import os,sys,tempfile,tkinter as tk
from pathlib import Path
from unittest.mock import patch
from PIL import ImageGrab
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio import Studio
from rookvision import studio_link as link
from rookvision.workflow import Workflow
with tempfile.TemporaryDirectory() as tmp, patch.object(link,'data_dir',return_value=Path(tmp)):
    r=tk.Tk();r.geometry('1100x650');a=Studio(r);r.geometry('1100x650');r.update()
    assert 'WAITING' in a.connected.get();s={'mode':'OBJECT','object_type':'MESH','properties':'MATERIAL','has_material':True,'shading':'SOLID','camera':True,'selected_faces':0,'version':'TEST FIXTURE','tool':'builtin.select_box','material_count':1,'pid':123}
    f=Workflow();f.start('Materials and color');f.tick(s);link.send('state','a'*32,state=s,workflow=f.view(s),ack='',notice='',speak=0,tamil=False);a.update_packet();r.update();assert 'CONNECTED' in a.connected.get();assert 'STEP 4 / 5'==a.progress.get();assert 'Base Color' in a.instruction.get();a.send('test');assert link.fresh('command')['action']=='test';a.show_popup();r.update();assert a.popup.winfo_exists();a.popup.destroy();a.popup=None;r.update();link.remove('state');a.update_packet();assert 'WAITING' in a.connected.get();r.update();
    if os.environ.get('ROOK_PREVIEW'):ImageGrab.grab().save(os.environ['ROOK_PREVIEW'])
    a.close()
print('V8 GUI smoke passed: disconnected, simulated heartbeat, step display, test request, popup, expiry.')
