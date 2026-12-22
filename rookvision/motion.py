"""Original lightweight perspective mesh, rendered with Tk canvas, no network/GPU dependency."""
import math


def mesh(angle, tilt=0.0, spin=0.0, nu=32, nv=12):
    """Projected, depth-sorted quads of a twisted toroidal sculpture."""
    points=[]
    ca,sa=math.cos(angle),math.sin(angle)
    cb,sb=math.cos(.64+tilt),math.sin(.64+tilt)
    for i in range(nu):
        u=2*math.pi*i/nu
        radius=1.03+.13*math.cos(3*u+spin)
        for j in range(nv):
            v=2*math.pi*j/nv+u*2
            tube=.32+.09*math.cos(3*u+spin)
            x=(radius+tube*math.cos(v))*math.cos(u)
            y=(radius+tube*math.cos(v))*math.sin(u)
            z=tube*math.sin(v)+.16*math.sin(3*u+spin)
            x,z=x*ca+z*sa,-x*sa+z*ca
            y,z=y*cb-z*sb,y*sb+z*cb
            points.append((x,y,z))
    faces=[]
    for i in range(nu):
        for j in range(nv):
            a,b,c,d=[points[k] for k in (i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv)]
            e=[b[k]-a[k] for k in range(3)]; f=[d[k]-a[k] for k in range(3)]
            n=(e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]); mag=math.sqrt(sum(k*k for k in n)) or 1
            # Only front-facing surfaces; viewer is on positive z axis.
            if n[2]<0:continue
            light=max(0,min(1,(n[0]*-.35+n[1]*-.55+n[2]*.76)/mag))
            sheen=light**7; tone=(.25+.75*light)
            color='#%02x%02x%02x'%(min(255,int(28+115*tone+105*sheen)),min(255,int(50+125*tone+80*sheen)),min(255,int(105+145*tone+5*sheen)))
            xy=[]
            for x,y,z in (a,b,c,d):
                p=4/(4-z);xy.extend((x*p,y*p))
            faces.append((sum(p[2] for p in (a,b,c,d))/4,xy,color))
    return sorted(faces,key=lambda f:f[0])


class Sculpture:
    def __init__(self,canvas):
        self.canvas=canvas;self.x=0;self.y=0;self.angle=.35;self.last=None;self.offset=0
        canvas.bind('<Motion>',self.motion);canvas.bind('<Leave>',self.leave)
    def motion(self,event):
        self.x=(event.x/max(1,self.canvas.winfo_width())-.5)*.8
        self.y=(event.y/max(1,self.canvas.winfo_height())-.5)*.7
    def leave(self,event):self.x=self.y=0
    def render(self,now,animate=True):
        c=self.canvas;w=max(1,c.winfo_width());h=max(1,c.winfo_height())
        if w<5 or h<5:return
        if not animate and self.last==(w,h,False):return
        self.last=(w,h,animate);c.delete('sculpture')
        cx=w*.5;cy=h*.5;scale=min(w*.26,h*.31)
        if animate:self.angle+=.035;self.offset+=(self.x-self.offset)*.13
        angle=self.angle+self.offset if animate else .5
        for _,xy,col in mesh(angle,self.y if animate else 0,self.angle*.6 if animate else 0):
            screen=[(cx if i%2==0 else cy)+v*scale for i,v in enumerate(xy)]
            c.create_polygon(*screen,fill=col,outline=col,tags='sculpture')
        c.create_text(10,h-9,text='01 / ROOK ENGINE',anchor='sw',fill='#aab9e5',font=('Segoe UI',7,'bold'),tags='sculpture')
