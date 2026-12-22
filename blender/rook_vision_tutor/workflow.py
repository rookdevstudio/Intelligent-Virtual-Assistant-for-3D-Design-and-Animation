"""Blender-only workflow planner. Verified conditions are state predicates, not guesses."""
from dataclasses import dataclass
from .lessons import LESSONS

@dataclass(frozen=True)
class Step:
    en: str
    ta: str
    where: str
    editor: str = 'VIEW_3D'
    check: str = ''

MATERIAL = [
 Step('Select a mesh object in the viewport or Outliner.','Viewport அல்லது Outliner-ல் mesh object தேர்வு செய்யவும்.','3D Viewport / Outliner',check='mesh_object'),
 Step('Open Material Properties: the red sphere icon in the Properties editor.','Properties editor-ல் சிவப்பு sphere icon (Material Properties) திறக்கவும்.','Properties → Material','PROPERTIES','material_tab'),
 Step('Click New or choose an existing material in Material Properties.','Material Properties-ல் New அல்லது existing material தேர்வு செய்யவும்.','Properties → Material → New','PROPERTIES','material'),
 Step('Under Surface, change Base Color. Adjust Roughness if needed, then confirm this step.','Surface பகுதியில் Base Color மாற்றவும். தேவையெனில் Roughness மாற்றி இந்த step-ஐ உறுதி செய்யவும்.','Properties → Material → Surface','PROPERTIES'),
 Step('Choose Material Preview using the shading icons or Z menu.','Z menu அல்லது shading icons மூலம் Material Preview தேர்வு செய்யவும்.','3D Viewport → Shading',check='preview')]
CAMERA = [Step('Use Object Mode (Tab if editing a mesh).','Object Mode செல்லவும் (mesh edit செய்தால் Tab).','3D Viewport',check='object_mode'),Step('Add a camera with Shift+A → Camera; set it as scene camera if needed.','Shift+A → Camera சேர்த்து scene camera அமைக்கவும்.','3D Viewport → Add',check='camera'),Step('Press Numpad 0 to view through the active camera. Frame the subject and confirm.','Numpad 0 மூலம் camera view பார்த்து subject frame செய்து உறுதி செய்யவும்.','3D Viewport → Camera view')]
EXTRUDE=[Step('Select a mesh in the viewport.','Viewport-ல் mesh தேர்வு செய்யவும்.','3D Viewport',check='mesh'),Step('Press Tab to enter Edit Mode.','Tab அழுத்தி Edit Mode செல்லவும்.','3D Viewport',check='edit_mesh'),Step('Press 3 (number row) for Face Select; choose a face.','Number row 3 அழுத்தி Face Select செய்து face தேர்வு செய்யவும்.','3D Viewport → Face Select',check='face_selected'),Step('Press E, move the face, confirm with left click or Enter. Inspect geometry, then mark done.','E அழுத்தி face நகர்த்தி click அல்லது Enter மூலம் உறுதி செய்யவும். Geometry பார்த்து Done அழுத்தவும்.','3D Viewport → Extrude')]
RENDER=[Step('Set an active scene camera; use Shift+A → Camera if needed.','Active camera அமைக்கவும்; தேவைப்பட்டால் Shift+A → Camera.','3D Viewport',check='camera'),Step('Preview camera with Numpad 0; ensure the subject and lights are ready.','Numpad 0 மூலம் camera view பார்த்து subject மற்றும் lights சரிபார்க்கவும்.','3D Viewport'),Step('Open Render Properties and choose an available render engine.','Render Properties திறந்து render engine தேர்வு செய்யவும்.','Properties → Render','PROPERTIES','render_tab'),Step('Press F12 to render. Inspect Render Result and confirm.','F12 அழுத்தி render செய்யவும். Render Result பார்த்து உறுதி செய்யவும்.','3D Viewport / Render Result'),Step('In Render Result, use Image → Save As; choose a path yourself.','Render Result-ல் Image → Save As மூலம் path தேர்வு செய்து save செய்யவும்.','Render Result','IMAGE_EDITOR')]
SUBDIV=[Step('Select a mesh in Object Mode.','Object Mode-ல் mesh தேர்வு செய்யவும்.','3D Viewport',check='mesh_object'),Step('Open Modifier Properties (wrench icon).','Modifier Properties (wrench icon) திறக்கவும்.','Properties → Modifiers','PROPERTIES','modifier_tab'),Step('Add Modifier → Subdivision Surface.','Add Modifier → Subdivision Surface தேர்வு செய்யவும்.','Properties → Modifiers','PROPERTIES','subsurf'),Step('Review viewport level and shape; leave modifier editable.','Viewport level மற்றும் shape பார்த்து modifier editable ஆக வைத்திருக்கவும்.','Properties → Modifiers','PROPERTIES')]
CUSTOM={'Materials and color':MATERIAL,'Camera setup':CAMERA,'Edit mesh / extrusion':EXTRUDE,'Rendering':RENDER,'Modifiers / subdivision':SUBDIV}
EDITOR_HINTS={'Geometry nodes':('Geometry Nodes workspace','NODE_EDITOR'),'Compositing':('Compositing workspace','NODE_EDITOR'),'Video editing':('Video Editing workspace','SEQUENCE_EDITOR'),'UV unwrapping':('3D Viewport / UV Editing','VIEW_3D'),'Mirror modeling':('Properties → Modifiers','PROPERTIES'),'Lighting':('3D Viewport / Light Properties','VIEW_3D'),'Physics / rigid body':('Properties → Physics','PROPERTIES')}
def steps_for(topic):
    if topic in CUSTOM:return CUSTOM[topic]
    where,editor=EDITOR_HINTS.get(topic,('3D Viewport / relevant menu','VIEW_3D'))
    return [Step(en,ta,where,editor) for en,ta in LESSONS[topic]]
