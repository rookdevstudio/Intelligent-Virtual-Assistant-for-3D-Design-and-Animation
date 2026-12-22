"""Blender cursor guidance with explicit, user-clicked lesson controls."""
import time
import bpy
import blf
import gpu
from gpu_extras.batch import batch_for_shader
from .tool_tips import tool_tip, position, shortcut_tip

ACTIVE={}

def stop_all():
    for coach in list(ACTIVE.values()):coach.cleanup()

class ROOK_OT_cursor_coach(bpy.types.Operator):
    bl_idname='rookvision.cursor_coach';bl_label='Start cursor coach';bl_description='Show passive cursor-side help for supported viewport tools';bl_options={'INTERNAL'}
    def invoke(self,context,event):
        if not context.window:return {'CANCELLED'}
        self.key=context.window.as_pointer()
        if self.key in ACTIVE:
            ACTIVE[self.key].cleanup();return {'FINISHED'}
        from .guide_pointer import Pointer
        self.guide=Pointer()
        self.wm=context.window_manager; self.window=context.window; self.handler=None;self.timer=None;self.running=True;self.area=None;self.region=None;self.pointer=(0,0);self.mouse=(event.mouse_x,event.mouse_y);self.text='';self.until=0;self.last_key=None;self.last_operator=None
        try:
            self.handler=bpy.types.SpaceView3D.draw_handler_add(self.draw_overlay,(),'WINDOW','POST_PIXEL')
            self.timer=self.wm.event_timer_add(.15,window=self.window);ACTIVE[self.key]=self;self.wm.modal_handler_add(self)
        except Exception as e:
            self.cleanup();self.report({'WARNING'},str(e));return {'CANCELLED'}
        self.report({'INFO'},'Rook cursor coach active; toggle in Rook Vision sidebar to stop.');return {'RUNNING_MODAL'}
    def cleanup(self):
        self.running=False
        if getattr(self,'handler',None) is not None:
            try:bpy.types.SpaceView3D.draw_handler_remove(self.handler,'WINDOW')
            except Exception:pass
            self.handler=None
        if getattr(self,'timer',None) is not None:
            try:self.wm.event_timer_remove(self.timer)
            except Exception:pass
            self.timer=None
        if ACTIVE.get(getattr(self,'key',None)) is self:ACTIVE.pop(self.key,None)
        try:
            for area in self.window.screen.areas:
                if area.type=='VIEW_3D':area.tag_redraw()
        except Exception:pass
    def cancel(self,context):self.cleanup()
    def modal(self,context,event):
        if not self.running:return {'CANCELLED'}
        try:
            if self.guide.event(context,self.window,event):
                self.text=''
                self.until=0
                return {'RUNNING_MODAL'}
            if event.type!='TIMER':self.mouse=(event.mouse_x,event.mouse_y)
            if event.type not in {'MOUSEMOVE','TIMER','LEFTMOUSE','RIGHTMOUSE','F3','TAB','G','R','S','D','J','B','N','E','I','K','M','U','P'}:return {'PASS_THROUGH'}
            x,y=self.mouse;area=next((a for a in self.window.screen.areas if a.type=='VIEW_3D' and a.x<=x<a.x+a.width and a.y<=y<a.y+a.height),None)
            old=self.area
            if not area:
                self.area=None;self.region=None
                if old is not None:
                    for a in self.window.screen.areas:
                        if a.as_pointer()==old:a.tag_redraw()
                return {'PASS_THROUGH'}
            region=next((r for r in area.regions if r.type=='WINDOW' and r.x<=x<r.x+r.width and r.y<=y<r.y+r.height),None)
            if not region:
                self.area=None;self.region=None;area.tag_redraw();return {'PASS_THROUGH'}
            self.area=area.as_pointer();self.region=region.as_pointer();self.pointer=(x-region.x,y-region.y)
            if old is not None and old!=self.area:
                for a in self.window.screen.areas:
                    if a.as_pointer()==old:a.tag_redraw()
            with context.temp_override(window=self.window,area=area,region=region):
                tool=context.workspace.tools.from_space_view3d_mode(context.mode,create=False);key=tool.idname if tool else '';p=context.window_manager.rookvision_settings
                ops=context.window_manager.operators;op=ops[-1] if len(ops) else None;opkey=(op.as_pointer(),op.bl_idname) if op else None
                now=time.monotonic();tip=None
                if key!=self.last_key:
                    self.last_key=key;tip=tool_tip(key,p.tamil)
                    if not tip:self.text='';self.until=0
                elif opkey!=self.last_operator and opkey:
                    identifier=opkey[1].split('_OT_')[-1];tip=tool_tip(identifier,p.tamil)
                elif event.type=='LEFTMOUSE' and event.value=='PRESS':tip=tool_tip(key,p.tamil)
                self.last_operator=opkey
                if event.value=='PRESS':
                    keytip=shortcut_tip(event.type,context.mode,p.tamil,event.ctrl,event.shift,event.alt)
                    if keytip:tip=keytip
                if tip:self.text=tip;self.until=now+5
            area.tag_redraw()
        except Exception as e:
            self.cleanup();self.report({'WARNING'},'Cursor coach stopped: '+str(e)[:100]);return {'CANCELLED'}
        return {'PASS_THROUGH'}
    def draw_overlay(self):
        now=time.monotonic(); c=bpy.context
        from . import studio_native as studio
        if not self.running or not c.area or not c.region or c.area.as_pointer()!=self.area or c.region.as_pointer()!=self.region:return
        if not c.window_manager.rookvision_settings.show_guide:return
        from .coffee_guide import ACTIVE as COFFEE
        from .spin import TRACING
        if self.key in COFFEE or self.region in TRACING:return
        from .guide_pointer import IDLE
        record=self.guide.targets.get(self.region)
        if record and (now-self.guide.last>=IDLE or self.pointer[1]<record[2][0][1][1]+90):return
        live=studio.FLOW.view(studio.LAST) if studio.SESSION else {}
        active=bool(now>=self.until and live.get("text") and live.get("kind")!="done")
        text=self.text
        if active:
            from .assist import action
            from .context_coach import prerequisite
            from . import progress
            task=action(studio.FLOW)
            ta=studio.FLOW.tamil
            text=('படி ' if ta else 'Step ')+f"{live['index']+1}/{live['total']} | {live['where']}"
            why=prerequisite(task,studio.LAST,ta)
            if why:text=why
            elif progress.automatic(studio.FLOW):
                text+=' · Auto Next'
                if task:text+=' · '+task
            elif task:
                text+=(' · மேலே Do this step → ' if ta else ' · Header → Do this step → ')+task
            else:
                text+=(' · முடித்ததும் Next அழுத்தவும்' if ta else ' · Choose Next when done')
        if not self.running or not text or (not active and now>=self.until) or not c.area or not c.region or c.area.as_pointer()!=self.area or c.region.as_pointer()!=self.region:return
        try:
            width=min(320,c.region.width-12)
            if width<160:return
            blf.size(0,13)
            lines=[]
            part=''
            for word in text.split():
                line=(part+' '+word).strip()
                if part and blf.dimensions(0,line)[0]>width-24:
                    lines.append(part)
                    part=word
                else:part=line
            if part:lines.append(part)
            height=48+20*len(lines)
            if height>c.region.height-12:return
            x,y=position(*self.pointer,width,height,c.region.width,c.region.height)
            alpha=1 if active else min(1,max(0,(self.until-now)*4),max(0,(now-(self.until-5))*6));shader=gpu.shader.from_builtin('UNIFORM_COLOR')
            def rect(x,y,w,h,col):
                shader.bind();shader.uniform_float('color',col);batch_for_shader(shader,'TRI_FAN',{'pos':((x,y),(x+w,y),(x+w,y+h),(x,y+h))}).draw(shader)
            gpu.state.blend_set('ALPHA');rect(x,y,width,height,(.012,.024,.034,.97*alpha));rect(x,y+height-30,width,30,(.02,.068,.075,.96*alpha));rect(x,y+height-3,width,3,(.3,.88,.72,alpha));rect(x,y,width*(1 if active else max(0,(self.until-now)/5)),3,(.46,.96,.82,alpha))
            def label(text,xx,yy,size,col):
                blf.size(0,size);blf.color(0,*col);blf.position(0,xx,yy,0);blf.draw(0,text)
            label('ROOK VISION  /  LIVE TASK' if active else 'ROOK VISION  /  TOOL COACH',x+12,y+height-23,13,(.46,.96,.82,alpha))
            for i,line in enumerate(lines):label(line,x+12,y+height-45-i*20,13,(.93,.96,1,alpha))
        except Exception:pass
        finally:
            try:gpu.state.blend_set('NONE')
            except Exception:pass

