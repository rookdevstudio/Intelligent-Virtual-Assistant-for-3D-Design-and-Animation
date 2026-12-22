"""Shared visual click hints for the local Blender tutor. No synthetic input."""
import math
import time
import textwrap
import bpy

IDLE=15.0


def phase(elapsed):
    return None if elapsed<IDLE else (elapsed-IDLE)%3.3


def hand(shape,box,t,s):
    a,d,w,h=box
    travel=(1-min(1,t/.9))**3
    x=a+w*.74+42*s*travel
    y=d+h*.48+53*s*travel
    if .9<t<1.7:
        radius=(6+(t-.9)*21)*s
        shape([(x+radius*math.cos(i*math.pi/20),y+radius*math.sin(i*math.pi/20))
               for i in range(41)],(1,.78,.24,1),'LINE_STRIP')
    shape([(x,y),(x+3*s,y-24*s),(x+10*s,y-15*s),(x+21*s,y-14*s)],(1,.8,.19,1))


def activity(e):
    return (not e.type.startswith('TIMER') and
            (e.value=='PRESS' or (e.type=='MOUSEMOVE' and
             (e.mouse_x,e.mouse_y)!=(e.mouse_prev_x,e.mouse_prev_y))))


def fmt(values):
    return '   '.join(f'{a} {v:g}' for a,v in zip('XYZ',values))


def entry(f):
    from .studies import STUDIES
    if f.topic=='Model project' and f.study:
        rows=STUDIES[f.study]['steps']
        if 0<=f.index<len(rows):return rows[f.index]


def step_action(c,f,v,task,key,detail,why):
    from . import project_steps as project,spin
    ta=c.window_manager.rookvision_settings.tamil
    def tr(en,tn):return tn if ta else en
    obj=spin.active(c) if not f.topic else None
    if not f.topic and obj:
        if c.mode!='OBJECT':return 'detail','Tab → Object Mode','Tab'
        if obj.type=='EMPTY':return 'trace',tr('Trace outline','வரையத் தொடங்கு'),'Bottom centre → Right edge'
        if spin.screw(obj) and spin.screw(obj).show_viewport:
            return 'outline',tr('Edit outline','வடிவத்தை மாற்று'),'Outline → Tab → G'
        return 'spin','Spin 360°','Z   /   360°'
    if not f.topic:return 'detail',tr('View tip','உதவிக் குறிப்பு'),key or detail
    if v['kind']=='done':return 'close',tr('End guide','முடி'),tr('Close the finished guide','பயிற்சியை மூடவும்')
    if f.hold:return 'next',tr('Resume','தொடரவும்'),tr('Next to resume','அடுத்து அழுத்தவும்')
    if why:return 'detail',tr('Check selection','தேர்வைச் சரிபார்'),why
    if task:
        if f.topic==project.TOPIC:
            p=project.PARTS[f.index]
            dims=fmt([d*.1 for d in p['size']])
            return 'assist',tr('Add part','பாகம் சேர்')+'  ·  '+p['name'],dims+' m'
        return 'assist',tr('Do step','செய்')+'  ·  '+task,key or task
    r=entry(f)
    if r:
        if 'dimensions_cm' in r:return 'size',tr('Set dimensions','அளவு கொடு'),fmt(r['dimensions_cm'])+' cm'
        if 'location_cm' in r:return 'move',tr('Set location','இடம் அமை'),fmt(r['location_cm'])+' cm'
        if 'bevel_cm' in r:return 'bevel','Bevel  ·  4 segments',f"Amount {r['bevel_cm']:g} cm"
        if r['title']=='Set the starting point':return 'origin',tr('Centre 3D cursor','மையத்தில் வை'),'X 0   Y 0   Z 0'
        if r['title']=='Start with a Cylinder':return 'detail',tr('Prepare the scene','முதலில் தயார் செய்'),'Cube → H   /   Object Mode'
        if r.get('guide_tip') and not r['start']:
            return 'detail',tr('Step details','படி விவரம்'),r['guide_tip']
        if r['start']:
            value=r.get("guide_tip",key)
            if 'radii_cm' in r:value='Radii   %g / %g cm'%tuple(r['radii_cm'])
            if r['shape']=='Circle':value='Radius   2.28 cm'
            return 'add',tr('Add ','சேர்  ')+r['shape'],value
        if r['title']=='Bring it into view':return 'frame','Frame Selected','Numpad .'
        if r['title']=='Switch to front view':return 'front','Front View','Numpad 1'
        if r['title']=='Apply the scale':return 'scale','Apply Scale','Ctrl+A → Scale'
    return 'detail',tr('Step details','படி விவரம்'),key or v['where'] or detail


