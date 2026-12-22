"""Run with Blender --factory-startup -b -P blender/start_tutor.py -P tests/guide_pointer_blender.py."""
import bpy,sys
from rook_vision_tutor import guide_pointer as g, studio_native as live, studies, project_steps as project
from rook_vision_tutor import coach, progress
from rook_vision_tutor.assist import action

assert bpy.app.background and '--factory-startup' in sys.argv
assert g.phase(14.999) is None and g.phase(15)==0
c=bpy.context
f=live.FLOW
live.tick()

def target():
    v=f.view(live.LAST)
    task=action(f)
    row=g.entry(f)
    key=row['keys'] if row else coach.shortcut(task,v['text'])
    spec=g.step_action(c,f,v,task,key,v['text'],'')
    assert all(spec),(f.topic,f.index,spec)
    return (*spec,task,v['text'])

count=0
for lang in (False,True):
    for key,m in studies.STUDIES.items():
        assert project.start(c,f,[{'study':key}],key,lang)
        for i,row in enumerate(m['steps']):
            f.index=i
            kind,title,tip,*_=target()
            if row.get('dimensions_cm'):assert kind=='size' and 'cm' in tip
            if row.get('location_cm'):assert kind=='move' and 'cm' in tip
            if row.get('guide_tip'):assert any(x.isdigit() for x in tip)
            count+=1
    for name in coach.LESSONS:
        f.start(name,lang)
        for i in range(f.view(live.LAST)['total']):
            f.index=i
            target()
            count+=1
print('PASS',count,'bilingual targets on',len(studies.STUDIES),'models and',len(coach.LESSONS),'lessons')

c.window_manager.rookvision_settings.tamil=False
cube=c.active_object
bpy.ops.rookvision.study_steps(key='mug')
def tick(i):
    c.view_layer.update()
    live.tick()
    assert f.index==i,(f.index,i,live.NOTICE)
cube.hide_set(True)
tick(1)
tick(2)
assert target()[0]=='add'
stamp=project.IDENT+'/2/add'
g.dispatch(c,target())
tick(3)
assert bpy.ops.rookvision.guided_value(expected=stamp)=={'CANCELLED'}
foot=c.active_object
assert target()[0]=='size'
g.dispatch(c,target())
tick(4)
assert progress.matches(foot.dimensions,[.0656,.0656,.0048])
g.dispatch(c,target())
tick(5)
assert progress.close(foot.location.z,.0024)
g.dispatch(c,target())
tick(6)
assert progress.unit_scale(foot)
v=progress.viewport(c).region_3d
v.view_location=foot.location
v.view_distance=.12
tick(7)
g.dispatch(c,target())
tick(8)
assert foot.modifiers[-1].segments==4
print('PASS add, stale click rejection, size, position, scale, bevel, verified progression')
plan=[dict(text='Build support',part=dict(name='Support',shape='cylinder',size=[2,2,7],pos=[0,0,4])),
      dict(text='Check alignment')]
assert project.start(c,f,plan,'Custom model',False)
tick(0)
assert '0.7' in target()[2]
g.dispatch(c,target())
tick(1)
assert target()[0]=='detail'
assert progress.matches(c.active_object.dimensions,[.2,.2,.7])
assert progress.matches(c.active_object.location,[0,0,.4])
print('PASS custom part and manual review')
old_send=live.send
session=live.SESSION
def locked(*args,**kwargs):raise PermissionError('state in use')
try:
    live.send=locked
    assert live.tick()==.15
finally:
    live.send=old_send
tick(1)
assert live.SESSION==session and f.topic==project.TOPIC
print('PASS temporary file lock retains the task')

