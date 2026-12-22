"""Editable, dimensioned study objects. Fixed operators, no model-generated Python."""
import math
import bpy
from mathutils import Vector

MUG = [(0.80,0),(0.87,.012),(.93,.045),(.96,.11),(.967,.21),
       (1.0,2.21),(.998,2.257),(.985,2.284),(.965,2.297),(.94,2.30),
       (.92,2.29),(.906,2.268),(.90,2.235),(.87,.28),(.86,.22),
       (.84,.183),(.79,.158),(.72,.15)]
BOTTLE = [(.77,0),(.85,.015),(.89,.05),(.907,.15),(.91,.25),(.91,2.24),
          (.9,2.37),(.86,2.47),(.79,2.55),(.42,2.82),(.365,2.89),
          (.34,2.96),(.34,3.5),(.345,3.515),(.38,3.54),(.385,3.63),
          (.37,3.655),(.345,3.66),(.31,3.66),(.294,3.64),(.29,3.60),
          (.29,2.96),(.32,2.84),(.37,2.78),(.75,2.5),(.81,2.43),
          (.844,2.34),(.85,2.23),(.85,.23),(.84,.17),(.80,.125),(.74,.105)]


def vessel(profile, name, count=48):
    verts = [(r*math.cos(i*math.tau/count), r*math.sin(i*math.tau/count), z)
             for r,z in profile for i in range(count)]
    faces = [tuple(reversed(range(count)))]
    for j in range(len(profile)-1):
        for i in range(count):
            a = j*count+i
            b = j*count+(i+1)%count
            faces.append((a,b,b+count,a+count))
    faces.append(tuple(range(len(verts)-count,len(verts))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = len(p.vertices)==4
    return mesh


def handle():
    curve=bpy.data.curves.new('Grip path','CURVE')
    curve.dimensions='3D'
    curve.resolution_u=16
    curve.bevel_depth=.10
    curve.bevel_resolution=5
    curve.use_fill_caps=True
    spline=curve.splines.new('BEZIER')
    points=[(.96,1.86),(1.37,1.92),(1.64,1.68),(1.58,1.1),(1.30,.78),(.95,.60)]
    spline.bezier_points.add(len(points)-1)
    for pt,(x,z) in zip(spline.bezier_points,points):
        pt.co=(x,0,z)
        pt.handle_left_type=pt.handle_right_type='AUTO'
    return curve


class ROOK_OT_example(bpy.types.Operator):
    bl_idname='rookvision.study_model'
    bl_label='Add editable study model'
    bl_description='Create an editable study in a new collection at the 3D cursor. Undo with Ctrl+Z'
    bl_options={'REGISTER','UNDO'}
    kind:bpy.props.EnumProperty(items=[('MUG','Ceramic mug','Mesh and separate curve handle'),
                                       ('BOTTLE','Bottle','Hollow body and rounded lip'),
                                       ('CHAIR','Chair','Separate beveled seat, legs and backrest'),
                                       ('CRATE','Wooden crate','Four adjustable Array walls and a floor')])
    @classmethod
    def poll(cls,c):
        return c.mode=='OBJECT'

    def execute(self,c):
        label='ROOK / '+self.kind.title()
        group=bpy.data.collections.new(label)
        c.scene.collection.children.link(group)
        mat=bpy.data.materials.new(label)
        mat.diffuse_color={'MUG':(.12,.52,.42,1),'BOTTLE':(.12,.27,.56,1),'CHAIR':(.46,.21,.083,1),'CRATE':(.52,.24,.07,1)}[self.kind]
        mat.roughness=.26 if self.kind!='CHAIR' else .46
        def add(data,part,offset=(0,0,0),parent=None):
            obj=bpy.data.objects.new(part,data)
            group.objects.link(obj)
            obj.parent=parent
            obj.location=Vector(offset) if parent else c.scene.cursor.location+Vector(offset)
            data.materials.append(mat)
            return obj
        if self.kind in {'CHAIR','CRATE'}:
            def block(name,dims,pos,parent=None):
                from itertools import product
                mesh=bpy.data.meshes.new(name)
                vertices=[tuple(i*d/2 for i,d in zip(sign,dims)) for sign in product((-1,1),repeat=3)]
                mesh.from_pydata(vertices,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
                mesh.update()
                obj=add(mesh,name,pos,parent)
                mod=obj.modifiers.new('Soft edges','BEVEL')
                mod.width=.025
                mod.segments=3
                return obj
        if self.kind=='CRATE':
            mat.roughness=.6
            root=block('Crate floor',(1.8,1.8,.1),(0,0,.05))
            for sign in (-1,1):
                for dims,pos in [((2,.1,.42),(0,.95*sign,.16)),((.1,1.8,.42),(.95*sign,0,.16))]:
                    board=block('Slats',dims,pos,root)
                    board.modifiers[0].width=.015
                    board.modifiers[0].segments=2
                    array=board.modifiers.new('Board spacing','ARRAY')
                    array.count=4
                    array.relative_offset_displace=(0,0,1.1)
                    board.modifiers.move(1,0)
            tip='Select a wall and change Array > Count to add boards. Move the floor to move the crate.'
        elif self.kind=='CHAIR':
            root=block('Seat',(2,2,.16),(0,0,2))
            for x in (-.8,.8):
                for y in (-.8,.8):
                    block('Leg',(.16,.16,1.92),(x,y,-1.04),root)
                block('Back post',(.16,.16,1.85),(x,.8,1.005),root)
            block('Backrest',(1.47,.14,.79),(0,.8,1.48),root)
            tip='Select a leg and inspect its Bevel modifier. Move the seat to move all parts.'
        else:
            root=add(vessel(MUG if self.kind=='MUG' else BOTTLE,label),label)
            if self.kind=='MUG':
                add(handle(),'Editable grip',parent=root)
                tip='Select the handle, then Tab to edit its Bezier points. The grip is separate from the cup.'
            else:
                tip='Tab, press 2 and Alt+click a horizontal ring. Scale it to adjust the profile.'
        for ob in c.selected_objects:
            ob.select_set(False)
        root.select_set(True)
        c.view_layer.objects.active=root
        self.report({'INFO'},tip)
        return {'FINISHED'}


class ROOK_MT_studies(bpy.types.Menu):
    bl_idname='ROOK_MT_studies'
    bl_label='Add study model'
    def draw(self,c):
        self.layout.label(text='At 3D cursor  /  Object Mode')
        for key,label in [('MUG','Mug + Bezier handle'),('BOTTLE','Bottle + rounded lip'),('CHAIR','Chair + bevels'),('CRATE','Wooden crate + Array')]:
            self.layout.operator('rookvision.study_model',text=label).kind=key

