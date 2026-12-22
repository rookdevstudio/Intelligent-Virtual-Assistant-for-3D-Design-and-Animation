"""Run after -P blender/start_tutor.py on a background factory-startup scene."""
import bpy,json
from pathlib import Path
from rook_vision_tutor import studies
assert bpy.app.background and '--factory-startup' in __import__('sys').argv
c=bpy.context
original=c.scene
n=len(original.objects)
base=Path(__file__).resolve().parents[1]/'frontend/dist/studies'
for key,m in studies.SIMPLE.items():
    c.scene.frame_set(1)
    assert bpy.ops.rookvision.reference(key=key,animated=True)=={'FINISHED'}
    root=c.active_object
    objects=list(root.users_collection[0].objects)[:-1]
    assert set(objects)==set(root.children)
    assert all(not ob.data.materials for ob in objects)
    data=json.loads((base/(key+'.motion.json')).read_text())
    assert data['frames']==m['frames']
    n+=len(objects)+1
    c.view_layer.update()
    rest=[o.matrix_world.copy() for o in objects]
    for k in (1,m['frames']//4,m['frames']//2,m['frames'],m['frames']+1):
        c.scene.frame_set(k)
        for i,o in enumerate(objects):
            if not o.animation_data:continue
            matrix=o.matrix_world@rest[i].inverted()
            flat=[n for col in matrix.transposed() for n in col]
            expected=data['tracks'][str(i)][(k-1)%m['frames']]
            assert max(abs(a-b) for a,b in zip(flat,expected))<.0001,(key,i,k)
    print('PASS',key,'loop and preview transforms')
assert bpy.ops.rookvision.coffee_pour()=={'FINISHED'}
assert c.scene!=original and original in list(bpy.data.scenes)
assert len(original.objects)==n
scene=c.scene
assert scene.camera and scene.frame_end==96 and scene.render.fps==24
assert len([o for o in scene.objects if o.type=='LIGHT'])==3
def find(label):
    return next(o for o in scene.objects if label in o.name)
liquid=find('Ripples and crema')
stream=find('Pour')
drop=find('Falling drop 01')
scene.frame_set(1)
start=liquid.location.z
scene.frame_set(63)
assert stream.scale.z>5 and liquid.location.z>start+.05
scene.frame_set(75)
assert stream.scale.x<.01 and drop.scale.x>.15 and .08<drop.location.z<.15
scene.frame_set(96)
assert .08<liquid.location.z<.09
print('PASS full scene, coffee flow, droplets, fill level and original scene preserved')
