"""Disposable foreground Blender process only. Verify real draw events."""
import bpy, sys, time, traceback
from rook_vision_tutor import cursor_coach, coach, model_help

assert '--factory-startup' in sys.argv and not bpy.app.background
deadline=time.monotonic()+24
phase=0
draws=[]
def draw():
    draws.append(bpy.context.region.width)

def smoke():
    global phase
    try:
        assert time.monotonic()<deadline, 'No active cursor coach or viewport redraw'
        c=bpy.context
        w=c.window_manager.windows[0]
        a=next(a for a in w.screen.areas if a.type=='VIEW_3D')
        r=next(r for r in a.regions if r.type=='WINDOW')
        with c.temp_override(window=w,area=a,region=r):
            if phase==0:
                if w.as_pointer() not in cursor_coach.ACTIVE:return .5
                assert c.window_manager.rookvision_settings.show_guide
                phase=3
                return .5
            if phase==3:
                phase=4
                bpy.ops.wm.read_homefile(use_factory_startup=True)
                return 1.8
            if phase==4:
                if w.as_pointer() not in cursor_coach.ACTIVE:return .4
                assert c.window_manager.rookvision_settings.live_studio
                print('PASS live guide restored after File > New',flush=True)
                c.window_manager.rookvision_settings.tamil=True
                assert coach.studio.SESSION
                assert 'selected_edges' in coach.studio.LAST
                bpy.ops.wm.call_panel(name='ROOK_PT_help',keep_open=False)
                bpy.types.SpaceView3D.draw_handler_add(draw,(),'WINDOW','POST_PIXEL')
                a.tag_redraw()
                phase=5
                return .7
            if phase==5:
                coach.begin(c,'Materials and color')
                bpy.ops.wm.call_panel(name='ROOK_PT_help',keep_open=False)
                a.tag_redraw()
                phase=1
                return .7
            if phase==1:
                if not draws:return .3
                model_help.popup(c,'ROOK','மரப்பெட்டி · Array > Count','CRATE')
                phase=2
                return 1.5
            print('PASS viewport, active cursor coach and popup invocation',draws[-1],flush=True)
    except Exception:
        traceback.print_exc()
    bpy.ops.wm.quit_blender()

bpy.app.timers.register(smoke,first_interval=2.0,persistent=True)
