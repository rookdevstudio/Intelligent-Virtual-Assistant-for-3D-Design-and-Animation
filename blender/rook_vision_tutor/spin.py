"""Offline tracing in Front Orthographic view and editable Screw surfaces."""
import math,time
from . import guide_pointer

TRACING=set()
from pathlib import Path
import bpy
from mathutils import Quaternion, Vector
from bpy_extras import view3d_utils
from bpy_extras.io_utils import ImportHelper
from .glass_profile import PATH, WIDTH, HEIGHT, CENTER

IMAGE = Path(__file__).with_name('wine-glass.png')
MARK = 'rook_spin_type'


def active(c):
    obj=c.active_object
    return obj if obj and obj.get(MARK) in ('reference','profile') else None


def reference(obj):
    if obj is None:return None
    if obj.get(MARK)=='reference':return obj
    return obj.get('rook_spin_ref')


def select(c,obj):
    for item in list(c.selected_objects):item.select_set(False)
    obj.hide_set(False)
    obj.select_set(True)
    c.view_layer.objects.active=obj


def window(c):
    if c.area and c.area.type=='VIEW_3D':
        return next((r for r in c.area.regions if r.type=='WINDOW'),None)


def front(c,ref):
    region=window(c)
    if not region:return
    space=c.area.spaces.active
    view=space.region_3d
    view.view_rotation=Quaternion((1,1,0,0)).normalized()
    view.view_perspective='ORTHO'
    view.view_location=ref.matrix_world.translation
    view.view_distance=6.0
    view.update()
    center=view.view_location
    project=view3d_utils.location_3d_to_region_2d
    p=project(region,view,center)
    q=project(region,view,center+Vector((1,0,0)))
    if p is not None and q is not None and (q-p).length>.1:
        w,h=ref.data.size
        size=ref.empty_display_size
        fit=size*max(w/max(region.width,1),h/max(region.height,1))/max(w,h)
        view.view_distance=max(.1,6*(q-p).length*fit*1.24)
        view.update()
    c.area.tag_redraw()


def add_reference(c,image):
    ref=bpy.data.objects.new('ROOK • Reference',None)
    ref.empty_display_type='IMAGE'
    ref.data=image
    ref.empty_display_size=HEIGHT
    ref.empty_image_depth='BACK'
    ref.empty_image_offset=(-.5,-.5)
    ref.use_empty_image_alpha=True
    ref.color=(1,1,1,.84)
    ref.rotation_euler.x=math.pi/2
    ref.show_empty_image_perspective=False
    ref.hide_render=True
    ref[MARK]='reference'
    # Place each study beside existing geometry, including the startup cube.
    x=max([c.scene.cursor.location.x]+[max((o.matrix_world@Vector(p)).x for p in o.bound_box)+3
          for o in c.visible_objects if o.type in {'MESH','CURVE','SURFACE','FONT'}]+
          [o.location.x+5 for o in c.visible_objects if o.get(MARK)=='reference'])
    ref.location=(x,c.scene.cursor.location.y,c.scene.cursor.location.z+CENTER)
    c.collection.objects.link(ref)
    if window(c) and c.space_data.local_view:ref.local_view_set(c.space_data,True)
    c.view_layer.update()
    select(c,ref)
    front(c,ref)
    return ref


def profile(c,ref,points,origin,name):
    mesh=bpy.data.meshes.new(name+' • Half section')
    mesh.from_pydata([(r,0,z) for r,z in points],[(i,i+1) for i in range(len(points)-1)],[])
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    c.collection.objects.link(obj)
    if window(c) and c.space_data.local_view:obj.local_view_set(c.space_data,True)
    obj.location=origin
    obj[MARK]='profile'
    obj['rook_spin_ref']=ref
    obj['rook_spin_open']=points[-1][0]>.0001
    obj.show_in_front=True
    select(c,obj)
    return obj


