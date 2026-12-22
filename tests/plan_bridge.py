"""Offline integration test. Only run in a clean background Blender instance."""
import sys, os, threading, http.client, json
from pathlib import Path
import bpy
assert bpy.app.background and '--factory-startup' in sys.argv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import web_studio
from rook_vision_tutor import studio_native as live, assist
from rookvision import project_plan as plans

server=web_studio.make_server(0)
runner=threading.Thread(target=server.serve_forever,daemon=True)
runner.start()
token=None

def request(path,body=None):
    client=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=15)
    if body is None:client.request('GET',path)
    else:client.request('POST',path,json.dumps(body),{'X-Rook-Token':token,'Content-Type':'application/json'})
    response=client.getresponse()
    result=json.loads(response.read())
    client.close()
    assert response.status==200,result
    return result

try:
    token=request('/api/session')['token']
    for query in ('penguin','கலங்கரை விளக்கம்','robot','car'):
        live.tick()
        assert request('/api/state')['connected']
        result=request('/api/action',dict(action='tutor',question=query,model_plan=True,tamil=True))
        assert result.get('blockout'),result
        reply=request('/api/action',dict(action='guide_project',plan=result['plan'],project=query,tamil=True))
        assert reply['ok'],reply
        live.tick()
        status=request('/api/state')
        assert not status['pending'] and status['packet']['workflow']['topic']==query
        assert status['packet']['workflow']['index']==0
        assert bpy.ops.rookvision.assist(expected=assist.action(live.FLOW))=={'FINISHED'}
        for act,expected in [('next',1),('back',0),('cancel',0)]:
            assert request('/api/action',dict(action=act))['ok']
            live.tick()
            assert request('/api/state')['packet']['workflow']['index']==expected
        assert not live.FLOW.topic
        print('PASS HTTP to Blender',query)
    sample=plans.package('test','Body|cube|8,8,8|0,0,0\nHidden|sphere|2,2,2|0,0,0\nFloat|cube|1,1,1|17,0,0',False,'test')
    assert 'hidden' in sample['plan'][1]['warning'] and 'gap' in sample['plan'][2]['warning']
    print('PASS bounds warnings')
finally:
    server.shutdown()
    server.server_close()
    runner.join(3)

