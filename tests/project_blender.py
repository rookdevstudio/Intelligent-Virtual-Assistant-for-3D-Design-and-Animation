"""Run after blender/start_tutor.py with --factory-startup --background."""
import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rookvision import project_plan, local_ai
from rook_vision_tutor import studio_native as live, project_steps, assist,model_help
from rook_vision_tutor.studio_link import command,fresh
assert bpy.app.background and '--factory-startup' in sys.argv
c=bpy.context
live.tick()
c.scene.cursor.location=(3,4,0)
count=0
queries=['robot','snowman','pine tree','mushroom','desk lamp','lighthouse','penguin','spaceship','car','rocket','sofa','castle','cat','windmill','bed']
assert len(queries)==len(project_plan.TEMPLATES)
for query in queries:
    assert project_plan.template(query),query
    result=local_ai.answer(dict(question=query,model_plan=True,tamil=True),{})
    plan=result['plan']
    command(live.SESSION,'start',project=query,plan=plan,tamil=True)
    live.tick()
    assert live.FLOW.topic==project_steps.TOPIC
    assert fresh('state')['workflow']['topic']==query
    for i,item in enumerate(plan):
        assert live.FLOW.index==i
        if 'part' in item:
            name=assist.action(live.FLOW)
            assert bpy.ops.rookvision.assist(expected=name)=={'FINISHED'}
            c.view_layer.update()
            ob=c.active_object
            assert all(abs(x-y*.1)<.002 for x,y in zip(ob.dimensions,item['part']['size'])),tuple(ob.dimensions)
            assert all(abs(x-y*.1-base)<.002 for x,y,base in zip(ob.location,item['part']['pos'],(3,4,0)))
            if i==0:assert bpy.ops.rookvision.assist(expected=name)=={'CANCELLED'}
            count+=1
        else:assert not assist.action(live.FLOW)
        live.local_next()
        live.tick()
    assert live.FLOW.view(live.LAST)['kind']=='done'
    live.FLOW.back()
    assert live.FLOW.index==len(plan)-1
    live.FLOW.cancel()
model_help.last_plan=[{'text':'First step'},{'text':'Second step'}]
assert bpy.ops.rookvision.guide_project()=={'FINISHED'}
assert not project_steps.start(c,live.FLOW,[dict(text='unknown',part={'shape':'other'})],'bad',False)
assert live.FLOW.view({})['text']=='First step'
print('PASS',len(queries),'project plans,', count, 'editable parts, positions, dimensions, duplicate protection and manual navigation')