def screw(obj):
    return next((m for m in obj.modifiers if m.type=='SCREW'),None)


def revolve(obj):
    mod=screw(obj)
    if not mod:
        mod=obj.modifiers.new('ROOK • 360°','SCREW')
        mod.axis='Z'
        mod.steps=96
        mod.render_steps=128
        mod.screw_offset=0
        mod.iterations=1
        mod.use_merge_vertices=True
        mod.merge_threshold=.0001
        mod.use_smooth_shade=True
        mod.use_normal_calculate=True
        mod.show_in_editmode=False
        if obj.get('rook_spin_open'):
            wall=obj.modifiers.new('ROOK • Thin wall','SOLIDIFY')
            wall.thickness=.012
            wall.offset=-1
            wall.show_in_editmode=False
    mod.angle=math.tau
    for m in obj.modifiers:
        if m==mod or m.name.startswith('ROOK • Thin wall'):
            m.show_viewport=m.show_render=True
    if not obj.data.materials:
        mat=bpy.data.materials.new('ROOK • Clear glass')
        mat.diffuse_color=(.48,.82,.91,1)
        mat.use_nodes=True
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            for key,value in [('Roughness',.075),('Transmission Weight',1.),('IOR',1.45),
                              ('Base Color',(.88,.965,1,1))]:
                if bsdf.inputs.get(key):bsdf.inputs[key].default_value=value
        obj.data.materials.append(mat)
    obj.show_in_front=False
    ref=reference(obj)
    if ref:ref.hide_set(True)


class ROOK_OT_wine(bpy.types.Operator):
    bl_idname='rookvision.wine_glass'
    bl_label='Wine glass • Ready outline'
    bl_description='Load the matching front reference and editable right half. Then click Spin 360°'
    bl_options={'REGISTER','UNDO'}

    @classmethod
    def poll(cls,c):return c.mode=='OBJECT'

    def execute(self,c):
        try:
            image=bpy.data.images.load(str(IMAGE),check_existing=True)
            if not image.packed_file:image.pack()
        except (OSError,RuntimeError) as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        ref=add_reference(c,image)
        profile(c,ref,PATH,ref.location-Vector((0,0,CENTER)),'ROOK • Wine glass')
        self.report({'INFO'},'Ready • Click Spin 360° in the viewport header')
        return {'FINISHED'}


class ROOK_OT_photo(bpy.types.Operator,ImportHelper):
    bl_idname='rookvision.spin_photo'
    bl_label='Use my image'
    bl_description='Choose a straight front photograph. Click Trace after it opens'
    bl_options={'UNDO'}
    filter_glob:bpy.props.StringProperty(default='*.jpg;*.jpeg;*.png;*.webp;*.bmp',options={'HIDDEN'})

    @classmethod
    def poll(cls,c):return c.mode=='OBJECT'

    def execute(self,c):
        try:
            path=Path(bpy.path.abspath(self.filepath))
            if path.suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.bmp'} or not path.is_file():
                raise ValueError('Choose a PNG, JPEG, WebP or BMP file')
            image=bpy.data.images.load(str(path),check_existing=True)
            if min(image.size)<1:raise ValueError('Cannot read this image')
        except (OSError,ValueError,RuntimeError) as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        add_reference(c,image)
        self.report({'INFO'},'Click Trace in the viewport header')
        return {'FINISHED'}


class ROOK_OT_spin(bpy.types.Operator):
    bl_idname='rookvision.spin360'
    bl_label='Spin 360°'
    bl_description='Revolve around the vertical axis and hide the reference. Orbit with the middle mouse button'
    bl_options={'REGISTER','UNDO'}

    @classmethod
    def poll(cls,c):
        obj=active(c)
        return c.mode=='OBJECT' and obj is not None and obj.type=='MESH'

    def execute(self,c):
        obj=active(c)
        if not obj.data.edges or obj.data.polygons or min(v.co.x for v in obj.data.vertices)<-.0001:
            self.report({'WARNING'},'Use one open half outline to the right of the axis')
            return {'CANCELLED'}
        revolve(obj)
        if window(c):
            v=c.space_data.region_3d
            v.view_rotation=Quaternion((1,0,0),math.radians(72))
            v.view_perspective='ORTHO'
            v.update()
        self.report({'INFO'},'360° ready • Orbit with middle mouse • 360° menu to adjust the outline')
        return {'FINISHED'}


