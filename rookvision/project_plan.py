"""Bounded primitive proposals. Labels and dimensions only, never executable code."""
import re

GRAMMAR = r'''root ::= part ("\n" part){2,6}
part ::= [a-zA-Z] [a-zA-Z ]{0,18} "|" ("cube" | "sphere" | "cylinder" | "cone" | "torus") "|" size "," size "," size "|" coord "," coord "," coord
size ::= [1-9] | "1" [0-9] | "20"
coord ::= "-"? ([0-9] | "1" [0-9] | "20")
'''
NAMES={'cube':'Cube','sphere':'UV Sphere','cylinder':'Cylinder','cone':'Cone','torus':'Torus'}
TEMPLATES=[
 (r'\b(lighthouse|light house)\b|கலங்கரை', '''Foundation|cylinder|9,9,2|0,0,1
Tower|cylinder|6,6,12|0,0,8
Gallery|cylinder|9,9,1|0,0,14
Lantern|cylinder|4,4,4|0,0,16
Beacon|sphere|2,2,2|0,-2,16
Roof|cone|7,7,3|0,0,19'''),
 (r'\bpenguins?\b|பென்குயின்', '''Body|sphere|10,8,13|0,0,7
Head|sphere|8,7,7|0,-1,14
Belly|sphere|7,3,10|0,-3,7
Left eye|sphere|1,1,1|-2,-4,15
Right eye|sphere|1,1,1|2,-4,15
Beak|sphere|3,3,2|0,-5,13
Left foot|sphere|4,5,2|-2,-2,1
Right foot|sphere|4,5,2|2,-2,1'''),
 (r'\b(spaceship|spacecraft|space ship|starship)\b|விண்கலம்', '''Hull|sphere|5,19,4|0,0,4
Cockpit|sphere|4,7,3|0,-4,6
Wings|sphere|19,7,1|0,2,4
Port engine|sphere|3,7,3|-6,3,4
Starboard engine|sphere|3,7,3|6,3,4
Tail fin|cube|1,4,5|0,6,6'''),
 (r'\b(car|sedan|taxi|automobile)\b|கார்', '''Body|cube|18,8,4|0,0,4
Cabin|cube|10,7,4|1,0,8
Front window|cube|4,1,2|-1,-4,8
Rear window|cube|3,1,2|4,-4,8
Front left wheel|sphere|5,2,5|-6,-4,3
Front right wheel|sphere|5,2,5|-6,4,3
Rear left wheel|sphere|5,2,5|6,-4,3
Rear right wheel|sphere|5,2,5|6,4,3'''),
 (r'\b(rocket|space rocket)\b|ராக்கெட்', '''Body|cylinder|6,6,12|0,0,10
Nose|cone|6,6,5|0,0,18
Porthole|sphere|3,1,3|0,-3,12
Left fin|cone|3,3,7|-3,0,4
Right fin|cone|3,3,7|3,0,4
Engine|cylinder|4,4,3|0,0,3'''),
 (r'\b(sofa|couch)\b|சோபா', '''Base|cube|18,8,3|0,0,2
Backrest|cube|18,2,8|0,3,7
Left arm|cube|2,8,5|-8,0,6
Right arm|cube|2,8,5|8,0,6
Left cushion|cube|7,6,2|-4,-1,4
Right cushion|cube|7,6,2|4,-1,4'''),
 (r'\b(castle|fort)\b|கோட்டை', '''Keep|cube|12,10,9|0,0,5
Gate|cube|4,1,6|0,-5,3
Left tower|cylinder|5,5,13|-6,-4,7
Right tower|cylinder|5,5,13|6,-4,7
Left roof|cone|6,6,6|-6,-4,16
Right roof|cone|6,6,6|6,-4,16'''),
 (r'\b(cat|kitten|kitty)\b|பூனை', '''Body|sphere|9,8,11|0,1,6
Head|sphere|9,8,8|0,-1,13
Left ear|cone|4,3,5|-3,-1,17
Right ear|cone|4,3,5|3,-1,17
Left eye|sphere|1,1,2|-2,-5,14
Right eye|sphere|1,1,2|2,-5,14
Muzzle|sphere|4,2,3|0,-5,12
Tail|cylinder|2,2,9|4,3,7'''),
 (r'\bwindmill\b|காற்றாலை', '''Tower|cylinder|6,6,13|0,0,7
Roof|cone|9,9,6|0,0,16
Hub|sphere|2,2,2|0,-4,11
Upright blade|cube|1,1,15|0,-4,11
Cross blade|cube|15,1,1|0,-4,11'''),
 (r'\b(bed|cot)\b|படுக்கை', '''Bed frame|cube|13,19,3|0,0,2
Mattress|cube|12,18,2|0,0,4
Headboard|cube|13,1,9|0,9,5
Left pillow|sphere|5,4,2|-3,6,6
Right pillow|sphere|5,4,2|3,6,6
Blanket|cube|12,12,1|0,-3,5'''),
 (r'\b(robot|bot)\b|ரோபோ',"""Torso|cube|8,5,9|0,0,10
Head|cube|7,5,5|0,0,17
Left arm|cylinder|2,2,8|-5,0,10
Right arm|cylinder|2,2,8|5,0,10
Left leg|cube|3,4,6|-2,0,3
Right leg|cube|3,4,6|2,0,3
Left eye|sphere|1,1,1|-2,-3,17
Right eye|sphere|1,1,1|2,-3,17"""),
 (r'\b(snowman)\b',"""Base|sphere|10,10,10|0,0,5
Body|sphere|8,8,8|0,0,12
Head|sphere|6,6,6|0,0,18
Left eye|sphere|1,1,1|-1,-3,18
Right eye|sphere|1,1,1|1,-3,18
Hat brim|cylinder|8,8,1|0,0,21
Hat|cylinder|5,5,4|0,0,23"""),
 (r'\b(pine|tree|christmas tree)\b|மரம்',"""Trunk|cylinder|3,3,6|0,0,3
Lower branches|cone|14,14,10|0,0,9
Middle branches|cone|11,11,9|0,0,13
Crown|cone|8,8,8|0,0,17"""),
 (r'\b(mushroom|toadstool)\b|காளான்',"""Stem|cylinder|4,4,9|0,0,5
Cap|sphere|14,14,7|0,0,11
Large spot|sphere|3,3,1|-2,-1,14
Small spot|sphere|2,2,1|2,1,14"""),
 (r'\b(desk lamp|table lamp)\b',"""Base|cylinder|9,9,1|0,0,1
Stem|cylinder|1,1,13|0,0,8
Bulb|sphere|4,4,5|0,0,15
Shade|cone|12,12,7|0,0,17""")]

