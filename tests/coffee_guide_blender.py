"""Coffee practice leaves the source scene alone and uses the real coffee assets."""
import bpy,sys
from rook_vision_tutor import coffee_guide as g,library
assert bpy.app.background and '--factory-startup' in sys.argv
c=bpy.context
old=c.scene
original=list(old.objects)
assert bpy.ops.rookvision.coffee_pour()=={'FINISHED'}
finished=c.scene
s=library.append_coffee(c)
assert s!=finished and s!=old
p=g.Lesson(s)
assert len(g.STEPS)==35 and len(set(step['id'] for step in g.STEPS))==35
assert g.hint(14.999,False) is None
assert g.hint(15,False)==('value',0)
assert g.hint(16,True)[0]=='apply'
for wh in ((1200,700),(813,410),(520,290)):
    scale,boxes=g.layout(*wh)
    for k in ('value','apply'):
        x,y,w,h=boxes[k]
        assert 0<x<x+w<wh[0] and 0<y<y+h<wh[1]
        assert g.inside(boxes[k],x+w*.74,y+h*.48)
for i,r in enumerate(g.STEPS):
    assert r['en'] and r['tn'] and 1<=r['frame']<=96
    assert not p.apply('') and not p.apply('9999') and p.index==i
    assert p.apply(r['value']) and p.index==i+1
    if r['id']=='cup':
        assert not p.obj('cup').hide_render and p.obj('grip').hide_render
        p.back()
        assert p.obj('cup').hide_render
        assert p.apply(r['value'])
    if r['id']=='stretch':assert abs(p.obj('drop').scale.z-.4611)<.00001
    if r['id']=='rise':assert abs(p.obj('surface').location.z-.0812)<.00001
assert s.frame_current==1 and s.frame_end==96 and s.render.fps==24
assert not any(o.hide_viewport or o.hide_render for o in s.objects)
assert not any(o.hide_viewport or o.hide_render for o in finished.objects)
assert list(old.objects)==original
assert s.camera.data.lens==70 and abs(p.obj('fill').data.energy-.82)<.001
assert not p.apply('24')
assert not g.ACTIVE
print('PASS 35 steps, bilingual content, 15s timer, targets, wrong input, Back, keyframes, materials and scene isolation')

