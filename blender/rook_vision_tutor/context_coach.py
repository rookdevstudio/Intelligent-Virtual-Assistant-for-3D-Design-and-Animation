"""Read-only coaching rules. Observed facts stay separate from suggested actions."""
GOALS=[('AUTO','Auto','Follow mode, selection and active tool'),
       ('SHAPE','Shape','Model the selected mesh'),
       ('BEVEL','Bevel','Round selected edges'),
       ('UV','UV','Prepare a UV layout'),
       ('COLOR','Color','Set and preview a material')]

def prerequisite(task,s,ta=False):
    if task not in ('Start bevel','Start extrusion','Start loop cut','Unwrap menu'):return ''
    if s.get('object_type')!='MESH' or not s.get('selected'):
        return 'முதலில் Mesh தேர்வு செய்யவும்.' if ta else 'Select a mesh first.'
    if s.get('mode')!='EDIT_MESH':
        return 'Edit Mode செல்ல Tab அழுத்தவும்.' if ta else 'Switch to Edit Mode with Tab first.'
    if task=='Start bevel' and not s.get('selected_edges'):
        return '2 அழுத்தி விளிம்பைத் தேர்வு செய்யவும்.' if ta else 'Press 2, then click an edge before beveling.'
    if task in ('Start extrusion','Unwrap menu') and not s.get('selected_faces'):
        return '3 அழுத்தி முகத்தைத் தேர்வு செய்யவும்.' if ta else 'Press 3, then click a face first.'
    return ''

def observation(s):
    mode=s.get('mode','OBJECT')
    if mode=='EDIT_MESH':
        stats='   '.join(f'{n} {s.get(k,0)}' for n,k in (('V','selected_vertices'),('E','selected_edges'),('F','selected_faces')))
        return 'Edit  /  '+s.get('component','VERT')+'   ·   '+stats
    label=mode.replace('_',' ').title()
    if mode=='OBJECT' and not s.get('selected'):return label+'   /   No selection'
    count=s.get('object_count',0)
    return label+'   /   '+str(s.get('object_type') or 'None').title()+('   × '+str(count) if count>1 else '')

