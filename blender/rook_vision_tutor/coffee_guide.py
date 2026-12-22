"""Coffee Pour workshop. Only the separately appended practice scene is changed."""
import json
import time
import math
from pathlib import Path
import bpy

STEPS=json.loads(Path(__file__).with_name('coffee_steps.json').read_text('utf-8'))
ACTIVE={}
from .guide_pointer import IDLE,hand,phase
# The supplied geometry includes the shaped surfaces and the in-between keys.
GROUPS={
 'counter':('Counter',),'coaster':('Coaster',),'foot':('01  ',),'cup':('02  ',),
 'rim':('03  ',),'grip':('04  ',),'head':('05 ','Outlet','Espresso head','Housing','Brass ferrule','Trim'),
 'bulk':('06 ',),'surface':('07 ',),'stream':('08 ','09 • Falling drop 00'),
 'drop':('09 • Falling drop 01',),'last':('09 • Falling drop 02',),
 'bubbles':('Crema bubble',),'splash':('Impact droplet',),'beans':('Bean ',),
 'window':('Window',),'edge':('Coffee rim',),'fill':('Fill',)
}
COLOR={'glaze':('cup',0),'inside':('cup',1),'brew':('stream',0)}
LIGHT={'window','edge','fill'}
KEYS={'surface':('surface','location',2,.01),'rise':('surface','location',2,.01),
 'stream':('stream','scale',2,1),'stop':('stream','scale',0,1),
 'drop':('drop','location',2,.01),'stretch':('drop','scale',2,1),'impact':('drop','location',2,.01)}


def stop_all():
    for op in list(ACTIVE.values()):op.cleanup()


def matches(step,text):
    if step['unit']=='HEX':return text.strip().upper().lstrip('#')==step['value']
    try:return math.isclose(float(text.strip()),float(step['value']),abs_tol=1e-8)
    except ValueError:return False


def hint(elapsed,ready):
    t=phase(elapsed)
    if t is not None:return ('apply' if ready else 'value',t)


