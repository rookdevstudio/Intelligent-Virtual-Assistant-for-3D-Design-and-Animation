"""Read just the opted-in Blender 3D region. No operating system screenshots."""
import bpy, json, math, os, time
from mathutils import Vector
from . import studio_link as link

handler = pending = target = None
last_gpu = last_read = last_mesh = 0.


def frame_path():
    return link.path('viewport').with_suffix('.bin')


def publish(req,kind,data,width=0,height=0):
    if len(data)>4200000:return
    path=frame_path()
    tmp=path.with_suffix('.'+str(os.getpid())+'.tmp')
    meta=[req['session'],req['key'],time.time(),kind,width,height]
    try:
        tmp.write_bytes(json.dumps(meta).encode()+b'\n'+data)
        os.replace(tmp,path)
    finally:
        try:tmp.unlink(missing_ok=True)
        except OSError:pass


def draw():
    global last_gpu,last_read
    if not pending or time.time()-pending['time']>2.8:return
    c=bpy.context
    if not c.region or c.region.as_pointer()!=target:return
    now=time.monotonic()
    if now-last_read<.9:return
    last_read=now
    try:
        import gpu,numpy as np
        x,y,w,h=gpu.state.viewport_get()
        if min(w,h)<64 or w*h>12000000:return
        buf=gpu.state.active_framebuffer_get().read_color(x,y,w,h,4,0,'UBYTE')
        try:arr=np.frombuffer(buf,dtype=np.uint8,count=w*h*4).reshape((h,w,4))
        except (TypeError,BufferError,ValueError):
            buf.dimensions=w*h*4
            arr=np.asarray(buf,dtype=np.uint8).reshape((h,w,4))
        step=max(1,math.ceil(max(w/1200,h/820)))
        pixels=arr[::-step,::step,:3].copy()
        if pixels[::4,::4].std()<1:return
        publish(pending,'viewport',pixels.tobytes(),pixels.shape[1],pixels.shape[0])
        last_gpu=now
    except Exception:
        # An unsupported GPU readback leaves the mesh preview running.
        return


def geometry(c):
    graph=c.evaluated_depsgraph_get()
    objs=[o for o in c.visible_objects if o.type=='MESH']
    objs.sort(key=lambda o:(o!=c.active_object,not o.select_get()))
    right=Vector((.91,.4146,0))
    up=Vector((-.127,.279,.952))
    normal=right.cross(up)
    def point(v):
        return [round(v.dot(axis),4) for axis in (right,up,normal)]
    groups=[]
    remaining=4400
    for obj in objs[:48]:
        if remaining<8:break
        e=obj.evaluated_get(graph)
        mesh=e.data
        mat=e.matrix_world.copy()
        count=len(mesh.polygons)
        stride=max(1,math.ceil(count/min(remaining,1350)))
        faces=[]
        for i in range(0,count,stride):
            face=mesh.polygons[i]
            if face.loop_total>96:continue
            faces.append([point(mat@mesh.vertices[j].co) for j in face.vertices])
        if not count:
            for i in range(min(len(mesh.edges),450,remaining)):
                faces.append([point(mat@mesh.vertices[j].co) for j in mesh.edges[i].vertices])
        remaining-=len(faces)
        if faces:groups.append([bool(obj.select_get()),faces])
    return json.dumps(groups,separators=(',',':'),allow_nan=False).encode()


def clear():
    global handler,pending,target,last_gpu
    pending=target=None
    last_gpu=0
    if handler is not None:
        try:bpy.types.SpaceView3D.draw_handler_remove(handler,'WINDOW')
        except Exception:pass
        handler=None


def tick(c,window,session):
    global handler,pending,target,last_mesh,last_gpu
    try:
        req=link.fresh('viewport_watch')
        if not req or req['session']!=session or not req.get('key'):
            if pending:
                clear()
                if not req:frame_path().unlink(missing_ok=True)
            return
        regions=[(a,r) for a in window.screen.areas if a.type=='VIEW_3D' for r in a.regions if r.type=='WINDOW']
        if not regions:
            clear()
            return
        area,region=max(regions,key=lambda v:v[1].width*v[1].height)
        if not pending or pending['key']!=req['key']:last_gpu=0
        pending=req
        target=region.as_pointer()
        if not bpy.app.background and handler is None:
            handler=bpy.types.SpaceView3D.draw_handler_add(draw,(),'WINDOW','POST_PIXEL')
        area.tag_redraw()
        now=time.monotonic()
        if now-last_gpu>2.3 and now-last_mesh>1.1:
            last_mesh=now
            with c.temp_override(window=window,area=area,region=region):
                publish(req,'mesh',geometry(c))
    except Exception as exc:
        print('ROOK Live Preview',str(exc)[:160])

