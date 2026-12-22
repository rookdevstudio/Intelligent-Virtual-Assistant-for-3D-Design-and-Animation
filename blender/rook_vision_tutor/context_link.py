"""Opt-in, local-only Blender context handoff. No file paths, names or geometry."""
import json, os, time, tempfile
from pathlib import Path

MAX_AGE = 4.0
FIELDS = ('mode','object_type','camera','material_count','tool','version')

def data_dir():
    if os.environ.get('ROOK_DATA_DIR'):
        return Path(os.environ['ROOK_DATA_DIR'])
    return Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'RookVisionAI'

def context_path():
    return data_dir() / 'blender_context.json'

def normalize(state):
    if not isinstance(state, dict): raise ValueError('Expected context object')
    out = {}
    for key in ('mode','object_type','tool','version'):
        v = state.get(key)
        if v is not None and (not isinstance(v,str) or len(v)>100): raise ValueError('Invalid context field')
        out[key] = v
    if type(state.get('camera')) is not bool: raise ValueError('Invalid camera flag')
    count=state.get('material_count',0)
    if type(count) is not int or not 0<=count<=100000: raise ValueError('Invalid material count')
    out.update(camera=state['camera'],material_count=count)
    return out

def atomic_json(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd, name=tempfile.mkstemp(prefix=path.name+'.',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False)
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)

def publish(state,path=None,now=None):
    atomic_json(path or context_path(), {'schema':1,'updated':time.time() if now is None else now,'state':normalize(state)})

def read_context(path=None,now=None):
    try:
        p=Path(path or context_path())
        with p.open('rb') as f: raw=f.read(8193)
        if len(raw)>8192:return None
        obj=json.loads(raw)
        if obj['schema']!=1 or type(obj['updated']) not in (int,float):return None
        age=(time.time() if now is None else now)-obj['updated']
        if not 0<=age<=MAX_AGE:return None
        return normalize(obj['state'])
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return None

def remove_context(path=None):
    try:Path(path or context_path()).unlink(missing_ok=True)
    except OSError:pass
