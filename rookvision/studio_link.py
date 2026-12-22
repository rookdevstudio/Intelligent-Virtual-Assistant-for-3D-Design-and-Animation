"""Local, opt-in file bridge. No arbitrary Blender execution or network access."""
import json,time,uuid,os
from pathlib import Path
from .context_link import data_dir,atomic_json
MAX_AGE=3.0
COMMANDS={'start','next','back','cancel','test','hint'}
def path(kind):return data_dir()/('studio_v8_'+kind+'.json')
def fresh(kind,now=None):
    try:
        with path(kind).open('rb') as f: raw=f.read(65537)
        if len(raw)>65536:return None
        d=json.loads(raw);age=(time.time() if now is None else now)-d['time']
        if d.get('schema')!=8 or not 0<=age<=MAX_AGE:return None
        if not isinstance(d.get('session'),str) or len(d['session'])!=32:return None
        return d
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return None
def send(kind,session,**fields):
    atomic_json(path(kind),dict(fields,schema=8,time=time.time(),session=session))
def command(session,action,**fields):
    if action not in COMMANDS:raise ValueError('Unsupported action')
    ident=uuid.uuid4().hex;send('command',session,action=action,id=ident,**fields);return ident
def remove(kind):
    try:path(kind).unlink(missing_ok=True)
    except OSError:pass
