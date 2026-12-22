"""Rebuild only the five material-free studies in background Blender 5.2."""
from pathlib import Path
import sys,json,math
from math import pi,cos,sin,tau
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studies as B
from build_studies import box,disc,bead,spin,part,V

def pivot(obj,point):
    # Move the mesh origin to the mechanical joint without changing its rest pose.
    dest=V(point)
    obj.data.transform(Matrix.Translation(obj.location-dest))
    obj.location=dest
    return obj

def ellipsoid(name,radii,center,stage):
    rings=[(radii[0]*cos(a),radii[2]*sin(a)) for a in (pi*(j/32-.5) for j in range(1,32))]
    o=spin(name,rings,clay,stage,center,n=48)
    for v in o.data.vertices:v.co.y*=radii[1]/radii[0]
    return o

def axial(name,r,depth,xyz,stage,b=.08):
    ob=disc(name,r,-depth/2,depth,clay,stage,b,xyz,48)
    ob.rotation_euler.x=pi/2
    return ob

def ball():
    disc('01 • Bounce pad',10,0,1,clay,1,.35)
    bead('01 • Raised edge',9.38,1,.15,clay,1)
    ob=ellipsoid('02 • Ball',(5,5,5),(0,0,6),2)
    # 10 frames in the air at 24 fps, then two frames to compress and recover.
    def pose(i):
        t=min(i,10)/10
        h=.5*9.81*(10/24)**2*t*(1-t)
        z=.79 if i==11 else 1
        return dict(location=(0,0,.01+.05*z+h),scale=(z**-.5,z**-.5,z))
    animate(ob,pose,12)

def case():
    box('01 • Bottom',(24,16,1),(0,0,.5),clay,1,.24)
    for s in (-1,1):
        box('02 • Long wall',(24,1,8),(0,s*7.5,5),clay,2,.19)
        box('02 • End wall',(1,14,8),(s*11.5,0,5),clay,2,.19)
        pin=disc('03 • Hinge pin',.42,-2.1,4.2,clay,3,.07,(s*7.6,8,9.19))
        pin.rotation_euler.y=pi/2
    lid=pivot(box('03 • Lid',(24.4,16.3,1.32),(0,0,9.87),clay,3,.26),(0,8,9.21))
    pull=pivot(box('03 • Lip',(6,1.05,.68),(0,-8.38,9.69),clay,3,.18),(0,8,9.21))
    def pose(i):
        t=max(0,min(1,(min(i,72-i)-5)/24))
        return dict(rotation_euler=(-math.radians(99)*(.5-.5*cos(pi*t)),0,0))
    for o in (lid,pull):animate(o,pose,72,2)

def fan():
    disc('01 • Foot',8.4,0,1.65,clay,1,.52)
    disc('01 • Collar',1.72,1.62,.72,clay,1,.17)
    disc('01 • Stand',1,2.25,16.5,clay,1,.09)
    axial('02 • Motor',3.1,4.9,(0,0,19),2,.52)
    axial('02 • Axle',1.05,2.6,(0,-2.9,19),2)
    ring=bead('02 • Rim',12.55,0,.37,clay,2,(0,-3.5,19))
    ring.rotation_euler.x=pi/2
    for j in range(3):
        angle=j*tau/3
        arm=box('02 • Rear brace',(.39,.42,10.2),(0,0,0),clay,2,.1)
        arm.location=V((7.31*sin(angle),-1.7,19+7.31*cos(angle)))
        arm.rotation_euler.y=angle
        axial('02 • Rim stud',.28,1.94,(12.45*sin(angle),-2.61,19+12.45*cos(angle)),2)
        blade=ellipsoid('03 • Blade '+str(j+1),(2.75,.51,5.5),(0,0,0),3)
        for v in blade.data.vertices:
            t=v.co.z/.055
            v.co.x*=1+.34*t
            v.co.x+=.012*t*t
            v.co.y+=.18*v.co.x
            v.co.z+=.062
        blade.location=V((0,-3.53,19))
        animate(blade,lambda i:dict(rotation_euler=(0,angle+tau*i/24,0)),24,6)
    axial('03 • Front cap',2.44,1.7,(0,-4.34,19),3,.72)

def pendulum():
    box('01 • Foot',(32,11,1.7),(0,0,.85),clay,1,.55)
    for x in (-14.6,14.6):
        box('01 • Upright',(1.62,2.1,28.7),(x,0,16),clay,1,.33)
    box('01 • Top rail',(31.1,2.45,2.3),(0,0,30),clay,1,.43)
    axial('02 • Pin',1.19,4.95,(0,-1.14,30),2,.19)
    rod=disc('02 • Rod',.32,-22,22,clay,2,.06,(0,-2.5,30),32)
    bob=pivot(ellipsoid('03 • Bob',(3.55,3.55,3.55),(0,-2.5,8),3),(0,-2.5,30))
    for ob in (rod,bob):
        animate(ob,lambda i:dict(rotation_euler=(0,.50*sin(tau*i/23),0)),23)

