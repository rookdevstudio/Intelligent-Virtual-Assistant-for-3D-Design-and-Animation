"""Blender main-thread live context + guidance. No automatic scene edits."""
import bpy,uuid,os,time
from .studio_link import send,fresh,remove,COMMANDS
from .workflow import Workflow,LESSONS
from .mind import predict
from .context_coach import advise,prerequisite
RECENT=None
OPS={'MESH_OT_extrude_region_move':'Extrude','MESH_OT_extrude_region':'Extrude',
     'MESH_OT_bevel':'Bevel','MESH_OT_inset':'Inset','MESH_OT_loopcut_slide':'Loop cut',
     'TRANSFORM_OT_translate':'Move','TRANSFORM_OT_rotate':'Rotate','TRANSFORM_OT_resize':'Scale',
     'OBJECT_OT_duplicate_move':'Duplicate','MESH_OT_primitive_cube_add':'Add cube',
     'OBJECT_OT_modifier_add':'Add modifier','OBJECT_OT_shade_smooth':'Shade smooth'}

def recent_operation(c,ob):
    global RECENT
    ops=c.window_manager.operators
    op=ops[-1] if len(ops) else None
    key=(op.as_pointer(),op.bl_idname) if op else None
    obj=ob.as_pointer() if ob else None
    now=time.monotonic()
    if RECENT is None or key!=RECENT[0] or obj!=RECENT[1] or c.mode!=RECENT[2]:
        label=OPS.get(key[1],'') if key and RECENT and key!=RECENT[0] else ''
        RECENT=(key,obj,c.mode,now,label)
    return RECENT[4] if now-RECENT[3]<8 else ''
FLOW=Workflow();SESSION=None;ACK='';NOTICE='';LAST={};HANDLERS=[];SPEAK_SEQ=0

def snapshot(c):
    ob=c.view_layer.objects.active; areas=list(c.window.screen.areas); props=next((a for a in areas if a.type=='PROPERTIES'),None); view=next((a for a in areas if a.type=='VIEW_3D'),None)
    tool=c.workspace.tools.from_space_view3d_mode(c.mode,create=False) if view else None
    edit=c.mode=='EDIT_MESH' and ob and ob.type=='MESH'
    faces=ob.data.total_face_sel if edit else 0
    flags=c.tool_settings.mesh_select_mode
    face_mode=bool(edit and flags[2])
    component='FACE' if face_mode else 'EDGE' if flags[1] else 'VERT'
    details=dict(component=component if edit else '',selected_edges=ob.data.total_edge_sel if edit else 0,
                 selected_vertices=ob.data.total_vert_sel if edit else 0,
                 selected=bool(ob and ob.select_get()),object_count=len(c.selected_objects or []),
                 uneven=bool(ob and max(ob.scale)-min(ob.scale)>.0001),
                 modifiers=[m.type for m in ob.modifiers][:6] if ob else [])
    return {**details,'mode':c.mode,'object_type':getattr(ob,'type',None),'camera':bool(c.scene.camera),'material_count':len(ob.material_slots) if ob else 0,'has_material':bool(getattr(ob,'active_material',None)),'tool':tool.idname if tool else '', 'version':bpy.app.version_string,'properties':props.spaces.active.context if props else '', 'shading':view.spaces.active.shading.type if view else '', 'face_mode':face_mode,'selected_faces':faces,'subsurf':bool(ob and any(m.type=='SUBSURF' for m in ob.modifiers)), 'editors':[a.type for a in areas], 'pid':os.getpid()}

def stop():
    from . import live_view
    live_view.clear()
    global SESSION,ACK,NOTICE,LAST,SPEAK_SEQ,RECENT
    RECENT=None
    if SESSION:remove('state')
    SESSION=None;ACK='';NOTICE='';LAST={};SPEAK_SEQ=0;FLOW.cancel();clear_handlers()

def clear_handlers():
    for cls,h in HANDLERS:
        try:cls.draw_handler_remove(h,'WINDOW')
        except Exception:pass
    HANDLERS.clear()