class ROOK_OT_guided_value(bpy.types.Operator):
    """Apply only a fixed library instruction after a click on its button."""
    bl_idname='rookvision.guided_value'
    bl_label='Apply guide value'
    bl_options={'UNDO','INTERNAL'}
    expected:bpy.props.StringProperty(options={'SKIP_SAVE'})

    def execute(self,c):
        from . import studio_native as live,project_steps as project,progress
        f=live.FLOW
        r=entry(f)
        if not r or f.hold or not live.SESSION or c.scene.as_pointer()!=project.SCENE:
            return {'CANCELLED'}
        kind=step_action(c,f,f.view(live.LAST),None,r['keys'],'','')[0]
        if self.expected!=f'{project.IDENT}/{f.index}/{kind}':return {'CANCELLED'}
        if c.mode!='OBJECT':
            self.report({'WARNING'},'Tab → Object Mode')
            return {'CANCELLED'}
        cm=.01/(c.scene.unit_settings.scale_length or 1)
        if kind=='origin':
            c.scene.cursor.location=(0,0,0)
            return {'FINISHED'}
        if kind=='add':
            shape=r['shape']
            if shape=='Cylinder':return bpy.ops.mesh.primitive_cylinder_add()
            if shape=='Cube':return bpy.ops.mesh.primitive_cube_add()
            if shape=='UV Sphere':return bpy.ops.mesh.primitive_uv_sphere_add()
            if shape=='Bézier':return bpy.ops.curve.primitive_bezier_curve_add()
            if shape=='Circle':return bpy.ops.mesh.primitive_circle_add(radius=2.28*cm)
            if shape=='Torus':
                radii=r.get('radii_cm') or r.get('preset_radii_cm')
                if not radii:return bpy.ops.mesh.primitive_torus_add()
                return bpy.ops.mesh.primitive_torus_add(major_radius=radii[0]*cm,minor_radius=radii[1]*cm)
            return {'CANCELLED'}
        if kind=='front':return bpy.ops.view3d.view_axis(type='FRONT')
        if kind=='frame':return bpy.ops.view3d.view_selected()
        ob=c.view_layer.objects.active
        owner=getattr(getattr(f,'watch',None),'owner',None)
        if not ob or not ob.select_get() or len(c.selected_objects)!=1 or ob.type!='MESH' or (
                owner and progress.uid(ob)!=owner) or (not owner and (progress.primitive(ob)!=r['shape'] or
                progress.uid(ob) in getattr(getattr(f,'watch',None),'initial',()))):
            self.report({'WARNING'},'Select only the part shown in the current step')
            return {'CANCELLED'}
        if kind=='size':ob.dimensions=tuple(a*cm for a in r['dimensions_cm'])
        elif kind=='move':ob.location=tuple(a*cm for a in r['location_cm'])
        elif kind=='scale':return bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        elif kind=='bevel':
            m=next((m for m in ob.modifiers if m.type=='BEVEL'),None)
            if not m:m=ob.modifiers.new('Bevel','BEVEL')
            m.width=r['bevel_cm']*cm
            m.segments=4
        else:return {'CANCELLED'}
        return {'FINISHED'}


def current(c):
    from . import studio_native as live,project_steps as project,spin
    f=live.FLOW
    obj=spin.active(c) if not f.topic else None
    mod=spin.screw(obj) if obj and obj.type=='MESH' else None
    return (c.scene.session_uid,f.topic,id(f.history),f.index,f.hold,f.tamil,
            project.IDENT if f.topic==project.TOPIC else None,
            obj.session_uid if obj else None,bool(mod and mod.show_viewport),
            c.mode if not f.topic else None)


def dispatch(c,spec):
    from . import studio_native as live,project_steps as project
    kind,title,tip,task,detail=spec
    if kind=='assist':
        if live.FLOW.topic==project.TOPIC and c.scene.as_pointer()!=project.SCENE:return
        bpy.ops.rookvision.assist(expected=task)
    elif kind=='next':bpy.ops.rookvision.live_next()
    elif kind=='back':bpy.ops.rookvision.previous()
    elif kind=='close':bpy.ops.rookvision.end()
    elif kind=='trace':bpy.ops.rookvision.trace_half('INVOKE_DEFAULT')
    elif kind=='spin':bpy.ops.rookvision.spin360()
    elif kind=='outline':bpy.ops.rookvision.show_outline()
    elif kind=='detail':
        def contents(self,context):
            for line in textwrap.wrap(tip,64):self.layout.label(text=line,icon='INFO')
            if detail!=tip:
                for line in textwrap.wrap(detail,65):self.layout.label(text=line)
        c.window_manager.popup_menu(contents,title=title)
    else:
        bpy.ops.rookvision.guided_value(expected=f'{project.IDENT}/{live.FLOW.index}/{kind}')


