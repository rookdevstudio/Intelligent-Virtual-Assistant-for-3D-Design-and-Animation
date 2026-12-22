"""Read-only guidance for the default Blender keymap."""
import os
import re
import bpy

KEYS={
 'Orbit right':'Middle mouse + drag','Front view':'Numpad 1','Add cube':'Shift+A > Mesh > Cube',
 'Start X move':'G, X','Start Z rotation':'R, Z','Select mesh':'Left click',
 'Edit Mode':'Tab','Object Mode':'Tab','Face Select':'3 (top row)','Edge Select':'2 (top row)',
 'Start extrusion':'E, Z','Start loop cut':'Ctrl+R','Start bevel':'Ctrl+B',
 'Add subdivision':'Ctrl+1 (Object Mode)','Material preview':'Z > Material Preview',
 'Select all faces':'3, A','Unwrap menu':'U','Add camera':'Shift+A > Camera',
 'Camera view':'Numpad 0','Add area light':'Shift+A > Light > Area','Add armature':'Shift+A > Armature',
 'Add cylinder':'Shift+A > Mesh > Cylinder','Add plane':'Shift+A > Mesh > Plane',
 'Add sphere':'Shift+A > Mesh > UV Sphere','Frame selected':'Numpad .',
 'Show overlays':'Shift+Alt+Z','Pose Mode':'Ctrl+Tab > Pose Mode',
 'Material tab':'Properties > Material (red sphere)','New material':'Material Properties > New',
 'Modifiers tab':'Properties > Modifiers (wrench)','Render tab':'Properties > Render (camera)',
 'Add mirror':'Add Modifier > Mirror','Base Color':'Surface > Base Color',
 'Light properties':'Properties > Light (bulb)','Physics tab':'Properties > Physics',
 'Insert location key':'N > Item > Location > Right-click > Insert Keyframes'}
def shortcut(task,text):
    if task in KEYS:return KEYS[task]
    if 'F12' in text:return 'F12'
    return ''

from .context_coach import advise,prerequisite

class ROOK_OT_dashboard(bpy.types.Operator):
    bl_idname='rookvision.dashboard'
    bl_label='Open dashboard'
    def execute(self,c):
        url=os.environ.get('ROOK_DASHBOARD','http://127.0.0.1:8769/')
        if not re.fullmatch(r'http://127\.0\.0\.1:\d{1,5}/',url):return {'CANCELLED'}
        os.startfile(url)
        return {'FINISHED'}

class ROOK_PT_help(bpy.types.Panel):
    bl_idname='ROOK_PT_help'
    bl_label='ROOK • Live help'
    bl_space_type='VIEW_3D'
    bl_region_type='HEADER'
    bl_ui_units_x=24
    def draw(self,c):
        from . import studio_native as studio
        from .assist import action
        from .workflow import steps_for
        import textwrap
        l=self.layout
        p=c.window_manager.rookvision_settings
        ta=p.tamil
        row=l.row(align=True)
        row.prop(p,'show_guide',text='Guide',toggle=True)
        row.prop(p,'compact_guide',toggle=True)
        row.prop(p,'tamil',text='தமிழ்',toggle=True)
        f=studio.FLOW
        v=f.view(studio.LAST)
        s=studio.snapshot(c)
        s['recent']=studio.LAST.get('recent','')
        tip=advise(s,p.guide_goal,ta)
        box=l.box()
        box.label(text=tip['now'],icon='VIEW3D')
        tool=s['tool'].split('.')[-1].replace('_',' ').title()
        box.label(text=f"{tool}   /   {s['object_count']} selected   /   {s['shading'].title()}")
        if s['modifiers']:box.label(text=' → '.join(s['modifiers'][:3]))
        if s['recent']:box.label(text=('கடைசி செயல் · ' if ta else 'Last action · ')+s['recent'],icon='HISTORY')
        def paragraph(layout,value):
            col=layout.column(align=True)
            for line in textwrap.wrap(value,46):col.label(text=line)
        if f.topic and v['kind']!='done':
            task=action(f)
            box=l.box()
            box.label(text=f'{f.index+1} / {v["total"]}    {f.topic}',icon='BOOKMARKS')
            box.label(text=v['where'],icon='ORIENTATION_VIEW')
            paragraph(box,v['text'])
            key=shortcut(task,v['text'])
            if key:box.label(text=key,icon='EVENT_SHIFT')
            why=prerequisite(task,s,ta)
            if why:box.label(text=why,icon='ERROR')
            elif task:box.operator('rookvision.assist',text='Do this step · '+task,icon='PLAY').expected=task
            steps=steps_for(f.topic)
            if f.index+1<len(steps):
                box.label(text='அடுத்த படி' if ta else 'Up next',icon='TRIA_RIGHT')
                step=steps[f.index+1]
                paragraph(box,step.ta if ta else step.en)
            row=l.row(align=True)
            from . import progress
            if progress.automatic(f):
                box.label(text='Auto Next · படியை முடிக்கவும்' if ta else 'Auto Next · Complete the action')
            row.operator('rookvision.previous',text='Back')
            row.operator('rookvision.live_next',text='Next')
            row.operator('rookvision.end',text='End lesson')
        else:
            l.prop(p,'guide_goal',expand=True)
            box=l.box()
            box.label(text=('பரிந்துரை  /  ' if ta else 'Suggestion  /  ')+tip['goal'],icon='ERROR' if tip['warn'] else 'LIGHT')
            box.label(text=tip['key'],icon='EVENT_SHIFT')
            paragraph(box,tip['step'])
            box.label(text='சரிபார்க்கவும்' if ta else 'What to check',icon='CHECKMARK')
            paragraph(box,tip['check'])
            l.menu('ROOK_MT_coach',text='Guided lessons',icon='BOOKMARKS')
        row=l.row(align=True)
        row.operator('rookvision.model_help',text='Ask AI',icon='QUESTION')
        row.operator('rookvision.mesh_review',text='Check mesh',icon='MESH_DATA')
        row.operator('rookvision.dashboard',text='Dashboard',icon='URL')