def advise(s,goal='AUTO',ta=False):
    mode=s.get('mode','OBJECT')
    obj=s.get('object_type')
    tool=s.get('tool','').split('.')[-1]
    def card(title,key,en,tamil,check,verify,warn=False):
        return dict(now=observation(s),goal=title,key=key,step=tamil if ta else en,
                    check=verify if ta else check,warn=warn)
    if mode=='SCULPT':
        return card('Sculpt','F   /   Shift+F','Set radius with F and strength with Shift+F. Hold Shift and drag lightly to smooth.',
            'F மூலம் அளவும் Shift+F மூலம் வலிமையும் மாற்றவும். Shift பிடித்து மெதுவாக இழுக்கவும்.',
            'Orbit to check the outline from both sides.','இரு பக்கமும் சுற்றிப் பார்த்து வடிவத்தைச் சரிபார்க்கவும்.')
    if mode=='POSE':
        return card('Pose','R  →  Enter','Select one pose bone. Press R and rotate it slightly.','ஒரு எலும்பைத் தேர்வு செய்து R மூலம் சிறிது சுழற்றவும்.',
                    'Check the bend at the joint. Esc cancels before confirmation.','மூட்டு சரியாக மடிகிறதா பாருங்கள். உறுதி செய்யும் முன் Esc ரத்து செய்யும்.')
    if mode!='EDIT_MESH' and mode!='OBJECT':
        return card('Find a tool','F3   /   Ctrl+Tab','Search available tools with F3 over the viewport. Ctrl+Tab opens the mode menu.',
            'Viewport மேல் F3 அழுத்தி கருவியைத் தேடவும். Ctrl+Tab மூலம் Mode மாற்றலாம்.',
            'Check the mode in the viewport header.','மேலே தற்போதைய Mode சரிபார்க்கவும்.')
    if mode=='OBJECT' and (not obj or not s.get('selected')):
        return card('Select a subject','Left click   /   Shift+A','Click an object in the viewport. To start from scratch choose Shift+A > Mesh > Cube.',
            'ஒரு பொருளை கிளிக் செய்யவும். புதிதாகத் தொடங்க Shift+A > Mesh > Cube தேர்வு செய்யவும்.',
            'The selected object gets an orange outline.','தேர்வு செய்த பொருளைச் சுற்றி ஆரஞ்சு கோடு தெரியும்.')
    if obj=='CAMERA':
        return card('Frame a shot','Numpad 0','View the scene camera. For the selected camera, G then Z twice moves along its own axis.',
            'காட்சி கேமராவைப் பார்க்க Numpad 0. தேர்ந்த கேமராவை நகர்த்த G பிறகு Z இருமுறை அழுத்தவும்.',
            'Check the subject fits inside the frame.','முழுப் பொருளும் சட்டத்துக்குள் இருக்கிறதா பாருங்கள்.')
    if obj=='LIGHT':
        return card('Light the subject','Z  →  Rendered','Open Light Data (bulb icon). Adjust Power a little at a time.',
            'பல்ப் சின்னம் உள்ள Light Data பகுதியில் Power மதிப்பைச் சிறிதாக மாற்றவும்.',
            'Look for detail in both shadows and highlights.','ஒளியிலும் நிழலிலும் விவரம் தெரிகிறதா பாருங்கள்.')
    if obj!='MESH':
        return card('Position object','G  →  X  →  Enter','Move along X. Use Y or Z for the other axes.','G பிறகு X மூலம் நகர்த்தவும். வேறு திசைக்கு Y அல்லது Z அழுத்தவும்.',
            'Enter confirms. Esc cancels.','Enter உறுதி செய்யும். Esc ரத்து செய்யும்.')
    edit=mode=='EDIT_MESH'
    faces=s.get('selected_faces',0)
    edges=s.get('selected_edges',0)
    verts=s.get('selected_vertices',0)
    comp=s.get('component','VERT')
    if goal=='AUTO':
        if edit and s.get('recent') in ('Extrude','Bevel','Inset','Loop cut'):
            return card('Review · '+s['recent'],'F9  /  Ctrl+Z','Inspect the result from another angle. F9 opens settings for the last adjustable operation.',
                'வேறு கோணத்தில் விளைவைப் பாருங்கள். F9 மூலம் கடைசி செயலின் அமைப்புகளை மாற்றலாம்.',
                'Check for overlaps. Undo only if the result is wrong.','முகங்கள் ஒன்றின் மேல் ஒன்று உள்ளதா பாருங்கள். தவறு இருந்தால் மட்டும் Undo செய்யவும்.')
        if tool in ('bevel','bevel_weight'):goal='BEVEL'
        elif tool.startswith('extrude'):goal='SHAPE'
        elif not edit and s.get('properties')=='MATERIAL':goal='COLOR'
    if goal=='COLOR':
        if not s.get('has_material'):
            return card('Create a material','Properties  →  Material  →  New','Click the red sphere in Properties. Choose New or pick an existing material.',
                'Properties பகுதியில் சிவப்பு உருண்டையைக் கிளிக் செய்து New அல்லது உள்ள material தேர்வு செய்யவும்.',
                'A material name should appear above Surface.','Surface மேல் material பெயர் தெரியும்.')
        return card('Preview color','Z  →  Material Preview','In Material Properties open Surface. Change Base Color if the shader input is unlinked.',
             'Material Properties > Surface செல்லவும். Base Color இணைக்கப்படவில்லை என்றால் நிறத்தை மாற்றவும்.',
             'Check the surface under preview lighting.','Preview வெளிச்சத்தில் நிறத்தைச் சரிபார்க்கவும்.')
    if not edit:
        if s.get('uneven') and goal in ('BEVEL','AUTO'):
            return card('Check scale','N  →  Item  →  Scale','Uneven scale can distort a bevel. Inspect X, Y and Z before modeling.',
                'சீரற்ற Scale காரணமாக Bevel மாறலாம். X, Y, Z மதிப்புகளைப் பாருங்கள்.',
                'For an unrigged copy only, consider Ctrl+A > Scale.','Rig இல்லாத நகலில் மட்டும் Ctrl+A > Scale பயன்படுத்தலாம்.',True)
        if goal in ('BEVEL','SHAPE','UV'):
            return card({'BEVEL':'Round edges','SHAPE':'Shape faces','UV':'UV layout'}[goal],'Tab',
                'Hover over the viewport and switch to Edit Mode.','Viewport மேல் mouse வைத்து Tab அழுத்தி Edit Mode செல்லவும்.',
                'The header should read Edit Mode.','மேலே Edit Mode என்று தெரிய வேண்டும்.')
        if tool in ('rotate','scale','move'):
            return card(tool.title(),{'rotate':'R','scale':'S','move':'G'}[tool]+'  →  X / Y / Z',
                'Constrain the transform to one axis, then type a value.','ஒரு அச்சைத் தேர்வு செய்து மதிப்பை உள்ளிடவும்.',
                'Enter confirms. Esc cancels.','Enter உறுதி செய்யும். Esc ரத்து செய்யும்.')
        return card('Shape the mesh','Tab  →  3','For face editing, press Tab over the viewport, then 3 on the top row.',
            'முகங்களை மாற்ற Viewport மேல் Tab அழுத்தி மேல் வரிசை 3 அழுத்தவும்.',
            'Click a face to highlight it. Choose another goal in Help.','ஒரு முகத்தைத் தேர்வு செய்யவும். வேறு பணிக்கு Help திறக்கவும்.')
    if goal=='UV':
        if not faces:
            return card('Select UV faces','3  →  A','Use face mode. A selects all visible geometry. Select fewer faces manually if needed.',
              'Face mode-ல் A அழுத்தினால் தெரியும் அனைத்தும் தேர்வாகும். தேவையான முகங்களை மட்டும் கிளிக் செய்யலாம்.',
              'Check the selected faces before unwrapping.','UV பிரிப்பதற்கு முன் தேர்வைச் சரிபார்க்கவும்.')
        return card('Unwrap','U  →  Unwrap','For a seam-based unwrap, check seams first. Unwrap selected faces and open the UV Editor.',
             'முதலில் seams சரிபார்க்கவும். முகங்களை Unwrap செய்து UV Editor திறக்கவும்.',
             'Inspect islands for stretching and overlap.','UV பகுதிகள் நீண்டுள்ளதா அல்லது ஒன்றின் மேல் ஒன்று உள்ளதா பாருங்கள்.')
    if goal=='BEVEL' or (goal=='AUTO' and comp=='EDGE'):
        if comp!='EDGE' or not edges:
            return card('Select an edge','2  →  Left click','Choose edge mode with the top-row 2. Click an edge. Shift-click to extend selection.',
                'மேல் வரிசை 2 அழுத்தி ஒரு விளிம்பைத் தேர்வு செய்யவும். மேலும் சேர்க்க Shift பிடித்து கிளிக் செய்யவும்.',
                'Check the E count increases.','E எண்ணிக்கை அதிகரிக்க வேண்டும்.')
        return card('Bevel edges','Ctrl+B  →  Wheel  →  Enter','Move the mouse slowly for width. Scroll for segments. Keep the bevel narrower than nearby edges.',
            'Mouse நகர்த்தி அகலத்தை மாற்றவும். Wheel மூலம் பிரிவுகளை மாற்றவும். அகலத்தைச் சிறியதாக வைக்கவும்.',
            'Check corners for overlaps. Ctrl+Z undoes the bevel.','மூலைகள் ஒன்றோடு ஒன்று மோதுகிறதா பாருங்கள். Ctrl+Z மூலம் திரும்பலாம்.')
    if goal=='AUTO' and comp=='VERT':
        if not verts:
            return card('Pick a vertex','1  →  Left click','Choose a single vertex. Shift-click to select more.','ஒரு புள்ளியைத் தேர்வு செய்யவும். மேலும் சேர்க்க Shift பிடித்துக் கிளிக் செய்யவும்.',
                 'Look for a highlighted point.','தேர்ந்த புள்ளி தெளிவாகத் தெரியும்.')
        return card('Adjust vertices','G  →  Z  →  Enter','Move selected vertices vertically. Press Esc before confirming to cancel.',
            'தேர்ந்த புள்ளிகளை மேலே நகர்த்தவும். உறுதி செய்யும் முன் Esc அழுத்தி நிறுத்தலாம்.',
            'Orbit to inspect the adjacent faces.','சுற்றிப் பார்த்து அருகிலுள்ள முகங்களைச் சரிபார்க்கவும்.')
    if comp!='FACE' or not faces:
        return card('Select a face','3  →  Left click','Press 3 on the top row and click the center of one face.',
            'மேல் வரிசை 3 அழுத்தி ஒரு முகத்தின் நடுவில் கிளிக் செய்யவும்.',
            'Check the F count before extruding.','Extrude முன் F எண்ணிக்கையைச் சரிபார்க்கவும்.')
    if tool in ('inset_faces','inset'):
        return card('Inset','I  →  Enter','Move inward a short distance to form a border.','சிறிய எல்லை உருவாக்க mouse-ஐ உள்ளே நகர்த்தவும்.',
             'Check the new inner face and border width.','உள்ளே புதிய முகமும் சீரான எல்லையும் தெரிகிறதா பாருங்கள்.')
    return card('Extrude faces','E  →  Z  →  Enter','Move a short distance on Z, then confirm. Use E alone to follow the default extrusion direction.',
        'Z திசையில் சிறிது நகர்த்தி உறுதி செய்யவும். இயல்பான திசைக்கு E மட்டும் அழுத்தவும்.',
        'Check for side faces. Ctrl+Z undoes the extrusion.','பக்க முகங்கள் உருவானதா பாருங்கள். Ctrl+Z மூலம் திரும்பலாம்.')