def car():
    moving=[]
    moving.append(box('01 • Chassis',(26,12.6,5.5),(0,0,6.2),clay,1,1.7))
    moving.append(box('02 • Cabin',(14.2,11.4,6.2),(-1.4,0,10.6),clay,2,1.9))
    for s in (-1,1):
        for x in (-4.35,1.6):
            moving.append(box('02 • Window',(5,.42,3.2),(x,s*5.59,10.9),clay,2,.2))
        head=disc('02 • Headlight',1.16,-.32,.64,clay,2,.28,(12.95,3.8*s,6.36),32)
        head.rotation_euler.y=pi/2
        moving.append(head)
    moving.append(box('02 • Bumper',(1,11,1.22),(12.68,0,4.62),clay,2,.32))
    def travel(i):return -.095*cos(tau*i/72)
    for ob in moving:
        start=ob.location.copy()
        animate(ob,lambda i:dict(location=start+Vector((travel(i),0,0))),72,2)
    for x in (-8,8):
        for side in (-1,1):
            wheel=axial('03 • Wheel',3.44,2.32,(x,side*6.65,3.44),3,.49)
            hub=axial('03 • Hub',2.02,.46,(x,side*7.83,3.44),3,.19)
            for obj in (wheel,hub):
                start=obj.location.copy()
                animate(obj,lambda i:dict(location=start+Vector((travel(i),0,0)),rotation_euler=(pi/2,0,-travel(i)/.0344)),72,2)
            for j in range(3):
                spoke=box('03 • Spoke',(.46,.23,1.36),(0,0,0),clay,3,.1)
                spoke.data.transform(Matrix.Translation(V((0,0,.87))))
                angle=j*tau/3
                animate(spoke,lambda i:dict(location=(x*.01+travel(i),side*.081, .0344),
                                             rotation_euler=(0,angle+travel(i)/.0344,0)),72,2)

def animate(ob,pose,frames,interval=1):
    for i in range(0,frames+1,interval):
        for path,value in pose(i).items():
            setattr(ob,path,value)
            ob.keyframe_insert(data_path=path,frame=i+1)
    ad=ob.animation_data
    ad.action.name='ROOK • '+ob.name
    curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    for f in curves:
        for k in f.keyframe_points:k.interpolation='LINEAR'
        f.modifiers.new('CYCLES')

def bounds(objects):
    pts=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
    return [Vector([fn(p[i] for p in pts) for i in range(3)]) for fn in (min,max)]

def export(slug,frames,poster,az,el):
    scene=bpy.context.scene
    scene.frame_start=1
    scene.frame_end=frames
    scene.render.fps=24
    scene.frame_set(1)
    objects=list(B.group.objects)
    rest=[o.matrix_world.copy() for o in objects]
    for o in objects:
        o['first_step']=o['stage']
        if o.animation_data:
            o['rest_pose']=[*o.location,*o.rotation_euler,*o.scale]
    B.export_mesh(B.assets/(slug+'.bin'))
    data={'frames':frames,'fps':24,'tracks':{}}
    extremes=[]
    for frame in range(1,frames+1):
        scene.frame_set(frame)
        lo,hi=bounds(objects)
        extremes.extend([lo,hi])
        if frame==poster:thumb=((lo+hi)/2,max(hi-lo))
        for j,o in enumerate(objects):
            if not o.animation_data:continue
            matrix=o.matrix_world@rest[j].inverted()
            data['tracks'].setdefault(j,[]).append([round(n,7) for col in matrix.transposed() for n in col])
    scene.frame_set(1)
    lo,hi=[Vector([fn(v[i] for v in extremes) for i in range(3)]) for fn in (min,max)]
    data.update(center=list((hi+lo)/2),size=max(hi-lo))
    (B.assets/(slug+'.motion.json')).write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    for o in objects:o.data.materials.clear()
    bpy.data.materials.remove(clay)
    B.studio(slug,az,el,dict(data,poster=poster,poster_center=thumb[0],poster_size=thumb[1]))
    print('Built',slug,frames,'frames',len(data['tracks']),'animated objects',flush=True)

for slug,fn,frames,poster,az,el in [
    ('bounce',ball,12,2,.42,.32),('hingebox',case,72,20,.59,.51),
    ('fan',fan,24,3,.37,.18),('pendulum',pendulum,23,6,.34,.2),('toycar',car,72,19,.64,.32)]:
    if '--' in sys.argv and slug not in sys.argv[sys.argv.index('--')+1:]:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    B.group=bpy.data.collections.new('ROOK '+slug)
    bpy.context.scene.collection.children.link(B.group)
    clay=B.finish('Preview only','c5c5c5',.62)
    fn()
    export(slug,frames,poster,az,el)
