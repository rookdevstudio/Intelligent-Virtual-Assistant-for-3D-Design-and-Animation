"""Native model library. Starting a guide never edits the scene."""
import bpy
from pathlib import Path
from . import project_steps, studio_native as studio, studies

items=[(key,model['name'],model['size']) for key,model in studies.STUDIES.items()]

class ROOK_OT_study_steps(bpy.types.Operator):
    bl_idname='rookvision.study_steps'
    bl_label='Start step-by-step guide'
    bl_description='Follow this exercise in the viewport without adding geometry'
    key:bpy.props.EnumProperty(items=items)
    def execute(self,c):
        settings=c.window_manager.rookvision_settings
        ta=settings.tamil
        model=studies.STUDIES[self.key]
        if not project_steps.start(c,studio.FLOW,studies.plan(self.key,ta),model['name'],ta):
            return {'CANCELLED'}
        settings.live_studio=True
        studio.NOTICE=model['name']
        return {'FINISHED'}

class ROOK_OT_reference(bpy.types.Operator):
    bl_idname='rookvision.reference'
    bl_label='Add editable reference at cursor'
    bl_description='Append only the model, grouped under a movable empty at the 3D cursor'
    bl_options={'UNDO'}
    key:bpy.props.EnumProperty(items=items)
    animated:bpy.props.BoolProperty(name='Keep animation',default=False,options={'SKIP_SAVE'})
    @classmethod
    def poll(cls,c):
        return c.mode=='OBJECT'
    def execute(self,c):
        path=Path(__file__).with_name(self.key+'.blend')
        name='ROOK '+self.key
        if not path.is_file():
            self.report({'ERROR'},'Missing library model')
            return {'CANCELLED'}
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            if name not in src.collections:
                self.report({'ERROR'},'Missing reference collection')
                return {'CANCELLED'}
            dst.collections=[name]
        collection=dst.collections[0]
        c.scene.collection.children.link(collection)
        root=bpy.data.objects.new(studies.STUDIES[self.key]['name']+' • reference',None)
        root.empty_display_size=.025
        for obj in collection.objects:
            if 'rest_pose' in obj and not self.animated:
                pose=list(obj['rest_pose'])
                obj.animation_data_clear()
                obj.location=pose[:3]
                obj.rotation_euler=pose[3:6]
                obj.scale=pose[6:9]
            obj.parent=root
        collection.objects.link(root)
        root.location=c.scene.cursor.location
        for obj in c.selected_objects:obj.select_set(False)
        for obj in collection.objects:obj.select_set(True)
        c.view_layer.objects.active=root
        if self.key in studies.SIMPLE:
            self.report({'INFO'},'Numpad . to frame.'+(' Space to play the loop.' if self.animated else ' Static model added.'))
        else:
            self.report({'INFO'},'Reference added. Numpad . to frame, Z → Material Preview for color.')
        return {'FINISHED'}

from . import coffee_guide

def append_coffee(c):
    path=Path(__file__).with_name('coffee.blend')
    if not path.is_file():raise FileNotFoundError('Missing coffee.blend')
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        if 'ROOK • Coffee pour' not in src.scenes:raise ValueError('Missing coffee scene')
        dst.scenes=['ROOK • Coffee pour']
    scene=dst.scenes[0]
    c.window.scene=scene
    scene.frame_set(1)
    if c.area and c.area.type=='VIEW_3D':
        c.space_data.region_3d.view_perspective='CAMERA'
        c.space_data.shading.color_type='MATERIAL'
    return scene

class ROOK_OT_coffee(bpy.types.Operator):
    bl_idname='rookvision.coffee_pour'
    bl_label='Coffee Pour • full scene'
    bl_description='Switch to a separate 96-frame coffee scene. The original scene remains in the scene selector'
    bl_options={'UNDO'}
    @classmethod
    def poll(cls,c):
        return c.mode=='OBJECT' and c.window is not None
    def execute(self,c):
        try:append_coffee(c)
        except (OSError,ValueError,RuntimeError) as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        self.report({'INFO'},'Space to play. F12 renders the current frame. Return via the scene selector.')
        return {'FINISHED'}

class ROOK_MT_simple(bpy.types.Menu):
    bl_idname='ROOK_MT_simple'
    bl_label='Simple Mode'
    def draw(self,c):
        ta=c.window_manager.rookvision_settings.tamil
        row=self.layout.row()
        for op,title,icon in [('study_steps','பயிற்சி' if ta else 'Guide','BOOKMARKS'),
                              ('reference','மாடல் மட்டும்' if ta else 'Add model','ADD'),
                              ('animated','அசைவுடன் சேர்க்க' if ta else 'Add animated','PLAY')]:
            col=row.column()
            col.label(text=title)
            for key,m in studies.SIMPLE.items():
                target='study_steps' if op=='study_steps' else 'reference'
                prop=col.operator('rookvision.'+target,text=m['ta' if ta else 'name'],icon=icon)
                prop.key=key
                if target=='reference':prop.animated=op=='animated'

class ROOK_MT_library(bpy.types.Menu):
    bl_idname='ROOK_MT_library'
    bl_label='3D Model Library'
    def draw(self,c):
        self.layout.menu('ROOK_MT_simple',text='Simple Mode  •  5',icon='MESH_CUBE')
        self.layout.operator('rookvision.coffee_pour',text='Coffee Pour  •  96 frames',icon='PLAY')
        self.layout.operator('rookvision.coffee_lesson',text='Coffee Pour  •  Guided practice',icon='BOOKMARKS')
        self.layout.separator()
        row=self.layout.row()
        ta=c.window_manager.rookvision_settings.tamil
        for op,title,icon in [('study_steps','படிப்படியாகக் கற்க' if ta else 'Start a guide','BOOKMARKS'),
                              ('reference','3D Cursor-ல் சேர்க்க' if ta else 'Add reference at cursor','ADD')]:
            col=row.column()
            col.label(text=title)
            for key,model in studies.STUDIES.items():
                if model.get('simple'):continue
                col.operator('rookvision.'+op,text=model['ta' if ta else 'name'],icon=icon).key=key

CLASSES=(coffee_guide.ROOK_OT_coffee_lesson,ROOK_OT_study_steps,ROOK_OT_reference,ROOK_OT_coffee,ROOK_MT_simple,ROOK_MT_library)