class Lesson:
    def __init__(self,scene):
        self.scene=scene
        self.index=0
        self.groups={key:[o for o in scene.objects if o.name.startswith(prefix)]
                     for key,prefix in GROUPS.items()}
        if any(not g for g in self.groups.values()):raise ValueError('Missing coffee geometry')
        # Default solid view uses each material's viewport colour.
        for group,slot in COLOR.values():
            self.obj(group).data.materials[slot].diffuse_color=(.55,.55,.55,1)
        self.reveal()

    def obj(self,key):
        return self.groups[key][0]

    def reveal(self):
        shown={r['id'] for r in STEPS[:self.index]}
        for group,objects in self.groups.items():
            for o in objects:
                hide=group not in shown
                o.hide_viewport=hide
                o.hide_render=hide
        if self.index:
            self.scene.frame_set(STEPS[self.index-1]['frame'])
        else:self.scene.frame_set(1)

    def back(self):
        if self.index:
            self.index-=1
            self.reveal()

    def apply(self,text):
        if self.index>=len(STEPS):return False
        step=STEPS[self.index]
        if not matches(step,text):return False
        key=step['id']
        scene=self.scene
        scene.frame_set(step['frame'])
        val=step['value'] if step['unit']=='HEX' else float(text)
        if key=='setup':
            scene.frame_start=1
            scene.frame_end=int(val)
            scene.render.fps=24
            scene.unit_settings.system='METRIC'
            scene.unit_settings.length_unit='CENTIMETERS'
        elif key in COLOR:
            group,slot=COLOR[key]
            mat=self.obj(group).data.materials[slot]
            color=tuple((int(val[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
            mat.diffuse_color=color
            mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=color
        elif key in ('rough','steel'):
            mat=self.obj('cup' if key=='rough' else 'head').data.materials[0]
            socket='Roughness' if key=='rough' else 'Metallic'
            setattr(mat,socket.lower(),val)
            mat.node_tree.nodes.get('Principled BSDF').inputs[socket].default_value=val
        elif key=='grip':self.obj('grip').data.bevel_depth=val*.01
        elif key in KEYS:
            group,path,axis,factor=KEYS[key]
            ob=self.obj(group)
            getattr(ob,path)[axis]=val*factor
            ob.keyframe_insert(data_path=path,index=axis,frame=step['frame'])
            if key=='stop':
                ob.scale.y=val
                ob.keyframe_insert(data_path='scale',index=1,frame=68)
        elif key=='wave':
            block=self.obj('surface').data.shape_keys.key_blocks['Impact']
            for frame in (77,86):
                block.value=val
                block.keyframe_insert(data_path='value',frame=frame)
        elif key in ('noise','crema'):
            tree=self.obj('surface').active_material.node_tree
            node=next(n for n in tree.nodes if n.type=='TEX_NOISE')
            if key=='noise':node.inputs['Scale'].default_value=val
            else:
                node.inputs['W'].default_value=val
                node.inputs['W'].keyframe_insert(data_path='default_value',frame=68)
        elif key in LIGHT:self.obj(key).data.energy=val
        elif key=='lens':scene.camera.data.lens=val
        elif key=='focus':
            scene.camera.data.dof.use_dof=True
            scene.camera.data.dof.aperture_fstop=val
        elif key=='render':
            scene.render.engine='CYCLES'
            scene.cycles.samples=int(val)
            scene.cycles.use_denoising=True
            scene.cycles.max_bounces=6
            scene.render.resolution_x,scene.render.resolution_y=960,1200
            scene.render.resolution_percentage=100
        elif key=='export':scene.render.fps=int(val)
        self.index+=1
        self.reveal()
        if self.index==len(STEPS):scene.frame_set(1)
        return True


def layout(width,height):
    # Coordinates are relative to the viewport WINDOW region, not the desktop.
    scale=min(1.12,(width-32)/416,(height-78)/306)
    x=width-416*scale-16
    y=height-306*scale-64
    def rect(a,b,w,h):return (x+a*scale,y+b*scale,w*scale,h*scale)
    return scale,{'panel':rect(0,0,416,306),'exit':rect(366,268,38,28),
        'value':rect(15,66,169,36),'apply':rect(194,66,206,36),
        'back':rect(15,14,86,32),'hint':rect(110,14,110,32)}


def inside(box,x,y):
    a,b,w,h=box
    return a<=x<=a+w and b<=y<=b+h


class ROOK_OT_coffee_lesson(bpy.types.Operator):
    bl_idname='rookvision.coffee_lesson'
    bl_label='Coffee Pour • Guided practice'
    bl_description='Build a separate practice scene using the coffee parts and keyframes'
    bl_options={'INTERNAL'}

    @classmethod
    def poll(cls,c):
        return c.mode=='OBJECT' and c.window and c.area and c.area.type=='VIEW_3D' and c.window.as_pointer() not in ACTIVE

    def execute(self,c):
        return self.invoke(c,None)

    def invoke(self,c,event):
        self.window=c.window
        self.wm=c.window_manager
        self.area=c.area
        self.region=next(r for r in c.area.regions if r.type=='WINDOW')
        self.handler=self.timer=None
        self.winid=c.window.as_pointer()
        self.ended=False
        self.original=c.scene
        self.space=c.space_data
        v=self.space.region_3d
        self.old=(v.view_perspective,v.view_camera_zoom,tuple(v.view_camera_offset),self.space.shading.color_type,self.space.overlay.show_overlays)
        try:
            from .library import append_coffee
            scene=append_coffee(c)
            scene.name='Coffee Pour • Practice'
            self.lesson=Lesson(scene)
            self.reset()
            self.space.overlay.show_overlays=False
            v.view_camera_zoom=-8
            v.view_camera_offset=(.22,0) if self.region.width>850 else (0,0)
            self.handler=bpy.types.SpaceView3D.draw_handler_add(self.draw_coach,(),'WINDOW','POST_PIXEL')
            self.timer=self.wm.event_timer_add(.055,window=self.window)
            ACTIVE[self.winid]=self
            self.wm.modal_handler_add(self)
            return {'RUNNING_MODAL'}
        except Exception as e:
            c.window.scene=self.original
            self.cleanup()
            self.report({'WARNING'},str(e)[:140])
            return {'CANCELLED'}

    def reset(self):
        self.text=''
        self.replace_text=False
        self.focus=False
        self.error=False
        self.last=time.monotonic()

    def cleanup(self):
        if self.ended:return
        self.ended=True
        ACTIVE.pop(self.winid,None)
        if self.handler:bpy.types.SpaceView3D.draw_handler_remove(self.handler,'WINDOW')
        if self.timer:self.wm.event_timer_remove(self.timer)
        try:
            v=self.space.region_3d
            if self.window.scene==self.original:
                v.view_perspective=self.old[0]
                self.space.shading.color_type=self.old[3]
            v.view_camera_zoom=self.old[1]
            v.view_camera_offset=self.old[2]
            self.space.overlay.show_overlays=self.old[4]
            self.area.tag_redraw()
        except (ReferenceError,AttributeError):pass

    def cancel(self,c):self.cleanup()

    def proceed(self):
        if not self.lesson.apply(self.text):
            self.error=True
            self.focus=True
            return False
        self.reset()
        return self.lesson.index==len(STEPS)

    def modal(self,c,event):
        if self.ended:return {'CANCELLED'}
        try:return self.handle(c,event)
        except (ReferenceError,ValueError,AttributeError,RuntimeError,KeyError,StopIteration) as e:
            self.cleanup()
            self.report({'WARNING'},'Practice stopped. '+str(e)[:95])
            return {'CANCELLED'}

    def handle(self,c,e):
        if self.window.scene!=self.lesson.scene or self.area.type!='VIEW_3D' or self.area not in list(self.window.screen.areas) or self.region not in list(self.area.regions):
            self.cleanup()
            return {'CANCELLED'}
        if e.type.startswith('TIMER'):
            if time.monotonic()-self.last>=IDLE:self.area.tag_redraw()
            return {'PASS_THROUGH'}
        if (e.type=='MOUSEMOVE' and (e.mouse_x!=e.mouse_prev_x or e.mouse_y!=e.mouse_prev_y)) or e.value=='PRESS':
            if self.last+IDLE<=time.monotonic():self.area.tag_redraw()
            self.last=time.monotonic()
        if e.value!='PRESS':return {'PASS_THROUGH'}
        region=self.region
        x,y=e.mouse_x-region.x,e.mouse_y-region.y
        _,boxes=layout(region.width,region.height)
        step=STEPS[self.lesson.index]
        target=next((k for k,b in boxes.items() if k!='panel' and inside(b,x,y)),None)
        self.area.tag_redraw()
        if e.type=='ESC' or (e.type=='LEFTMOUSE' and target=='exit'):
            if self.window.scene==self.lesson.scene:self.window.scene=self.original
            self.cleanup()
            return {'FINISHED'}
        if e.type=='LEFTMOUSE':
            self.focus=target=='value'
            if target=='value':
                self.text=step['value']
                self.replace_text=True
                self.error=False
            elif target=='back':
                self.lesson.back()
                self.reset()
            elif target=='hint':self.last=time.monotonic()-IDLE
            elif target=='apply':
                if not self.proceed():return {'RUNNING_MODAL'}
            elif not inside(boxes['panel'],x,y):return {'PASS_THROUGH'}
            if target!='apply':return {'RUNNING_MODAL'}
        elif self.focus:
            if e.ctrl or e.alt or e.oskey:return {'PASS_THROUGH'}
            if e.type=='BACK_SPACE':self.text='' if self.replace_text else self.text[:-1]
            elif e.type=='DEL':self.text=''
            elif e.type in ('RET','NUMPAD_ENTER'):
                if not self.proceed():return {'RUNNING_MODAL'}
            elif e.unicode and e.unicode in '0123456789.ABCDEFabcdef#' and len(self.text)<14:
                self.text=('' if self.replace_text else self.text)+e.unicode
                self.error=False
            else:return {'RUNNING_MODAL'}
            self.replace_text=False
            if e.type not in ('RET','NUMPAD_ENTER'):return {'RUNNING_MODAL'}
        else:return {'PASS_THROUGH'}
        self.cleanup()
        self.report({'INFO'},'Coffee Pour ready. Space to play. F12 renders one frame. Ctrl+Shift+S saves a copy.')
        return {'FINISHED'}

    def draw_coach(self):
        c=bpy.context
        if self.ended or c.window!=self.window or c.area!=self.area or c.region!=self.region:return
        import gpu,blf
        from gpu_extras.batch import batch_for_shader
        shader=gpu.shader.from_builtin('UNIFORM_COLOR')
        s,b=layout(c.region.width,c.region.height)
        if s<=0:return
        x,y,w,h=b['panel']
        mint=(.3,.98,.76,1)
        white=(.95,.97,1,1)
        muted=(.72,.81,.88,1)
        bg=(.035,.063,.092,.98)
        box=(.11,.18,.23,1)
        def shape(verts,col,mode='TRI_FAN'):
            shader.bind()
            shader.uniform_float('color',col)
            if mode=='TRI_FAN':
                verts=[verts[i] for i in (0,1,2,0,2,3)]
                mode='TRIS'
            batch_for_shader(shader,mode,{'pos':verts}).draw(shader)
        def rect(bounds,col):
            a,d,width,height=bounds
            shape([(a,d),(a+width,d),(a+width,d+height),(a,d+height)],col)
        def label(a,d,t,sz=14,col=white,maxw=383):
            blf.size(0,max(8,round(sz*s)))
            while t and blf.dimensions(0,t)[0]>maxw*s:t=t[:-1]
            blf.color(0,*col)
            blf.position(0,x+a*s,y+d*s,0)
            blf.draw(0,t)
        step=STEPS[self.lesson.index]
        ta=self.wm.rookvision_settings.tamil
        valid=matches(step,self.text)
        value=step['value']+' '+step['unit']
        gpu.state.blend_set('ALPHA')
        try:
            rect(b['panel'],bg)
            rect((x,y+h-3*s,w*(self.lesson.index+1)/len(STEPS),3*s),mint)
            label(16,276,'COFFEE POUR    /    %02d of %d    /    F %02d'%(self.lesson.index+1,len(STEPS),step['frame']),13,mint)
            rect(b['exit'],box)
            label(379,276,'X',15)
            label(16,247,step['ta' if ta else 'title'],18)
            label(16,224,step['path'],14,mint)
            blf.size(0,max(8,round(14*s)))
            lines=['']
            for word in step['tn' if ta else 'en'].split():
                t=(lines[-1]+' '+word).strip()
                if blf.dimensions(0,t)[0]>380*s:lines.append(word)
                else:lines[-1]=t
            for i,t in enumerate(lines[:5]):label(16,201-i*17,t,14,muted)
            for k in ('value','apply','back','hint'):rect(b[k],mint if k=='apply' and valid else box)
            label(23,78,(self.text+('|' if self.focus else '')) if self.text else 'Use '+value,15,mint,154)
            label(206,78,('Apply + Next' if self.lesson.index<len(STEPS)-1 else 'Finish practice'),15,bg if valid else white,185)
            label(25,25,'< Back',14)
            label(125,25,'Show me',14)
            label(232,25,('Enter ' if self.error else 'Target  ')+value,13,(1,.55,.3,1) if self.error else muted,172)
            ghost=hint(time.monotonic()-self.last,valid)
            if ghost:
                key,t=ghost
                a,d,bw,bh=b[key]
                hand(shape,b[key],t,s)
                rect((a,d+bh+3*s,bw,25*s),(.16,.1,.02,1))
                label((a-x)/s+6,(d+bh-y)/s+10,'Click Apply' if valid else value,14,(1,.85,.3,1),bw/s-12)
        finally:gpu.state.blend_set('NONE')

