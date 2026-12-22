"""Short, material-free modeling lessons with a separate motion exercise."""
from .beginner import SHAPES

def simple(name,ta,size,pattern,animation,animation_ta,frames,parts,exercise):
    steps=[]
    mapping=[]
    chapters=[]
    for i,(shape,part,label,en,tamil) in enumerate(parts,1):
        path='Shift+A → Mesh → '+shape
        mapping.append(dict(name=part,ta=label,index=len(steps),shape=shape,path=path))
        meta=dict(stage=i,preview=i,shape=shape,mesh=SHAPES[shape],part=part,label=label)
        steps.append(dict(**meta,start=True,title='Add a '+shape,heading=shape+' சேர்க்கவும்',keys=path,
            en=f'In Object Mode, hover over the grid. Press Shift+A → Mesh → {shape} for the {part.lower()}.',
            ta=f'Object Mode-ல் {label} செய்ய 3D கட்டத்தின் மேல் Shift+A → Mesh → {shape} தேர்வு செய்யவும்.'))
        step=dict(**meta,start=False,title=part,heading=label,keys='N → Item',en=en,ta=tamil)
        steps.append(step)
        chapters.append(step)
    for j,(en,tamil,keys) in enumerate(exercise):
        steps.append(dict(stage=len(parts),preview=len(parts),shape='',mesh=None,
                          part='Animation',label='அசைவு',start=False,
                          title=animation,heading=animation_ta,keys=keys,en=en,ta=tamil))
    return dict(name=name,ta=ta,size=size,pattern=pattern,steps=steps,parts=mapping,chapters=chapters,
                simple=True,animation=animation,animation_ta=animation_ta,frames=frames)

