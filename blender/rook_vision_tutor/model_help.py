"""Modeling help. All Blender access stays on Blender's main thread."""
import textwrap
import time
import uuid
import re
import bpy
from . import studio_native as studio
from .studio_link import fresh, send

pending = None
last = ''
title = ''
example = ''
last_plan = None
last_project = ''
last_tamil = False


def example_for(question):
    matches = [key for key, pattern in (
        ('MUG', r'\b(mug|cup)\b|கோப்பை'),
        ('BOTTLE', r'\bbottle\b|பாட்டில்'),
        ('CHAIR', r'\bchair\b|நாற்காலி'),
        ('CRATE', r'\b(crate|wooden box)\b|மரப்பெட்டி')
    ) if re.search(pattern, question, re.I)]
    return matches[0] if len(matches)==1 else ''


def report_mesh(c):
    ob = c.view_layer.objects.active
    if not ob or ob.type != 'MESH':
        return 'Select a mesh in the viewport to inspect its geometry.'
    import bmesh
    edit = ob.mode == 'EDIT'
    mesh = ob.data
    lines = [ob.name[:48] + '  /  Base mesh before modifiers']
    if max(ob.scale) - min(ob.scale) > .0001:
        lines.append('Uneven scale can distort bevels. On an unrigged copy, try Object Mode > Ctrl+A > Scale.')
    if min(ob.scale) < 0:
        lines.append('Negative scale. Check Overlays > Face Orientation before export.')
    if len(mesh.vertices) + len(mesh.edges) + len(mesh.polygons) > 180000:
        return '\n'.join(lines + ['Large mesh. Use Edit Mode > Select > Select All by Trait > Non-Manifold in vertex mode.'])
    bm = bmesh.from_edit_mesh(mesh) if edit else bmesh.new()
    try:
        if not edit:
            bm.from_mesh(mesh)
        lines.append(f'{len(bm.verts)} vertices   {len(bm.edges)} edges   {len(bm.faces)} faces')
        borders = sum(e.is_boundary for e in bm.edges)
        bad = sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
        loose = sum(not v.link_edges for v in bm.verts)
        zero = sum(f.calc_area() < 1e-12 for f in bm.faces)
        ngons = sum(len(f.verts) > 4 for f in bm.faces)
        if borders:
            lines.append(f'{borders} boundary edges. Open rims are fine. For a closed solid, inspect openings in vertex mode via Select > Select All by Trait > Non-Manifold.')
        if bad or loose:
            lines.append(f'{bad} wire or multi-face edges, {loose} isolated vertices. Check for internal faces and loose geometry before subdividing.')
        if zero:
            lines.append(f'{zero} near-zero area faces. Inspect overlapping vertices before using Merge by Distance.')
        if ngons:
            lines.append(f'{ngons} n-gons. Keep flat caps if shading is clean. Use quads where loops or deformation matter.')
        if not (borders or bad or loose or zero or ngons):
            lines.append('No open edges, wire edges, isolated vertices, tiny faces or n-gons detected. Check shading under a side light.')
        return '\n'.join(lines)
    finally:
        if not edit:
            bm.free()


def popup(c, heading, message, kind='', guided=False):
    def draw(self, context):
        col = self.layout.column(align=True)
        ta = context.window_manager.rookvision_settings.tamil
        if heading=='ROOK • 360°':
            col.operator('rookvision.wine_glass',text='Wine Glass • Ready outline',icon='MOD_SCREW')
            col.operator('rookvision.spin_photo',text='Use my image',icon='FILE_IMAGE')
        if guided:
            col.operator('rookvision.guide_project',text='படிப்படியாக தொடங்கு' if ta else 'Guide me step by step',icon='PLAY')
        if guided and last_plan and last_plan[0].get('study'):
            if context.mode=='OBJECT':
                col.operator('rookvision.reference',text='Add library reference at cursor',icon='ADD').key=last_plan[0]['study']
        elif kind:
            if context.mode=='OBJECT':
                label = ('3D Cursor இடத்தில் சேர்க்கவும் · ' if ta else 'Add at 3D cursor · ') + kind.title()
                col.operator('rookvision.study_model',text=label,icon='ADD').kind=kind
            else:
                col.label(text='Object Mode > ROOK > Add study model',icon='INFO')
        if context.active_object and context.active_object.type=='MESH':
            if min(context.active_object.scale)<0 or max(context.active_object.scale)-min(context.active_object.scale)>.0001:
                col.label(text='Scale சரிபார்க்கவும் · N > Item > Scale' if ta else 'Check scale before beveling · N > Item > Scale',icon='ERROR')
        if kind:
            col.separator()
        for part in message.splitlines()[:(5 if guided else 20)]:
            for line in textwrap.wrap(part, 62):
                col.label(text=line)
            col.separator(factor=.35)
        if guided and len(message.splitlines())>5:
            col.label(text='Guide me → அனைத்து படிகளும்' if ta else 'Choose Guide me for all steps.',icon='INFO')
    c.window_manager.popup_menu(draw, title=heading, icon='INFO')