class ROOK_OT_show_outline(bpy.types.Operator):
    bl_idname='rookvision.show_outline'
    bl_label='Back to outline'
    bl_options={'UNDO'}

    @classmethod
    def poll(cls,c):
        obj=active(c)
        return c.mode=='OBJECT' and obj is not None and obj.type=='MESH' and reference(obj) is not None

    def execute(self,c):
        obj=active(c)
        ref=reference(obj)
        ref.hide_set(False)
        for m in obj.modifiers:
            if m==screw(obj) or m.name.startswith('ROOK • Thin wall'):
                m.show_viewport=m.show_render=False
        obj.show_in_front=True
        front(c,ref)
        self.report({'INFO'},'Tab → select a point → G to move → Tab → Spin 360°')
        return {'FINISHED'}

def section(points):
    """The first click is the center of the foot. Snap a return to the axis."""
    if len(points)<3:raise ValueError('Click the bottom center, foot edge and right outline first')
    x0,z0=points[0]
    result=[(x-x0,z-z0) for x,z in points]
    if any(r<.0002 for r,z in result[1:-1]) or result[-1][0]<-.006:
        raise ValueError('Keep the outline right of the gold axis • Backspace removes a point')
    if result[-1][0]<.006:result[-1]=(0,result[-1][1])
    if max(z for r,z in result)<.01 or any(math.dist(a,b)<.0005 for a,b in zip(result,result[1:])):
        raise ValueError('Trace upward and avoid overlapping points')
    return result


