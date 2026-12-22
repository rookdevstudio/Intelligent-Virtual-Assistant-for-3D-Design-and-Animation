"""Decode session-owned viewport frames or draw bounded Blender geometry."""
import io,json,math,time,uuid
from . import studio_link as link

def path():return link.path('viewport').with_suffix('.bin')

def clear():
    link.remove('viewport_watch')
    try:path().unlink(missing_ok=True)
    except OSError:pass

def mesh_image(data):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(960,570),(15,23,35))
    g=ImageDraw.Draw(im)
    for x in range(0,960,36):g.line((x,0,x,570),fill=(23,35,48))
    for y in range(0,570,36):g.line((0,y,960,y),fill=(23,35,48))
    groups=json.loads(data)
    g.text((20,16),'ROOK   /   LIVE MESH     +     ISOMETRIC',fill='#7ad6c4')
    points=[p for _,faces in groups for f in faces for p in f]
    if not points:
        g.text((370,265),'No visible meshes in Blender',fill='white')
        return im
    left,right=min(p[0] for p in points),max(p[0] for p in points)
    bottom,top=min(p[1] for p in points),max(p[1] for p in points)
    scale=min(845/max(.001,right-left),440/max(.001,top-bottom))
    def xy(v):return (round(480+(v[0]-(left+right)/2)*scale),round(279-(v[1]-(top+bottom)/2)*scale))
    def depth(f):return sum(p[2] for p in f)/len(f)
    groups.sort(key=lambda item:sum(map(depth,item[1]))/len(item[1]))
    for selected,faces in groups:
        for face in sorted(faces,key=depth):
            coords=[xy(p) for p in face]
            if len(coords)==2:
                g.line(coords,fill='#b5f2d8',width=2)
                continue
            a,b,c=face[:3]
            x,y,z=[m-n for m,n in zip(b,a)]
            i,j,k=[m-n for m,n in zip(c,a)]
            nx,ny,nz=y*k-z*j,z*i-x*k,x*j-y*i
            light=.44+.55*abs((-.38*nx+.81*ny+.44*nz)/(math.sqrt(nx*nx+ny*ny+nz*nz) or 1))
            base=(105,245,206) if selected else (163,193,234)
            color=tuple(int(t*light) for t in base)
            g.polygon(coords,fill=color,outline=tuple(round(v*.82) for v in color))
    return im

def refresh(s,p,generation):
    from PIL import Image
    with s.lock:
        if not s.preview or generation!=s.preview_generation:return
        owner=(p['session'],generation)
        if getattr(s,'view_owner',None)!=owner:
            s.view_owner=owner
            s.view_key=uuid.uuid4().hex
            s.frame=s.frame_time=s.frame_session=None
        key=s.view_key
        link.send('viewport_watch',p['session'],key=key)
    try:
        with path().open('rb') as f:
            sid,stamp,ts,kind,w,h=json.loads(f.readline(250))
            if sid!=p['session'] or stamp!=key or not 0<=time.time()-ts<3.8:raise ValueError
            if ts==s.frame_time:return
            raw=f.read(4200001)
        if len(raw)>4200000:raise ValueError
        if kind=='mesh':
            im=mesh_image(raw)
            note='Live mesh • geometry only'
        elif kind=='viewport' and 0<w<=1200 and 0<h<=820 and len(raw)==w*h*3:
            im=Image.frombytes('RGB',(w,h),raw)
            note='Blender • 3D Viewport'
        else:raise ValueError
        out=io.BytesIO()
        im.save(out,format='JPEG',quality=87)
        image=out.getvalue()
    except (ValueError,TypeError,KeyError,IndexError,OSError,OverflowError):
        image=ts=None
        note='Waiting for a frame • keep a 3D Viewport open in the ROOK Blender window'
    with s.lock:
        if s.preview and generation==s.preview_generation:
            s.frame=image
            s.frame_time=ts
            s.frame_session=p['session'] if image else None
            s.frame_note=note