def primitive(q,ta):
    """A single requested primitive should never turn into an invented multipart object."""
    aliases={'cube':r'\bcube\b|கனசதுரம்','sphere':r'\b(?:uv )?(?:sphere|ball)\b|கோளம்',
             'cylinder':r'\bcylinder\b|உருளை','cone':r'\bcone\b|கூம்பு','torus':r'\btorus\b|வளையம்'}
    base=re.sub(r'\b(?:how|do|i|can|a|an|the|to|create|draw|model|make|design|build|add|3d|shape|basic|simple|in|blender|please|pannu|pannanum|pannaum|panrathu|eppadi|epdi|oru|enna|venum|step|by|steps)\b|ஒரு|செய்வது|செய்|எப்படி|உருவாக்கு|வேண்டும்',' ',q,flags=re.I)
    key=next((k for k,p in aliases.items() if re.fullmatch(p,' '.join(base.strip(' .!?').split()),re.I)),None)
    if not key:return
    name=NAMES[key]
    dim=[10,10,3 if key=='torus' else 10]
    part=dict(name=name,shape=key,size=dim,pos=[0,0,0])
    items=[('In Object Mode, Shift+right-click an empty spot to place the 3D cursor at the center of your shape.',
            'Object Mode-ல் காலியான இடத்தில் Shift + வலது கிளிக் செய்து வடிவத்தின் மையத்தில் 3D Cursor வைக்கவும்.'),
           (f'Shift+A → Mesh → {name}, or click Add part once for a starter size. Numpad . frames the new object.',
            f'Shift+A → Mesh → {name} தேர்வு செய்யவும் அல்லது Add part ஒருமுறை அழுத்தவும். Numpad . மூலம் அருகில் பார்க்கவும்.'),
           ('N → Item → Dimensions. Set X and Y to 1 m. Set Z to '+('0.3 m.' if key=='torus' else '1 m.')+' Ctrl+A → Scale.',
            'N → Item → Dimensions-ல் X, Y இரண்டுக்கும் 1 m கொடுக்கவும். Z அளவு '+('0.3 m.' if key=='torus' else '1 m.')+' Ctrl+A → Scale.'),
           ('Inspect the silhouette with Numpad 1, 3 and 7. '+('Round the edges with a small Bevel modifier.' if key=='cube' else 'Use Shade Auto Smooth to soften the curved surface.'),
            'Numpad 1, 3, 7 மூலம் மூன்று பக்கங்களையும் பாருங்கள். '+('Bevel Modifier மூலம் ஓரங்களைச் சிறிது வளைக்கவும்.' if key=='cube' else 'Shade Auto Smooth மூலம் வளைந்த பகுதியை மென்மையாக்கவும்.')),
           ('Material Properties → New → Base Color. Use Z → Material Preview to check the surface.',
            'Material Properties → New → Base Color-ல் நிறம் தேர்வு செய்து Z → Material Preview-ல் பார்க்கவும்.')]
    plan=[dict(text=row[int(ta)]) for row in items]
    plan[1]['part']=part
    return dict(ok=True,project=name,context=q,engine='ROOK • Shape guide',plan=plan,language=ta,
                text='\n'.join(f"{i}. {item['text']}" for i,item in enumerate(plan,1)))

