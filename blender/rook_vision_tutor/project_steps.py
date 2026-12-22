"""Session-only project steps, with explicit insertion of one bounded mesh at a time."""
import bpy
import uuid
import re
from mathutils import Matrix,Vector
from .workflow import CUSTOM,Step
from .studies import STUDIES

TOPIC='Model project'
PARTS=[]
ORIGIN=None
IDENT=''
SCENE=None
OPERATORS={'cube':'primitive_cube_add','cylinder':'primitive_cylinder_add',
           'cone':'primitive_cone_add','sphere':'primitive_uv_sphere_add','torus':'primitive_torus_add'}


def valid(part):
    if not isinstance(part,dict) or not isinstance(part.get('shape'),str) or part['shape'] not in OPERATORS:return False
    if not isinstance(part.get('name'),str) or not re.fullmatch('[A-Za-z][A-Za-z ]{0,24}',part['name']):return False
    for key,low in [('size',1),('pos',-20)]:
        values=part.get(key)
        if not isinstance(values,list) or len(values)!=3 or not all(type(i) is int and low<=i<=20 for i in values):return False
    return True


def start(c,flow,plan,title,ta):
    global ORIGIN,IDENT,PARTS,SCENE
    if not isinstance(plan,list) or not plan:return False
    key=plan[0].get('study') if isinstance(plan[0],dict) else None
    if key is not None:
        if not isinstance(key,str) or key not in STUDIES:return False
        if len(plan)==1 and set(plan[0])=={'study'}:
            from .studies import plan as build_plan
            plan=build_plan(key,ta)
        if len(plan)!=len(STUDIES[key]['steps']):return False
    elif len(plan)>10:return False
    steps=[]
    parts=[]
    for item in plan:
        if not isinstance(item,dict) or not isinstance(item.get('text'),str):return False
        text=' '.join(item['text'].split())[:460]
        part=item.get('part')
        if not text or (part is not None and not valid(part)):return False
        where='Object Mode · '+part['name'] if part else '3D Viewport'
        if key:
            entry=STUDIES[key]
            if item.get('study')!=key or part is not None:return False
            row=entry['steps'][len(steps)]
            steps.append(Step(row['en'],row['ta'],row['title']))
        else:
            steps.append(Step(text,text,where))
        parts.append(part)
    ORIGIN=c.scene.cursor.location.copy()
    SCENE=c.scene.as_pointer()
    IDENT=uuid.uuid4().hex
    PARTS=parts
    CUSTOM[TOPIC]=steps
    flow.cancel()
    flow.topic=TOPIC
    flow.study=key
    flow.tamil=bool(ta)
    flow.project_name=' '.join(str(title).split())[:55] or TOPIC
    c.window_manager.rookvision_settings.tamil=bool(ta)
    c.window_manager.rookvision_settings.show_guide=True
    from . import progress
    progress.arm(c,flow)
    return True


def task(flow):
    if flow.topic!=TOPIC or not 0<=flow.index<len(PARTS):return None
    p=PARTS[flow.index]
    if p:return f"Add part {flow.index+1} · {p['name']}"


def add(c,flow):
    if c.mode!='OBJECT':raise ValueError('Return to Object Mode before adding a part.')
    if c.scene.as_pointer()!=SCENE:raise ValueError('Return to the scene where this project started.')
    if not task(flow):raise ValueError('No part on this step.')
    part=PARTS[flow.index]
    tag=IDENT+'-'+str(flow.index)
    if any(o.get('rook_part')==tag for o in c.scene.objects):
        raise ValueError('Already added. Adjust the part, or choose Next.')
    pos=ORIGIN+Vector(part['pos'])*.1
    op=getattr(bpy.ops.mesh,OPERATORS[part['shape']])
    if 'FINISHED' not in op(location=pos,align='WORLD',rotation=(0,0,0)):
        raise ValueError('Could not add this mesh.')
    obj=c.view_layer.objects.active
    obj.name='ROOK · '+part['name']
    obj['rook_part']=tag
    size=[d*.1/max(float(axis),1e-6) for d,axis in zip(part['size'],obj.dimensions)]
    obj.data.transform(Matrix.Diagonal((*size,1.0)))
    obj.data.update()

