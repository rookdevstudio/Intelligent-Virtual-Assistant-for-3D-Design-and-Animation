"""Local verification with temporary Blender scenes, never the user's open file."""
import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from web_studio import ROOT, BLENDER

def main():
    runtime=ROOT/'runtime'
    runtime.mkdir(exist_ok=True)
    py=sys.executable
    failures=[]
    skipped=[]
    extended='--blender' in sys.argv or '--viewport' in sys.argv
    report=ROOT/('Blender_Verification.txt' if extended else 'Verification_Report.txt')
    with tempfile.TemporaryDirectory(dir=runtime) as tmp, report.open('w',encoding='utf-8') as log:
        def record(line):
            print(line,flush=True)
            print(line,file=log,flush=True)
        record('ROOK offline verification | '+datetime.datetime.now().isoformat(timespec='seconds'))
        record('Tests run on local copies. The desktop browser launcher is not started by this check.')
        env=dict(os.environ,ROOK_DATA_DIR=tmp,PYTHONUTF8='1',ROOK_START_BLENDER='0')
        for k in ('ROOK_REAL_MODEL','ROOK_OFFLINE_PORT','ROOK_DASHBOARD'):env.pop(k,None)
        def check(label,argv,marker=None,timeout=120):
            start=time.monotonic()
            try:
                proc=subprocess.run(argv,cwd=ROOT,env=env,capture_output=True,text=True,
                                    encoding='utf8',errors='replace',timeout=timeout)
                output=proc.stdout+'\n'+proc.stderr
                ok=proc.returncode==0 and (marker is None or marker in output) and 'Traceback (most recent call last)' not in output
            except (OSError,subprocess.TimeoutExpired) as exc:
                ok=False
                output=str(exc)
            if not ok:failures.append(label)
            record(f'{"PASS" if ok else "FAIL"}  {label}  ({time.monotonic()-start:.1f}s)')
            for line in output.splitlines():
                if not ok or line.startswith(('PASS ','Ran ','Qwen3 SHA-256','Blender 5.','OK    ')):record('  '+line)
        check('Installed files and model checksum',[py,'web_studio.py','--check'],'Local setup PASS')
        check('Python unit tests',[py,'-m','unittest','discover','-s','tests'],'\nOK')
        node=shutil.which('node')
        if node:
            for name in ('interface','studio','tutor'):
                check(name+'.js syntax',[node,'--check','frontend/dist/'+name+'.js'])
            check('Tamil and English UI logic',[node,'tests/ui_logic.js'],'PASS UI')
        else:
            skipped.append('Node dashboard tests')
        def blender_test(script,expected,visible=False):
            flags=[] if visible else ['--background']
            check(script,[str(BLENDER),*flags,'--factory-startup','--offline-mode','--python-exit-code','1',
                   '--python','blender/start_tutor.py','--python','tests/'+script],expected)
        if extended:
            blender_test('coach_blender.py','PASS Blender offline coach')
            blender_test('guide_matrix.py','PASS 1000 checks')
            blender_test('project_blender.py','PASS 15 project plans')
            blender_test('spin_blender.py','PASS imported reference')
            blender_test('plan_bridge.py','PASS bounds warnings')
            check('Real Qwen3 and Blender round trip',[py,'-u','tests/run_local_model.py'],'Free-form response Qwen3',timeout=280)
        else:
            record('Scope: installation, unit tests and UI logic only. No Blender, model inference or browser launch.')
        if '--viewport' in sys.argv:
            blender_test('viewport_smoke.py','PASS viewport, active cursor coach and popup invocation',True)
        elif extended:
            skipped.append('Viewport window (use --viewport to include it)')
        for name in skipped:record('SKIPPED  '+name)
        record('FAILED  '+', '.join(failures) if failures else 'PASS  All executed checks')
    print('Report:',report,flush=True)
    return int(bool(failures))
if __name__=='__main__':
    sys.exit(main())

