"""Viewport lesson controls and offline reference search."""
import bpy, textwrap
from . import studio_native as studio
from .assist import action, ROOK_OT_assist
from .workflow import LESSONS,steps_for
from .labs import LABS
from . import tutor
from . import model_help, spin, library, guide_pointer
from .live_guide import advise, shortcut, prerequisite, ROOK_PT_help, ROOK_OT_dashboard
from .examples import ROOK_OT_example, ROOK_MT_studies

for title,(english,tamil) in LABS.items():
    LESSONS[title]=list(zip(english.splitlines(),tamil.splitlines()))

def begin(c,topic):
    p=c.window_manager.rookvision_settings
    p.live_studio=True
    p.show_guide=True
    p.topic=topic
    studio.FLOW.start(topic,p.tamil)
    studio.NOTICE='Follow the viewport guide'
    studio.FLOW.tick(studio.snapshot(c))
    from . import progress
    progress.arm(c,studio.FLOW)

class ROOK_OT_start(bpy.types.Operator):
    bl_idname='rookvision.begin'
    bl_label='Start lesson'
    topic:bpy.props.StringProperty()
    def execute(self,c):
        begin(c,self.topic or c.window_manager.rookvision_settings.topic)
        return {'FINISHED'}

class ROOK_OT_stop(bpy.types.Operator):
    bl_idname='rookvision.end'
    bl_label='End lesson'
    def execute(self,c):
        studio.FLOW.cancel()
        studio.NOTICE='Lesson stopped'
        return {'FINISHED'}

class ROOK_OT_back(bpy.types.Operator):
    bl_idname='rookvision.previous'
    bl_label='Back'
    def execute(self,c):
        studio.FLOW.back()
        studio.NOTICE='Previous step'
        return {'FINISHED'}

class ROOK_OT_find(bpy.types.Operator):
    bl_idname='rookvision.find'
    bl_label='ROOK • Ask offline'
    question:bpy.props.StringProperty(name='Blender question',maxlen=320)
    def invoke(self,c,event):
        self.question=c.window_manager.rookvision_settings.question
        return c.window_manager.invoke_props_dialog(self,width=430)
    def draw(self,c):
        self.layout.prop(self,'question')
        self.layout.prop(c.window_manager.rookvision_settings,'tamil')
        self.layout.label(text='Search local lessons, manual and Python API',icon='VIEWZOOM')
    def execute(self,c):
        p=c.window_manager.rookvision_settings
        p.question=self.question
        return ask(c,p)

def ask(c,p):
    if not p.question.strip():return {'CANCELLED'}
    r=tutor.answer({'question':p.question,'tamil':p.tamil},studio.snapshot(c))
    topic=r['lab'] or r['topic']
    if topic in LESSONS:
        if any('஀'<=ch<='௿' for ch in p.question):p.tamil=True
        begin(c,topic)
        p.result=topic
    else:
        p.result=r['text'][:550]
        def show(self,context):
            for ref in r['refs'][:3]:
                col=self.layout.column(align=True)
                col.label(text=ref['source']+' / '+ref['title'][:54],icon='BOOKMARKS')
                for line in textwrap.wrap(ref['text'][:350],64):col.label(text=line)
            if not r['refs']:self.layout.label(text=p.result[:70])
        c.window_manager.popup_menu(show,title='ROOK • Offline references')
    return {'FINISHED'}

