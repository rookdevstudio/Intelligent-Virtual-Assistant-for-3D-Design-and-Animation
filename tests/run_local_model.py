"""End-to-end offline smoke test with a disposable Blender process and real GGUF."""
from pathlib import Path
import sys, os, tempfile, subprocess, threading, time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import web_studio
from rookvision import local_ai
assert local_ai.installed()
with tempfile.TemporaryDirectory(dir=ROOT/'runtime') as folder:
    os.environ['ROOK_DATA_DIR']=folder
    os.environ['ROOK_REAL_MODEL']='1'
    service=web_studio.Service()
    runner=threading.Thread(target=service.loop,daemon=True)
    runner.start()
    try:
        subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
                        '--background','--factory-startup','--offline-mode','--python-exit-code','1',
                        '--python','blender/start_tutor.py','--python','tests/model_blender.py'],
                        check=True,cwd=ROOT,timeout=140)
        start=time.monotonic()
        reply=service.action(dict(action='tutor',question='How do I model a simple wooden crate in Blender?',turns=[]))
        print('Free-form response',reply['engine'],round(time.monotonic()-start,2),reply['text'])
        assert reply.get('generated')
    finally:
        service.closed.set()
        runner.join(2)