class ROOK_OT_trace(bpy.types.Operator):
    bl_idname='rookvision.trace_half'
    bl_label='Trace right half'
    bl_description='Click bottom center, then right edge up to the rim. Backspace fixes a point. Enter finishes'
    bl_options={'UNDO','BLOCKING'}
    handler=None

    @classmethod
    def poll(cls,c):
        obj=active(c)
        return c.mode=='OBJECT' and obj is not None and obj.get(MARK)=='reference' and bool(window(c))

    def invoke(self,c,event):
        self.ref=active(c)
        front(c,self.ref)
        self.area=c.area
        self.region=window(c)
        self.view=c.space_data.region_3d
        self.points=[]
        self.last=time.monotonic()
        self.timer=c.window_manager.event_timer_add(.1,window=c.window)
        TRACING.add(self.region.as_pointer())
        self.hover=None
        self.ta=c.window_manager.rookvision_settings.tamil
        self.handler=bpy.types.SpaceView3D.draw_handler_add(self.overlay,(),'WINDOW','POST_PIXEL')
        c.window_manager.modal_handler_add(self)
        self.area.tag_redraw()
        return {'RUNNING_MODAL'}

    def controls(self):
        w,h=self.region.width,self.region.height
        if w<300 or h<235:return {}
        return {'demo':(min(585,w-8)-98,h-133,98,30),
                'finish':(min(585,w-8)-205,h-133,102,30)}

    def overlay(self):
        import gpu,blf
        from gpu_extras.batch import batch_for_shader
        if bpy.context.region!=self.region:return
        w,h=self.region.width,self.region.height
        shader=gpu.shader.from_builtin('UNIFORM_COLOR')
        def line(coords,col,kind='LINE_STRIP'):
            shader.bind()
            shader.uniform_float('color',col)
            batch_for_shader(shader,kind,{'pos':coords}).draw(shader)
        prev=gpu.state.line_width_get()
        try:
            gpu.state.line_width_set(2)
            if self.points:
                x=self.points[0][0]
                line([(x,0),(x,h)],(1,.7,.23,1))
                coords=self.points+([self.hover] if self.hover else [])
                if len(coords)>1:
                    line([(2*x-a,b) for a,b in coords],(.43,.69,.89,1))
                    line(coords,(.15,1,.66,1))
                for a,b in self.points:
                    line([(a-3,b-3),(a+3,b-3),(a+3,b+3),(a-3,b+3)],(.92,1,1,1),'TRI_FAN')
            line([(62,h-40),(min(585,w-8),h-40),(min(585,w-8),h-101),(62,h-101)],(.016,.046,.065,1),'TRI_FAN')
            first=('அடிப்பகுதியின் நடுவில் கிளிக் செய்யவும்' if self.ta else 'Click the bottom center of the foot to set the axis')
            following=('வலது ஓரத்தில் கீழிருந்து மேல் வரை புள்ளிகள் வைக்கவும்' if self.ta else 'Click along the right edge from the base up to the lip')
            for i,txt in enumerate([following if self.points else first,
                                  f'{len(self.points)}   •   Backspace  undo     Enter  finish     Esc  cancel']):
                blf.size(0,14)
                blf.position(0,74,h-64-i*23,0)
                blf.color(0,.65,1,.84,1)
                blf.draw(0,txt)
            controls=self.controls()
            if not controls:return
            for key,(x,y,b,d) in controls.items():
                if key=='finish' and len(self.points)<3:continue
                line([(x,y),(x+b,y),(x+b,y+d),(x,y+d)],(.05,.19,.23,1),'TRI_FAN')
                blf.position(0,x+14,y+10,0)
                blf.draw(0,'Show me' if key=='demo' else 'Finish  ↵')
            t=guide_pointer.phase(time.monotonic()-self.last)
            if t is not None:
                if len(self.points)>=3:
                    guide_pointer.hand(line,controls['finish'],t,1)
                else:
                    # Demonstrate in a labelled inset. The user's image can be any shape.
                    x,y=66,h-227
                    line([(x,y),(x+119,y),(x+119,y+122),(x,y+122)],(.02,.06,.08,1),'TRI_FAN')
                    blf.position(0,x+17,y+101,0)
                    blf.draw(0,'மாதிரி' if self.ta else 'Example')
                    line([(x+40,y+18),(x+40,y+93)],(1,.73,.18,1))
                    line([(x+40,y+18),(x+78,y+18),(x+45,y+30),(x+45,y+52),
                          (x+70,y+66),(x+76,y+90)],(.2,1,.72,1))
                    pt=(x+40,y+18) if not self.points else (x+78,y+18) if len(self.points)==1 else (x+45,y+30)
                    guide_pointer.hand(line,(*pt,0,0),t,1)
        finally:gpu.state.line_width_set(prev)

    def cancel(self,c):
        if getattr(self,'timer',None):
            c.window_manager.event_timer_remove(self.timer)
            self.timer=None
            TRACING.discard(self.region.as_pointer())
        if self.handler is not None:
            bpy.types.SpaceView3D.draw_handler_remove(self.handler,'WINDOW')
            self.handler=None
        if c.area:c.area.tag_redraw()

    def modal(self,c,e):
        if c.area!=self.area or e.type in {'ESC','RIGHTMOUSE','WINDOW_DEACTIVATE'}:
            self.cancel(c)
            return {'CANCELLED'}
        x,y=e.mouse_x-self.region.x,e.mouse_y-self.region.y
        self.area.tag_redraw()
        finish=False
        if hasattr(self,'last'):
            if e.type.startswith('TIMER'):return {'RUNNING_MODAL'}
            now=time.monotonic()
            if e.type=='LEFTMOUSE' and e.value=='PRESS' and self.controls():
                if 62<=x<=min(585,self.region.width-8) and self.region.height-101<=y<=self.region.height-40:
                    return {'RUNNING_MODAL'}
                if now-self.last>=guide_pointer.IDLE and len(self.points)<3 and 66<=x<=185 and self.region.height-227<=y<=self.region.height-105:
                    return {'RUNNING_MODAL'}
                for k,(a,b,w,h) in self.controls().items():
                    if not (a<=x<a+w and b<=y<b+h):continue
                    if k=='demo':
                        self.last=now-guide_pointer.IDLE
                        return {'RUNNING_MODAL'}
                    finish=len(self.points)>=3
                    if not finish:break
            if guide_pointer.activity(e):self.last=now
        if not finish and e.type in {'MOUSEMOVE','LEFTMOUSE'}:
            if not (0<=x<self.region.width and 0<=y<self.region.height):return {'RUNNING_MODAL'}
            if self.points:
                axis=self.points[0][0]
                if abs(x-axis)<=3 and len(self.points)>2:x=axis
                if x<axis:return {'RUNNING_MODAL'}
            self.hover=(x,y)
        if e.value!='PRESS':return {'RUNNING_MODAL'}
        if e.type=='BACK_SPACE' and self.points:self.points.pop()
        if not finish and e.type=='LEFTMOUSE' and len(self.points)<300:
            if not self.points or math.dist(self.hover,self.points[-1])>2:
                self.points.append(self.hover)
        if finish or e.type in {'RET','NUMPAD_ENTER'}:
            pts=[view3d_utils.region_2d_to_location_3d(self.region,self.view,p,self.ref.location) for p in self.points]
            try:
                path=section([(p.x,p.z) for p in pts])
            except ValueError as exc:
                self.report({'WARNING'},str(exc))
                return {'RUNNING_MODAL'}
            self.cancel(c)
            profile(c,self.ref,path,pts[0],'ROOK • Traced glass')
            self.report({'INFO'},'Outline ready • Click Spin 360°')
            return {'FINISHED'}
        return {'RUNNING_MODAL'}