class ROOK_MT_coach(bpy.types.Menu):
    bl_idname='ROOK_MT_coach'
    bl_label='ROOK • Offline tutor'
    def draw(self,c):
        p=c.window_manager.rookvision_settings
        l=self.layout
        l.operator('rookvision.model_help',text='Ask AI about this mesh',icon='QUESTION')
        l.operator('rookvision.mesh_review',icon='MESH_DATA')
        l.menu('ROOK_MT_spin',icon='MOD_SCREW')
        l.menu('ROOK_MT_library',icon='ASSET_MANAGER')
        l.menu('ROOK_MT_studies',icon='ADD')
        l.operator('rookvision.last_reply',icon='TEXT')
        l.operator('rookvision.cursor_coach',text='Toggle cursor tips',icon='CURSOR')
        l.operator('rookvision.find',text='Ask offline',icon='VIEWZOOM')
        l.prop(p,'tamil')
        if studio.FLOW.topic:
            l.operator('rookvision.previous',icon='TRIA_LEFT')
            l.operator('rookvision.end',icon='X')
        l.separator()
        split=l.split()
        for names in (list(LESSONS)[:12],list(LESSONS)[12:22],list(LABS)):
            col=split.column()
            for name in names:col.operator('rookvision.begin',text=name).topic=name

def header(self,c):
    p=getattr(c.window_manager,'rookvision_settings',None)
    if not p:return
    row=self.layout.row(align=True)
    row.menu('ROOK_MT_coach',text='ROOK')
    row.popover(panel='ROOK_PT_help',text='Help',icon='INFO')
    row.operator('rookvision.dashboard',text='',icon='URL')
    ai=row.row(align=True)
    ai.enabled=not model_help.pending
    ai.operator('rookvision.model_help',text='Thinking...' if model_help.pending else 'Ask AI',icon='QUESTION')
    spin.header(row,c)
    f=studio.FLOW
    if not f.topic:return
    task=action(f)
    if f.topic=='Model project' and f.index:
        row.operator('rookvision.previous',text='Back',icon='TRIA_LEFT')
    if task and not prerequisite(task,studio.LAST,p.tamil):
        row.operator('rookvision.assist',text=(f'Add part {f.index+1}' if f.topic=='Model project' else f'Do this step ({f.index+1})'),icon='PLAY').expected=task
    if f.index<len(steps_for(f.topic)):
        row.operator('rookvision.live_next',text='Next',icon='TRIA_RIGHT')
    row.operator('rookvision.end',text='',icon='X')

