"""Create a self-contained keyframed coffee study. Run with Blender --background --factory-startup."""
from pathlib import Path
import bpy,sys,math,random
from math import sin,cos,exp,pi,tau,sqrt
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studies as B
from build_studies import V,finish,spin,disc,bead,part
assert bpy.app.background and '--factory-startup' in sys.argv
rng=random.Random(48)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='ROOK • Coffee pour'
scene.frame_start=1
scene.frame_end=96
scene.render.fps=24
scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.cycles.max_bounces=6
scene.cycles.use_denoising=True
scene.render.resolution_x=960
scene.render.resolution_y=1200
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//Coffee_frames/Pour_'
scene.unit_settings.length_unit='CENTIMETERS'
scene.view_settings.look='AgX - Medium High Contrast'
def collection(name):
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col

B.group=collection('ROOK coffee')
B.brass=finish('Brushed brass','edbf71',.23,.87)
B.mug()
steel=finish('Steel','a6aaad',.19,.95)
dark=finish('Espresso machine','22242b',.28,.55)
black=finish('Outlet','201416',.44)
brew=finish('Espresso • gloss','692907',.13)
liquid=finish('Coffee • dark roast','411708',.19)
foam=finish('Caramel crema','d79551',.38)
# Outlet ends over the center of the mug.
spin('05 • Portafilter',[(.49,15),(.56,15.1),(.56,15.93),(.69,16.1),(1.68,16.63),(1.84,17),(1.84,17.65),(.34,17.65),(.34,15)],steel,5,loop=True)
disc('Outlet interior',.37,15.01,.3,black,5)
bead('Brass ferrule',.57,15.82,.072,B.brass,5)
disc('Espresso head',3.05,17.4,1.25,steel,5,.22)
disc('Housing',3.45,18.46,4.5,dark,5,.31)
bead('Trim',3.43,19,.07,B.brass,5)

def sphere(name,mat,n=24):
    return spin(name,[(cos(i*pi/16),sin(i*pi/16)) for i in range(-7,8)],mat,6,n=n)

def key(ob,frame,**values):
    for prop,val in values.items():
        setattr(ob,prop,val)
        ob.keyframe_insert(data_path=prop,frame=frame)

def sat(t):return max(0,min(1,t))
def level(f):
    u=sat((f-9)/59)
    return 1.08+7.04*(u+.02*sin(pi*u))+.025*sat((f-76)/3)+.018*sat((f-85)/3)

# The body rises from the inside floor, tapering gently to meet the ceramic wall.
bulk=spin('06 • Rising coffee',[(3.32,0),(3.71,.12),(3.813,.48),(3.9,1)],liquid,6)
bulk.location.z=.01
surface_rings=[(4.04,-.08)]+[(4-i*.05,.075*exp(-i/2)) for i in range(80)]
surface=spin('07 • Ripples and crema',surface_rings,liquid,6)
surface.shape_key_add(name='Flat surface')
keys=[]
for name in ('Impact','Concentric wave A','Concentric wave B'):
    k=surface.shape_key_add(name=name)
    k.slider_min=-1
    keys.append(k)
for i,v in enumerate(surface.data.vertices):
    r=100*math.hypot(v.co.x,v.co.y)
    if r>4:continue
    for k,dh in zip(keys,[-.29*exp(-(r/.39)**2)+.105*exp(-((r-.51)/.2)**2),
                          .075*sin(6.6*r)*exp(-r*.39),.075*cos(6.6*r)*exp(-r*.39)]):
        k.data[i].co.z+=.01*dh

# A moving noise field breaks up the crema at the ring around the wall.
tree=liquid.node_tree
bs=tree.nodes.get('Principled BSDF')
def node(kind,x,y):
    n=tree.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n
