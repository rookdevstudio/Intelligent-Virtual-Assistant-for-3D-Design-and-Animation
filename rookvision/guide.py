"""Grounded task guidance using ROOK-MIND and reviewed bilingual lesson steps."""
from .mind import predict
from .core import Step, local_step
from .blender_lessons import LESSONS, context_hint
DESKTOP={
'Desktop: PDF': [('Open the File menu, or locate Export / Save As.','File menu அல்லது Export / Save As திறக்கவும்.',['File']),('Choose PDF as the output format (or use Microsoft Print to PDF if supported).','PDF format தேர்வு செய்யவும் (ஆதரவு இருந்தால் Microsoft Print to PDF).',['Save as PDF','Export to PDF','PDF']),('Choose an output location and verify the resulting PDF.','Output location தேர்வு செய்து PDF சரிபார்க்கவும்.',[])],
'Desktop: Print':[('Open Print (Ctrl+P in many apps).','Print திறக்கவும் (பல apps-ல் Ctrl+P).',['Print']),('Check printer, pages and preview before confirming.','Printer, pages, preview சரிபார்த்து உறுதி செய்யவும்.',[])],
'Desktop: Save':[('Use File > Save or Ctrl+S in supported apps.','File > Save அல்லது Ctrl+S பயன்படுத்தவும்.',['Save']),('If a dialog appears, choose a filename and location; verify saved file.','Dialog வந்தால் filename, location தேர்வு செய்து file சரிபார்க்கவும்.',[])],
'Desktop: Open':[('Open File > Open or Ctrl+O in supported apps.','File > Open அல்லது Ctrl+O பயன்படுத்தவும்.',['Open']),('Choose the intended file in the dialog.','தேவையான file தேர்வு செய்யவும்.',[])],
'Desktop: Find':[('Open Find (usually Ctrl+F).','Find திறக்கவும் (பொதுவாக Ctrl+F).',['Find']),('Type the search text and inspect matching results.','தேட வேண்டிய text type செய்து results பார்க்கவும்.',[])]}

def guide(goal,elements,index=0,tamil=False,state=None):
    exact=[e for e in elements if e.role not in ('Text','OCR text','Edit') and e.name.strip().casefold()==goal.strip().casefold()]
    if len(exact)==1 and index==0:return local_step(goal,elements,tamil)
    result=predict(goal); topic=result['topic']; source='ROOK-MIND 1.0'
    if topic is None:
        s=local_step(goal,elements,tamil)
        if s.target is not None:return s
        return Step('புரியவில்லை. Blender task அல்லது திரையில் தெரியும் control பெயரை உள்ளிடவும்.' if tamil else 'Not confident about this task. Try a specific Blender task or exact visible control name.',source=source+' / abstain')
    if topic in LESSONS:
        steps=[(en,ta,[]) for en,ta in LESSONS[topic]]
        hint=context_hint(state,topic,tamil)
        if hint:return Step(hint,source=source+' / context prerequisite')
    else:steps=DESKTOP[topic]
    index=max(0,int(index)); source=f'{source} / {topic} / score {result["score"]:.2f}'
    if index>=len(steps):return Step('வழிகாட்டுதல் முடிந்தது. Result சரிபார்க்கவும்.' if tamil else 'End of guide. Verify the result yourself.',done=True,source=source)
    en,ta,labels=steps[index]
    # Ground only exact, unique visible labels, never guessed coordinates.
    targets=[e for e in elements if e.name.casefold().strip() in [s.casefold() for s in labels] and e.role not in ('Edit','Text','OCR text')]
    target=targets[0].id if len(targets)==1 else None
    return Step(f'{index+1}/{len(steps)} • '+(ta if tamil else en),target,False,source)
