"""Beginner actions for the five studies. Each action points to a finished chapter preview."""
SHAPES={'Cylinder':101,'Cube':102,'Torus':103,'UV Sphere':104,'Circle':105,'Bézier':106}

def expand(key,model):
    chapters=model.pop('steps')
    model['chapters']=chapters
    steps=model['steps']=[]
    parts=model['parts']=[]
    chapter=1
    shape='Cylinder'
    part=label=''

    def step(title,heading,en,ta,keys='',start=False):
        steps.append(dict(title=title,heading=heading,en=en,ta=ta,keys=keys,
                          stage=chapters[chapter-1]['stage'],preview=chapter,
                          shape=shape,mesh=SHAPES.get(shape),part=part,label=label,start=start))

    def pick(ch,name,ta,primitive='Cylinder',settings=''):
        nonlocal chapter,shape,part,label
        chapter,shape,part,label=ch,primitive,name,ta
        category='Curve' if shape=='Bézier' else 'Mesh'
        path=f'Shift+A → {category} → {shape}'
        parts.append(dict(name=name,ta=ta,shape=shape,index=len(steps),path=path))
        detail=' Immediately press F9 and enter '+settings+'.' if settings else ''
        Tamil=' உடனே F9 அழுத்தி '+settings+' கொடுக்கவும்.' if settings else ''
        step('Add a '+shape,shape+' சேர்க்கவும்',
             f'In Object Mode, hover over the 3D grid. Press Shift+A, open {category} and click {shape} for the {name.lower()}.'+detail,
             f'{ta} உருவாக்க Object Mode-ல் 3D கட்டத்தின் மீது mouse வைக்கவும். Shift+A அழுத்தி {category} பட்டியலில் {shape} தேர்வு செய்யவும்.'+Tamil,path,True)

    def size(x,y,z):
        xyz=f'X {x} cm   Y {y} cm   Z {z} cm'
        step('Set the size','அளவை மாற்றவும்',
             'Keep the new object selected. If the right sidebar is closed, press N. Open Item → Transform → Dimensions. Type each value with cm and press Enter. '+xyz+'.',
             'புதிய பொருள் தேர்வில் இருக்கட்டும். வலது பக்கப் பட்டி தெரியாவிட்டால் N அழுத்தவும். Item → Transform → Dimensions-ல் ஒவ்வொரு அளவையும் cm உடன் கொடுத்து Enter அழுத்தவும். '+xyz+'.','N → Item → Dimensions')

        steps[-1]['dimensions_cm']=(x,y,z)

    def place(z,x=0,y=0,apply=True):
        coords=f'X {x} cm, Y {y} cm, Z {z} cm'
        step('Position the part','சரியான இடத்தில் வைக்கவும்',
             'In Item → Transform use the Location fields. Enter '+coords+'. Press Enter after each value.',
             'Item → Transform-ல் Location பகுதியில் '+coords+' கொடுக்கவும். ஒவ்வொரு மதிப்புக்கும் Enter அழுத்தவும்.','N → Item → Location')
        steps[-1]['location_cm']=(x,y,z)
        if apply:
            step('Apply the scale','அளவை உறுதிசெய்யவும்',
                 'Move the pointer back over the grid. Press Ctrl+A and click Scale. The object stays the same size. All three Scale values should now read 1.',
                 'Mouse-ஐ மீண்டும் 3D கட்டத்தின் மேல் வைக்கவும். Ctrl+A அழுத்தி Scale தேர்வு செய்யவும். வடிவம் மாறாமல் Scale மதிப்புகள் மூன்றும் 1 ஆக வேண்டும்.','Ctrl+A → Scale')

    def frame():
        step('Bring it into view','அருகில் பார்க்கவும்',
             'If the object looks tiny, choose View → Frame Selected in the viewport header. Drag the middle mouse button to look around it.',
             'பொருள் சிறியதாகத் தெரிந்தால் 3D திரையின் மேல் View → Frame Selected அழுத்தவும். Mouse நடுப் பொத்தானை அழுத்தி இழுத்துச் சுற்றிப் பார்க்கவும்.','View → Frame Selected')

    def bevel(width):
        step('Soften the edges','ஓரங்களை வளைக்கவும்',
             f'Click the wrench in Properties. Choose Add Modifier, search Bevel and click it. Set Amount to {width} cm and Segments to 4. Check for a narrow rounded edge.',
             f'Properties-ல் குறடு சின்னத்தை அழுத்தவும். Add Modifier-ல் Bevel என்று தேடித் தேர்வு செய்யவும். Amount {width} cm, Segments 4 கொடுக்கவும். ஓரம் சற்று வளைந்திருக்க வேண்டும்.','Modifiers → Bevel')

        steps[-1]['bevel_cm']=width

    def cylinder(ch,en,ta,diam,h,z,x=0,y=0,rounding=None,first=False):
        pick(ch,en,ta)
        size(diam,diam,h)
        place(z,x,y)
        if first:frame()
        if rounding:bevel(rounding)

    def torus(ch,en,ta,major,minor,z):
        pick(ch,en,ta,'Torus',f'Major Radius {major} cm, Minor Radius {minor} cm')
        steps[-1]['radii_cm']=(major,minor)
        place(z,apply=False)

    def front():
        step('Switch to front view','முன்பக்கம் பார்க்கவும்',
             'From the 3D Viewport menu choose View → Viewpoint → Front. The vertical direction is Z and the horizontal direction is X.',
             '3D திரையில் View → Viewpoint → Front தேர்வு செய்யவும். மேலே செல்லும் அச்சு Z, பக்கவாட்டில் செல்லும் அச்சு X.','Numpad 1')

    def face(top=True):
        side='top' if top else 'bottom'
        step('Select the '+side+' face','மேல் முகத்தைத் தேர்வு செய்யவும்' if top else 'கீழ் முகத்தைத் தேர்வு செய்யவும்',
             f'Tab enters Edit Mode. Press 3 on the number row for Face Select. Orbit until the {side} is visible. Click that face once without Shift. Only that face should turn orange.',
             'Tab அழுத்தி Edit Mode செல்லவும். கீபோர்டின் மேல் வரிசையில் 3 அழுத்தவும். சுற்றிப் பார்த்து '+('மேல்' if top else 'கீழ்')+' முகத்தை மட்டும் கிளிக் செய்யவும். அது மட்டும் ஆரஞ்சு நிறத்தில் தெரிய வேண்டும்.','Tab → 3 → Click')

    def leave():
        step('Return to Object Mode','Object Mode-க்குத் திரும்பவும்',
             'Press Tab once. Check the top-left mode selector says Object Mode before adding another part.',
             'Tab ஒருமுறை அழுத்தவும். அடுத்த பகுதியைச் சேர்க்கும் முன் மேல் இடது மூலையில் Object Mode என்று இருக்கிறதா பார்க்கவும்.','Tab')

    def rotate():
        step('Stand it upright','செங்குத்தாகத் திருப்பவும்',
             'Over the grid press R, then X. Type 90 and press Enter. The circle should now face the front.',
             '3D பகுதியில் R, பிறகு X அழுத்தவும். 90 என டைப் செய்து Enter அழுத்தவும். வட்டம் முன்பக்கம் தெரிய வேண்டும்.','R → X → 90 → Enter')

    def details(ch,keys=''):
        nonlocal chapter
        chapter=ch
        r=chapters[ch-1]
        step(r['title'],r['heading'],r['en'],r['ta'],keys)

    def pivot(z=0):
        step('Choose the rotation center','சுழலும் மையம்',
             f'Open N → View → 3D Cursor. Set Location to X 0, Y 0, Z {z} cm. Move over the grid, press the period key and choose 3D Cursor as the pivot.',
             f'N → View → 3D Cursor-ல் Location X 0, Y 0, Z {z} cm வைக்கவும். 3D கட்டத்தில் புள்ளி விசையை அழுத்தி 3D Cursor-ஐ Pivot ஆகத் தேர்வு செய்யவும்.','N → View → 3D Cursor')

        steps[-1]['pivot_cm']=z

    def reset_pivot():
        step('Restore the pivot','சுழலும் மையத்தை மீட்டமைக்கவும்',
             'Press the period key over the grid and choose Median Point. Shift+S → Cursor to World Origin centers the cursor for the next part.',
             '3D கட்டத்தில் புள்ளி விசையை அழுத்தி Median Point தேர்வு செய்யவும். Shift+S → Cursor to World Origin மூலம் Cursor-ஐ மீண்டும் மையத்திற்குக் கொண்டு வரவும்.','Period → Median Point')

    first={'mug':('foot','அடிப்பகுதி'),'bottle':('rubber base','ரப்பர் அடித்தளம்'),
           'lamp':('lamp base','விளக்கின் அடித்தளம்'),'stool':('seat','இருக்கை'),'clock':('case','கடிகார உடல்')}
    part,label=first[key]
    step('Start with a Cylinder','முதல் வடிவம் · Cylinder',
         f'The {part} starts as a Cylinder. Before adding it, in a fresh scene use the top-left menu to select Object Mode. Click the default cube and press H to hide it. Skip H if the grid is empty.',
         f'{label} செய்ய முதலில் Cylinder (உருளை) தேவை. புதிய Blender காட்சியில் மேல் இடது பட்டியில் Object Mode தேர்வு செய்யவும். நடுவில் Cube இருந்தால் அதைக் கிளிக் செய்து H அழுத்தி மறைக்கவும்.','Shift+A → Mesh → Cylinder',True)
    step('Set the starting point','தொடக்க இடத்தை அமைக்கவும்',
         'Place the mouse over the 3D grid. Press Shift+S and click Cursor to World Origin. The red and white circle should sit where the axes meet.',
         'Mouse-ஐ 3D கட்டத்தின் மேல் வைக்கவும். Shift+S அழுத்தி Cursor to World Origin தேர்வு செய்யவும். சிவப்பு வெள்ளை வட்டம் அச்சுகள் சந்திக்கும் இடத்தில் இருக்க வேண்டும்.','Shift+S → Cursor to World Origin',True)

    if key=='mug':
        cylinder(1,'Foot','அடிப்பகுதி',6.56,0.48,0.24,rounding=0.12,first=True)
        cylinder(2,'Cup body','கோப்பையின் உடல்',8.56,8.82,4.79)
        frame()
        front()
        step('Narrow the base','கீழே குறுக்கவும்',
             'Tab into Edit Mode. Switch to front view and press Alt+Z for X-Ray. Press 1 on the number row, then Alt+A to deselect. Press B and drag a box around only the lowest row of vertices.',
             'Tab மூலம் Edit Mode செல்லவும். முன்பக்கப் பார்வையில் Alt+Z அழுத்தவும். மேல் வரிசையில் 1, பிறகு Alt+A அழுத்தவும். B அழுத்தி கீழ் வரிசைப் புள்ளிகளை மட்டும் பெட்டிக்குள் தேர்வு செய்யவும்.','Tab → Alt+Z → 1 → Alt+A → B')
        step('Scale the bottom ring','கீழ் வளையத்தின் அளவு',
             'Press S, type 0.83 and Enter. Turn X-Ray off with Alt+Z. Press Tab to leave Edit Mode. The bottom should be narrower than the rim.',
             'S அழுத்தி 0.83 என டைப் செய்து Enter அழுத்தவும். Alt+Z மூலம் X-Ray நிறுத்தி Tab அழுத்தவும். வாயை விட அடிப்பகுதி குறுகியிருக்க வேண்டும்.','S → 0.83 → Enter')
        chapter=3
        face()
        step('Make the lip','வாய் ஓரத்தை உருவாக்கவும்',
             'Press I once to inset the selected face. Type 0.35cm and Enter. A narrow border appears. Keep the center face selected.',
             'I ஒருமுறை அழுத்தி 0.35cm எனக் கொடுத்து Enter அழுத்தவும். ஓரத்தில் மெல்லிய வளையம் தெரியும். நடு முகம் தேர்வில் இருக்கட்டும்.','I → 0.35cm → Enter')
        step('Push the center down','நடுப்பகுதியை உள்ளே இறக்கவும்',
             'Press E to extrude. The top face moves along its normal. Type -8.2cm and press Enter. Press S, type 0.82 and Enter. Look inside for a closed bottom.',
             'E அழுத்தி -8.2cm எனக் கொடுத்து Enter அழுத்தவும். S அழுத்தி 0.82 கொடுத்து Enter அழுத்தவும். மேலிருந்து பார்த்தால் உள்ளே குழியும் அடியில் மூடிய தளமும் இருக்க வேண்டும்.','E → -8.2cm → Enter')
        leave()
        torus(4,'Gold rim','தங்க விளிம்பு',4.25,0.055,8.88)
        pick(5,'Handle','கைப்பிடி','Bézier')
        step('Stand the curve upright','வளைவைத் திருப்பவும்','Press R, X, 90, Enter to align the curve with the front of the cup.','R, X, 90, Enter அழுத்தவும். வளைவு கோப்பையின் முன்பக்கத்துக்கு இணையாகத் திரும்பும்.','R → X → 90 → Enter')
        step('Resize the curve','வளைவின் அளவு',
             'In Object Mode type S, 0.025, Enter to shrink the default curve. Ctrl+A → Scale. Move it near the right side of the cup using N → Item → Location, X 5 cm, Y 0, Z 5 cm.',
             'Object Mode-ல் S, 0.025, Enter அழுத்தி Ctrl+A → Scale செய்யவும். N → Item → Location-ல் X 5 cm, Y 0, Z 5 cm கொடுத்து வலது பக்கத்தில் வைக்கவும்.','S → 0.025 → Enter')
        front()
        step('Shape the grip','கைப்பிடியை வளைக்கவும்',
             'Tab, A, then right-click → Subdivide. Repeat Subdivide once. Click each end point and use G to move it onto the right wall, one near the rim and one near the base. Pull the middle points to the right to form a C.',
             'Tab, A அழுத்தி வலது கிளிக் → Subdivide இருமுறை செய்யவும். இரு முனைகளையும் தனித்தனியாகத் தேர்வு செய்து G மூலம் வலது சுவரின் மேலும் கீழும் வைக்கவும். நடுப்புள்ளிகளை வலப்புறம் இழுத்து C போல வளைக்கவும்.','Tab → A → Subdivide → G')
        leave()
        step('Thicken the grip','கைப்பிடியின் தடிமன்',
             'Select the curve. In Curve Data Properties (green curve icon), open Geometry → Bevel. Set Depth to 0.52 cm. Both ends should enter the cup wall.',
             'Curve தேர்வு செய்து பச்சை வளைவு சின்னத்தில் Geometry → Bevel செல்லவும். Depth 0.52 cm வைக்கவும். இரு முனைகளும் கோப்பையைத் தொட வேண்டும்.','Geometry → Bevel → Depth')
    elif key=='bottle':
        cylinder(1,'Rubber base','ரப்பர் அடித்தளம்',6.76,.45,.225,rounding=.16,first=True)
        cylinder(2,'Bottle body','பாட்டில் உடல்',7.22,16,8.3)
        frame()
        face()
        for c,h,s in [(2,.5,.99),(3,1,.89),(3,1.2,.73),(3,.8,None)]:
            chapter=c
            step('Lift the top','மேல் முகத்தை உயர்த்தவும்',
                 f'Keep the top selected. Press E, type {h}cm and Enter. The new section rises vertically.',
                 f'மேல் முகம் தேர்வில் இருக்கட்டும். E அழுத்தி {h}cm கொடுத்து Enter அழுத்தவும். புதிய பகுதி மேலே உயரும்.',f'E → {h}cm → Enter')
            if s:
                step('Taper the shoulder','தோளைக் குறுக்கவும்',
                     f'Press S, type {s} and Enter to narrow the new face. Keep it selected.',
                     f'S அழுத்தி {s} கொடுத்து Enter அழுத்தவும். குறுகிய மேல் முகம் தேர்வில் இருக்கட்டும்.',f'S → {s} → Enter')
        step('Open the neck','வாய் திறப்பு',
             'With only the small top face selected, press X and choose Only Faces. Check the opening from above.',
             'சிறிய மேல் முகத்தை மட்டும் தேர்வு செய்து X அழுத்தி Only Faces தேர்வு செய்யவும். மேலிருந்து பார்த்து திறப்பைச் சரிபார்க்கவும்.','X → Only Faces')
        leave()
        step('Give the wall thickness','சுவருக்குத் தடிமன்',
             'In the wrench tab choose Add Modifier → Solidify. Enter Thickness 0.22 cm and Offset -1 to thicken inward.',
             'குறடு சின்னத்தில் Add Modifier → Solidify தேர்வு செய்யவும். Thickness 0.22 cm, Offset -1 கொடுத்து உள்ளே தடிமன் சேர்க்கவும்.','Modifiers → Solidify')
        pick(4,'Steel neck','உலோகக் கழுத்து','Circle','Radius 2.28 cm')
        place(19.45,apply=False)
        step('Raise the ring','வளையத்தை உயர்த்தவும்',
             'Tab to Edit Mode. Press A, E, Z, type 1.07cm and Enter. Press Tab to return to Object Mode. Add Solidify to this ring too, thickness 0.24 cm.',
             'Tab மூலம் Edit Mode செல்லவும். A, E, Z அழுத்தி 1.07cm கொடுத்து Enter அழுத்தவும். Tab மூலம் திரும்பி Solidify-ல் 0.24 cm தடிமன் வைக்கவும்.','Tab → A → E → Z → 1.07cm')
        cylinder(5,'Seal','கருப்பு வளையம்',4.54,.26,20.37)
        cylinder(5,'Cap','மூடி',4.76,2.8,21.85,rounding=.18)
        cylinder(5,'Cap insert','மேல் தட்டு',4.06,.06,23.265)
        cylinder(6,'Grip ridge','பிடிப்புக் கோடு',.15,1.91,21.845,x=2.37)
        step('Center the rotation','சுழற்சி மையம்',
             'Leave the ridge selected. Right-click → Set Origin → Origin to 3D Cursor. The cursor should still be at the world origin.',
             'கோட்டைத் தேர்வு செய்து வலது கிளிக் → Set Origin → Origin to 3D Cursor தேர்வு செய்யவும். Cursor உலக மையத்தில் இருக்க வேண்டும்.','Set Origin → Origin to 3D Cursor')
        step('Set the repeat angle','சுழற்சி கோணம்',
             'Shift+A → Empty → Plain Axes adds a rotation helper. Press R, Z, type 6.428571 and Enter. The Empty stays at the origin.',
             'Shift+A → Empty → Plain Axes சேர்க்கவும். R, Z அழுத்தி 6.428571 கொடுத்து Enter அழுத்தவும். Empty மையத்திலேயே இருக்க வேண்டும்.','Shift+A → Empty → Plain Axes')
        step('Repeat the grip','கோடுகளைப் பெருக்கவும்',
             'Select the ridge again. Add Modifier → Array. Set Count 56, turn off Relative Offset and turn on Object Offset. Pick the Empty as Object. Check for an even ring of ridges.',
             'கோட்டை மீண்டும் தேர்வு செய்து Add Modifier → Array சேர்க்கவும். Count 56 கொடுக்கவும். Relative Offset அணைத்து Object Offset இயக்கி Empty தேர்வு செய்யவும். கோடுகள் சீராக இருக்க வேண்டும்.','Modifiers → Array')
        torus(7,'Heel trim','அடிவளையம்',3.58,.055,1.12)
    elif key=='lamp':
        cylinder(1,'Lamp base','விளக்கின் அடித்தளம்',17,1.6,1.05,rounding=.54,first=True)
        cylinder(1,'Felt pad','கீழ்த் தட்டு',16.1,.28,.14)
        cylinder(2,'Collar','தண்டு இணைப்பு',3.8,1,2.26)
        cylinder(2,'Stem','நடுத் தண்டு',1.36,22,13.5)
        frame()
        cylinder(3,'Socket','மேல் இணைப்பு',4.4,3.3,23.75)
        cylinder(3,'Switch ring','சுவிட்ச் வளையம்',1.96,.13,1.905,4,-3)
        cylinder(3,'Switch','சுவிட்ச்',1.72,.9,2.25,4,-3)
        pick(4,'Shade','விளக்குக் குடை','UV Sphere')
        size(24,24,18.72)
        place(24)
        frame()
        front()
        step('See through the sphere','கோளத்தின் மறுபக்கம்',
             'Tab into Edit Mode. Press 1 on the number row for vertices. Alt+Z enables X-Ray so the back points can be selected too. Alt+A deselects everything.',
             'Tab மூலம் Edit Mode செல்லவும். மேல் வரிசையில் 1 அழுத்தவும். Alt+Z மூலம் பின்புறப் புள்ளிகளையும் காட்டவும். Alt+A மூலம் தேர்வை நீக்கவும்.','Tab → 1 → Alt+Z → Alt+A')
        step('Keep the upper half','மேல் பாதியை வைத்துக்கொள்ளவும்',
             'Press B and drag a box around all points below the middle row. Leave that row unselected. Press X → Vertices. Turn X-Ray off with Alt+Z. A dome should remain.',
             'B அழுத்தி நடு வரிசைக்குக் கீழே உள்ள புள்ளிகளை மட்டும் பெட்டிக்குள் தேர்வு செய்யவும். நடு வரிசையை விடவும். X → Vertices கொடுத்து Alt+Z அழுத்தவும். மேலே குடை வடிவம் இருக்கும்.','B → X → Vertices')
        leave()
        step('Thicken the dome','குடையின் தடிமன்',
             'In Properties click the wrench. Add Modifier → Solidify, Thickness 0.3 cm and Offset -1. Orbit underneath to check the opening.',
             'Properties-ல் குறடு சின்னம் → Add Modifier → Solidify. Thickness 0.3 cm, Offset -1 வைக்கவும். கீழிருந்து பார்த்தால் திறப்பு இருக்க வேண்டும்.','Modifiers → Solidify')
        torus(5,'Rolled edge','குடை ஓரம்',11.86,.18,24)
        pick(6,'Diffuser','ஒளித் தட்டு','UV Sphere')
        size(23.5,23.5,3.5)
        place(24)
        cylinder(6,'Top button','மேல் பொத்தான்',1.74,.74,33.41)
    elif key=='stool':
        cylinder(1,'Seat','இருக்கை',34,4,43,first=True)
        face()
        step('Make two inset rings','இரண்டு உள்வளையங்கள்',
             'Press I, type 3cm and Enter. Repeat I, 3cm, Enter. The top now has two rings and a selected center.',
             'I அழுத்தி 3cm கொடுத்து Enter அழுத்தவும். இதை மீண்டும் ஒருமுறை செய்யவும். இரண்டு வளையங்களுடன் மையம் தேர்வில் இருக்க வேண்டும்.','I → 3cm → Enter × 2')
        step('Dip the middle','மையத்தைத் தாழ்த்தவும்',
             'Press G, Z, type -0.85cm and Enter to lower just the center. Look from the side for a shallow dip.',
             'G, Z அழுத்தி -0.85cm கொடுத்து Enter அழுத்தவும். பக்கவாட்டில் மையம் சற்றுத் தாழ்வாக இருக்க வேண்டும்.','G → Z → -0.85cm')
        leave()
        bevel(1)
        cylinder(2,'Support','இருக்கையின் கீழ் ஆதாரம்',27.2,2.25,40.025,rounding=.38)
        cylinder(3,'First leg','முதல் கால்',3.1,39.7,20.15,x=16.2)
        frame()
        step('Select the leg top','காலின் மேல் முகம்',
             'Press Numpad / to isolate the leg, then Tab and number-row 3. Orbit above the leg and click only the top face.',
             'Numpad / மூலம் காலை மட்டும் காட்டவும். Tab அழுத்தி மேல் வரிசையில் 3 அழுத்தவும். மேலிருந்து பார்த்து மேல் முகத்தை மட்டும் தேர்வு செய்யவும்.','Numpad / → Tab → 3')
        step('Angle the leg','காலைச் சாய்க்கவும்',
             'S, 1.36, Enter widens the top. G, X, -5.8cm, Enter moves it toward the seat. Press Tab and Numpad / to see the other pieces.',
             'மேல் முகத்தில் S, 1.36, Enter அழுத்தவும். G, X, -5.8cm, Enter மூலம் இருக்கையை நோக்கி நகர்த்தவும். Tab, Numpad / அழுத்தித் திரும்பவும்.','S → 1.36 · G → X → -5.8cm')
        chapter=4
        pivot()
        step('Space four legs','நான்கு கால்கள்',
             'Rotate with R Z 45 Enter. On the selected leg press Shift+D, right-click, R Z 90 Enter. Repeat this entire copy and rotate sequence twice more. There should be four legs.',
             'R Z 45 Enter அழுத்தவும். தேர்வில் இருக்கும் காலில் Shift+D, வலது கிளிக், R Z 90 Enter செய்யவும். இதே வரிசையை மேலும் இருமுறை செய்தால் நான்கு கால்கள் வரும்.','Shift+D → Right-click → R Z 90')
        reset_pivot()
        torus(5,'Footrest','கால் வைக்கும் வளையம்',12.85,.81,14)
        cylinder(6,'Foot pad','கால் தட்டு',2.84,.4,.2,11.42,11.42)
        step('Copy the pads','தட்டுகளை நகலெடுக்கவும்',
             'Use the 3D Cursor pivot again. Make three more copies with Shift+D, right-click, R Z 90 Enter for each. Restore Median Point. Inspect all four feet from below.',
             '3D Cursor Pivot வைத்து Shift+D, வலது கிளிக், R Z 90 Enter என மூன்று நகல்கள் எடுக்கவும். Median Point-க்கு மாற்றிக் கீழிருந்து சரிபார்க்கவும்.','Shift+D → R Z 90')
        torus(6,'Seat inlay','இருக்கை ஓரம்',16.96,.12,42.52)
    elif key=='clock':
        cylinder(1,'Case','கடிகார உடல்',16,16,5.2,9,rounding=.59,first=True)
        rotate()
        front()
        cylinder(2,'Dial','முகப்பு',14.52,.18,9,y=-2.57)
        rotate()
        torus(2,'Bezel','முகப்பு வளையம்',7.39,.24,9)
        rotate()
        step('Bring the bezel forward','வளையத்தை முன்னே நகர்த்தவும்',
             'In N → Item set Location Y to -2.59 cm. Check that the ring sits around the dial.',
             'N → Item → Location Y மதிப்பை -2.59 cm ஆக்கவும். வளையம் முகப்பைச் சுற்றி இருக்க வேண்டும்.','N → Item → Location Y')
        pick(3,'Hour mark','மணிக் குறி','Cube')
        size(.25,.075,1.02)
        place(15.24,y=-2.69)
        pivot(9)
        step('Mark twelve hours','12 மணி குறிகள்',
             'Press Shift+D, right-click to keep the copy in place, then R Y 30 Enter. Repeat this entire sequence ten more times. Twelve marks should circle the dial.',
             'Shift+D அழுத்தி வலது கிளிக் செய்து R Y 30 Enter கொடுக்கவும். இந்த வரிசையை மேலும் பத்து முறை செய்தால் மொத்தம் 12 குறிகள் வரும்.','Shift+D → Right-click → R Y 30')
        reset_pivot()
        pick(4,'Minute tick','நிமிடக் குறி','Cube')
        size(.08,.075,.34)
        place(15.6,y=-2.69)
        pivot(9)
        step('Fill each gap','இடைவெளியை நிரப்பவும்',
             'R Y 6 Enter turns the first tick. Duplicate it three times, rotating each copy 6° farther. Shift-click the four ticks. Copy this group 11 times at 30° intervals as for the hour marks.',
             'R Y 6 Enter அழுத்தவும். மேலும் 3 நகல்களை ஒவ்வொன்றாக 6° திருப்பவும். Shift உடன் நான்கையும் தேர்வு செய்து மணி குறிகள் போல 30° இடைவெளியில் 11 நகல்கள் எடுக்கவும்.','Shift+D → Right-click → R Y 6')
        reset_pivot()
        for name,ta,width,length,y,angle in [('Hour hand','மணி முள்',.49,3.7,-2.84,-55),('Minute hand','நிமிட முள்',.28,5.5,-3,60),('Second hand','வினாடி முள்',.095,6.1,-3.15,157)]:
            pick(5,name,ta,'Cube')
            size(width,.11,length)
            place(round(9+length/2,3),y=y)
            pivot(9)
            step('Turn the hand','முள்ளைத் திருப்பவும்',
                 f'Press R, Y, type {angle} and Enter. The hand should turn around the center of the clock.',
                 f'R, Y அழுத்தி {angle} கொடுத்து Enter அழுத்தவும். முள் கடிகார மையத்தைச் சுற்றித் திரும்ப வேண்டும்.',f'R → Y → {angle}')
            reset_pivot()
        cylinder(5,'Pivot cover','மையத் தட்டு',.96,.68,9,y=-3.04)
        rotate()
        cylinder(6,'Left foot','இடது கால்',1.36,2.73,1.415,x=-4)
        step('Duplicate the foot','காலை நகலெடுக்கவும்',
             'Shift+D duplicates the selected foot. Press X, type 8cm and Enter. The copy should land at X 4 cm.',
             'Shift+D அழுத்தி X, 8cm, Enter கொடுக்கவும். வலது கால் X 4 cm-ல் இருக்க வேண்டும்.','Shift+D → X → 8cm')
        cylinder(6,'Top button','மேல் பொத்தான்',1.42,.68,17.25)
        cylinder(6,'Back cover','பின் மூடி',11.2,.2,9,y=2.68)
        rotate()
    chapter=len(chapters)
    shape=''
    part,label='Finish','இறுதிப் பணிகள்'
    step('Add your first material','நிறம் கொடுக்கவும்',
         'Click the main body. In Properties click the red sphere (Material Properties) → New. Click Base Color to pick a color. Repeat for separate pieces.',
         'முக்கிய உடலைத் தேர்வு செய்யவும். Properties-ல் சிவப்பு உருண்டை சின்னம் (Material Properties) → New அழுத்தவும். Base Color-ல் நிறம் தேர்வு செய்யவும். மற்ற பகுதிகளுக்கும் இப்படியே செய்யவும்.','Material Properties → New')
    if key=='mug':details(chapter)
    if key=='bottle':
        step('Choose the finishes','நிறங்களைத் தேர்வு செய்யவும்',
             'Use satin blue on the body and cap. Give the foot dark rubber. Choose a light gray for the neck and trim and set Metallic to 0.9.',
             'உடலுக்கும் மூடிக்கும் நீலம், அடிக்கு கருப்பு கொடுக்கவும். கழுத்துக்கும் வளையத்துக்கும் இளஞ்சாம்பல் தேர்வு செய்து Metallic 0.9 கொடுக்கவும்.','Material Properties → Metallic')
    if key=='stool':
        step('Choose the wood finish','மரத்தின் நிறம்',
             'Give the seat and legs a warm brown. Use a darker brown under the seat. For the footrest choose a gold color and increase Metallic to 0.8. See stage notes for optional grain.',
             'இருக்கைக்கும் கால்களுக்கும் மர நிறம், கீழ்த் தட்டுக்கு அடர் பழுப்பு கொடுக்கவும். கால் வளையத்துக்குத் தங்க நிறம் கொடுத்து Metallic 0.8 வைக்கவும். மர வரிகளுக்குப் பகுதிக் குறிப்புகளைப் பார்க்கவும்.','Material Properties → Base Color')
    if key=='lamp':
        step('Light the diffuser','ஒளித் தட்டு',
             'Use red for the shade and base. Select the diffuser, add an ivory material and set Emission Color to warm white and Strength to 1.3.',
             'குடைக்கும் அடிக்கும் சிவப்பு கொடுக்கவும். ஒளித் தட்டுக்கு கிரீம் நிறம் கொடுத்து Emission Color-ல் வெள்ளையும் Strength 1.3-ம் வைக்கவும்.','Material Properties → Emission')
    if key=='clock':
        step('Color the dial','முகப்பின் நிறம்',
             'Give the case and hands a dark material. Set the dial to ivory, the bezel to gold and the second hand to red.',
             'உடலுக்கும் முட்களுக்கும் அடர் நிறம், முகப்புக்கு கிரீம், வளையத்துக்குத் தங்க நிறம் கொடுக்கவும். வினாடி முள்ளுக்கு சிவப்பு வைக்கவும்.','Material Properties → Base Color')
    step('Check and save','சரிபார்த்து சேமிக்கவும்',
         'Press Z → Material Preview. Compare the result against Full model from the front, side and top. Save your own copy with Ctrl+Shift+S.',
         'Z → Material Preview தேர்வு செய்யவும். முழு வடிவத்துடன் முன், பக்க, மேல் கோணங்களில் ஒப்பிடவும். Ctrl+Shift+S மூலம் தனி கோப்பாகச் சேமிக்கவும்.','Z → Material Preview')