SIMPLE={
'bounce':simple('Bouncing ball','துள்ளும் பந்து','20 cm',r'\bbouncing ball\b|\bball bounce\b|துள்ளும் பந்து',
 'Bounce','துள்ளல்',12,[
 ('Cylinder','Pad','அடித்தளம்','Set Dimensions to 20 × 20 × 1 cm. Set Location Z to 0.5 cm. Frame the selected pad with Numpad .',
 'Dimensions-ல் 20 × 20 × 1 cm, Location Z-ல் 0.5 cm கொடுக்கவும். Numpad . அழுத்தி அருகில் பார்க்கவும்.'),
 ('UV Sphere','Ball','பந்து','Set X, Y and Z dimensions to 10 cm each. Set Location Z to 6 cm. Right-click → Shade Smooth. The ball should touch the pad.',
 'Dimensions-ல் X, Y, Z மூன்றுக்கும் 10 cm கொடுக்கவும். Location Z 6 cm. வலது கிளிக் → Shade Smooth செய்யவும். பந்து தட்டின் மீது இருக்க வேண்டும்.')],[
 ('Select the ball. Set the timeline to frame 1. Hover over Location Z and press I. At frame 6 set Z to 27.3 cm and press I over the same field.',
 'பந்தைத் தேர்வு செய்து Frame 1-ல் Location Z மீது I அழுத்தவும். Frame 6-ல் Z மதிப்பை 27.3 cm ஆக்கி மீண்டும் I அழுத்தவும்.','1 → 6 · Location Z → I'),
 ('At frames 11 and 13 set Z back to 6 cm and key it with I. Play frames 1–12 with Space. The sample also squeezes the ball on impact.',
 'Frame 11, 13 ஆகிய இரண்டிலும் Z 6 cm வைத்து I அழுத்தவும். 1–12 வரை Space மூலம் பார்க்கவும். மாதிரியில் பந்து தரையைத் தொடும்போது சற்று அமுங்கும்.','11 → 13 · I → Space')]),

'hingebox':simple('Hinged box','மூடிப் பெட்டி','24 cm',r'\b(?:hinged box|opening box|jewelry box)\b|மூடிப் பெட்டி',
 'Open and close','மூடி திறந்து மூடுதல்',72,[
 ('Cube','Base','அடித்தட்டு','Enter Dimensions 24 × 16 × 1 cm. Set Location Z to 0.5 cm. Ctrl+A → Scale.',
 'Dimensions 24 × 16 × 1 cm, Location Z 0.5 cm கொடுக்கவும். Ctrl+A → Scale செய்யவும்.'),
 ('Cube','Walls','சுவர்கள்','Set a long wall to 24 × 1 × 8 cm at Y 7.5, Z 5 cm. Shift+D to copy at Y -7.5 cm. Use two more cubes, 1 × 14 × 8 cm at X ±11.5, Y 0, Z 5 cm.',
 '24 × 1 × 8 cm சுவரை Y 7.5, Z 5 cm-ல் வைக்கவும். Shift+D மூலம் Y -7.5 cm-ல் நகல் எடுக்கவும். 1 × 14 × 8 cm பக்கச் சுவர்களை X ±11.5, Y 0, Z 5 cm-ல் வைக்கவும்.'),
 ('Cube','Lid','மூடி','Set Dimensions 24.4 × 16.3 × 1.32 cm, Z 9.87 cm. Apply Scale. Move the 3D Cursor to (0, 8, 9.21) cm. Right-click the lid → Set Origin → Origin to 3D Cursor.',
 'Dimensions 24.4 × 16.3 × 1.32 cm, Z 9.87 cm. Ctrl+A → Scale செய்யவும். 3D Cursor-ஐ (0, 8, 9.21) cm-ல் வைத்து மூடியில் வலது கிளிக் → Set Origin → Origin to 3D Cursor தேர்வு செய்யவும்.')],[
 ('Hover over Rotation X on the lid. Set 0° at frame 1 and -99° at frame 30. Press I over the field at each frame.',
 'மூடியில் Rotation X மதிப்பை Frame 1-ல் 0°, Frame 30-ல் -99° வைத்து இரு முறையும் அதே இடத்தில் I அழுத்தவும்.','Rotation X → I'),
 ('Key -99° at frame 44 and 0° at frame 73. Play frames 1–72. The back edge should stay on the hinge.',
 'Frame 44-ல் -99°, Frame 73-ல் 0° கொடுத்து I அழுத்தவும். 1–72 வரை இயக்கவும். பின் ஓரம் நகராமல் இருக்க வேண்டும்.','44 → 73 · Space')]),

'fan':simple('Desk fan','மேசை விசிறி','32 cm',r'\b(?:fan|desk fan)\b|விசிறி',
 'Spin the blades','இறக்கைகள் சுழற்சி',24,[
 ('Cylinder','Stand','தண்டு','Make the foot 16.8 × 16.8 × 1.65 cm at Z 0.825 cm. Add a second cylinder 2 × 2 × 16.5 cm at Z 10.5 cm for the post.',
 'அடித்தட்டு அளவு 16.8 × 16.8 × 1.65 cm, Z 0.825 cm. தண்டுக்கு மற்றொரு Cylinder சேர்த்து 2 × 2 × 16.5 cm, Z 10.5 cm வைக்கவும்.'),
 ('Torus','Guard','பாதுகாப்பு வளையம்','On adding the torus press F9. Use Major Radius 12.55 cm and Minor Radius 0.37 cm. R X 90 Enter. Place at Y -3.5, Z 19 cm. Add a short cylinder for the center hub.',
 'Torus சேர்த்தவுடன் F9 மூலம் Major Radius 12.55 cm, Minor Radius 0.37 cm வைக்கவும். R X 90 Enter. Y -3.5, Z 19 cm-ல் வைக்கவும். மையத்தில் சிறிய Cylinder சேர்க்கவும்.'),
 ('UV Sphere','Blade','இறக்கை','Flatten to 5.5 × 1 × 11 cm. Place at Y -3.53, Z 25.2 cm. Set the 3D cursor to (0, -3.53, 19) cm. Choose the cursor pivot. Duplicate twice with Shift+D, right-click, R Y 120.',
 '5.5 × 1 × 11 cm அளவில் Y -3.53, Z 25.2 cm-ல் வைக்கவும். (0, -3.53, 19) cm-ல் 3D Cursor வைத்து Pivot ஆக்கவும். Shift+D, வலது கிளிக், R Y 120 என இரு நகல்கள் எடுக்கவும்.')],[
 ('Select only the three blades and Ctrl+J to join. Set Origin → Origin to 3D Cursor. At frame 1 hover over Rotation Y and press I.',
 'மூன்று இறக்கைகளை மட்டும் தேர்வு செய்து Ctrl+J அழுத்தவும். Set Origin → Origin to 3D Cursor செய்யவும். Frame 1-ல் Rotation Y மீது I அழுத்தவும்.','Ctrl+J → Set Origin → I'),
 ('At frame 25 rotate the blades one full turn by adding 360° to Rotation Y. Key with I. In the Dope Sheet select keys and use T → Linear. Play frames 1–24.',
 'Frame 25-ல் Rotation Y மதிப்புடன் 360° கூட்டி I அழுத்தவும். Dope Sheet-ல் Keyframes தேர்வு செய்து T → Linear அழுத்தவும். 1–24 வரை இயக்கவும்.','25 · I → T → Linear')]),

'pendulum':simple('Pendulum','ஊசல்','32 cm',r'\bpendulum\b|ஊசல்',
 'Swing','ஊசலாட்டம்',23,[
 ('Cube','Frame','சட்டம்','Use a 32 × 11 × 1.7 cm base at Z 0.85 cm. Add two narrow 29 cm tall cubes at X ±14.6 cm. Bridge them with a 31 cm wide cube at Z 30 cm.',
 '32 × 11 × 1.7 cm அடித்தளத்தை Z 0.85 cm-ல் வைக்கவும். X ±14.6 cm-ல் 29 cm உயரமுள்ள இரண்டு தூண்கள் சேர்க்கவும். Z 30 cm-ல் 31 cm அகல மேல் சட்டம் வைக்கவும்.'),
 ('Cylinder','Rod','கம்பி','Size the rod to 0.64 × 0.64 × 22 cm. Set Location Y to -2.5 cm and Z to 19 cm. Its top is the pivot.',
 'கம்பி அளவு 0.64 × 0.64 × 22 cm. Location Y -2.5 cm, Z 19 cm வைக்கவும். மேல் முனையே சுழற்சி மையம்.'),
 ('UV Sphere','Bob','ஊசல் பந்து','Set all three dimensions to 7.1 cm. Place it at Y -2.5 and Z 8 cm. Select the ball and rod, then press Ctrl+J.',
 'மூன்று அளவுகளும் 7.1 cm. Y -2.5, Z 8 cm-ல் வைக்கவும். கம்பியையும் பந்தையும் தேர்வு செய்து Ctrl+J அழுத்தவும்.')],[
 ('Place the cursor at (0, -2.5, 30) cm. Set Origin → Origin to 3D Cursor. Key Rotation Y at frame 1 with 0° and frame 7 with 29°.',
 'Cursor-ஐ (0, -2.5, 30) cm-ல் வைத்து Set Origin → Origin to 3D Cursor தேர்வு செய்யவும். Rotation Y மதிப்பை Frame 1-ல் 0°, 7-ல் 29° வைத்து I அழுத்தவும்.','Set Origin → Rotation Y → I'),
 ('At frame 18 key -29° and at frame 24 key 0°. Play frames 1–23. The top of the rod should stay fixed.',
 'Frame 18-ல் -29°, Frame 24-ல் 0° வைத்து I அழுத்தவும். 1–23 வரை இயக்கும்போது கம்பியின் மேல் முனை நகரக்கூடாது.','18 → 24 · Space')]),

'toycar':simple('Toy car','பொம்மைக் கார்','26 cm',r'\btoy car\b|பொம்மைக் கார்',
 'Drive and return','முன்னும் பின்னும் ஓட்டுதல்',72,[
 ('Cube','Body','கார் உடல்','Set Dimensions 26 × 12.6 × 5.5 cm and Location Z 6.2 cm. Apply Scale. Add a Bevel modifier with Amount 1.7 cm, Segments 4.',
 'Dimensions 26 × 12.6 × 5.5 cm, Z 6.2 cm கொடுத்து Ctrl+A → Scale செய்யவும். Bevel Modifier-ல் Amount 1.7 cm, Segments 4 வைக்கவும்.'),
 ('Cube','Cabin','மேல் பகுதி','Set Dimensions 14.2 × 11.4 × 6.2 cm. Set Location X -1.4 cm and Z 10.6 cm. Round its corners with Bevel.',
 'அளவு 14.2 × 11.4 × 6.2 cm, X -1.4 cm, Z 10.6 cm வைக்கவும். Bevel மூலம் ஓரங்களை வளைக்கவும்.'),
 ('Cylinder','Wheels','சக்கரங்கள்','Set Dimensions 6.88 × 6.88 × 2.32 cm. Apply Scale and rotate X 90°. Place at (8, 6.65, 3.44) cm. Duplicate at the other three corners, X ±8 and Y ±6.65 cm.',
 '6.88 × 6.88 × 2.32 cm அளவு கொடுத்து Ctrl+A → Scale, R X 90 செய்யவும். (8, 6.65, 3.44) cm-ல் வைக்கவும். X ±8, Y ±6.65 cm மூலைகளில் மற்ற மூன்று நகல்களை வைக்கவும்.')],[
 ('Add an Empty at the origin. Select the car parts, then select the Empty last. Ctrl+P → Object. Key the Empty’s Location X at frame 1 with -9.5 cm.',
 'மையத்தில் Empty சேர்க்கவும். கார் பகுதிகளைத் தேர்வு செய்து கடைசியாக Empty தேர்வு செய்யவும். Ctrl+P → Object. Frame 1-ல் Empty-ன் Location X -9.5 cm வைத்து I அழுத்தவும்.','Shift+A → Empty · Ctrl+P'),
 ('Key X 9.5 cm at frame 37 and X -9.5 cm at 73. Play frames 1–72. The animated sample also rolls each wheel according to the distance traveled.',
 'Frame 37-ல் X 9.5 cm, 73-ல் X -9.5 cm வைத்து I அழுத்தவும். 1–72 வரை இயக்கவும். மாதிரியில் பயணத் தூரத்துக்கு ஏற்ப சக்கரங்களும் சுழலும்.','37 → 73 · Space')])
}

