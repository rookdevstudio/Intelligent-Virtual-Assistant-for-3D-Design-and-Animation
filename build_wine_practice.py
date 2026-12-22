"""Create a new, self-contained, editable Blender practice file in a factory process."""
from pathlib import Path
import math, sys, bpy
from mathutils import Vector,Quaternion
from rook_vision_tutor import spin

root=Path(__file__).resolve().parent
target=root/'Wine_Glass_360.blend'
assert bpy.app.background and '--factory-startup' in sys.argv and not bpy.data.filepath
if target.exists():raise RuntimeError('Practice file already exists. Preserve any learner edits.')
c=bpy.context
scene=c.scene
for obj in list(scene.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
scene.name='ROOK • Trace to glass'
bpy.ops.rookvision.wine_glass()
profile=c.active_object
ref=spin.reference(profile)
ref.name='01 • Front reference'
ref.location.x=profile.location.x=-1.66
profile.name='02 • Right half outline'
obj=spin.profile(c,ref,spin.PATH,Vector((1.66,0,0)),'03 • Finished glass')
spin.revolve(obj)
ref.hide_set(False)
del obj['rook_spin_ref']
del obj[spin.MARK]
# Leave an editable Screw modifier, disabled, on the practice copy too.
spin.revolve(profile)
ref.hide_set(False)
spin.select(c,profile)
bpy.ops.rookvision.show_outline()
profile.hide_render=False
# No renderable faces on the left until the learner spins the outline.
rig=bpy.data.collections.new('Studio • F12')
scene.collection.children.link(rig)
def add(name,data,loc):
    ob=bpy.data.objects.new(name,data)
    rig.objects.link(ob)
    ob.location=loc
    return ob
center=Vector((1.66,0,2.09))
def aim(o,target=center):
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
cam=add('Studio camera',bpy.data.cameras.new('Portrait'),(1.66,-11,5.55))
aim(cam)
cam.data.lens=67
scene.camera=cam
def light(name,loc,energy,color,width,height):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE'
    data.energy=energy
    data.color=color
    data.size=width
    data.size_y=height
    aim(add(name,data,loc))
light('Left strip',(-1.8,-1.4,3.1),380,(.66,.88,1),.65,5)
light('Right strip',(4.5,-.4,3.0),450,(1,.85,.62),.4,5)
light('Rim',(2.1,3.1,6.2),750,(.56,.91,1),4,2)
light('Top',(.7,-1.2,7),280,(.84,.97,1),3,3)
mesh=bpy.data.meshes.new('Studio floor')
mesh.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)])
floor=add('Slate',mesh,(0,0,-.001))
mat=bpy.data.materials.new('Deep teal slate')
mat.use_nodes=True
bsdf=mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value=(.028,.075,.1,1)
bsdf.inputs['Roughness'].default_value=.29
mesh.materials.append(mat)
scene.world.color=(.075,.1,.13)
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.15,.195,.26,1)
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.cycles.max_bounces=12
scene.cycles.transmission_bounces=10
scene.render.resolution_x=600
scene.render.resolution_y=750
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
for o in rig.objects:o.hide_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active
            s.region_3d.view_location=(0,0,2.1)
            s.region_3d.view_distance=8
            s.region_3d.view_rotation=Quaternion((1,1,0,0)).normalized()
            s.region_3d.view_perspective='ORTHO'
            s.overlay.show_floor=False
            s.overlay.show_axis_x=False
            s.overlay.show_axis_y=False
            s.overlay.show_cursor=False
            s.shading.color_type='MATERIAL'
            s.shading.show_cavity=True
        if area.type=='PROPERTIES':area.spaces.active.context='MODIFIER'
note=bpy.data.texts.new('START HERE')
note.write('Left • Select the outline and click Spin 360° in the ROOK header. Without ROOK, enable the monitor and camera icons on the Screw modifier.\nRight • Finished example. Middle mouse to orbit. F12 renders the example.\nTab to edit points. G moves a point. Ctrl + Shift + S saves your own copy.\nCreated by rookdevstudio')
spin.select(c,profile)
assert not spin.screw(profile).show_viewport
assert ref.data.packed_file and not ref.hide_get()
scene.render.filepath='//Glass_Render.png'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('PASS saved editable practice',flush=True)
scene.render.filepath=str(root/'Wine_Glass_Preview.png')
bpy.ops.render.render(write_still=True)
