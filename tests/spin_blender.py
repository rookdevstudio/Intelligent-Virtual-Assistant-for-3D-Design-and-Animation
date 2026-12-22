"""Run in a disposable factory scene with blender/start_tutor.py loaded."""
import bpy, math, bmesh, tempfile
from pathlib import Path
from rook_vision_tutor import spin

assert bpy.app.background
c=bpy.context
old=set(c.scene.objects)
def check(obj):
    c.view_layer.update()
    ev=obj.evaluated_get(c.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        volume=bm.calc_volume(signed=True)
        print('Mesh',len(bm.faces),'volume',volume,'open edges',sum(not e.is_manifold for e in bm.edges))
        assert len(bm.faces)>500
        assert all(e.is_manifold for e in bm.edges)
        assert volume>0
        assert not any(f.calc_area()<1e-10 for f in bm.faces)
    finally:
        bm.free()
        ev.to_mesh_clear()

assert bpy.ops.rookvision.wine_glass()=={'FINISHED'}
obj=c.active_object
ref=spin.reference(obj)
assert ref.data.packed_file and ref.empty_image_depth=='BACK'
assert tuple(ref.data.size)==(700,1200)
assert ref.hide_render and not ref.hide_get()
assert len(obj.data.vertices)==113 and len(obj.data.edges)==112
for i in range(2):
    assert bpy.ops.rookvision.spin360()=={'FINISHED'}
    assert len(obj.modifiers)==1 and ref.hide_get()
    assert math.isclose(spin.screw(obj).angle,math.tau,abs_tol=1e-5)
    check(obj)
    assert abs(obj.dimensions.z-4.19)<.01 and abs(obj.dimensions.x-1.94)<.005
    assert bpy.ops.rookvision.show_outline()=={'FINISHED'}
    assert not ref.hide_get() and not spin.screw(obj).show_viewport
assert bpy.ops.rookvision.spin360()=={'FINISHED'}
print('PASS ready outline, 360 degrees, closed glass, non-destructive edits')
assert bpy.ops.rookvision.spin_photo(filepath=str(spin.IMAGE))=={'FINISHED'}
ref=c.active_object
pts=spin.section([(2,1),(2.65,1),(2.6,1.08),(2.08,1.15),(2.08,2.2),(2.55,2.4),(2.79,3),(2.68,4)])
custom=spin.profile(c,ref,pts,ref.location,'Test')
assert bpy.ops.rookvision.spin360()=={'FINISHED'}
assert len(custom.modifiers)==2 and custom.modifiers[-1].type=='SOLIDIFY'
check(custom)
for invalid in [[], [(0,0),(1,0)],[(0,0),(-1,0),(1,1)],[(0,0),(1,0),(1,0),(1,1)]]:
    try:spin.section(invalid)
    except ValueError:continue
    raise AssertionError('Bad profile accepted')
assert old.issubset(set(c.scene.objects))
assert bpy.types.SpaceView3D and hasattr(spin.ROOK_OT_trace,'modal')
print('PASS imported reference, traced open rim with wall, invalid clicks and scene preservation')


# Simulated mouse events with a deterministic front projection in headless Blender.
from types import SimpleNamespace
from unittest.mock import patch
from mathutils import Vector
ref.hide_set(False)
spin.select(c,ref)
region=SimpleNamespace(x=25,y=50,width=800,height=600)
area=SimpleNamespace(tag_redraw=lambda:None)
fake=SimpleNamespace(ref=ref,region=region,area=area,points=[],hover=None,view=None,
                     report=lambda *_:None,cancel=lambda *_:None)
def event(kind,x=200,y=100):
    evt=SimpleNamespace(type=kind,value='PRESS',mouse_x=25+x,mouse_y=50+y)
    return spin.ROOK_OT_trace.modal(fake,SimpleNamespace(area=area,collection=c.collection,
        selected_objects=c.selected_objects,view_layer=c.view_layer),evt)
assert event('LEFTMOUSE')=={'RUNNING_MODAL'}
event('LEFTMOUSE',140,110)
assert len(fake.points)==1
event('LEFTMOUSE',255,100)
event('LEFTMOUSE',300,150)
event('BACK_SPACE')
assert fake.points==[(200,100),(255,100)]
event('LEFTMOUSE',210,125)
event('LEFTMOUSE',210,240)
event('LEFTMOUSE',280,300)
event('LEFTMOUSE',270,480)
area.type='OTHER'
with patch.object(spin.view3d_utils,'region_2d_to_location_3d',side_effect=lambda r,v,p,d:Vector((p[0]/100,0,p[1]/100))):
    assert event('RET')=={'FINISHED'}
assert len(c.active_object.data.vertices)==6
assert bpy.ops.rookvision.spin360()=={'FINISHED'}
check(c.active_object)
assert event('ESC')=={'CANCELLED'}
print('PASS simulated clicks, right-side constraint, Backspace, Enter, Escape and 360 mesh')
