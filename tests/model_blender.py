"""Run with Blender factory startup, offline, after start_tutor.py."""
import os
import time
import bpy
import bmesh
from rook_vision_tutor import studio_native as live, model_help as ai

c=bpy.context
assert bpy.app.background
live.tick()
assert live.SESSION
assert ai.example_for('மரப்பெட்டி எப்படி செய்வது?')=='CRATE'
assert ai.example_for('mug and chair')==''
assert ai.example_for('create a bottle')=='BOTTLE'
cube=c.active_object
cube.scale.x=2
assert 'Uneven scale' in ai.report_mesh(c)
bpy.ops.object.mode_set(mode='EDIT')
assert '8 vertices' in ai.report_mesh(c)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.primitive_plane_add()
assert '4 boundary edges' in ai.report_mesh(c)
for i,kind in enumerate(('MUG','BOTTLE','CHAIR','CRATE')):
    c.scene.cursor.location=(i*4,0,0)
    assert bpy.ops.rookvision.study_model(kind=kind)=={'FINISHED'}
    root=c.active_object
    assert len(root.children)==[1,0,7,4][i]
    if kind=='CRATE':
        c.view_layer.update()
        assert all(child.modifiers[0].type=='ARRAY' and abs(child.dimensions.z-1.806)<.001 for child in root.children)
    assert root.location.x==i*4
    for ob in [root,*root.children]:
        if ob.type=='CURVE':
            assert ob.data.bevel_depth>0
            continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(f.calc_area()>1e-9 for f in bm.faces)
        assert bm.calc_volume(signed=True)>0
        bm.free()
    print(kind,ai.report_mesh(c))
assert cube.name in c.scene.objects
assert bpy.ops.rookvision.model_help(question='How do I build a chair?')=={'FINISHED'}
assert ai.pending
if os.getenv('ROOK_REAL_MODEL'):
    for n in range(450):
        live.tick()
        if not ai.pending:break
        time.sleep(.2)
    print('Actual reply',ai.title,ai.last)
    assert 'Qwen3' in ai.title and 'AI tip' in ai.last
else:
    from rook_vision_tutor.studio_link import send
    send('ai_reply',live.SESSION,id='wrong',engine='test',text='stale')
    live.tick()
    assert ai.pending
    send('ai_reply',live.SESSION,id=ai.pending[0],engine='test',text='correct')
    live.tick()
    assert not ai.pending and ai.last=='correct'
print('PASS offline mesh checks, editable examples and Blender request bridge')
