import bpy, gpu, math
from pathlib import Path
assert bpy.app.background
from rook_vision_tutor import spin
c=bpy.context
assert c.active_object.name.startswith('02')
obj=c.active_object
ref=spin.reference(obj)
assert ref and ref.data.packed_file and not ref.hide_get()
assert spin.screw(obj) and not spin.screw(obj).show_viewport
assert c.scene.camera and c.scene.render.engine=='CYCLES'
assert any(o.name.startswith('03') and spin.screw(o).show_viewport for o in c.scene.objects)
icons=bpy.types.UILayout.bl_rna.functions['operator'].parameters['icon'].enum_items.keys()
for icon in ['MOD_SCREW','GREASEPENCIL','EDITMODE_HLT','FILE_IMAGE','MESH_CIRCLE']:
    assert icon in icons,icon
assert hasattr(gpu.state,'line_width_get')
assert bpy.ops.rookvision.spin360()=={'FINISHED'}
c.view_layer.update()
assert abs(obj.dimensions.z-4.19)<.02
assert spin.screw(obj).show_render
print('PASS reopened file, packed reference, icon IDs, profile, screw and camera')
print('View:',[(a.spaces.active.region_3d.view_distance,a.spaces.active.region_3d.view_location) for a in c.screen.areas if a.type=='VIEW_3D'])
