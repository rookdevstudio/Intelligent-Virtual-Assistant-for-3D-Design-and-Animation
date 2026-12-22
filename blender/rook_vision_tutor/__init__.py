"""Blender native contextual tutor. No network, arbitrary script or external execution."""
bl_info = {'name':'ROOK Vision AI Tutor','author':'rookdevstudio','version':(8,0,0),'blender':(4,2,0),'location':'3D Viewport > Sidebar > Rook Vision','description':'Context-aware bilingual Blender learning assistant','category':'3D View'}
import bpy
from bpy.props import EnumProperty, IntProperty, PointerProperty, BoolProperty, StringProperty
from .lessons import LESSONS, lesson_step, context_hint
from .mind import predict
from .cursor_coach import ROOK_OT_cursor_coach, ACTIVE, stop_all
from bpy.app.handlers import persistent
from .context_link import publish, remove_context
from . import studio_native as studio
from . import coach
from .context_coach import GOALS

_link_writing=False
def link_timer():
    global _link_writing
    try:
        c=bpy.context; p=getattr(c.window_manager,"rookvision_settings",None)
        if p and p.share_context and len(c.window_manager.windows)==1:
            window=c.window_manager.windows[0]
            with c.temp_override(window=window):
                ob=c.view_layer.objects.active; mode=c.mode; tool=c.workspace.tools.from_space_view3d_mode(mode,create=False)
                publish({"object_type":getattr(ob,"type",None),"mode":mode,"camera":bool(c.scene.camera),"material_count":len(ob.material_slots) if ob else 0,"tool":tool.idname if tool else None,"version":bpy.app.version_string})
            _link_writing=True
        elif _link_writing:
            remove_context();_link_writing=False
    except Exception:
        # A failed snapshot expires automatically; do not interrupt Blender.
        pass
    return 1.0


@persistent
def rook_before_load(_):
    coach.library.coffee_guide.stop_all()
    stop_all()
    studio.stop()
    if _link_writing:remove_context()

def reset_step(self, context): self.step = 0

def state(context):
    ob=context.active_object
    return {'object_type':getattr(ob,'type',None),'mode':context.mode,'camera':bool(context.scene.camera)}

class ROOK_PG_settings(bpy.types.PropertyGroup):
    guide_goal: EnumProperty(name='Focus',items=GOALS,default='AUTO',options={'SKIP_SAVE'})
    compact_guide: BoolProperty(name='Compact',default=False,options={'SKIP_SAVE'})
    show_guide: BoolProperty(name='Show live guide',default=True,options={'SKIP_SAVE'})
    topic: EnumProperty(name='Learning topic',items=[(k,k,'') for k in LESSONS],update=reset_step)
    step: IntProperty(default=0,min=0)
    question: StringProperty(name="Ask ROOK-MIND",default="")
    result: StringProperty(default="")
    tamil: BoolProperty(name='Tamil instructions',default=False)
    live_studio: BoolProperty(name='Connect to ROOK Live Studio',description='Share local scene state and accept tutorial navigation only; no scene edits',default=False,options={'SKIP_SAVE'})
    share_context: BoolProperty(name='Share local context',description='Share only mode, object type, camera flag, tool ID, Blender version and material count with ROOK on this PC',default=False,options={'SKIP_SAVE'})

class ROOK_OT_ask(bpy.types.Operator):
    bl_idname='rookvision.ask'; bl_label='Ask offline AI'
    def execute(self,context):
        p=context.window_manager.rookvision_settings
        return coach.ask(context,p)

class ROOK_OT_step(bpy.types.Operator):
    bl_idname='rookvision.step'; bl_label='Change lesson step'; bl_options={'INTERNAL'}
    direction: IntProperty(default=1,min=-1,max=1)
    def execute(self,context):
        p=context.window_manager.rookvision_settings
        p.step=max(0,min(len(LESSONS[p.topic])-1,p.step+self.direction))
        return {'FINISHED'}

class ROOK_OT_copy(bpy.types.Operator):
    bl_idname='rookvision.copy_instruction'; bl_label='Copy instruction'
    def execute(self,context):
        p=context.window_manager.rookvision_settings
        context.window_manager.clipboard=lesson_step(p.topic,min(p.step,len(LESSONS[p.topic])-1),p.tamil)
        self.report({'INFO'},'Instruction copied')
        return {'FINISHED'}

class ROOK_OT_live_connect(bpy.types.Operator):
    bl_idname='rookvision.live_connect';bl_label='Connect / disconnect Live Studio'
    def execute(self,context):
        p=context.window_manager.rookvision_settings;p.live_studio=not p.live_studio
        if not p.live_studio:studio.stop();stop_all()
        elif context.window.as_pointer() not in ACTIVE:
            bpy.ops.rookvision.cursor_coach('INVOKE_DEFAULT')
        return {'FINISHED'}

class ROOK_OT_live_next(bpy.types.Operator):
    bl_idname='rookvision.live_next';bl_label='Confirm / Next'
    def execute(self,context):studio.local_next();return {'FINISHED'}

class ROOK_OT_live_speak(bpy.types.Operator):
    bl_idname='rookvision.live_speak';bl_label='Speak in ROOK Desktop'
    def execute(self,context):studio.local_speak();return {'FINISHED'}

