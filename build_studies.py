"""Rebuild ROOK's editable model references, studio photographs and web meshes with Blender."""
import bpy, math, sys, struct
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi, tau
assert bpy.app.background and '--factory-startup' in sys.argv
root=Path(__file__).resolve().parent
assets=root/'frontend/dist/studies'
assets.mkdir(exist_ok=True)
addon=root/'blender/rook_vision_tutor'
V=lambda p: Vector(p)*.01  # author lengths in cm

def finish(name,hexcolor,rough=.3,metal=0,wood=False):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    shader=tree.nodes.get('Principled BSDF')
    rgb=tuple((int(hexcolor[i:i+2],16)/255)**2.2 for i in (0,2,4))
    m.diffuse_color=(*rgb,1)
    m.roughness=rough
    m.metallic=metal
    for key,val in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal)]:
        shader.inputs[key].default_value=val
    if wood:
        def node(kind,x):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(x,40)
            return n
        uv=node('TexCoord',-1150)
        stretch=node('VectorMath',-930)
        stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=(.8,15,2.5)
        noise=node('TexNoise',-710)
        noise.inputs['Scale'].default_value=5
        noise.inputs['Detail'].default_value=3
        noise.inputs['Distortion'].default_value=1.3
        ramp=node('ValToRGB',-420)
        for e,pos,k in zip(ramp.color_ramp.elements,[.27,.74],[.38,1.35]):
            e.position=pos
            e.color=(*(v*k for v in rgb),1)
        for a,b in [(uv.outputs['Generated'],stretch.inputs[0]),(stretch.outputs[0],noise.inputs[0]),(noise.outputs[0],ramp.inputs[0]),(ramp.outputs[0],shader.inputs['Base Color'])]:
            tree.links.new(a,b)
    return m

def part(name,verts,faces,mat,stage,at=(0,0,0),smooth=True,bevel=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata([V(v) for v in verts],[],faces)
    me.update()
    assert not me.validate(),name
    ob=bpy.data.objects.new(name,me)
    group.objects.link(ob)
    ob.location=V(at)
    ob['stage']=stage
    ob.data.materials.append(mat)
    for f in me.polygons:f.use_smooth=smooth and len(f.vertices)==4
    if bevel:
        mod=ob.modifiers.new('Edge radius','BEVEL')
        mod.width=bevel*.01
        mod.segments=4
        mod.harden_normals=True
        ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob

def spin(name,rings,m,stage,at=(0,0,0),n=96,loop=False):
    v=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for r,z in rings for i in range(n)]
    f=[]
    for j in range(len(rings) if loop else len(rings)-1):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n
            f.append((a,b,(b+n)%len(v),(a+n)%len(v)))
    if not loop:f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    return part(name,v,f,m,stage,at)

def disc(name,r,z,h,m,s,b=.025,at=(0,0,0),n=96):
    b=min(b,h*.45,r*.45)
    return spin(name,[(r-b,z),(r-b*.3,z+b*.3),(r,z+b),(r,z+h-b),(r-b*.3,z+h-b*.3),(r-b,z+h)],m,s,at,n)

def bead(name,r,z,w,m,s,at=(0,0,0)):
    return spin(name,[(r+w*cos(i*tau/12),z+w*sin(i*tau/12)) for i in range(12)],m,s,at,loop=True)

