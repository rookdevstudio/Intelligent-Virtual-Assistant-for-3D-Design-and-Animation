"""Save non-sensitive preferences only; no question or screenshot history."""
import json
from pathlib import Path
from .context_link import atomic_json,data_dir
DEFAULTS={'language':'English','engine':'ROOK-MIND','ocr':False,'motion':True,'blender_link':False}

def load_preferences(path=None):
    p=Path(path or data_dir()/'preferences.json')
    try:
        with p.open('rb') as f: raw=f.read(8193)
        if len(raw)>8192:return DEFAULTS.copy()
        obj=json.loads(raw)
        if not isinstance(obj,dict):return DEFAULTS.copy()
    except (OSError,ValueError):return DEFAULTS.copy()
    return validate(obj)

def validate(obj):
    out=DEFAULTS.copy()
    for k,v in DEFAULTS.items():
        if type(v) is bool and type(obj.get(k)) is bool:out[k]=obj[k]
    if obj.get('language') in ('English','Tamil'):out['language']=obj['language']
    if obj.get('engine') in ('ROOK-MIND','Local rules'):out['engine']=obj['engine']
    return out

def save_preferences(obj,path=None):atomic_json(path or data_dir()/'preferences.json',validate(obj))
