"""Grounded guidance, local AI, and opt-in metric storage."""
import json, sqlite3, time, re
from dataclasses import dataclass, asdict
from pathlib import Path
from contextlib import closing

@dataclass(frozen=True)
class Element:
    id: int
    name: str
    role: str
    box: tuple[int,int,int,int]
    source: str = 'UIA'

@dataclass(frozen=True)
class Step:
    instruction: str
    target: int | None = None
    done: bool = False
    source: str = 'local rules'

def valid_box(box, width, height):
    return isinstance(box,(tuple,list)) and len(box)==4 and all(type(x) is int for x in box) and 0<=box[0]<box[2]<=width and 0<=box[1]<box[3]<=height

def find_target(elements, ident):
    if type(ident) is not int: return None
    return next((e for e in elements if e.id == ident), None)

def parse_step(raw, elements):
    obj=json.loads(raw)
    if not isinstance(obj,dict) or not isinstance(obj.get('instruction'),str) or not obj['instruction'].strip(): raise ValueError('Invalid model response')
    done=obj.get('done') is True
    target=find_target(elements,obj.get('target'))
    return Step(obj['instruction'].strip()[:2000], None if done or not target else target.id, done,'structured guide')

def local_step(goal, elements, tamil=False):
    # Explicit deterministic fallback, not an AI-generated answer.
    elements=[e for e in elements if e.role not in ('Text','OCR text','Edit')]
    terms=re.findall(r'\w+',goal.casefold()); exact=[e for e in elements if e.name.strip().casefold()==goal.strip().casefold()]
    if len(exact)==1:
        e=exact[0]; return Step(f'{e.name} பொத்தானை சரிபார்த்து அழுத்துங்கள்.' if tamil else f'Check and select “{e.name}”.',e.id)
    matches=[e for e in elements if e.name and (e.name.casefold() in goal.casefold() or (len(e.name)>2 and e.name.casefold() in terms))]
    if len(matches)==1:
        e=matches[0]; return Step(f'{e.name} பொத்தானை சரிபார்த்து அழுத்துங்கள்.' if tamil else f'Check and select “{e.name}”.',e.id)
    if len(matches)>1: return Step('பல controls பொருந்துகின்றன. சரியான பெயரை மட்டும் உள்ளிடுங்கள்.' if tamil else 'Several controls match. Enter the exact visible control name.')
    return Step('திரையில் உள்ள control பெயரை உள்ளிடுங்கள் அல்லது ROOK-MIND mode பயன்படுத்துங்கள்.' if tamil else 'Enter a visible control name, or use ROOK-MIND mode.')

def record_metric(path, source, elapsed, result):
    with closing(sqlite3.connect(path)) as con, con:
        con.execute('CREATE TABLE IF NOT EXISTS metrics (ts REAL, source TEXT, latency_ms INTEGER, result TEXT)')
        con.execute('INSERT INTO metrics VALUES (?,?,?,?)',(time.time(),source,round(elapsed*1000),result))

def metrics(path):
    if not Path(path).exists(): return []
    with closing(sqlite3.connect(path)) as con, con:
        return con.execute('SELECT source, COUNT(*), ROUND(AVG(latency_ms)), SUM(result="success") FROM metrics GROUP BY source').fetchall()