def draw_target():
    # Outline only a real editor region, never invented button coordinates.
    if not SESSION or not LAST:return
    c=bpy.context;v=FLOW.view(LAST)
    from .coffee_guide import ACTIVE
    if c.window and c.window.as_pointer() in ACTIVE:return
    if not c.area or not c.region or not c.window_manager.rookvision_settings.show_guide:return
    if c.area.type=='VIEW_3D':
        from .spin import TRACING
        if c.region.as_pointer() in TRACING:return
        from .coach import hud
        hud(c,v)
    if not v['editor']:return
    if c.area.type!=v['editor'] and c.area.type!='VIEW_3D':return
    import gpu,blf
    from gpu_extras.batch import batch_for_shader
    w,h=c.region.width,c.region.height
    if w<60 or h<60:return
    shader=gpu.shader.from_builtin('UNIFORM_COLOR');shader.bind();shader.uniform_float('color',(.23,.7,1,1))
    try:
        if c.area.type!=v['editor']:
            # Point toward an actually existing editor in the same Blender window.
            target=next((a for a in c.window.screen.areas if a.type==v['editor']),None)
            if not target:return
            dx=target.x+target.width/2-(c.region.x+w/2);dy=target.y+target.height/2-(c.region.y+h/2)
            import math
            norm=math.hypot(dx,dy)
            if norm<1:return
            ux,uy=dx/norm,dy/norm;scale=min((w/2-22)/max(abs(ux),.0001),(h/2-22)/max(abs(uy),.0001));x=w/2+ux*scale;y=h/2+uy*scale;px=-uy;py=ux
            pts=[(x-ux*42,y-uy*42),(x,y),(x-ux*14+px*8,y-uy*14+py*8),(x,y),(x-ux*14-px*8,y-uy*14-py*8)]
            gpu.state.line_width_set(3);batch_for_shader(shader,'LINE_STRIP',{'pos':pts}).draw(shader);return
        gpu.state.line_width_set(3);batch_for_shader(shader,'LINE_STRIP',{'pos':[(3,3),(w-3,3),(w-3,h-3),(3,h-3),(3,3)]}).draw(shader)

    except Exception:pass
    finally:
        try:gpu.state.line_width_set(1)
        except Exception:pass
def add_handlers():
    if HANDLERS:return
    for name in ('SpaceView3D','SpaceProperties','SpaceImageEditor','SpaceNodeEditor','SpaceSequenceEditor'):
        try:
            cls=getattr(bpy.types,name);HANDLERS.append((cls,cls.draw_handler_add(draw_target,(),'WINDOW','POST_PIXEL')))
        except Exception:pass

def local_next():
    global NOTICE
    if not LAST:return
    if not FLOW.advance(LAST,manual=True):
        NOTICE='Complete the visible requirement first.'
        return
    NOTICE='Step accepted'
    if bpy.context.window:
        from . import progress
        progress.arm(bpy.context,FLOW)
        FLOW.watch.manual=True
def local_speak():
    global SPEAK_SEQ
    SPEAK_SEQ+=1