# Short value labels shared by the viewport and the offline lesson card.
for _key,_tips in {
    'bounce':{1:'20 × 20 × 1 cm  ·  Z 0.5 cm',3:'10 × 10 × 10 cm  ·  Z 6 cm',
              4:'Z  ·  F1  6 cm  →  F6  27.3 cm  ·  I',5:'Z  ·  F11 + F13  6 cm  ·  I'},
    'hingebox':{1:'24 × 16 × 1 cm  ·  Z 0.5 cm',3:'24 × 1 × 8 cm  ·  Y ±7.5  ·  Z 5 cm',
                5:'24.4 × 16.3 × 1.32 cm  ·  Z 9.87 cm',6:'X  ·  F1  0°  →  F30  -99°  ·  I',
                7:'X  ·  F44  -99°  →  F73  0°  ·  I'},
    'fan':{1:'16.8 × 16.8 × 1.65 cm  ·  Z 0.825 cm',2:'Torus  ·  12.55 / 0.37 cm',
           3:'R X 90°  ·  Y -3.5  ·  Z 19 cm',5:'5.5 × 1 × 11 cm  ·  Y -3.53  ·  Z 25.2 cm',
           6:'Ctrl+J  ·  F1  →  Rotation Y  →  I',7:'F25  ·  Y +360°  →  I  ·  T → Linear'},
    'pendulum':{1:'32 × 11 × 1.7 cm  ·  Z 0.85 cm',3:'0.64 × 0.64 × 22 cm  ·  Y -2.5  ·  Z 19 cm',
                5:'7.1 × 7.1 × 7.1 cm  ·  Y -2.5  ·  Z 8 cm',6:'Y  ·  F1  0°  →  F7  29°  ·  I',
                7:'Y  ·  F18  -29°  →  F24  0°  ·  I'},
    'toycar':{1:'26 × 12.6 × 5.5 cm  ·  Z 6.2 cm',3:'14.2 × 11.4 × 6.2 cm  ·  X -1.4  ·  Z 10.6 cm',
              5:'6.88 × 6.88 × 2.32 cm  ·  R X 90°',6:'Ctrl+P  ·  F1  →  X -9.5 cm  ·  I',
              7:'X  ·  F37  9.5 cm  →  F73  -9.5 cm  ·  I'}
}.items():
    for _i,_tip in _tips.items():SIMPLE[_key]['steps'][_i]['guide_tip']=_tip
SIMPLE['fan']['steps'][2]['preset_radii_cm']=(12.55,.37)
