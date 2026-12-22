"""Run in factory-startup Blender after start_tutor.py, no user documents."""
import sys,bpy,bmesh
from rook_vision_tutor import studio_native as live
from rook_vision_tutor.context_coach import advise,GOALS
from rook_vision_tutor.tool_tips import position
assert bpy.app.background and '--factory-startup' in sys.argv
c=bpy.context
bpy.ops.mesh.primitive_grid_add(x_subdivisions=11,y_subdivisions=11)
obj=c.active_object
bpy.ops.object.mode_set(mode='EDIT')
bm=bmesh.from_edit_mesh(obj.data)
count=0
for comp,collection,field,goal,key in [
    ('VERT',bm.verts,'selected_vertices','Adjust vertices','G'),
    ('EDGE',bm.edges,'selected_edges','Bevel edges','Ctrl+B'),
    ('FACE',bm.faces,'selected_faces','Extrude faces','E')]:
    bpy.ops.mesh.select_mode(type=comp)
    for n in range(100):
        bpy.ops.mesh.select_all(action='DESELECT')
        for item in list(collection)[:n]:item.select_set(True)
        bmesh.update_edit_mesh(obj.data,loop_triangles=False,destructive=False)
        s=live.snapshot(c)
        assert s[field]==n and s['component']==comp,(field,n,s)
        for ta in (False,True):
            a=advise(s,'AUTO',ta)
            assert a['goal']==(goal if n else dict(VERT='Pick a vertex',EDGE='Select an edge',FACE='Select a face')[comp]),(s,a)
            if n:assert a['key'].startswith(key)
            assert any('\u0b80'<=ch<='\u0bff' for ch in a['step'])==ta
            assert a['check'] and str(n) in a['now']
            count+=1
        if comp=='FACE':
            a=advise(s,'UV',True)
            assert a['goal']==('Unwrap' if n else 'Select UV faces')
            count+=1
assert count==700
bpy.ops.object.mode_set(mode='OBJECT')
for n in range(100):
    obj.scale=(1+n*.02,1,1)
    s=live.snapshot(c)
    for ta in (False,True):
        a=advise(s,'BEVEL',ta)
        assert a['warn']==(n>0)
        assert a['goal']==('Check scale' if n else 'Round edges')
        count+=1
for i in range(100):
    width,height=400+i*7,245+i*4
    x,y=(width-1 if i%2 else 0),(height-1 if i%4<2 else 0)
    left,bottom=position(x,y,340,126,width,height)
    assert 0<=left<=width-340 and 0<=bottom<=height-126
    count+=1
assert count==1000
print('PASS 1000 checks: 600 edit selections in two languages, 100 UV, 200 scale, 100 popup positions')

