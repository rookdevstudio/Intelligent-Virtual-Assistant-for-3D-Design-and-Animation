"""Load the bundled tutor for this Blender process only."""
from pathlib import Path
import sys
import bpy
from bpy.app.handlers import persistent

if not hasattr(bpy.types.WindowManager, 'rookvision_settings'):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import rook_vision_tutor
    rook_vision_tutor.register()
bpy.context.window_manager.rookvision_settings.live_studio=True
print("ROOK tutor enabled for this session")

def start_tips():
    from rook_vision_tutor.cursor_coach import ACTIVE
    for w in bpy.context.window_manager.windows:
        if w.as_pointer() in ACTIVE:
            return
        for area in w.screen.areas:
            if area.type=='VIEW_3D':
                region=next((r for r in area.regions if r.type=='WINDOW'),None)
                if region:
                    with bpy.context.temp_override(window=w,area=area,region=region):
                        bpy.ops.rookvision.cursor_coach('INVOKE_DEFAULT')
                    return
    return 1.0

@persistent
def restore_coach(_):
    p=getattr(bpy.context.window_manager,'rookvision_settings',None)
    if p is None:return
    p.live_studio=True
    p.show_guide=True
    if not bpy.app.timers.is_registered(start_tips):
        bpy.app.timers.register(start_tips,first_interval=.8)

if not bpy.app.background:
    bpy.app.handlers.load_post.append(restore_coach)
    restore_coach(None)

