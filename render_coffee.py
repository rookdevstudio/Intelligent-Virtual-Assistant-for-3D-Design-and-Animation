"""Render the offline preview without changing the saved full-resolution project."""
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
scene=bpy.context.scene
assert bpy.app.background and scene.name=='ROOK • Coffee pour'
scene.render.resolution_percentage=50
scene.cycles.samples=4
scene.cycles.max_bounces=4
scene.render.use_persistent_data=True
scene.cycles.use_denoising=True
scene.render.filepath=str(base/'runtime/coffee_frames/pour_')
bpy.ops.render.render(animation=True)