def options(layout,c):
    ta=c.window_manager.rookvision_settings.tamil
    obj=active(c)
    if obj and obj.type=='MESH':
        if c.mode!='OBJECT':
            layout.label(text='Tab → Object Mode',icon='INFO')
        else:
            layout.operator('rookvision.spin360',icon='MOD_SCREW')
            layout.operator('rookvision.show_outline',icon='EDITMODE_HLT')
            layout.label(text='Tab → G → Tab → Spin 360°')
        layout.separator()
    elif obj:
        layout.operator('rookvision.trace_half',icon='GREASEPENCIL')
        layout.label(text='Bottom center → right edge → Enter')
        layout.separator()
    layout.operator('rookvision.wine_glass',text='Wine Glass • தயார் வடிவம்' if ta else 'Wine Glass • Ready outline',icon='MESH_CIRCLE')
    layout.operator('rookvision.spin_photo',text='என் படத்தைத் தேர்வு செய்' if ta else 'Use my image',icon='FILE_IMAGE')


class ROOK_MT_spin(bpy.types.Menu):
    bl_idname='ROOK_MT_spin'
    bl_label='360° • Image to model'
    def draw(self,c):options(self.layout,c)


def header(row,c):
    row.menu('ROOK_MT_spin',text='360°')
    obj=active(c)
    if not obj or c.mode!='OBJECT':return
    if obj.type=='EMPTY':
        row.operator('rookvision.trace_half',text='Trace')
    elif screw(obj) and screw(obj).show_viewport:
        row.operator('rookvision.show_outline',text='Outline')
    else:row.operator('rookvision.spin360',text='Spin 360°',icon='MOD_SCREW')


CLASSES=(ROOK_OT_wine,ROOK_OT_photo,ROOK_OT_spin,ROOK_OT_show_outline,ROOK_OT_trace,ROOK_MT_spin)

