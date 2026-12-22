"""Run only in Blender --background --factory-startup after blender/start_tutor.py."""
import bpy
import rook_vision_tutor as addon
from rook_vision_tutor import studio_native as live,coach,assist
from rook_vision_tutor.workflow import steps_for
c=bpy.context
assert bpy.app.background
live.tick()
assert live.SESSION
for title in coach.LESSONS:
    for idx,step in enumerate(steps_for(title)):
        live.FLOW.start(title,True)
        live.FLOW.index=idx
        assert live.FLOW.view({})['text']
        assert assist.action(live.FLOW) is None or isinstance(assist.action(live.FLOW),str)
print('Bilingual lessons:',len(coach.LESSONS))
def do(topic,idx,expected):
    live.FLOW.start(topic)
    live.FLOW.index=idx
    assert assist.action(live.FLOW)==expected
    assert bpy.ops.rookvision.assist(expected=expected)=={'FINISHED'},live.NOTICE
    live.tick()
    print('Verified operation',expected)
ob=c.active_object
do('Materials and color',1,'Material tab')
assert live.LAST['properties']=='MATERIAL'
do('Modifiers / subdivision',1,'Modifiers tab')
assert live.LAST['properties']=='MODIFIER'
do('Modifiers / subdivision',2,'Add subdivision')
assert ob.modifiers[0].type=='SUBSURF' and live.LAST['subsurf']
do('Mirror modeling',1,'Add mirror')
assert ob.modifiers[1].type=='MIRROR'
do('Edit mesh / extrusion',1,'Edit Mode')
assert c.mode=='EDIT_MESH'
do('Edit mesh / extrusion',2,'Face Select')
assert live.LAST['face_mode']
do('Camera setup',0,'Object Mode')
assert c.mode=='OBJECT'
do('Rendering',2,'Render tab')
assert live.LAST['properties']=='RENDER'
do('Add and transform mesh',0,'Add cube')
assert c.active_object!=ob
do('Materials and color',2,'New material')
assert c.active_object.active_material
do('Keyframe animation',2,'Frame 60')
assert c.scene.frame_current==60
do('Lighting',0,'Add area light')
assert c.active_object.data.type=='AREA'
do('Camera setup',2,'Camera view')
assert next(a for a in c.screen.areas if a.type=='VIEW_3D').spaces.active.region_3d.view_perspective=='CAMERA'
assert bpy.ops.rookvision.assist(expected='Add cube')=={'CANCELLED'}
live.FLOW.start('Export GLB / FBX')
assert not assist.action(live.FLOW)
assert bpy.ops.rookvision.assist()=={'CANCELLED'}
assert bpy.ops.rookvision.begin(topic='Cloth simulation')=={'FINISHED'}
assert live.FLOW.topic=='Cloth simulation'
assert bpy.ops.rookvision.end()=={'FINISHED'}
assert not live.FLOW.topic
addon.unregister()
print('PASS Blender offline coach')