def tick():
    global SESSION,ACK,NOTICE,LAST
    try:
        c=bpy.context;p=getattr(c.window_manager,'rookvision_settings',None)
        if not p or not p.live_studio or not len(c.window_manager.windows):
            if SESSION:stop()
            return .4
        if SESSION is None:SESSION=uuid.uuid4().hex;add_handlers()
        windows=list(c.window_manager.windows)
        window=next((w for w in windows if any(a.type=='VIEW_3D' for a in w.screen.areas)),windows[0])
        from . import model_help
        with c.temp_override(window=window):
            LAST=snapshot(c)
            LAST.update(focus=p.guide_goal,recent=recent_operation(c,c.view_layer.objects.active))
            FLOW.tamil=p.tamil
            model_help.poll(c)
        action_started=False
        cmd=fresh('command')
        if cmd and cmd['session']==SESSION and isinstance(cmd.get('id'),str) and cmd['id']!=ACK and cmd.get('action') in COMMANDS:
            ACK=cmd['id'];action=cmd['action'];NOTICE=''
            action_started=action in ('start','next','back')
            if action=='start' and 'plan' in cmd:
                from .project_steps import start
                with c.temp_override(window=window):
                    ok=start(c,FLOW,cmd['plan'],cmd.get('project',''),cmd.get('tamil') is True)
                index=cmd.get('study_index',0)
                if ok and FLOW.study and type(index) is int and 0<index<FLOW.view({})['total']:
                    FLOW.index=index
                    FLOW.history=['skipped']*index
                NOTICE='Project started' if ok else 'Invalid model steps'
            elif action=='start':
                topic=cmd.get('topic');question=str(cmd.get('question',''))[:600]
                if topic not in LESSONS:topic=predict(question)['topic']
                if topic in LESSONS:p.show_guide=True;FLOW.start(topic,cmd.get('tamil') is True);p.tamil=FLOW.tamil;NOTICE='Task started'
                else:NOTICE='Unsupported Blender question. Select a lesson or rephrase.'
            elif action=='next':local_next()
            elif action=='back':FLOW.back();NOTICE='Previous step (paused until confirmed)'
            elif action=='cancel':FLOW.cancel();NOTICE='Task cleared'
            elif action=='test':NOTICE='Connection test acknowledged by Blender'
            elif action=='hint':
                from .cursor_coach import ACTIVE as coaches
                from .coffee_guide import ACTIVE as coffee
                from .guide_pointer import IDLE
                key=window.as_pointer()
                guide=coffee.get(key) or getattr(coaches.get(key),'guide',None)
                if guide and p.show_guide:
                    guide.last=time.monotonic()-IDLE
                    for a in window.screen.areas:
                        if a.type=='VIEW_3D':a.tag_redraw()
                    NOTICE='See the yellow pointer in the Blender viewport.'
                else:NOTICE='Enable Guide and Cursor Coach in Blender.'
        from . import progress
        from .coffee_guide import ACTIVE
        in_coffee=window.as_pointer() in ACTIVE
        previous=FLOW.index
        if not in_coffee:FLOW.tick(LAST)
        with c.temp_override(window=window):
            try:
                if in_coffee:pass
                elif previous!=FLOW.index or action_started:
                    progress.arm(c,FLOW)
                elif progress.observe(c,FLOW,LAST):
                    NOTICE='படி முடிந்தது' if FLOW.tamil else 'Step complete'
            except (AttributeError,ReferenceError,RuntimeError,ValueError,IndexError,TypeError,KeyError) as exc:
                print('ROOK step check:',exc)
                NOTICE='Use Next to confirm this step.'
        from .assist import action as assist_action
        workflow=FLOW.view(LAST)
        workflow['auto_next']=progress.automatic(FLOW)
        if FLOW.topic=='Model project':
            workflow['topic']=FLOW.project_name
            workflow['study']=getattr(FLOW,'study',None)
            if workflow['study'] and FLOW.tamil and workflow['kind']!='done':
                from .studies import STUDIES
                workflow['where']=STUDIES[FLOW.study]['steps'][FLOW.index]['heading']
        workflow['assist']=assist_action(FLOW)
        from .live_guide import shortcut
        workflow['shortcut']=shortcut(workflow['assist'],workflow['text'])
        if workflow.get('study') and workflow['kind']!='done':
            from .studies import STUDIES
            row=STUDIES[FLOW.study]['steps'][FLOW.index]
            workflow['shortcut']=row['keys']
            workflow['shape']=row['shape']
            workflow['part']=row['label' if FLOW.tamil else 'part']
        workflow['blocker']=prerequisite(workflow['assist'],LAST,p.tamil)
        tips={lang:advise(LAST,p.guide_goal,lang=='ta') for lang in ('ta','en')}
        from . import live_view
        live_view.tick(c,window,SESSION)
        if FLOW.topic:
            from .guide_pointer import step_action
            _,_,workflow['guide_tip']=step_action(c,FLOW,workflow,workflow['assist'],workflow['shortcut'],
                                                  workflow['text'],workflow['blocker'])
        try:
            send('state',SESSION,state=LAST,projects=True,guidance=tips,workflow=workflow,ack=ACK,
                 notice=NOTICE,speak=SPEAK_SEQ,tamil=FLOW.tamil)
        except PermissionError:
            # A Windows reader can briefly lock the old state during atomic replace.
            # Keep the current task and ACK. Retry on the next heartbeat.
            return .15
        for w in windows:
            for area in w.screen.areas:area.tag_redraw()
    except Exception as e:
        # Fail closed; stale heartbeat is not considered connected.
        if SESSION:stop()
        print('ROOK Studio link:',str(e)[:150])
    return .4
