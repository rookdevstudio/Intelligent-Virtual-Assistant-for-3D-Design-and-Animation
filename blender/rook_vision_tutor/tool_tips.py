"""Bilingual, explicitly scoped tips; no bpy dependency for unit tests."""
TIPS={
'move':('Move: drag an axis handle, or press G then X/Y/Z. Enter confirms; Esc cancels.','Move: axis handle இழுக்கவும் அல்லது G, X/Y/Z. Enter உறுதி; Esc cancel.'),
'rotate':('Rotate: drag an axis ring, or press R then X/Y/Z. Enter confirms.','Rotate: axis ring இழுக்கவும் அல்லது R, X/Y/Z. Enter உறுதி.'),
'scale':('Scale: drag a handle or press S. X/Y/Z limits the axis.','Scale: handle இழுக்கவும் அல்லது S. X/Y/Z axis தேர்வு.'),
 'transform':('Transform: use the move, rotate or scale gizmo handles.','Transform: move, rotate, scale gizmo பயன்படுத்தவும்.'),
 'select_box':('Box Select: drag a box around items. Shift adds to selection.','Box Select: box இழுக்கவும். Shift மூலம் selection சேர்க்கவும்.'),
 'select_circle':('Circle Select: paint a selection with the circle. Adjust radius as needed.','Circle Select: circle மூலம் தேர்வு செய்யவும்.'),
 'select_lasso':('Lasso Select: draw a freehand outline around items.','Lasso Select: பொருட்களைச் சுற்றி வரையவும்.'),
 'cursor':('3D Cursor: place the cursor to set an insertion or pivot reference.','3D Cursor: insertion அல்லது pivot reference அமைக்கவும்.'),
 'extrude_region':('Extrude: in Edit Mode select faces, then drag or press E. Confirm the result.','Extrude: Edit Mode-ல் faces தேர்வு செய்து E. Result சரிபார்க்கவும்.'),
 'extrude_manifold':('Extrude Manifold: extrude selected faces and inspect the joined geometry.','Extrude Manifold: faces extrude செய்து geometry சரிபார்க்கவும்.'),
 'inset_faces':('Inset: select a face and drag or press I to create an inner face.','Inset: face தேர்வு செய்து I மூலம் inner face உருவாக்கவும்.'),
 'bevel':('Bevel: select edges; Ctrl+B adjusts width, wheel changes segments.','Bevel: edges தேர்வு; Ctrl+B width, wheel segments.'),
 'loop_cut':('Loop Cut: hover a quad edge, Ctrl+R; confirm cut, slide and confirm.','Loop Cut: quad edge மேல் Ctrl+R; cut, slide உறுதி.'),
 'knife':('Knife: click cut points on a mesh. Enter confirms; Esc cancels.','Knife: cut points click செய்யவும். Enter உறுதி; Esc cancel.'),
 'bisect':('Bisect: draw a cut line through the mesh; inspect the operator options.','Bisect: mesh மீது cut line வரையவும்; options பார்க்கவும்.'),
 'measure':('Measure: drag between points to inspect distance.','Measure: points இடையே இழுத்து distance பார்க்கவும்.'),
 'annotate':('Annotate: draw notes in the viewport without changing mesh geometry.','Annotate: mesh மாற்றாமல் viewport-ல் notes வரையவும்.'),
 'add_cube':('Add Cube: drag to place a cube; inspect scale and position.','Add Cube: cube place செய்து scale, position பார்க்கவும்.'),
 'rip_region':('Rip: separate selected mesh vertices in Edit Mode; inspect topology.','Rip: Edit Mode-ல் vertices பிரித்து topology பார்க்கவும்.'),
 'smooth':('Smooth: apply gently and check the mesh shape.','Smooth: மெதுவாக பயன்படுத்தி mesh shape பார்க்கவும்.'),
 'shrink_fatten':('Shrink/Fatten: move selected vertices along their normals.','Shrink/Fatten: vertices normals வழியாக நகர்த்தவும்.'),
 'shear':('Shear: skew selected geometry; inspect before confirming.','Shear: geometry skew செய்து confirm முன் பார்க்கவும்.'),
}
TIPS.update({
 'duplicate':('Duplicate: Shift+D creates a separate copy; move and confirm.','Duplicate: Shift+D மூலம் copy உருவாக்கி நகர்த்தி உறுதி செய்யவும்.'),
 'merge':('Merge: in Edit Mode select vertices, press M and choose a merge option.','Merge: Edit Mode-ல் vertices தேர்வு செய்து M மூலம் option தேர்வு செய்யவும்.'),
 'delete':('Delete: inspect the selection and choose the correct delete type before confirming.','Delete: selection மற்றும் delete type சரிபார்த்த பின் உறுதி செய்யவும்.'),
 'unwrap':('UV Unwrap: select faces in Edit Mode, press U and choose a method.','UV Unwrap: Edit Mode-ல் faces தேர்வு செய்து U மூலம் method தேர்வு செய்யவும்.'),
 'shade_smooth':('Shade Smooth: changes shading, not the geometry itself. Inspect edges.','Shade Smooth: geometry மாற்றாமல் shading மாற்றும். Edges பார்க்கவும்.'),
 'recalculate_normals':('Recalculate normals: select faces in Edit Mode, Shift+N recalculates outside.','Normals: Edit Mode-ல் faces தேர்வு செய்து Shift+N அழுத்தவும்.'),
 'bridge_edge_loops':('Bridge Edge Loops: select compatible edge loops and inspect the result.','Bridge Edge Loops: பொருத்தமான loops தேர்வு செய்து result பார்க்கவும்.'),
 'separate':('Separate: in Edit Mode select geometry, press P and choose the separation type.','Separate: Edit Mode-ல் geometry தேர்வு செய்து P மூலம் type தேர்வு செய்யவும்.'),
 'join':('Join: in Object Mode select compatible objects, Ctrl+J joins to the active object.','Join: Object Mode-ல் பொருத்தமான objects தேர்வு செய்து Ctrl+J அழுத்தவும்.'),
 'mode_toggle':('Tab toggles Object/Edit Mode for an editable object. Check the mode selector.','Tab மூலம் Object/Edit Mode மாற்றலாம். Mode selector பார்க்கவும்.'),
 'subdivide':('Subdivide: select mesh edges or faces and use the Subdivide command.','Subdivide: mesh edges அல்லது faces தேர்வு செய்து Subdivide பயன்படுத்தவும்.'),
 'search':('F3 opens command search. Type the command name and inspect the results.','F3 மூலம் command search திறந்து பெயரை type செய்யவும்.'),
})
ALIASES={'translate':'move','duplicate_move':'duplicate','duplicate_move_linked':'duplicate','normals_make_consistent':'recalculate_normals','object_mode_toggle':'mode_toggle','editmode_toggle':'mode_toggle','extrude_region_move':'extrude_region','extrude_manifold':'extrude_manifold','loopcut_slide':'loop_cut','bevel':'bevel','inset':'inset_faces','knife_tool':'knife','select':'select_box','select_circle':'select_circle','select_lasso':'select_lasso'}
def tool_tip(identifier,tamil=False):
    key=str(identifier or '').split('.')[-1].lower();key=ALIASES.get(key,key)
    pair=TIPS.get(key)
    if pair:return pair[bool(tamil)]
    return None

