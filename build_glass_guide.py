"""Build a pixel-calibrated orthographic diagram from the actual mesh profile."""
from pathlib import Path
import runpy
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
folder=ROOT/'blender'/'rook_vision_tutor'
g=runpy.run_path(str(folder/'glass_profile.py'))
unit=600
w,h=int(unit*g['WIDTH']),int(unit*g['HEIGHT'])
def xy(x,z):
    return round(w/2+x*unit),round(h/2+(g['CENTER']-z)*unit)
im=Image.new('RGB',(w,h),'#112233')
d=ImageDraw.Draw(im)
for i in range(-8,9):
    d.line([xy(i*.2,-1),xy(i*.2,5)],fill='#203446',width=2)
for i in range(-2,24):
    d.line([xy(-2,i*.2),xy(2,i*.2)],fill='#203446',width=2)
p=g['PATH']
outer=p[:69]
d.polygon([xy(x,z) for x,z in outer]+[xy(-x,z) for x,z in reversed(outer)],fill='#253f52')
for side in [-1,1]:
    a=[xy(side*x,z) for x,z in p]
    d.polygon(a,fill='#82a9bd')
    d.line(a,fill='#c6e7f5' if side<0 else '#67ffca',width=7,joint='curve')
    for section in [outer[38:55],outer[57:68]]:
        d.line([xy(side*x*.87,z) for x,z in section],fill='#597c90',width=6,joint='curve')
for i in range(0,h,45):
    d.line([(w//2,i),(w//2,i+21)],fill='#ecb565',width=4)
for x,z in p[:69:4]:
    X,Y=xy(x,z)
    d.ellipse((X-7,Y-7,X+7,Y+7),fill='#dcfff6')
im=im.resize((700,1200),Image.Resampling.LANCZOS)
for dest in [folder,ROOT/'frontend'/'dist']:
    im.save(dest/'wine-glass.png')
print('Guide ready',len(p),'vertices')