def wire(a,b):tree.links.new(a,b)
tc=node('TexCoord',-1350,0)
flat=node('VectorMath',-1160,0)
flat.operation='MULTIPLY'
flat.inputs[1].default_value=(1,1,0)
wire(tc.outputs['Generated'],flat.inputs[0])
distance=node('VectorMath',-940,180)
distance.operation='DISTANCE'
distance.inputs[1].default_value=(.5,.5,0)
wire(flat.outputs[0],distance.inputs[0])
noise=node('TexNoise',-960,-150)
noise.noise_dimensions='4D'
noise.inputs['Scale'].default_value=6
noise.inputs['Detail'].default_value=6
noise.inputs['Distortion'].default_value=1.1
wire(flat.outputs[0],noise.inputs[0])
for f,w in [(1,0),(68,1.21),(96,1.31)]:
    noise.inputs['W'].default_value=w
    noise.inputs['W'].keyframe_insert(data_path='default_value',frame=f)
add=node('Math',-680,50)
add.operation='MULTIPLY_ADD'
add.inputs[1].default_value=.48
wire(noise.outputs[0],add.inputs[0])
wire(distance.outputs['Value'],add.inputs[2])
ramp=node('ValToRGB',-400,50)
wire(add.outputs[0],ramp.inputs[0])
colors=[(.25,(.025,.005,.001,1)),(.48,(.062,.013,.003,1)),(.57,(.115,.026,.004,1)),(.62,(.36,.105,.021,1)),(.70,(.66,.312,.094,1)),(.83,(.83,.56,.28,1))]
for j,(stop,color) in enumerate(colors):
    el=ramp.color_ramp.elements[j] if j<2 else ramp.color_ramp.elements.new(stop)
    el.position=stop
    el.color=color
wire(ramp.outputs[0],bs.inputs['Base Color'])

# Length and radius are keyed separately. The tail leaves the outlet before reaching the pool.
stream=spin('08 • Pour',[(.79,-1),(.83,-.97),(.8,-.85),(.87,-.55),(.98,-.23),(1.1,-.05),(1.28,0)],brew,6,n=48)
stream.shape_key_add(name='Steady pour')
flutter=stream.shape_key_add(name='Stream variation')
flutter.slider_min=-1
for p in flutter.data:
    t=-p.co.z*100
    p.co.x+=.0017*t*sin(8*t)
    p.co.y+=.0009*t*cos(6*t)
    p.co.x*=1+.055*sin(16*t)
    p.co.y*=1+.055*sin(16*t)
for f in range(1,97):
    flutter.value=.68*sin(f*.78)+.24*sin(f*1.67)
    flutter.keyframe_insert(data_path='value',frame=f)
    h=level(f)
    key(bulk,f,scale=(.965+.035*sat((f-9)/59),)*2+(max(.002,h-1.04),))
    key(surface,f,location=V((0,0,h)),scale=(.94+.042*sat((f-9)/59),)*2+(1,))
    a=sat((f-8)/3)*sat((70-f)/4)
    wave=a*.84+.75*sum(exp(-max(0,f-hit)*.26) for hit in (77,86) if f>=hit)
    for k,val in zip(keys,(min(1,a+.91*sum(exp(-((f-hit)/1.6)**2) for hit in (77,86))),wave*sin(f*.91),wave*cos(f*.91))):
        k.value=val
        k.keyframe_insert(data_path='value',frame=f)
    top=15.14-7.2*sat((f-65)/3)**1.5
    bottom=max(h-.21,15.14-14.35*sat((f-5)/4.1)**1.8)
    radius=(.305+.012*sin(f*1.33)+.016*sin(f*.5))*sat((f-4)/2)*sat((69-f)/5)
    if f>=68:radius=.0005
    key(stream,f,location=V((0,0,top)),scale=(max(.0005,radius),max(.0005,radius),max(.002,top-bottom)))
for j,(release,impact) in enumerate([(5,9),(73,77),(82,86)]):
    drop=sphere('09 • Falling drop %02d'%j,brew)
    for f in range(release-6,impact+2):
        t=sat((f-release)/(impact-release))
        r=.265*sat((f-release+5)/5)*sat(impact+1-f)
        key(drop,f,location=V((0,0,15-.17-(14.96-level(impact))*t*t)),
            scale=(max(.001,r),max(.001,r),max(.001,r*(1.17+.57*sin(pi*t)))))
