"""Run after start_tutor.py inside a clean background Blender session."""
import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rook_vision_tutor import studio_native as live, studies
from rookvision import local_ai
import web_studio
assert bpy.app.background and '--factory-startup' in sys.argv
c=bpy.context
svc=web_studio.Service()
assert 'ASSET_MANAGER' in bpy.types.UILayout.bl_rna.functions['menu'].parameters['icon'].enum_items.keys()
for key,m in studies.STUDIES.items():
    n=len(c.scene.objects)
    live.tick()
    for ta in (False,True):
        result=svc.action(dict(action='tutor',question=m['ta' if ta else 'name'],tamil=ta))
        assert result['study']==key and len(result['plan'])==len(m['steps'])
        assert svc.action(dict(action='study_steps',study=key,tamil=ta))['ok']
        live.tick()
        for i,row in enumerate(m['steps']):
            packet=svc.status()['packet']['workflow']
            assert packet['study']==key and packet['index']==i and packet['text']==row['ta' if ta else 'en'],packet
            assert not packet['assist']
            assert packet['shape']==row['shape'] and packet['shortcut']==row['keys']
            assert packet['part']==row['label' if ta else 'part']
            live.local_next()
            live.tick()
        assert svc.status()['packet']['workflow']['kind']=='done'
        assert bpy.ops.rookvision.previous()=={'FINISHED'}
        assert live.FLOW.index==len(m['steps'])-1
    target=m['parts'][-1]['index']
    assert svc.action(dict(action='study_steps',study=key,index=target))['ok']
    live.tick()
    assert svc.status()['packet']['workflow']['index']==target
    for invalid in (-1,True,len(m['steps'])):
        assert not svc.action(dict(action='study_steps',study=key,index=invalid))['ok']
    assert bpy.ops.rookvision.study_steps(key=key)=={'FINISHED'}
    assert live.FLOW.index==0 and len(c.scene.objects)==n
    c.scene.cursor.location=(1,2,3)
    assert bpy.ops.rookvision.reference(key=key)=={'FINISHED'}
    c.view_layer.update()
    root=c.active_object
    assert tuple(root.location)==(1,2,3)
    if m.get('simple'):
        assert all(o.type=='MESH' and not o.data.materials and not o.animation_data for o in root.children)
    else:
        assert all(o.type in ('MESH','CURVE') and o.data.materials for o in root.children)
    assert {o['stage'] for o in root.children}=={r['stage'] for r in m['steps']}
    for o in root.children:
        if o.type=='MESH':assert not o.data.validate(),o.name
    print('PASS',key,len(m['steps']),'bilingual steps',len(root.children),'editable objects')
assert not svc.action(dict(action='study_steps',study='../bad'))['ok']
print('PASS library and native bridge')