class ROOK_PT_tutor(bpy.types.Panel):
    bl_label='ROOK VISION • Blender Tutor'; bl_idname='ROOK_PT_tutor'; bl_space_type='VIEW_3D'; bl_region_type='UI'; bl_category='Rook Vision'
    def draw(self,context):
        import textwrap
        l=self.layout; p=context.window_manager.rookvision_settings; s=state(context)
        l.operator('rookvision.live_connect',text='Disconnect Live Studio' if p.live_studio else 'Connect Live Studio',icon='LINKED' if p.live_studio else 'UNLINKED')
        if p.live_studio:
            live=l.box();live.label(text='LIVE / Local Blender link',icon='INFO');v=studio.FLOW.view(studio.LAST)
            if v['text']:
                live.label(text=f"{min(v['index']+1,v['total'])} / {v['total']} | {v['kind']}")
                for line in textwrap.wrap(v['text'],width=30):live.label(text=line)
                task=coach.action(studio.FLOW)
                if task:live.operator('rookvision.assist',text=task,icon='PLAY').expected=task
                live.label(text=v['where'][:35]);row=live.row();row.operator('rookvision.live_next');row.operator('rookvision.live_speak')
            else:live.label(text='Waiting for desktop task')
        l.label(text='Blender '+bpy.app.version_string,icon='INFO'); l.operator('rookvision.cursor_coach',text='Stop Cursor Coach' if context.window and context.window.as_pointer() in ACTIVE else 'Start Cursor Coach',icon='MOUSE_MOVE'); l.label(text='Tool tips in 3D Viewport'); l.prop(p,'tamil'); l.prop(p,'share_context'); l.prop(p,'question',text=''); l.operator('rookvision.ask',icon='VIEWZOOM');
        row=l.row(align=True)
        row.operator('rookvision.model_help',text='Ask AI',icon='QUESTION')
        row.operator('rookvision.mesh_review',text='Inspect',icon='MESH_DATA')
        l.menu('ROOK_MT_library',icon='ASSET_MANAGER')
        l.menu('ROOK_MT_studies',icon='ADD')
        if p.result:
            for line in textwrap.wrap(p.result,width=32): l.label(text=line)
        l.prop(p,'topic',text='')
        l.operator('rookvision.begin',text='Start in viewport',icon='PLAY').topic=p.topic
        if p.live_studio and studio.FLOW.topic:return
        step=min(p.step,len(LESSONS[p.topic])-1); box=l.box(); box.label(text=f'Step {step+1} / {len(LESSONS[p.topic])}',icon='BOOKMARKS')
        for line in textwrap.wrap(lesson_step(p.topic,step,p.tamil),width=32): box.label(text=line)
        hint=context_hint(s,p.topic,p.tamil)
        if hint:
            col=l.box().column(); col.alert=True
            for line in textwrap.wrap(hint,width=32): col.label(text=line)
        row=l.row(align=True); a=row.row(); a.enabled=step>0; a.operator('rookvision.step',text='Back',icon='TRIA_LEFT').direction=-1
        a=row.row(); a.enabled=step+1<len(LESSONS[p.topic]); a.operator('rookvision.step',text='Done / Next',icon='TRIA_RIGHT').direction=1
        l.operator('rookvision.copy_instruction',icon='COPYDOWN'); l.separator(); l.label(text='Scene context',icon='SCENE_DATA'); l.label(text='Mode: '+s['mode']); l.label(text='Object: '+str(s['object_type'] or 'None')); l.label(text='Camera: '+('Ready' if s['camera'] else 'Not set')); l.label(text='Use Do this step for guided actions')

CLASSES=coach.CLASSES+(ROOK_PG_settings,ROOK_OT_ask,ROOK_OT_step,ROOK_OT_copy,ROOK_OT_cursor_coach,ROOK_OT_live_connect,ROOK_OT_live_next,ROOK_OT_live_speak,ROOK_PT_tutor)
def register():
    if rook_before_load not in bpy.app.handlers.load_pre: bpy.app.handlers.load_pre.append(rook_before_load)
    for cls in CLASSES: bpy.utils.register_class(cls)
    bpy.types.WindowManager.rookvision_settings=PointerProperty(type=ROOK_PG_settings)
    bpy.types.VIEW3D_HT_header.prepend(coach.header)
    if not bpy.app.timers.is_registered(studio.tick):bpy.app.timers.register(studio.tick,first_interval=.4,persistent=True)
    if not bpy.app.timers.is_registered(link_timer):bpy.app.timers.register(link_timer,first_interval=1.0,persistent=True)
def unregister():
    coach.library.coffee_guide.stop_all()
    global _link_writing
    bpy.types.VIEW3D_HT_header.remove(coach.header)
    studio.stop()
    if bpy.app.timers.is_registered(studio.tick):bpy.app.timers.unregister(studio.tick)
    stop_all()
    if bpy.app.timers.is_registered(link_timer):bpy.app.timers.unregister(link_timer)
    if _link_writing:remove_context();_link_writing=False
    if rook_before_load in bpy.app.handlers.load_pre: bpy.app.handlers.load_pre.remove(rook_before_load)
    if hasattr(bpy.types.WindowManager,'rookvision_settings'): del bpy.types.WindowManager.rookvision_settings
    for cls in reversed(CLASSES): bpy.utils.unregister_class(cls)
