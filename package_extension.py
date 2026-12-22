from pathlib import Path
import shutil,zipfile
root=Path(__file__).resolve().parent; ext=root/'blender/rook_vision_tutor'
for filename in ('simple_studies.py','beginner.py','studies.py','mind.py','mind_weights.json','context_link.py','studio_link.py','labs.py','tutor.py','knowledge.sqlite'):shutil.copyfile(root/'rookvision'/filename,ext/filename)
shutil.copyfile(root/'rookvision/blender_lessons.py',ext/'lessons.py')
(ext/'workflow.py').write_text((root/'rookvision/workflow.py').read_text(encoding='utf-8').replace('from .blender_lessons import','from .lessons import'),encoding='utf-8')
with zipfile.ZipFile(root/'blender/ROOK_Vision_Blender_Extension.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(ext.glob('*')):
        if f.is_file():z.write(f,f.name)