def position(x,y,w,h,width,height,gap=20):
    """Viewport coordinates have origin at bottom left."""
    px=x+gap if x+gap+w<=width else x-gap-w
    py=y-h-gap if y-h-gap>=0 else y+gap
    return max(0,min(px,width-w)),max(0,min(py,height-h))


def shortcut_tip(key,mode,tamil=False,ctrl=False,shift=False,alt=False):
    """Recognize a small default-keymap subset; never record typed content."""
    if alt:return None
    if key=='F3' and not (ctrl or shift):return tool_tip('search',tamil)
    if key=='TAB' and not (ctrl or shift):return tool_tip('mode_toggle',tamil) if mode in ('OBJECT','EDIT_MESH') else None
    if mode not in ('OBJECT','EDIT_MESH'):return None
    if not (ctrl or shift) and key in ('G','R','S'):return tool_tip({'G':'move','R':'rotate','S':'scale'}[key],tamil)
    if shift and not ctrl and key=='D':return tool_tip('duplicate',tamil)
    if mode=='OBJECT':return tool_tip('join',tamil) if ctrl and not shift and key=='J' else None
    if ctrl and not shift and key in ('B','R'):return tool_tip({'B':'bevel','R':'loop_cut'}[key],tamil)
    if shift and not ctrl and key=='N':return tool_tip('recalculate_normals',tamil)
    if not (ctrl or shift):return tool_tip({'E':'extrude_region','I':'inset_faces','K':'knife','M':'merge','U':'unwrap','P':'separate'}.get(key),tamil)
    return None