def hud(c,v):
    import blf,gpu
    from gpu_extras.batch import batch_for_shader
    w,h=c.region.width,c.region.height
    if w<260 or h<145:return
    font=0
    scale=max(.85,min(1.5,c.preferences.system.ui_scale))
    size=int(14*scale)
    blf.size(font,size)
    left=60
    right=min(w-18,left+int(565*scale))
    for r in c.area.regions:
        if r.type=='UI' and r.width>2:right=min(right,w-r.width-14)
    if right-left<180:return
    def wrap(s):
        out=[]
        line=''
        for word in s.split():
            test=(line+' '+word).strip()
            if line and blf.dimensions(font,test)[0]>right-left-34:
                out.append(line)
                line=word
            else:line=test
        if line:out.append(line)
        return out
    p=c.window_manager.rookvision_settings
    ta=p.tamil
    tip=advise(studio.LAST,p.guide_goal,ta)
    task=action(studio.FLOW)
    total=v['total']
    title=tip['now']
    if studio.LAST.get('recent'):title+='   /   '+('கடைசி · ' if ta else 'Last · ')+studio.LAST['recent']
    key=tip['key']
    label=('பரிந்துரை   /   ' if ta else 'Try   /   ')+tip['goal']
    detail=tip['step']
    check=tip['check']
    why=''
    warning=tip['warn']
    if total:
        title=f"{min(v['index']+1,total)} / {total}    {v['topic']}"
        if studio.FLOW.topic=='Model project':title=f"{min(v['index']+1,total)} / {total}    {studio.FLOW.project_name}"
        label=v['where'] or 'Review'
        detail=v['text']
        key=shortcut(task,detail)
        if getattr(studio.FLOW,'study',None) and studio.FLOW.topic=='Model project' and v['kind']!='done':
            row=library.studies.STUDIES[studio.FLOW.study]['steps'][v['index']]
            part=row['label' if ta else 'part']
            label='  ·  '.join(x for x in (part,row['shape'],row['heading' if ta else 'title']) if x)
            key=row['keys']
        check=('மேலே Do this step அழுத்தவும்' if ta else 'Use Do this step in the header') if task else ('முடித்ததும் Next அழுத்தவும்' if ta else 'Review the result, then choose Next')
        if v['kind']=='done':check='மூட X அழுத்தவும்' if ta else 'Choose X to close'
        warning=False
        if task and studio.FLOW.topic=='Model project':
            check='Add part → சரிபார்த்து Next அழுத்தவும்' if ta else 'Add part once, check its placement, then choose Next.'
        from . import progress
        if progress.automatic(studio.FLOW):
            check='Auto Next · சரியாக முடித்ததும் அடுத்த படி வரும்' if ta else 'Auto Next · Complete the action to continue'
        elif studio.FLOW.hold:
            check='மீண்டும் தொடர Next அழுத்தவும்' if ta else 'Review paused · Press Next to resume'
        why=prerequisite(task,studio.LAST,ta)
        if why:warning=True;key=why;check='தேர்வை சரிபார்க்கவும்' if ta else 'Check the selection before continuing.'
    spacing=int(21*scale)
    bottom=24+sum(r.height for r in c.area.regions if r.type in ('ASSET_SHELF','ASSET_SHELF_HEADER') and r.height>2)
    from .cursor_coach import ACTIVE
    pointer=getattr(ACTIVE.get(c.window.as_pointer()),'guide',None)
    strip=None
    if pointer and right-left>=300*scale and h-bottom>=112*scale:
        target=guide_pointer.step_action(c,studio.FLOW,v,task,key,detail,why)
        nav=['back'] if total and v['index']>0 else []
        if total and v['kind']!='done' and not studio.FLOW.hold:nav.append('next')
        strip=((left,bottom,right-left,32*scale),(*target,task,detail),nav,scale)
        bottom+=64*scale
    elif pointer:pointer.targets.pop(c.region.as_pointer(),None)
    accent=(1,.73,.31) if warning else (.39,.94,.77)
    rows=[('ROOK    /    '+title,accent),(label,(.98,.99,1))]
    if key:rows.append((key,(.59,.79,1)))
    if not p.compact_guide:
        rows.extend((value,(.94,.96,1)) for value in wrap(detail))
        rows.extend((value,(.66,.81,.8)) for value in wrap(check))
    rows=rows[:max(0,int((h-bottom-24)/spacing))]
    if not rows:return
    top=bottom+spacing*len(rows)+18
    shader=gpu.shader.from_builtin('UNIFORM_COLOR')
    def rect(x,y,r,t,color):
        shader.bind()
        shader.uniform_float('color',color)
        batch_for_shader(shader,'TRI_FAN',{'pos':[(x,y),(r,y),(r,t),(x,t)]}).draw(shader)
    prev=gpu.state.blend_get()
    try:
        gpu.state.blend_set('ALPHA')
        rect(left,bottom,right,top,(.012,.023,.032,.95))
        rect(left,top-spacing-11,right,top,(.02,.065,.074,.98))
        rect(left,bottom,left+3,top,(*accent,1))
        if total:rect(left,bottom,left+(right-left)*v['index']/total,bottom+2,(*accent,1))
        y=top-spacing-2
        for value,color in rows:
            if blf.dimensions(font,value)[0]>right-left-30:
                while value and blf.dimensions(font,value+'…')[0]>right-left-30:value=value[:-1]
                value+='…'
            blf.position(font,left+15,y,0)
            blf.color(font,*color,1)
            blf.draw(font,value)
            y-=spacing
        if strip:pointer.draw(c,*strip)
    finally:gpu.state.blend_set(prev)

CLASSES=(guide_pointer.ROOK_OT_guided_value,)+library.CLASSES+spin.CLASSES+model_help.CLASSES+(ROOK_OT_dashboard,ROOK_PT_help,ROOK_OT_example,ROOK_MT_studies,ROOK_OT_assist,ROOK_OT_start,ROOK_OT_stop,ROOK_OT_back,ROOK_OT_find,ROOK_MT_coach)