class ROOK_OT_inspect_mesh(bpy.types.Operator):
    bl_idname = 'rookvision.mesh_review'
    bl_label = 'Inspect active mesh'
    bl_description = 'Check topology and scale without changing your model'

    def execute(self, c):
        popup(c, 'ROOK  /  Mesh review', report_mesh(c))
        return {'FINISHED'}


class ROOK_OT_model_help(bpy.types.Operator):
    bl_idname = 'rookvision.model_help'
    bl_label = 'Ask ROOK AI'
    bl_description = 'Ask the offline modeling coach about the active object'
    model_plan: bpy.props.BoolProperty(name='Build a model from its name',default=False)
    question: bpy.props.StringProperty(name='Question', maxlen=320)

    def invoke(self, c, event):
        self.question = c.window_manager.rookvision_settings.question
        return c.window_manager.invoke_props_dialog(self, width=480, confirm_text='Ask on this PC')

    def draw(self, c):
        col = self.layout
        col.label(text='3D modeling   /   ' + c.mode.replace('_',' '), icon='MESH_CUBE')
        col.prop(self, 'question', text='')
        col.prop(self,'model_plan')
        col.label(text='Try “How do I model a mug?” or “Why is my bevel uneven?”')
        col.prop(c.window_manager.rookvision_settings, 'tamil')
        col.label(text='Keep working. Your reply will appear in the viewport.')

    def execute(self, c):
        global pending
        p = c.window_manager.rookvision_settings
        if not studio.SESSION or pending or not self.question.strip():
            self.report({'WARNING'}, 'Start the offline studio, enter a question and wait for any current reply.')
            return {'CANCELLED'}
        p.question = self.question.strip()
        ident = uuid.uuid4().hex
        send('ai_request', studio.SESSION, id=ident, question=p.question, tamil=p.tamil,model_plan=self.model_plan,
             mesh=report_mesh(c), step=studio.FLOW.view(studio.LAST).get('text',''))
        pending = (ident, time.monotonic(), example_for(p.question),p.tamil)
        studio.NOTICE = 'AI is reading local modeling notes...'
        return {'FINISHED'}


class ROOK_OT_project(bpy.types.Operator):
    bl_idname='rookvision.guide_project'
    bl_label='Start model guide'
    def execute(self,c):
        from .project_steps import start
        if not start(c,studio.FLOW,last_plan,last_project,last_tamil):
            self.report({'WARNING'},'Ask for a new project plan.')
            return {'CANCELLED'}
        return {'FINISHED'}


class ROOK_OT_reopen(bpy.types.Operator):
    bl_idname = 'rookvision.last_reply'
    bl_label = 'Read last AI reply'

    def execute(self, c):
        popup(c, title, last or 'Ask a modeling question first.', example, bool(last_plan))
        return {'FINISHED'}


def poll(c):
    global pending, last, title, example, last_plan, last_project, last_tamil
    if not pending:
        return
    reply = fresh('ai_reply')
    if reply and reply['session'] == studio.SESSION and reply.get('id') == pending[0]:
        last = str(reply.get('text',''))[:1800]
        title = str(reply.get('engine','ROOK'))[:60]
        example = pending[2]
        last_plan=reply.get('plan')
        last_project=reply.get('project')
        last_tamil=pending[3]
        if reply.get('blockout'):
            parts=[item['part']['name'] for item in last_plan if 'part' in item]
            last=('ஆரம்ப வடிவம் · Add part மூலம் ஒவ்வொரு பகுதியையும் சேர்க்கவும்.' if last_tamil else 'Rough model · add one part at a time. Adjust placement as needed.')+'\n'+' → '.join(parts)
            last+='\n'+('முதல் படி · ' if last_tamil else 'First step · ')+last_plan[0]['text']
    elif time.monotonic() - pending[1] > 100:
        last = 'No reply. Open Start_Blender_Offline.bat and try again. ROOK > Ask offline still works.'
        title = 'ROOK  /  Studio unavailable'
        example = ''
        last_plan=None
    else:
        return
    pending = None
    studio.NOTICE = 'ROOK > Read last AI reply'
    c.window_manager.rookvision_settings.result = last
    if not bpy.app.background:
        popup(c, title, last, example, bool(last_plan))


CLASSES = (ROOK_OT_project, ROOK_OT_model_help, ROOK_OT_inspect_mesh, ROOK_OT_reopen)
