"""User-invoked Blender operations. No raw mouse events or generated code."""
import bpy
from .workflow import steps_for

# Explicit actions for specific lesson steps. Other steps stay manual.
TASKS = {
    'Navigation': ['Orbit right', 'Front view'],
    'Add and transform mesh': ['Add cube', 'Start X move', 'Start Z rotation'],
    'Edit mesh / extrusion': ['Select mesh', 'Edit Mode', 'Face Select', 'Start extrusion'],
    'Loop cuts': ['Edit Mode', 'Start loop cut'],
    'Bevel edges': ['Edge Select', 'Start bevel'],
    'Modifiers / subdivision': ['Select mesh', 'Modifiers tab', 'Add subdivision', 'Modifiers tab'],
    'Mirror modeling': ['Modifiers tab', 'Add mirror'],
    'Materials and color': ['Select mesh', 'Material tab', 'New material', 'Base Color', 'Material preview'],
    'UV unwrapping': ['Select all faces','Unwrap menu','UV Editing workspace'],
    'Texture painting': ['Shading workspace','Texture Paint workspace'],
    'Sculpting': ['Select mesh','Sculpting workspace'],
    'Geometry nodes': ['Geometry Nodes workspace','New geometry nodes',None],
    'Camera setup': ['Object Mode','Add camera','Camera view'],
    'Lighting': ['Add area light','Light properties'],
    'Rendering': ['Add camera','Camera view','Render tab',None,None],
    'Keyframe animation': ['Frame 1','Insert location key','Frame 60'],
    'Armature / rigging': ['Add armature',None,'Pose Mode'],
    'Physics / rigid body': ['Physics tab',None],
    'Compositing': ['Compositing workspace',None],
    'Video editing': ['Video Editing workspace',None],
    'Troubleshoot missing object': [None,'Frame selected','Show overlays'],
    'Cloth simulation': ['Add sphere','Add plane','Physics tab',None],
    'Boolean modifier': ['Add cylinder','Modifiers tab',None,None],
    'Inverse kinematics': ['Add armature','Add empty','Bone constraints',None],
    'Weight paint': ['Mesh data', 'Weight Paint Mode',None],
    'Instance on Points': ['Geometry Nodes workspace',None,None,None],
    'Drivers': ['Add sphere',None,None,None],
}
TABS={'Modifiers tab':'MODIFIER','Material tab':'MATERIAL','Render tab':'RENDER','Physics tab':'PHYSICS',
      'Light properties':'DATA','Bone constraints':'BONE_CONSTRAINT','Mesh data':'DATA'}
ADD={'Add cube': 'primitive_cube_add','Add sphere':'primitive_uv_sphere_add',
     'Add cylinder':'primitive_cylinder_add','Add plane':'primitive_plane_add'}

def action(flow):
    from . import project_steps
    if flow.topic==project_steps.TOPIC:return project_steps.task(flow)
    items=TASKS.get(flow.topic,[])
    return items[flow.index] if 0<=flow.index<len(items) else None

def require(test,message):
    if not test:raise ValueError(message)