def box(name,d,at,m,s,b=.025):
    v=[(x*d[0]/2,y*d[1]/2,z*d[2]/2) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return part(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,s,at,False,b)

def mug():
    jade=finish('Celadon glaze','348f85',.18)
    ivory=finish('Porcelain','ffedcd',.23)
    clay=finish('Stoneware foot','bd8456',.68)
    disc('01  Foot ring',3.28,0,.48,clay,1,.12)
    rings=[(3.15,.38),(3.48,.4),(3.71,.51),(3.89,.78),(3.99,1.18),(4.06,1.9),(4.18,4.6),(4.28,8.96),(4.27,9.07),(4.23,9.15),(4.15,9.2),(4.07,9.2),(3.99,9.16),(3.94,9.07),(3.93,8.94),(3.84,4.6),(3.69,1.85),(3.61,1.42),(3.45,1.2),(3.19,1.06),(2.88,1)]
    body=spin('02  Hollow cup',rings,jade,2)
    body.data.materials.append(ivory)
    for f in body.data.polygons:
        if 9*96<=f.index<(len(rings)-1)*96 or f.index==len(body.data.polygons)-1:f.material_index=1
    bead('03  Honey rim',4.25,8.88,.055,brass,3)
    curve=bpy.data.curves.new('Pulled ceramic','CURVE')
    curve.dimensions='3D'
    curve.resolution_u=20
    curve.bevel_depth=.0052
    curve.bevel_resolution=6
    curve.use_fill_caps=True
    path=curve.splines.new('BEZIER')
    points=[(4.05,7.42,1.25),(5.66,7.45,1),(6.75,6.68,.96),(6.82,5.23,.98),(5.91,3.4,.96),(3.95,2.36,1.2)]
    path.bezier_points.add(len(points)-1)
    for p,(x,z,r) in zip(path.bezier_points,points):
        p.co=V((x,0,z))
        p.radius=r
        p.handle_left_type=p.handle_right_type='AUTO'
    handle=bpy.data.objects.new('04  Curved grip',curve)
    group.objects.link(handle)
    handle['stage']=4
    curve.materials.append(jade)

def bottle():
    shell=finish('Powder coat','385e92',.38,.12)
    steel=finish('Satin steel','d6dce4',.27,.9)
    disc('01  Rubber foot',3.38,0,.45,rubber,1,.16)
    spin('02  Double wall',[(3.15,.3),(3.38,.37),(3.55,.53),(3.61,.88),(3.61,16.3),(3.58,16.8),(3.44,17.3),(3.18,17.75),(2.53,18.54),(2.31,18.96),(2.24,19.35),(2.24,19.8),(2.06,19.8),(2.06,19.24),(2.35,18.45),(3.19,17.31),(3.33,16.4),(3.33,1.1),(3.24,.94),(3.03,.9)],shell,2)
    spin('03  Steel neck',[(2.24,19.45),(2.28,19.48),(2.28,20.45),(2.15,20.52),(2.01,20.48),(2.01,19.45)],steel,3,loop=True)
    disc('04  Seal',2.27,20.24,.26,rubber,4)
    disc('04  Cap',2.38,20.45,2.8,shell,4,.18)
    disc('04  Cap insert',2.03,23.235,.06,steel,4)
    for i in range(56):
        a=tau*i/56
        disc('05  Knurl %02d'%i,.075,.0,1.91,shell,5,.05,(2.37*cos(a),2.37*sin(a),20.89),12)
    bead('05  Heel trim',3.58,1.12,.055,steel,5)

def lamp():
    red=finish('Vermilion enamel','dc4f2d',.24,.15)
    white=finish('Opal diffuser','fff2d6',.44)
    bs=white.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(1,.68,.31,1)
    bs.inputs['Emission Strength'].default_value=1.3
    disc('01  Felt pad',8.05,0,.28,rubber,1,.09)
    disc('01  Weighted base',8.5,.25,1.6,red,1,.54)
    disc('02  Collar',1.9,1.76,1,brass,2,.18)
    disc('02  Stem',.68,2.5,22,brass,2,.07)
    disc('03  Socket',2.2,22.1,3.3,red,3,.26)
    disc('03  Dimmer',.86,1.8,.9,brass,3,.12,(4,-3,0))
    disc('03  Switch inset',.98,1.84,.13,rubber,3,.06,(4,-3,0))
    spin('04  Spun dome',[(12,24),(12,24.7),(11.96,25.45),(11.73,26.49),(11.36,27.5),(10.78,28.58),(9.87,29.81),(8.65,30.99),(7.12,31.94),(5.48,32.63),(3.82,33.04),(2.1,33.28),(.55,33.36),(.55,33.06),(2.1,32.98),(5.32,32.34),(7,31.69),(8.5,30.74),(9.67,29.58),(10.52,28.45),(11.11,27.4),(11.48,26.38),(11.7,25.37),(11.7,24)],red,4,loop=True)
    bead('04  Rolled edge',11.86,24,.18,brass,4)
    spin('05  Opal lens',[(2.1,22.28),(4.3,22.35),(7.72,22.82),(10.3,23.5),(11.78,24.08),(11.78,24.5),(2.1,24.5)],white,5,loop=True)
    disc('05  Top button',.87,33.04,.74,brass,5,.24)

def stool():
    oak=finish('Honey oak','c68b55',.39,0,True)
    walnut=finish('Smoked oak','69422f',.4,0,True)
    spin('01  Dished seat',[(15.5,41),(16.36,41.12),(16.8,41.51),(17,42.2),(17,43.8),(16.85,44.44),(16.43,44.87),(15.8,45),(14.56,45),(13.2,44.91),(10.5,44.57),(6.5,44.23),(2.1,44.14)],oak,1)
    disc('02  Underseat hub',13.6,38.9,2.25,walnut,2,.38)
    for i in range(4):
        a=pi/4+i*pi/2
        x,y=cos(a),sin(a)
        ob=spin('03  Splayed leg %d'%(i+1),[(1.35,.3),(1.54,.43),(1.59,.71),(2.16,38.96),(2.08,40)],oak,3,(16.2*x,16.2*y,0),48)
        for v in ob.data.vertices:v.co+=Vector((-x,-y,0))*v.co.z*.145
        disc('05  Foot %d'%i,1.42,0,.4,walnut,5,.09,(16.15*x,16.15*y,0),48)
        disc('05  Flush dowel %d'%i,.52,44.45,.29,walnut,5,.03,(11.8*x,11.8*y,0),32)
    bead('04  Brass footrest',12.85,14,.81,brass,4)
    bead('05  Seat inlay',16.96,42.52,.12,walnut,5)

def clock():
    ink=finish('Midnight enamel','203548',.27,.16)
    ivory=finish('Ivory dial','fff2d5',.51)
    accent=finish('Second hand','ed512c',.3)
    center=(0,0,9)
    def axial(ob):
        ob.rotation_euler.x=pi/2
        return ob
    axial(disc('01  Case',8,-2.65,5.2,ink,1,.59,center))
    axial(disc('02  Dial',7.26,2.48,.18,ivory,2,.06,center))
    axial(bead('02  Gold bezel',7.39,2.59,.24,brass,2,center))
    for i in range(60):
        major=i%5==0
        a=i*tau/60
        r=6.24 if major else 6.6
        marker=box('03  Index %02d'%i,(.25 if major else .08,.075,1.02 if major else .34),(r*sin(a),-2.69,9+r*cos(a)),ink,3,.022)
        marker.rotation_euler.y=a
    for name,length,tail,width,deg,y,m in [('Hour',3.69,.62,.49,-55,2.84,ink),('Minute',5.47,.62,.28,60,3,ink),('Second',6.08,1.83,.095,157,3.15,accent)]:
        a=math.radians(deg)
        d=(length-tail)/2
        hand=box('04  '+name,(width,.11,length+tail),(sin(a)*d,-y,9+cos(a)*d),m,4,.044)
        hand.rotation_euler.y=a
    axial(disc('04  Pivot',.48,2.7,.68,brass,4,.11,center,48))
    for x in (-4,4):
        disc('05  Foot',.68,.05,2.73,brass,5,.12,(x,0,0))
        disc('05  Glide',.71,0,.22,rubber,5,.05,(x,0,0))
    disc('05  Crown',.71,16.91,.68,brass,5,.13)
    axial(disc('05  Rear access',5.6,-2.78,.2,rubber,5,.08,center))

def preview_stages(slug):
    """Keep intermediate construction forms out of the finished .blend."""
    proxies=[]
    for obj in group.objects:
        s=obj['stage']
        if slug in ('mug','bottle') and s>=2:s+=1
        if slug=='lamp':
            if s==5:s=6
            if 'Rolled edge' in obj.name:s=5
        if slug=='clock':
            if s>3 or (s==3 and int(obj.name[-2:])%5):s+=1
        if slug=='stool':
            if s>3 or (s==3 and not obj.name.endswith('1')):s+=1
        obj['first_step']=s
        obj.name=f'{s:02}'+obj.name[2:]
    if slug in ('mug','bottle'):
        body=next(o for o in group.objects if o['stage']==2)
        rings=([(3.15,.38),(3.48,.4),(3.71,.51),(3.89,.78),(3.99,1.18),(4.06,1.9),(4.18,4.6),(4.28,9.2)]
               if slug=='mug' else [(3.15,.3),(3.38,.37),(3.55,.53),(3.61,.88),(3.61,16.3),(3.58,16.8)])
        proxy=spin('Before hollowing',rings,body.data.materials[0],2)
        proxy['first_step']=2
        proxy['last_step']=2
        proxies.append(proxy)
    return proxies

def export_mesh(path):
    # World-space evaluated vertices and split normals. One independent draw range per material.
    graph=bpy.context.evaluated_depsgraph_get()
    with path.open('wb') as out:
        for obj in group.objects:
            ev=obj.evaluated_get(graph)
            mesh=ev.to_mesh()
            mesh.calc_loop_triangles()
            mat=ev.matrix_world
            norm=mat.to_3x3().inverted().transposed()
            for i,m in enumerate(mesh.materials):
                tris=[t for t in mesh.loop_triangles if t.material_index==i]
                out.write(struct.pack('<HHI5f',obj['first_step'],obj.get('last_step',99),3*len(tris),*m.diffuse_color[:3],m.metallic,m.roughness))
                for t in tris:
                    for v,l in zip(t.vertices,t.loops):
                        out.write(struct.pack('<6f',*(mat@mesh.vertices[v].co),*(norm@mesh.corner_normals[l].vector).normalized()))
            ev.to_mesh_clear()

def studio(slug,az,el,motion=None):
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    bounds=[o.matrix_world@Vector(c) for o in group.objects for c in o.bound_box]
    lo,hi=[Vector([fn(v[i] for v in bounds) for i in range(3)]) for fn in (min,max)]
    mid=(hi+lo)/2
    size=max(hi-lo)
    if motion:
        mid=Vector(motion['center'])
        size=motion['size']
    rig=bpy.data.collections.new('Studio • camera and lighting')
    scene.collection.children.link(rig)
    def setup(data,loc):
        o=bpy.data.objects.new(data.name,data)
        rig.objects.link(o)
        o.location=loc
        o.rotation_euler=(mid-loc).to_track_quat('-Z','Y').to_euler()
        o.hide_set(True)
        return o
    camera=setup(bpy.data.cameras.new('Product view'),mid+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*size*3.3)
    camera.data.lens=73
    camera.data.clip_start=.001
    scene.camera=camera
    for name,xyz,power,color in [('Softbox',(-1.6,-1.9,2.4),80,(1,.90,.79)),('Fill',(1.65,-1,.98),32,(.78,.89,1)),('Edge',(.5,1.6,2),86,(1,.93,.84))]:
        l=bpy.data.lights.new(name,'AREA')
        l.color=(1,1,1) if motion else color
        l.energy=power*size**2
        l.size=size*1.75
        setup(l,mid+Vector(xyz)*size)
    floor=bpy.data.meshes.new('Seamless sweep')
    profile=[(-6,0)]+[(1.45+sin(i*pi/48),1-cos(i*pi/48)) for i in range(25)]+[(2.45,5)]
    floor.from_pydata([(x*size,y*size,z*size) for y,z in profile for x in (-6,6)],[],
                      [(j,j+1,j+3,j+2) for j in range(0,2*len(profile)-2,2)])
    for f in floor.polygons:f.use_smooth=True
    floor.materials.append(finish('Backdrop','999999' if motion else '9eabb4',.85))
    plane=setup(floor,Vector((0,0,-.0001)))
    plane.rotation_euler=(0,0,az)
    world=bpy.data.worlds.new('Studio')
    world.color=(.42,.42,.42) if motion else (.41,.43,.46)
    scene.world=world
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5
    scene.render.resolution_x=768
    scene.render.resolution_y=640
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath='//'+slug+'.png'
    scene.unit_settings.length_unit='CENTIMETERS'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_location=mid
                space.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
                space.region_3d.view_distance=size*1.95
                space.clip_start=.001
                space.shading.color_type='MATERIAL'
                space.overlay.show_floor=False
                space.overlay.show_cursor=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(addon/(slug+'.blend')),compress=True)
    if motion:
        scene.frame_set(motion['poster'])
        camera.location=motion['poster_center']+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*motion['poster_size']*3.5
        camera.rotation_euler=(motion['poster_center']-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(assets/(slug+'.png'))
    bpy.ops.render.render(write_still=True)

def starter_shapes():
    """Export standard Add menu silhouettes for the beginner viewer."""
    global group
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group=bpy.context.scene.collection
    material=finish('Shape preview','499d92',.44)
    mesh=bpy.ops.mesh
    for number,op in enumerate((mesh.primitive_cylinder_add,mesh.primitive_cube_add,
                               mesh.primitive_torus_add,mesh.primitive_uv_sphere_add,
                               mesh.primitive_circle_add,bpy.ops.curve.primitive_bezier_curve_add),101):
        op()
        obj=bpy.context.object
        if number==105:
            # Give the edge loop just enough thickness to be visible from the side.
            bpy.ops.object.convert(target='CURVE')
            obj=bpy.context.object
        if number in (105,106):
            obj.data.bevel_depth=.026
            obj.data.bevel_resolution=3
            obj.data.use_fill_caps=True
        if number in (103,104):bpy.ops.object.shade_smooth()
        obj.data.materials.append(material)
        obj['first_step']=obj['last_step']=number
    bpy.context.view_layer.update()
    export_mesh(assets/'shapes.bin')

if __name__=='__main__' and ('--' not in sys.argv or 'shapes' in sys.argv[sys.argv.index('--')+1:]):
    starter_shapes()

for fn,az,el in [(mug,.36,.43),(clock,.42,.2),(lamp,.48,.15),(stool,.35,.39),(bottle,.5,.24)]:
    if __name__!='__main__':break
    slug=fn.__name__
    if '--' in sys.argv and slug not in sys.argv[sys.argv.index('--')+1:]:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group=bpy.data.collections.new('ROOK '+slug)
    bpy.context.scene.collection.children.link(group)
    brass=finish('Brushed brass','e9b562',.24,.82)
    rubber=finish('Graphite','252e3c',.61)
    fn()
    proxies=preview_stages(slug)
    bpy.context.view_layer.update()
    export_mesh(assets/(slug+'.bin'))
    for proxy in proxies:
        me=proxy.data
        bpy.data.objects.remove(proxy,do_unlink=True)
        bpy.data.meshes.remove(me)
    studio(slug,az,el)
    print('Built',slug,flush=True)