def wants(q):
    return bool(re.search(r'\b(3d|model(?:ling|ing)?|build|design|create|make|pannanum|pannaum|pannum|pannu|seiyanum)\b|உருவாக்க|மாடல்|செய்ய',q,re.I))

def template(q):
    return next((spec for pat,spec in TEMPLATES if re.search(pat,q,re.I)),None)

def prompt(q):
    return ('<|im_start|>system\nOutput only part rows. Start immediately with the part name. Design a recognizable rough Blender model of the requested object using 3 to 7 simple solid parts. '
            'Each row: English part name|primitive|width,depth,height|center X,Y,Z. Integer grid, Z up, front is negative Y. '
            'Use a total height about 18. Make adjacent parts touch. Cylinders and cones point up. Use distinct positions. '
            'Example for a stool:\nSeat|cylinder|12,12,2|0,0,11\nPost|cylinder|2,2,9|0,0,6\nFoot|cylinder|9,9,2|0,0,1'
            '<|im_end|>\n<|im_start|>user\n'+q+' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')

def parse(raw):
    parts=[]
    for line in raw.splitlines()[:8]:
        fields=line.split('|')
        if len(fields)!=4:continue
        name,shape,dim,xyz=fields
        if name.lower().startswith(('sure','here','okay','yes ','i ')):name='Main body'
        if shape not in NAMES or not re.fullmatch('[A-Za-z][A-Za-z ]{0,24}',name):continue
        if not re.fullmatch(r'\d{1,2}(,\d{1,2}){2}',dim) or not re.fullmatch(r'-?\d{1,2}(,-?\d{1,2}){2}',xyz):continue
        d=list(map(int,dim.split(',')))
        pos=list(map(int,xyz.split(',')))
        if min(d)<1 or max(d)>20 or max(map(abs,pos))>20:continue
        if any(p['shape']==shape and p['size']==d and p['pos']==pos for p in parts):continue
        parts.append(dict(name=name.strip(),shape=shape,size=d,pos=pos))
    return parts

def step(part,ta):
    fmt=lambda arr:', '.join(f'{x/10:g}' for x in arr)
    name=part['name']
    shape=NAMES[part['shape']]
    dims=fmt(part['size'])
    pos=fmt(part['pos'])
    if ta:return f'{name} · Shift+A > Mesh > {shape}. N > Item > Dimensions XYZ ({dims}). ஆரம்ப 3D Cursor இடத்திலிருந்து XYZ ({pos}) நகர்த்தவும். அல்லது Add part அழுத்தவும்.'
    return f'{name} · Shift+A > Mesh > {shape}. N > Item > Dimensions XYZ ({dims}). Offset XYZ ({pos}) from the initial 3D cursor. Or choose Add part.'

def placement_hint(parts,i,ta):
    """Conservative bounds checks on proposed parts, not a mesh collision test."""
    if not i:return ''
    current=parts[i]
    contact=False
    for other in parts[:i]:
        separation=[2*abs(x-y) for x,y in zip(current['pos'],other['pos'])]
        pairs=list(zip(separation,current['size'],other['size']))
        if all(delta+size<=prev for delta,size,prev in pairs):
            return 'உள்ளே மறையலாம். G மூலம் இடத்தை மாற்றவும்.' if ta else 'May be hidden inside another part. Use G to adjust.'
        if all(delta<=size+prev for delta,size,prev in pairs):
            contact=True
    if not contact:
        return 'இடைவெளி இருக்கலாம். G மூலம் சரிசெய்யவும்.' if ta else 'Possible gap. Use G to align the parts.'
    return ''

def package(q,raw,ta,engine):
    parts=parse(raw)
    if len(parts)<2:return None
    plan=[]
    for i,part in enumerate(parts):
        warning=placement_hint(parts,i,ta)
        plan.append(dict(text=(step(part,ta)+' '+warning).strip(),part=part,warning=warning))
    plan.append(dict(text='Numpad 1, 3, 7 மூலம் மூன்று பக்கமும் பாருங்கள். இடைவெளி இருந்தால் G, அளவுக்கு S, சுழற்ற R பயன்படுத்தவும்.' if ta else 'Inspect front, side and top with Numpad 1, 3, 7. Correct gaps with G, proportions with S and rotation with R.'))
    plan.append(dict(text='Material Properties > New மூலம் நிறம் கொடுக்கவும். Z > Material Preview மூலம் சரிபார்க்கவும்.' if ta else 'Select each part. Use Material Properties > New for color and Z > Material Preview to inspect the result.'))
    return dict(ok=True,project=q[:80],context=q,text='\n'.join(f'{i}. '+s['text'] for i,s in enumerate(plan,1)),plan=plan,engine=engine,refs=[],topic=None,lab=None,generated=engine.startswith('Qwen'),blockout=True)

def guide(q,text):
    lines=re.split(r'(?:^|\n)\s*\d+[.)]\s+',text.split('\n\nAI tip')[0])
    return [dict(text=item.strip()[:460]) for item in lines if item.strip()][:10]