def verified(key,s):
    mesh=s.get('object_type')=='MESH'; obj=s.get('mode')=='OBJECT'
    return {'mesh':mesh,'mesh_object':mesh and obj,'object_mode':obj,'material_tab':s.get('properties')=='MATERIAL','material':mesh and s.get('has_material') is True,'preview':s.get('shading') in ('MATERIAL','RENDERED'),'camera':s.get('camera') is True,'edit_mesh':mesh and s.get('mode')=='EDIT_MESH','face_selected':mesh and s.get('mode')=='EDIT_MESH' and s.get('face_mode') is True and s.get('selected_faces',0)>0,'render_tab':s.get('properties')=='RENDER','modifier_tab':s.get('properties')=='MODIFIER','subsurf':mesh and s.get('subsurf') is True}.get(key,False)
class Workflow:
    def __init__(self):self.topic='';self.index=0;self.history=[];self.tamil=False;self.hold=False
    def start(self,topic,tamil=False):
        if topic not in LESSONS:raise ValueError('Unsupported Blender task')
        self.topic=topic;self.index=0;self.history=[];self.tamil=bool(tamil);self.hold=False
    def cancel(self):self.__init__()
    def advance(self,s,manual=False):
        if not self.topic:return False
        steps=steps_for(self.topic)
        if self.index>=len(steps):return False
        step=steps[self.index]
        if step.check and not verified(step.check,s):return False
        if not step.check and not manual:return False
        self.history.append('verified' if step.check else 'confirmed');self.index+=1;self.hold=False;return True
    def back(self):
        if self.index>0:self.index-=1;self.history=self.history[:self.index];self.hold=True
    def tick(self,s):
        if self.hold:return
        while self.advance(s):pass
    def view(self,s):
        if not self.topic:return {'topic':'','index':0,'total':0,'text':'','where':'','editor':'','kind':'idle','history':[]}
        steps=steps_for(self.topic);done=self.index>=len(steps)
        step=None if done else steps[self.index]
        return {'topic':self.topic,'index':self.index,'total':len(steps),'text':('பணி முடிந்தது. சரிபார்க்கவும்.' if self.tamil else 'Task complete. Review the result.') if done else (step.ta if self.tamil else step.en),'where':step.where if step else '', 'editor':step.editor if step else '', 'kind':'done' if done else ('verified' if step.check else 'manual'),'history':list(self.history)}