def run(c,name):
    obj=c.view_layer.objects.active
    view=next((a for a in c.screen.areas if a.type=='VIEW_3D'),None)
    require(view,'Open a 3D Viewport first.')
    def mesh():
        require(obj and obj.type=='MESH' and obj.select_get(),'Select the intended mesh first.')
    def tab(key):
        area=next((a for a in c.screen.areas if a.type=='PROPERTIES' and not a.spaces.active.use_pin_id),None)
        require(area,'Open or unpin the Properties editor.')
        area.spaces.active.context=key
        area.tag_redraw()
    def edit():
        mesh()
        require(c.mode in ('OBJECT','EDIT_MESH'),'Return to Object Mode.')
        if c.mode=='OBJECT':bpy.ops.object.mode_set(mode='EDIT')
    def result(status):
        require('FINISHED' in status or 'RUNNING_MODAL' in status or 'INTERFACE' in status,'Operation unavailable in this context.')
    if name=='Select mesh':
        require(c.mode=='OBJECT','Switch to Object Mode first.')
        choices=[o for o in c.selectable_objects if o.type=='MESH']
        if obj not in choices:
            require(len(choices)==1,'Click the desired mesh in the Outliner.')
            obj=choices[0]
        obj.select_set(True)
        c.view_layer.objects.active=obj
    elif name in TABS:
        if name in ('Modifiers tab','Material tab','Mesh data'):mesh()
        if name=='Light properties':require(obj and obj.type=='LIGHT','Select a light first.')
        tab(TABS[name])
    elif name=='Base Color':
        mesh()
        tab('MATERIAL')
        mat=obj.active_material
        require(mat,'Choose a material first.')
        node=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if mat.use_nodes and mat.node_tree else None
        require(node and not node.inputs['Base Color'].is_linked,'Adjust the shader in the Shading workspace.')
        def color_popup(self,ctx):
            self.layout.label(text='Pick a color, then click outside')
            self.layout.template_color_picker(node.inputs['Base Color'],'default_value',value_slider=True)
            self.layout.prop(node.inputs['Base Color'],'default_value',text='Base Color')
        c.window_manager.popup_menu(color_popup,title='ROOK · '+mat.name,icon='MATERIAL')
    elif name=='Material preview':view.spaces.active.shading.type='MATERIAL'
    elif name=='New material':
        mesh()
        require(not obj.active_material and obj.data.users==1,'Select a single-user mesh with an empty material slot.')
        mat=bpy.data.materials.new('ROOK Material')
        mat.use_nodes=True
        if obj.material_slots:obj.active_material=mat
        else:obj.data.materials.append(mat)
    elif name in ('Add subdivision','Add mirror','New geometry nodes'):
        mesh()
        require(c.mode=='OBJECT' and len(c.selected_objects)==1,'Select just one mesh in Object Mode.')
        kind={'Add subdivision':'SUBSURF','Add mirror':'MIRROR','New geometry nodes':'NODES'}[name]
        require(not any(m.type==kind for m in obj.modifiers),'This modifier already exists.')
        if kind=='NODES':result(bpy.ops.node.new_geometry_nodes_modifier())
        else:obj.modifiers.new(name,kind)
    elif name in ADD or name in ('Add camera','Add area light','Add armature','Add empty'):
        require(c.mode=='OBJECT','Return to Object Mode before adding an object.')
        if name in ADD:result(getattr(bpy.ops.mesh,ADD[name])())
        elif name=='Add area light':result(bpy.ops.object.light_add(type='AREA',location=(2,-2,4)))
        elif name=='Add armature':result(bpy.ops.object.armature_add())
        elif name=='Add empty':result(bpy.ops.object.empty_add())
        else:
            require(not c.scene.camera,'A camera is already active.')
            result(bpy.ops.object.camera_add(location=(6,-6,5)))
            cam=c.view_layer.objects.active
            cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
            c.scene.camera=cam
    elif name.endswith(' workspace'):
        ws=bpy.data.workspaces.get(name[:-10])
        require(ws,'Add this workspace using + in the top bar.')
        c.window.workspace=ws
    elif name in ('Edit Mode','Face Select','Edge Select','Select all faces'):
        edit()
        if name!='Edit Mode':
            result(bpy.ops.mesh.select_mode(type='EDGE' if name=='Edge Select' else 'FACE'))
            if name=='Select all faces':result(bpy.ops.mesh.select_all(action='SELECT'))
    elif name in ('Pose Mode','Object Mode','Weight Paint Mode'):
        require(obj,'Select the intended object.')
        result(bpy.ops.object.mode_set(mode={'Pose Mode':'POSE','Object Mode':'OBJECT','Weight Paint Mode':'WEIGHT_PAINT'}[name]))
    elif name in ('Frame 1','Frame 60'):c.scene.frame_set(1 if name=='Frame 1' else 60)
    elif name=='Insert location key':
        require(obj and obj.select_get() and c.mode=='OBJECT','Select the object in Object Mode.')
        require(obj.keyframe_insert(data_path='location'),'Could not insert keyframe.')
    elif name=='Show overlays':view.spaces.active.overlay.show_overlays=True
    elif name=='Camera view':
        require(c.scene.camera,'Add an active camera first.')
        view.spaces.active.region_3d.view_perspective='CAMERA'
    elif name=='Front view':result(bpy.ops.view3d.view_axis(type='FRONT'))
    elif name=='Orbit right':result(bpy.ops.view3d.view_orbit(type='ORBITRIGHT'))
    elif name=='Frame selected':result(bpy.ops.view3d.view_selected())
    elif name in ('Start X move','Start Z rotation'):
        require(c.mode=='OBJECT' and len(c.selected_objects)==1,'Select only one object in Object Mode.')
        if name=='Start X move':result(bpy.ops.transform.translate('INVOKE_DEFAULT',constraint_axis=(True,False,False)))
        else:result(bpy.ops.transform.rotate('INVOKE_DEFAULT',orient_axis='Z'))
    elif name in ('Start bevel','Start loop cut','Start extrusion','Unwrap menu'):
        mesh()
        require(c.mode=='EDIT_MESH','Enter Edit Mode first.')
        if name=='Start bevel':
            require(obj.data.total_edge_sel,'Press 2 and select an edge before beveling.')
            result(bpy.ops.mesh.bevel('INVOKE_DEFAULT'))
        elif name=='Start loop cut':result(bpy.ops.mesh.loopcut_slide('INVOKE_DEFAULT'))
        elif name=='Start extrusion':
            require(obj.data.total_face_sel,'Select a face first.')
            result(bpy.ops.view3d.edit_mesh_extrude_move_normal('INVOKE_DEFAULT'))
        else:
            require(obj.data.total_face_sel,'Press 3 and select faces before unwrapping.')
            result(bpy.ops.wm.call_menu(name='VIEW3D_MT_uv_map'))
    else:raise ValueError('Complete this choice manually.')

class ROOK_OT_assist(bpy.types.Operator):
    bl_idname='rookvision.assist'
    bl_label='ROOK • Do this step'
    bl_description='Run the named Blender tool for the current step. Inspect the result before continuing'
    bl_options={'UNDO'}
    expected:bpy.props.StringProperty(options={'SKIP_SAVE'})
    def execute(self,c):
        from . import studio_native as studio
        name=action(studio.FLOW)
        if not name or not studio.SESSION or (self.expected and name!=self.expected):
            self.report({'WARNING'},'Step changed. Move off the button and click again.' if name else 'Complete this step manually.')
            return {'CANCELLED'}
        try:
            area=c.area if c.area and c.area.type=='VIEW_3D' else next(a for a in c.screen.areas if a.type=='VIEW_3D')
            region=next(r for r in area.regions if r.type=='WINDOW')
            with c.temp_override(area=area,region=region):
                from . import project_steps
                if studio.FLOW.topic==project_steps.TOPIC:project_steps.add(c,studio.FLOW)
                else:run(c,name)
            studio.NOTICE=name+' • Check the result'
            return {'FINISHED'}
        except Exception as exc:
            studio.NOTICE=str(exc)[:125] or 'Open the 3D Viewport.'
            self.report({'WARNING'},studio.NOTICE)
            return {'CANCELLED'}