for j in range(52):
    angle=rng.random()*tau
    radius=rng.uniform(3.12,3.79)
    r=rng.uniform(.026,.108)
    ob=sphere('Crema bubble',foam if j%3 else brew,12)
    for f in [1,40,60,68,78,96]:
        a=angle+.003*min(70,f)
        size=.001+r*sat((f-32-j*.4)/23)
        key(ob,f,location=V((radius*cos(a),radius*sin(a),level(f)+.017)),scale=(size,size,.56*size))
for j in range(19):
    t0=rng.choice((45,50,55,58,63,67,77,86))
    a=rng.random()*tau
    height=rng.uniform(.35,1.12)
    duration=max(2,round(48*sqrt(2*height/981)))
    r=rng.uniform(.045,.108)
    ob=sphere('Impact droplet',brew,12)
    for age in range(-1,duration+2):
        t=max(0,min(1,age/duration))
        rad=.32+1.2*t
        z=level(t0+age)+4*height*t*(1-t)
        s=r if 0<=age<=duration else .001
        key(ob,t0+age,location=V((rad*cos(a),rad*sin(a),z)),scale=(s,s,s*1.13))

B.group=collection('Studio • counter and lighting')
wood=finish('Walnut counter','865638',.45,0,True)
B.box('Counter',(145,145,2),(0,0,-2.04),wood,1,.2)
cork=finish('Oiled oak','bb8253',.42,0,True)
disc('Coaster',5.82,-1.04,1.03,cork,1,.23)
bead('Coaster trim',5.61,-.12,.047,B.brass,1)
beanmat=finish('Roasted beans','48251a',.33)
for j,(x,y) in enumerate([(-5.8,-3.42),(-4.75,-4.38),(-5.23,-5.14),(5.82,-3.83),(6.26,-2.52),(-6.67,3.8)]):
    o=sphere('Bean '+str(j),beanmat)
    for v in o.data.vertices:
        v.co.z-=.0024*exp(-((v.co.y*100+.08*sin(v.co.x*500))/.13)**2)*max(0,v.co.z*100)
    o.location=V((x,y,-.7))
    o.scale=(.65,.44,.34)
    o.rotation_euler.z=rng.random()*pi

target=V((.82,0,7.86))
def rig(data,point):
    obj=bpy.data.objects.new(data.name,data)
    B.group.objects.link(obj)
    obj.location=V(point)
    obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj
camera=rig(bpy.data.cameras.new('Coffee close-up'),(16,-36,31))
camera.data.lens=70
camera.data.clip_start=.002
camera.data.dof.use_dof=True
camera.data.dof.focus_distance=(camera.location-V((0,0,8.4))).length
camera.data.dof.aperture_fstop=11
scene.camera=camera
for name,pt,power,rgb,w,h in [('Window',(-20,-18,30),1.64,(1,.86,.69),.18,.32),('Coffee rim',(-5,14,24),1.72,(1,.7,.42),.19,.18),('Fill',(22,-8,17),.82,(.73,.87,1),.14,.29)]:
    l=bpy.data.lights.new(name,'AREA')
    l.shape='RECTANGLE'
    l.size=w
    l.size_y=h
    l.energy=power
    l.color=rgb
    rig(l,pt)
scene.world=bpy.data.worlds.new('Coffee shop')
scene.world.color=(.23,.19,.17)
for f,label in [(1,'Ready'),(6,'Pour'),(61,'Crema'),(73,'Drop 1'),(82,'Drop 2'),(91,'Settle')]:
    scene.timeline_markers.new(label,frame=f)
scene.frame_set(63)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.clip_start=.001
            v.region_3d.view_perspective='CAMERA'
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B.addon/'coffee.blend'),compress=True)
scene.cycles.samples=8
scene.render.resolution_percentage=65
scene.render.filepath=str(B.assets/'coffee.png')
bpy.ops.render.render(write_still=True)