class Pointer:
    """The drawing and event handlers use the same per-region hit rectangles."""
    def __init__(self):
        self.stamp=None
        self.targets={}
        self.last=time.monotonic()
        self.focus=None
        self.cooldown=0

    def track(self,c):
        stamp=current(c)
        if self.stamp!=stamp:
            self.stamp=stamp
            self.last=time.monotonic()
            self.targets.clear()

    def event(self,c,window,e):
        from . import coffee_guide
        if window.as_pointer() in coffee_guide.ACTIVE:
            self.targets.clear()
            self.last=time.monotonic()
            return False
        settings=c.window_manager.rookvision_settings
        if not settings.live_studio or not settings.show_guide:
            self.targets.clear()
            return False
        now=time.monotonic()
        if e.type.startswith('TIMER'):
            if self.targets and now-self.last>=IDLE:
                for a in window.screen.areas:
                    if a.type=='VIEW_3D':a.tag_redraw()
            return False
        if not activity(e):return False
        self.last=now
        for area in window.screen.areas:
            if area.type!='VIEW_3D':continue
            if not (area.x<=e.mouse_x<area.x+area.width and area.y<=e.mouse_y<area.y+area.height):continue
            for region in area.regions:
                if region.type!='WINDOW':continue
                x,y=e.mouse_x-region.x,e.mouse_y-region.y
                if not (0<=x<region.width and 0<=y<region.height):continue
                rid=region.as_pointer()
                self.focus=rid
                if e.type!='LEFTMOUSE' or e.value!='PRESS':return False
                record=self.targets.get(rid)
                if not record:return False
                stamp,extent,items=record
                if extent!=(region.width,region.height):return False
                for kind,(a,b,w,h),spec in items:
                    if not (a<=x<a+w and b<=y<b+h):continue
                    with c.temp_override(window=window,area=area,region=region):
                        if current(c)!=stamp:return True
                        if kind=='show':self.last=now-IDLE
                        elif now>=self.cooldown:
                            self.cooldown=now+.35
                            try:dispatch(c,spec)
                            except RuntimeError as err:
                                from . import studio_native as live
                                live.NOTICE=str(err)[:120]
                        area.tag_redraw()
                    return True
        return False

    def draw(self,c,bounds,spec,nav,scale):
        import blf,gpu
        from gpu_extras.batch import batch_for_shader
        self.track(c)
        x,y,w,h=bounds
        rid=c.region.as_pointer()
        gap=5
        aux=min(w*.185,92*scale)
        n=1+len(nav)
        bw=w-n*(aux+gap)
        items=[(spec[0],(x,y,bw,h),spec)]
        for i,k in enumerate(['show']+nav):
            name={'show':'Show me','back':'< Back','next':'Next >'}[k]
            items.append((k,(x+bw+gap+i*(aux+gap),y,aux,h),(k,name,'',None,'')))
        self.targets[rid]=(self.stamp,(c.region.width,c.region.height),items)
        shader=gpu.shader.from_builtin('UNIFORM_COLOR')
        def shape(points,color,mode='TRI_FAN'):
            shader.bind()
            shader.uniform_float('color',color)
            batch_for_shader(shader,mode,{'pos':points}).draw(shader)
        def button(box,label,bg,fg):
            a,b,width,height=box
            shape([(a,b),(a+width,b),(a+width,b+height),(a,b+height)],bg)
            blf.size(0,max(10,round(13*scale)))
            txt=label
            while txt and blf.dimensions(0,txt)[0]>width-14:txt=txt[:-1]
            if txt!=label:txt=txt[:-1]+'…'
            blf.position(0,a+(width-blf.dimensions(0,txt)[0])/2,b+height*.35,0)
            blf.color(0,*fg)
            blf.draw(0,txt)
        for i,(_,box,info) in enumerate(items):
            button(box,info[1],(.25,.88,.68,1) if i==0 else (.1,.17,.22,1),
                   (.01,.035,.05,1) if i==0 else (.96,.98,1,1))
        t=phase(time.monotonic()-self.last)
        if t is None or (self.focus in self.targets and self.focus!=rid):
            button((x,y+h+3,w,26*scale),spec[2] or spec[1],(.04,.09,.12,1),(.8,.91,1,1))
            return
        button((x,y+h+3,w,26*scale),spec[2] or spec[1],(.15,.085,.008,1),(1,.84,.32,1))
        hand(shape,items[0][1],t,scale)

