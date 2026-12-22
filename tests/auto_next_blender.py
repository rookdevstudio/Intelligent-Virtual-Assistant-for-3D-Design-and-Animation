"""Exercise the real timer, scene edits and dashboard messages in a clean Blender process."""
import bpy,sys
from pathlib import Path
assert bpy.app.background and '--factory-startup' in sys.argv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rook_vision_tutor import studio_native as live, progress, project_steps
from rook_vision_tutor.studio_link import fresh,command
from rookvision.project_plan import primitive,package,template
c=bpy.context
flow=live.FLOW
live.tick()

def check(index):
    c.view_layer.update()
    live.tick()
    packet=fresh('state')['workflow']
    assert packet['index']==index and flow.index==index,(index,packet['index'],packet['text'],live.NOTICE)
    assert 'Use Next to confirm' not in live.NOTICE
    return packet

def start(key):
    assert bpy.ops.rookvision.study_steps(key=key)=={'FINISHED'}

def key(ob,frame,value):
    ob.location.z=value
    ob.keyframe_insert(data_path='location',index=2,frame=frame)

cube=c.active_object
start('mug')
assert check(0)['auto_next']
cube.hide_set(True)
check(1)
check(2)
bpy.ops.mesh.primitive_cube_add()
check(2)
bpy.ops.mesh.primitive_cylinder_add()
check(3)
foot=c.active_object
foot.dimensions=(.0656,.0656,.03)
check(3)
foot.dimensions=(.0656,.0656,.0048)
check(4)
foot.location.z=.0024
check(5)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
check(6)
v=progress.viewport(c).region_3d
v.view_location=foot.location
v.view_distance=.12
check(7)
m=foot.modifiers.new('Bevel','BEVEL')
m.width=.0012
m.segments=2
check(7)
m.segments=4
check(8)
check(8)
bpy.ops.mesh.primitive_cylinder_add()
check(9)
assert flow.history==['verified']*9
flow.back()
assert not check(8)['auto_next']
check(8)
live.local_next()
check(9)
# Finish the mug body by editing real mesh vertices and faces.
import bmesh
body=c.active_object
body.dimensions=(.0856,.0856,.0882)
check(10)
body.location.z=.0479
check(11)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
check(12)
v.view_distance=.16
v.view_location=body.location
check(13)
v.view_rotation=(.70710678,.70710678,0,0)
check(14)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='VERT')
bpy.ops.mesh.select_all(action='DESELECT')
bm=bmesh.from_edit_mesh(body.data)
for vert in bm.verts:vert.select=vert.co.z<0
bmesh.update_edit_mesh(body.data)
check(15)
for vert in bm.verts:
    if vert.select:
        vert.co.x*=.83
        vert.co.y*=.83
bmesh.update_edit_mesh(body.data)
bpy.ops.object.mode_set(mode='OBJECT')
check(16)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.mesh.select_all(action='DESELECT')
bm=bmesh.from_edit_mesh(body.data)
max(bm.faces,key=lambda f:f.calc_center_median().z).select_set(True)
bmesh.update_edit_mesh(body.data)
check(17)
bpy.ops.mesh.inset(thickness=.0035)
check(18)
bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value':(0,0,-.082)})
check(19)
bpy.ops.object.mode_set(mode='OBJECT')
check(20)
bpy.ops.mesh.primitive_torus_add(major_radius=.0425,minor_radius=.00055)
check(21)
print('PASS mug, wrong primitive, partial dimensions, scale, framing, bevel, repeated shape, Back and Next')
command(live.SESSION,'start',project='Ball',plan=[{'study':'bounce'}],tamil=True)
assert check(0)['study']=='bounce'
check(0)
bpy.ops.mesh.primitive_cylinder_add()
check(1)
pad=c.active_object
pad.dimensions=(.2,.2,.01)
check(1)
pad.location.z=.005
check(2)
bpy.ops.mesh.primitive_uv_sphere_add()
check(3)
ball=c.active_object
ball.dimensions=(.1,.1,.1)
ball.location.z=.06
bpy.ops.object.shade_smooth()
check(4)
key(ball,1,.06)
key(ball,6,.15)
check(4)
key(ball,6,.273)
check(5)
key(ball,11,.06)
check(5)
key(ball,13,.06)
assert check(6)['kind']=='done'
print('PASS Tamil bouncing ball, all steps including location keys and completion')
start('toycar')
check(0)
bpy.ops.mesh.primitive_cube_add()
check(1)
car=c.active_object
car.dimensions=(.26,.126,.055)
c.view_layer.update()
car.location.z=.062
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
check(1)
mod=car.modifiers.new('round','BEVEL')
mod.width=.017
mod.segments=4
check(2)
check(2)
bpy.ops.mesh.primitive_cube_add()
check(3)
print('PASS car, applied scale and rounded body, second cube')
for name in ('cube','cylinder','sphere','cone','torus'):
    p=primitive(name,False)
    assert project_steps.start(c,flow,p['plan'],p['project'],False)
    check(0)
    c.scene.cursor.location.x+=1
    check(1)
    assert bpy.ops.rookvision.assist()=={'FINISHED'}
    check(2)
    check(3)
    assert progress.close(c.active_object.location.x,c.scene.cursor.location.x)
print('PASS primitive plans, cursor and Add part')
p=package('robot',template('robot'),False,'template')
assert project_steps.start(c,flow,p['plan'],p['project'],False)
for i,item in enumerate(p['plan']):
    if not item.get('part'):break
    check(i)
    assert bpy.ops.rookvision.assist()=={'FINISHED'}
    check(i+1)
assert not check(i)['auto_next']
print('PASS multi-part model and manual review')
bpy.ops.rookvision.begin(topic='Add and transform mesh')
check(0)
bpy.ops.mesh.primitive_cube_add()
check(1)
c.active_object.location.y+=1
check(1)
c.active_object.location.x+=1
check(2)
c.active_object.rotation_euler.z+=.5
assert check(3)['kind']=='done'
print('PASS basic mesh lesson')

