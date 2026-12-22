"""Observe the current guide in Blender. Do not execute operators or edit the scene."""
from math import radians, isclose
import bmesh
from . import project_steps as project
from .studies import STUDIES
from .assist import action, TABS
from .workflow import steps_for


def uid(ob):
    return ob.session_uid if ob else None


def close(a,b):
    return isclose(a,b,rel_tol=.001,abs_tol=.00001)


def matches(values,target,factor=1):
    return all(v is None or close(x,v*factor) for x,v in zip(values,target))


def unit_scale(ob):
    return matches(ob.scale,(1,1,1))


def primitive(ob):
    """Use topology so a translated Blender UI or renamed object still works."""
    if not ob:return None
    if ob.type=='CURVE':
        return 'Bézier' if any(s.type=='BEZIER' for s in ob.data.splines) else None
    if ob.type!='MESH' or ob.mode!='OBJECT':return None
    data=ob.data
    v,e,f=len(data.vertices),len(data.edges),len(data.polygons)
    if (v,e,f)==(8,12,6):return 'Cube'
    if (v,e,f)==(4,4,1):return 'Plane'
    if v>=3 and e==v and not f:return 'Circle'
    if v>=6 and e*2==v*3 and f in (v//2,v//2+2):return 'Cylinder'
    if v>4 and f==v and e==2*(v-1):return 'Cone'
    if v>=9 and v==f and e==2*v:return 'Torus'
    if v>=10 and v-e+f==2 and f>v and len(data.polygons[0].vertices) in (3,4):
        # UV spheres have triangular caps and quad bands.
        if v<100000 and any(len(p.vertices)==4 for p in data.polygons):return 'UV Sphere'
    return None


def keyed(ob,path,axis,expected,linear=False):
    anim=ob.animation_data
    if not anim or not anim.action:return False
    for layer in anim.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(anim.action_slot) if anim.action_slot else None
            fc=bag.fcurves.find(path,index=axis) if bag else None
            if not fc:continue
            points={round(p.co.x,4):p for p in fc.keyframe_points}
            if all(f in points and (value is None or close(points[f].co.y,value))
                   for f,value in expected.items()):
                return not linear or points[min(expected)].interpolation=='LINEAR'
    return False


def simple(c,key,i,ob,cm,existing):
    # The five loops have different pivot points and keyframe channels.
    if not ob or c.mode!='OBJECT':return False
    if i>=len(STUDIES[key]['steps'])-2:
        last=i==len(STUDIES[key]['steps'])-1
        if key=='bounce':
            return primitive(ob)=='UV Sphere' and keyed(ob,'location',2,
                {11:6*cm,13:6*cm} if last else {1:6*cm,6:27.3*cm})
        if key=='hingebox':
            return keyed(ob,'rotation_euler',0,{44:radians(-99),73:0} if last else {1:0,30:radians(-99)})
        if key=='pendulum':
            return keyed(ob,'rotation_euler',1,{18:radians(-29),24:0} if last else {1:0,7:radians(29)})
        if key=='toycar':
            return ob.type=='EMPTY' and len(ob.children)>=6 and keyed(ob,'location',0,
                {37:9.5*cm,73:-9.5*cm} if last else {1:-9.5*cm})
        if key=='fan':
            return matches(ob.location,(0,-3.53,19),cm) and keyed(ob,'rotation_euler',1,
                {1:0,25:radians(360)} if last else {1:0},last)
    def at(obj,dims,pos):
        return matches(obj.dimensions,dims,cm) and matches(obj.location,pos,cm)
    def bevel(amount=None):
        return any(m.type=='BEVEL' and (m.width>0 if amount is None else
                   close(m.width,amount*cm) and m.segments==4) for m in ob.modifiers)
    if key=='bounce':
        if i==1:return at(ob,(20,20,1),(0,0,.5))
        return at(ob,(10,10,10),(0,0,6)) and all(p.use_smooth for p in ob.data.polygons)
    if key=='hingebox':
        if i==1:return at(ob,(24,16,1),(0,0,.5)) and unit_scale(ob)
        if i==5:return at(ob,(24.4,16.3,1.32),(0,8,9.21)) and unit_scale(ob)
    if key=='toycar':
        if i==1:return at(ob,(26,12.6,5.5),(0,0,6.2)) and unit_scale(ob) and bevel(1.7)
        if i==3:return at(ob,(14.2,11.4,6.2),(-1.4,0,10.6)) and bevel()
    if key=='pendulum' and i==3:return at(ob,(.64,.64,22),(0,-2.5,19))
    # Multi-object steps count only parts created during this exercise.
    parts=[o for o in c.scene.objects if uid(o) not in existing and o.type=='MESH']
    def have(dims,pos):
        return any(at(o,dims,pos) for o in parts)
    if key=='hingebox':
        return all(have((24,1,8),(0,y,5)) for y in (-7.5,7.5)) and all(
            have((1,14,8),(x,0,5)) for x in (-11.5,11.5))
    if key=='fan':
        if i==1:return have((16.8,16.8,1.65),(0,0,.825)) and have((2,2,16.5),(0,0,10.5))
        if i==3:return have((25.84,.74,25.84),(0,-3.5,19)) and any(
            primitive(o)=='Cylinder' and close(o.location.z,19*cm) for o in parts)
        return sum(primitive(o)=='UV Sphere' for o in parts)>=3 and matches(c.scene.cursor.location,(0,-3.53,19),cm)
    if key=='toycar':
        return all(have((6.88,6.88,2.32),(x,y,3.44)) for x in (-8,8) for y in (-6.65,6.65))
    if key=='pendulum':
        if i==1:return have((32,11,1.7),(0,0,.85)) and all(
            have((None,None,29),(x,None,None)) for x in (-14.6,14.6)) and have((31,None,None),(0,None,30))
        return len(ob.data.vertices)>100 and matches(ob.dimensions,(7.1,7.1,25.55),cm)
    return False


def material_state(ob):
    mat=ob.active_material if ob else None
    if not mat:return None
    tree=mat.node_tree
    node=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if tree else None
    return (uid(mat),tuple(mat.diffuse_color),tuple(node.inputs['Base Color'].default_value) if node else ())


def viewport(c):
    area=next((a for a in c.window.screen.areas if a.type=='VIEW_3D'),None)
    return area.spaces.active if area else None


def frame(view,ob):
    if not view or not ob:return False
    region=view.region_3d
    extent=max(ob.dimensions)
    return extent>0 and region.view_distance<extent*6 and (region.view_location-ob.matrix_world.translation).length<extent*.6


def face_data(ob):
    bm=bmesh.from_edit_mesh(ob.data)
    if len(bm.verts)>12000:return None
    selected=[f for f in bm.faces if f.select]
    if len(selected)!=1:return None
    f=selected[0]
    return (len(bm.faces),f.calc_center_median().z,max(v.co.xy.length for v in f.verts))


class Watch:
    def __init__(self,c,flow):
        self.scene=uid(c.scene)
        self.history=flow.history
        self.manual=False
        self.initial={uid(o) for o in c.scene.objects}
        self.cursor=tuple(c.scene.cursor.location)
        self.owner=None
        self.arm(c,flow)

    def arm(self,c,flow):
        self.index=flow.index
        self.before={uid(o) for o in c.scene.objects}
        ob=c.view_layer.objects.active
        self.active=uid(ob)
        self.loc=tuple(ob.location) if ob else ()
        self.rot=tuple(ob.rotation_euler) if ob else ()
        self.scale=tuple(ob.scale) if ob else ()
        self.face=face_data(ob) if c.mode=='EDIT_MESH' and ob else None
        space=viewport(c)
        self.view=tuple(space.region_3d.view_rotation) if space else ()
        self.count=len(ob.data.vertices) if ob and ob.type=='MESH' else 0
        self.material=material_state(ob)

    def check(self,c,flow,state):
        ob=c.view_layer.objects.active
        if flow.topic!=project.TOPIC:
            return self.lesson(c,flow,ob,state)
        if not flow.study:
            return self.plan(c,flow,ob,state)
        model=STUDIES[flow.study]
        row=model['steps'][flow.index]
        cm=.01/(c.scene.unit_settings.scale_length or 1)
        name=row['title']
        if name=='Start with a Cylinder':
            return c.mode=='OBJECT' and not any(
                o.type=='MESH' and o.name=='Cube' and o.visible_get() for o in c.view_layer.objects)
        if name=='Set the starting point':
            return c.mode=='OBJECT' and c.scene.cursor.location.length<.00001
        if row['start']:
            if c.mode!='OBJECT' or not ob or not ob.select_get():return False
            baseline=self.initial if flow.index==2 and not model.get('simple') else self.before
            if uid(ob) in baseline or primitive(ob)!=row['shape']:return False
            if 'radii_cm' in row:
                major,minor=row['radii_cm']
                if not matches(ob.dimensions,(2*(major+minor),2*(major+minor),2*minor),cm):return False
            if row['shape']=='Circle' and not close(ob.dimensions.x,4.56*cm):return False
            self.owner=uid(ob)
            return True
        if not ob:return False
        if model.get('simple'):
            if flow.index in (1,3,5) and (flow.study,flow.index) in SINGLE and self.owner and uid(ob)!=self.owner:
                return False
            return simple(c,flow.study,flow.index,ob,cm,self.initial)
        if 'dimensions_cm' in row or 'location_cm' in row or name in ('Apply the scale','Soften the edges'):
            if c.mode!='OBJECT' or not ob.select_get() or (self.owner and uid(ob)!=self.owner):return False
            if 'dimensions_cm' in row:return matches(ob.dimensions,row['dimensions_cm'],cm)
            if 'location_cm' in row:return matches(ob.location,row['location_cm'],cm)
            if name=='Apply the scale':return unit_scale(ob)
            return any(m.type=='BEVEL' and close(m.width,row['bevel_cm']*cm) and m.segments==4 for m in ob.modifiers)
        view=viewport(c)
        if name=='Bring it into view':return frame(view,ob) and (not self.owner or uid(ob)==self.owner)
        if name=='Switch to front view':return bool(view and abs(view.region_3d.view_rotation.x-.707107)<.001 and abs(view.region_3d.view_rotation.w-.707107)<.001 and abs(view.region_3d.view_rotation.y)<.001)
        if name=='Angle the leg' and c.mode=='OBJECT' and uid(ob)==self.active and ob.type=='MESH':
            verts=ob.data.vertices
            if not 6<=len(verts)<=1000:return False
            top=max(v.co.z for v in verts)
            ring=[v.co.x for v in verts if close(v.co.z,top)]
            return close(sum(ring)/len(ring),-5.8*cm) and not view.local_view
        if name=='Return to Object Mode':return c.mode=='OBJECT' and uid(ob)==self.active
        if name in ('Stand it upright','Stand the curve upright'):return close(ob.rotation_euler.x,radians(90))
        if name=='Choose the rotation center':return c.scene.tool_settings.transform_pivot_point=='CURSOR' and matches(c.scene.cursor.location,(0,0,row['pivot_cm']),cm)
        if name=='Restore the pivot':return c.scene.tool_settings.transform_pivot_point=='MEDIAN_POINT' and c.scene.cursor.location.length<.00001
        if name=='Add your first material':return bool(ob.active_material and ob.select_get())
        if name=='Bring the bezel forward':return close(ob.location.y,-2.59*cm)
        if name=='Turn the hand':return close(ob.rotation_euler.y,radians(float(row['keys'].split()[-1])))
        if name=='Resize the curve':return ob.type=='CURVE' and unit_scale(ob) and matches(ob.location,(5,0,5),cm)
        if name=='Thicken the grip':return ob.type=='CURVE' and close(ob.data.bevel_depth,.52*cm)
        if name=='Shape the grip':
            return c.mode=='EDIT_CURVE' and any(len(s.bezier_points)>2 for s in ob.data.splines)
        if name in ('Give the wall thickness','Thicken the dome','Raise the ring'):
            thickness={'Give the wall thickness':.22,'Thicken the dome':.3,'Raise the ring':.24}[name]
            return any(m.type=='SOLIDIFY' and close(m.thickness,thickness*cm) for m in ob.modifiers)
        if name=='Repeat the grip':return any(m.type=='ARRAY' and m.count==56 and m.use_object_offset and m.offset_object for m in ob.modifiers)
        if name=='Set the repeat angle':return ob.type=='EMPTY' and close(ob.rotation_euler.z,radians(6.428571))
        if name=='Center the rotation':return ob.location.length<.00001 and uid(ob)==self.active
        if name=='Duplicate the foot':return uid(ob) not in self.before and close(ob.location.x,4*cm)
        if name in ('Mark twelve hours','Fill each gap','Space four legs','Copy the pads'):
            copies={'Mark twelve hours':11,'Fill each gap':47,'Space four legs':3,'Copy the pads':3}
            return sum(uid(o) not in self.before and o.type=='MESH' and len(o.data.vertices)==self.count for o in c.scene.objects)>=copies[name]
        return self.edit(c,ob,name,cm,row)

    def edit(self,c,ob,name,cm,row):
        if name=='Scale the bottom ring' and c.mode=='OBJECT' and ob.type=='MESH' and 6<=len(ob.data.vertices)<10000:
            verts=ob.data.vertices
            z=min(v.co.z for v in verts)
            return close(max(v.co.xy.length for v in verts if close(v.co.z,z)),.83*max(v.co.xy.length for v in verts))
        if c.mode!='EDIT_MESH' or uid(ob)!=self.active:return False
        bm=bmesh.from_edit_mesh(ob.data)
        if not 0<len(bm.verts)<12000:return False
        if name=='Narrow the base':
            z=min(v.co.z for v in bm.verts)
            return all(v.select==close(v.co.z,z) for v in bm.verts)
        if name=='See through the sphere':
            space=viewport(c)
            return bool(space and space.shading.show_xray and not ob.data.total_vert_sel)
        if name=='Keep the upper half':return min(v.co.z for v in bm.verts)>=-.00001 and len(bm.verts)<self.count
        if name=='Open the neck':return bool(self.face and len(bm.faces)==self.face[0]-1)
        face=face_data(ob)
        if not face:return False
        n,z,r=face
        if name in ('Select the leg top','Select the top face'):
            return c.tool_settings.mesh_select_mode[2] and close(z,max(v.co.z for v in bm.verts))
        if not self.face:return False
        count,height,radius=self.face
        if name=='Make the lip':return n>count and abs(radius-r-.35*cm)<.025*cm
        if name=='Make two inset rings':return n>count and abs(radius-r-6*cm)<.1*cm
        if name=='Push the center down':return n>count and close(height-z,8.2*cm)
        if name=='Dip the middle':return close(height-z,.85*cm)
        if name=='Lift the top':return n>count and close(z-height,float(row['keys'].split()[2][:-2])*cm)
        if name=='Taper the shoulder':return close(r,radius*float(row['keys'].split()[2]))
        return False

    def plan(self,c,flow,ob,state):
        i=flow.index
        parts=project.PARTS
        single=len(parts)==5 and parts[1] and sum(bool(p) for p in parts)==1
        if single and i==0:
            if c.mode=='OBJECT' and not matches(c.scene.cursor.location,self.cursor):
                project.ORIGIN=c.scene.cursor.location.copy()
                return True
            return False
        if not ob or c.mode!='OBJECT':return False
        part=parts[i]
        if part:
            if uid(ob) in self.before or not ob.select_get():return False
            shape={'sphere':'UV Sphere'}.get(part['shape'],part['shape'].title())
            if ob.get('rook_part')!=project.IDENT+'-'+str(i):
                if primitive(ob)!=shape:return False
                if not single and (not matches(ob.dimensions,part['size'],.1) or
                      not matches(ob.location,[a+.1*b for a,b in zip(project.ORIGIN,part['pos'])])):return False
            self.owner=uid(ob)
            return True
        if single and self.owner==uid(ob):
            if i==2:return unit_scale(ob) and matches(ob.dimensions,parts[1]['size'],.1)
            if i==3:return (any(m.type=='BEVEL' for m in ob.modifiers) if parts[1]['shape']=='cube'
                             else bool(ob.data.polygons and ob.data.polygons[0].use_smooth))
        return bool((single or any(parts)) and i==len(parts)-1 and ob.active_material and state['shading'] in ('MATERIAL','RENDERED'))

    def lesson(self,c,flow,ob,state):
        task=action(flow)
        if task in TABS:return state['properties']==TABS[task]
        if task in ('Add cube','Add sphere','Add cylinder','Add plane'):
            return uid(ob) not in self.before and primitive(ob)=={'Add sphere':'UV Sphere'}.get(task,task[4:].title())
        if task in ('Add armature','Add empty','Add area light','Add camera'):
            return bool(ob and uid(ob) not in self.before and ob.type=={'Add armature':'ARMATURE','Add empty':'EMPTY','Add area light':'LIGHT','Add camera':'CAMERA'}[task] and (ob.type!='LIGHT' or ob.data.type=='AREA'))
        if task and task.endswith(' workspace'):return c.workspace.name==task[:-10]
        if task=='Camera view':return bool(viewport(c) and viewport(c).region_3d.view_perspective=='CAMERA')
        if task=='Orbit right':return bool(viewport(c) and tuple(viewport(c).region_3d.view_rotation)!=self.view)
        if task=='Front view':return bool(viewport(c) and close(viewport(c).region_3d.view_rotation.x,.707107) and close(viewport(c).region_3d.view_rotation.w,.707107))
        if not ob:return False
        if task=='Start X move':return uid(ob)==self.active and not close(ob.location.x,self.loc[0])
        if task=='Start Z rotation':return uid(ob)==self.active and not close(ob.rotation_euler.z,self.rot[2])
        if task=='Base Color':
            value=material_state(ob)
            return bool(value and self.material and value[0]==self.material[0] and value!=self.material)
        if task=='Show overlays':return bool(viewport(c) and viewport(c).overlay.show_overlays)
        if task=='Select mesh':return state.get('selected') and ob.type=='MESH'
        if task=='Edit Mode':return c.mode=='EDIT_MESH'
        if task=='Edge Select':return c.mode=='EDIT_MESH' and c.tool_settings.mesh_select_mode[1] and state['selected_edges']>0
        if task=='Select all faces':return c.mode=='EDIT_MESH' and state['selected_faces']==len(ob.data.polygons)>0
        if task=='Pose Mode':return c.mode=='POSE'
        if task=='Weight Paint Mode':return c.mode=='PAINT_WEIGHT'
        if task=='Add mirror':return any(m.type=='MIRROR' for m in ob.modifiers)
        if task=='New geometry nodes':return any(m.type=='NODES' for m in ob.modifiers)
        if task=='Frame 1':return ob.select_get() and c.scene.frame_current==1
        if task=='Insert location key':return keyed(ob,'location',0,{1:None})
        if task=='Frame 60':return c.scene.frame_current==60 and keyed(ob,'location',0,{60:None})
        if task=='Frame selected':return frame(viewport(c),ob)
        if task in ('Start extrusion','Start bevel','Start loop cut') and c.mode=='EDIT_MESH' and uid(ob)==self.active:
            return len(bmesh.from_edit_mesh(ob.data).verts)>self.count
        return False


SINGLE={('bounce',1),('bounce',3),('toycar',1),('toycar',3),('hingebox',1),('hingebox',5),('pendulum',3)}
REVIEW={'Glaze and inspect','Choose the finishes','Light the diffuser','Choose the wood finish','Color the dial','Check and save'}


def arm(c,flow):
    flow.watch=Watch(c,flow)


def automatic(flow):
    if not flow.topic or flow.hold or flow.index>=len(steps_for(flow.topic)):return False
    if flow.topic==project.TOPIC:
        if flow.study:return STUDIES[flow.study]['steps'][flow.index]['title'] not in REVIEW
        if project.PARTS[flow.index]:return True
        if len(project.PARTS)==5 and project.PARTS[1] and sum(bool(p) for p in project.PARTS)==1:return True
        return bool(any(project.PARTS) and flow.index==len(project.PARTS)-1)
    return bool(steps_for(flow.topic)[flow.index].check or action(flow) not in (None,'Unwrap menu'))


def observe(c,flow,state):
    """Take at most one step per poll. Manual navigation always wins."""
    if not flow.topic or flow.hold or flow.index>=len(steps_for(flow.topic)):return False
    w=getattr(flow,'watch',None)
    if not w or w.history is not flow.history:
        arm(c,flow)
        return False
    if w.scene!=uid(c.scene):return False
    if w.manual:
        # Publish the requested step before considering an already satisfied condition.
        w.manual=False
        return False
    if w.index!=flow.index:
        w.arm(c,flow)
        return False
    if not automatic(flow) or steps_for(flow.topic)[flow.index].check:return False
    if any(op.bl_idname.startswith(('TRANSFORM_OT_','MESH_OT_','CURVE_OT_')) for op in getattr(c.window,'modal_operators',())):return False
    if not w.check(c,flow,state):return False
    if not flow.advance(state,manual=True):return False
    flow.history[-1]='verified'
    w.arm(c,flow)
    return True

