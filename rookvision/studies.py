"""Ordered bilingual Blender exercises. Stage numbers also identify the reference geometry."""
import re
from .beginner import expand
from .simple_studies import SIMPLE

STUDIES={}
def model(key,name,tamil,size,pattern,steps):
    STUDIES[key]=dict(name=name,ta=tamil,size=size,pattern=pattern,steps=[
        dict(stage=i,title=t,heading=h,en=en,ta=ta) for i,t,h,en,ta in steps])

model('mug','Ceramic mug','பீங்கான் கோப்பை','9.2 cm',r'\b(?:mug|coffee cup|tea cup|cup)\b|கோப்பை|கப்|மக்',[
(1,'Shape the foot','அடிப்பகுதி',
'Shift+A → Mesh → Cylinder. In F9 set 64 vertices, Radius 3.28 cm, Depth 0.48 cm. Set Location Z to 0.24 cm. Bevel the outer loops by 0.12 cm.',
'Shift+A → Mesh → Cylinder. F9-ல் 64 vertices, Radius 3.28 cm, Depth 0.48 cm கொடுக்கவும். Location Z-ஐ 0.24 cm ஆக்கவும். ஓரங்களில் 0.12 cm Bevel செய்யவும்.'),
(2,'Build the cup','கோப்பையின் வடிவம்',
'Add another cylinder, radius 4.28 cm, depth 8.82 cm, Z 4.79 cm. Tab → 3. Select the bottom face, S 0.83. Round its edge with Ctrl+B, 4 segments.',
'அடுத்த Cylinder-க்கு Radius 4.28 cm, Depth 8.82 cm, Z 4.79 cm. Tab → 3. கீழ் முகத்தைத் தேர்ந்தெடுத்து S 0.83 அழுத்தவும். Ctrl+B மூலம் 4 segments வைத்து ஓரத்தை வளைக்கவும்.'),
(2,'Hollow the inside','உட்புறக் குழி',
'Select the top face. Press I and type 0.35 cm, then E, Z, −8.2 cm. Scale the inner floor to 0.82. Bevel both lip loops slightly. Look down from above to check that the base is closed.',
'மேல் முகத்தைத் தேர்ந்தெடுத்து I மூலம் 0.35 cm உள்தள்ளவும். E, Z மூலம் 8.2 cm கீழே இறக்கி S 0.82 கொடுக்கவும். வாயின் இரு ஓரங்களையும் சிறிது வளைக்கவும். மேலிருந்து பார்த்து அடியில் துளை இல்லை என உறுதி செய்யவும்.'),
(3,'Add the trim','தங்க வளையம்',
'Tab to Object Mode. Add a Torus, major radius 4.25 cm, minor radius 0.055 cm, Z 8.88 cm. Check that the ring follows the lip without floating.',
'Object Mode-ல் Torus சேர்க்கவும். Major Radius 4.25 cm, Minor Radius 0.055 cm, Z 8.88 cm. வளையம் கோப்பையைச் சுற்றித் தொட்டபடி இருக்க வேண்டும்.'),
(4,'Bend the handle','கைப்பிடி',
'In front view add a Bézier curve. In Edit Mode move its ends to the right wall at Z 7.4 and 2.4 cm. Subdivide twice and pull the middle out to X 6.8 cm. Set Geometry → Bevel → Depth to 0.52 cm. Both ends should enter the wall.',
'Front View-ல் Bézier Curve சேர்க்கவும். Edit Mode-ல் இரு முனைகளையும் வலது சுவரில் Z 7.4, 2.4 cm இடங்களில் வைக்கவும். இருமுறை Subdivide செய்து நடுப்புள்ளிகளை X 6.8 cm வரை இழுக்கவும். Bevel Depth 0.52 cm. இரு முனைகளும் சுவரைத் தொட வேண்டும்.'),
(4,'Glaze and inspect','நிறமும் சரிபார்ப்பும்',
'Shade Smooth. Give the body and grip teal glaze, Roughness 0.18. Assign ivory to the inner faces and gold to the trim. Z → Material Preview. Orbit underneath and check the handle joints.',
'Shade Smooth கொடுத்து உடலுக்கும் கைப்பிடிக்கும் பச்சை கலந்த நீலம், Roughness 0.18 வைக்கவும். உள்ளே கிரீம் நிறம், வளையத்துக்குத் தங்க நிறம் கொடுக்கவும். Z → Material Preview-ல் கைப்பிடி இணைப்புகளைச் சுற்றிப் பார்க்கவும்.')])

model('bottle','Water bottle','தண்ணீர் பாட்டில்','23.3 cm',r'\b(?:bottle|flask|thermos)\b|பாட்டில்|குடுவை',[
(1,'Rubber base','ரப்பர் அடித்தளம்',
'Add a 64-sided cylinder. F9 → Radius 3.38 cm, Depth 0.45 cm. Set Z to 0.225 cm. Round its edges with a Bevel modifier, width 0.16 cm, 4 segments.',
'64 பக்க Cylinder சேர்க்கவும். F9 → Radius 3.38 cm, Depth 0.45 cm. Z 0.225 cm. Bevel Modifier-ல் Width 0.16 cm, 4 segments வைக்கவும்.'),
(2,'Raise the body','உடல்',
'Add a second cylinder, radius 3.61 cm, depth 16 cm, Z 8.3 cm. In Edit Mode select the top face. E, Z up 0.5 cm, then S 0.99. Leave the face selected.',
'மற்றொரு Cylinder சேர்க்கவும். Radius 3.61 cm, Depth 16 cm, Z 8.3 cm. Edit Mode-ல் மேல் முகத்தைத் தேர்வு செய்து E, Z மூலம் 0.5 cm உயர்த்தி S 0.99 கொடுக்கவும்.'),
(2,'Taper the shoulder','குறுகும் தோள் பகுதி',
'Repeat E, Z up 1 cm and S 0.89, then up 1.2 cm and S 0.73. Extrude 0.8 cm straight up. Delete only the top face. Add Solidify, thickness 0.22 cm inward. Check the opening from above.',
'E, Z மூலம் 1 cm உயர்த்தி S 0.89, பிறகு 1.2 cm உயர்த்தி S 0.73 கொடுக்கவும். நேராக 0.8 cm உயர்த்தவும். மேல் முகத்தை மட்டும் நீக்கி Solidify மூலம் உள்ளே 0.22 cm தடிமன் கொடுக்கவும்.'),
(3,'Fit the neck','உலோகக் கழுத்து',
'Add a mesh Circle at Z 19.45 cm, radius 2.28 cm. Tab, A, E, Z up 1.07 cm. Use Solidify for a 0.24 cm wall. Keep the neck open and centered.',
'Z 19.45 cm-ல் Radius 2.28 cm கொண்ட Circle சேர்க்கவும். Tab, A, E, Z மூலம் 1.07 cm உயர்த்தவும். Solidify-ல் 0.24 cm தடிமன் வைக்கவும். நடுவில் துளை இருக்க வேண்டும்.'),
(4,'Seat the cap','மூடி',
'Add a dark seal at Z 20.37 cm, radius 2.27 cm, depth 0.26 cm. Above it add a rounded cylinder, radius 2.38 cm, depth 2.8 cm, Z 21.85 cm. Top it with a thin steel disk.',
'Z 20.37 cm-ல் Radius 2.27 cm, Depth 0.26 cm கொண்ட கருப்பு வளையம் வைக்கவும். மூடிக்கு Radius 2.38 cm, Depth 2.8 cm, Z 21.85 cm. மேலே மெல்லிய உலோகத் தட்டு சேர்க்கவும்.'),
(5,'Repeat the grip','பிடிப்புக்கான கோடுகள்',
'Place one small cylinder at X 2.37 cm, Z 21.845 cm, radius 0.075 cm, depth 1.91 cm. Put the cursor at the world origin. Set Origin → Origin to 3D Cursor. Add an Empty at the origin and rotate it Z 360/56°. Add Array to the small cylinder, Count 56. Disable Relative Offset and set Object Offset to the Empty.',
'X 2.37 cm, Z 21.845 cm-ல் Radius 0.075 cm, Depth 1.91 cm கொண்ட Cylinder வைக்கவும். உலக மையத்தில் 3D Cursor வைக்கவும். Set Origin → Origin to 3D Cursor. அங்கே Empty சேர்த்து Z அச்சில் 360/56° திருப்பவும். சிறிய Cylinder-ல் Array, Count 56 வைக்கவும். Relative Offset அணைத்து Object Offset-ல் அந்த Empty-ஐத் தேர்வு செய்யவும்.'),
(5,'Finish the surfaces','நிறங்களும் ஒளியும்',
'Add a fine steel torus at Z 1.12 cm. Use satin blue on the body and cap, dark rubber at the base and Metallic 0.9 on steel. Inspect the shoulder in Material Preview.',
'Z 1.12 cm-ல் மெல்லிய உலோக Torus வைக்கவும். உடல், மூடிக்கு நீலம், அடியில் கருப்பு, உலோகத்துக்கு Metallic 0.9 கொடுத்து Material Preview-ல் பார்க்கவும்.')])

model('lamp','Desk lamp','மேசை விளக்கு','33.8 cm',r'\b(?:(?:desk|table) )?lamp\b|விளக்கு',[
(1,'Weighted base','அடித்தளம்',
'Add a 96-sided cylinder, radius 8.5 cm, depth 1.6 cm, Z 1.05 cm. Bevel both edges by 0.54 cm. Add a dark felt disk underneath, radius 8.05 cm, depth 0.28 cm.',
'96 பக்க Cylinder-க்கு Radius 8.5 cm, Depth 1.6 cm, Z 1.05 cm கொடுக்கவும். இரு ஓரங்களுக்கும் 0.54 cm Bevel செய்யவும். கீழே Radius 8.05 cm, Depth 0.28 cm கருப்புத் தட்டு சேர்க்கவும்.'),
(2,'Center the stem','நடுத் தண்டு',
'Center a brass collar at Z 2.26 cm, radius 1.9 cm, depth 1 cm. Add a cylinder, radius 0.68 cm and depth 22 cm, at Z 13.5 cm. In top view the two circles should be concentric.',
'Z 2.26 cm-ல் Radius 1.9 cm, Depth 1 cm வளையம் வைக்கவும். தண்டுக்கு Radius 0.68 cm, Depth 22 cm, Z 13.5 cm கொடுக்கவும். மேலிருந்து பார்க்கும்போது மையங்கள் ஒன்றாக இருக்க வேண்டும்.'),
(3,'Socket and switch','இணைப்பும் சுவிட்சும்',
'Add the socket cylinder at Z 23.75 cm, radius 2.2 cm, depth 3.3 cm. On the base add a small round switch at X 4, Y −3, Z 2.25 cm. Give it a dark ring below.',
'Z 23.75 cm-ல் Radius 2.2 cm, Depth 3.3 cm Cylinder வைக்கவும். அடித்தளத்தில் X 4, Y −3, Z 2.25 cm இடத்தில் சிறிய வட்ட சுவிட்சும் அதன் கீழ் கருப்பு வளையமும் சேர்க்கவும்.'),
(4,'Form the dome','விளக்குக் குடை',
'Add a UV Sphere of radius 12 cm at Z 24 cm. S Z 0.78, Ctrl+A → Scale. In front view use Edit Mode and X-Ray to select and delete vertices below the equator. Solidify inward by 0.3 cm.',
'Z 24 cm-ல் Radius 12 cm UV Sphere சேர்த்து S Z 0.78, Ctrl+A → Scale செய்யவும். Front View, Edit Mode, X-Ray-ல் நடுக்கோட்டுக்குக் கீழே உள்ள புள்ளிகளை மட்டும் நீக்கவும். Solidify மூலம் உள்ளே 0.3 cm தடிமன் கொடுக்கவும்.'),
(4,'Roll the lip','குடையின் ஓரம்',
'Add a brass Torus with major radius 11.86 cm and minor radius 0.18 cm at Z 24 cm. Shade Smooth. Look up from below to check the rim all the way around.',
'Z 24 cm-ல் Major Radius 11.86 cm, Minor Radius 0.18 cm கொண்ட பித்தளை Torus வைக்கவும். Shade Smooth செய்து கீழிருந்து முழு ஓரத்தையும் சரிபார்க்கவும்.'),
(5,'Diffuse the light','ஒளி பரவும் தட்டு',
'Flatten a second sphere to 23.5 × 23.5 × 3.5 cm at Z 24 cm. Use warm ivory with Emission Strength 1.3. Add a brass button at Z 33.4 cm. Use red enamel on the dome and base, Roughness 0.24.',
'இரண்டாவது கோளத்தை 23.5 × 23.5 × 3.5 cm அளவுக்கு மாற்றி Z 24 cm-ல் வைக்கவும். கிரீம் நிறம், Emission Strength 1.3 கொடுக்கவும். மேலே Z 33.4 cm-ல் பித்தளை பொத்தான் சேர்க்கவும். குடைக்கும் அடிக்கும் சிவப்பு, Roughness 0.24 வைக்கவும்.')])

model('stool','Oak stool','மர ஸ்டூல்','45 cm',r'\bstool\b|ஸ்டூல்',[
(1,'Round seat','இருக்கை',
'Add a 96-sided cylinder, radius 17 cm, depth 4 cm, Z 43 cm. In Edit Mode inset the top face twice by 3 cm. Lower the center 0.85 cm. Bevel the outer rim 1 cm with 5 segments.',
'Radius 17 cm, Depth 4 cm, Z 43 cm கொண்ட 96 பக்க Cylinder சேர்க்கவும். மேல் முகத்தில் I மூலம் இருமுறை 3 cm Inset செய்து மையத்தை 0.85 cm கீழே இறக்கவும். வெளி ஓரத்தில் 1 cm Bevel, 5 segments வைக்கவும்.'),
(2,'Underseat support','இருக்கையின் கீழ் ஆதாரம்',
'Add a darker wooden support disk, radius 13.6 cm, depth 2.25 cm, Z 40.025 cm. Round the lower rim with Ctrl+B. The top should meet the seat.',
'Radius 13.6 cm, Depth 2.25 cm, Z 40.025 cm கொண்ட அடர் மரத் தட்டு சேர்க்கவும். கீழ் ஓரத்தை Ctrl+B மூலம் வளைக்கவும். மேல்பகுதி இருக்கையைத் தொட வேண்டும்.'),
(3,'Splay one leg','சாய்வான கால்',
'Add a cylinder at X 16.2 cm, Z 20.15 cm, radius 1.55 cm, depth 39.7 cm. In Edit Mode select the top face. S 1.36, then G X −5.8 cm. Leave the foot flat.',
'X 16.2 cm, Z 20.15 cm-ல் Radius 1.55 cm, Depth 39.7 cm Cylinder சேர்க்கவும். Edit Mode-ல் மேல் முகத்தை மட்டும் தேர்வு செய்து S 1.36, பிறகு G X −5.8 cm கொடுக்கவும். பாதம் தட்டையாக இருக்க வேண்டும்.'),
(3,'Space four legs','நான்கு கால்கள்',
'In Object Mode set the pivot to the 3D cursor at the origin. R Z 45. Make three copies, each time using Shift+D, right-click, R Z 90, Enter on the latest leg. Check the square footprint from above. Reset the pivot to Median Point.',
'Object Mode-ல் Origin-இல் உள்ள 3D Cursor-ஐ Pivot ஆக்கவும். R Z 45. Shift+D, வலது கிளிக், R Z 90, Enter என்ற வரிசையை மூன்று முறை செய்யவும். மேலிருந்து சதுரமாக இருப்பதைப் பார்த்து Pivot-ஐ Median Point-க்கு மாற்றவும்.'),
(4,'Fit a footrest','கால் வைக்கும் வளையம்',
'At Z 14 cm add a Torus, major radius 12.85 cm, minor radius 0.81 cm. Use Shade Smooth. Check from below that it intersects all four legs equally.',
'Z 14 cm-ல் Major Radius 12.85 cm, Minor Radius 0.81 cm Torus சேர்க்கவும். Shade Smooth கொடுத்து நான்கு கால்களையும் வளையம் சமமாகத் தொடுகிறதா எனக் கீழிருந்து பார்க்கவும்.'),
(5,'Joinery and wood','மரத்தின் தோற்றம்',
'Add small dark disks under each leg and matching dowels on the seat. Add a fine dark torus around the edge at Z 42.52 cm. For oak, stretch Generated coordinates along Y with Vector Math → Multiply (0.8, 15, 2.5), then Noise → Color Ramp → Base Color.',
'கால்களுக்கு அடியில் சிறிய அடர் தட்டுகளும் இருக்கையில் மர ஆணிகளும் சேர்க்கவும். Z 42.52 cm-ல் மெல்லிய Torus வைக்கவும். மர வரிகளுக்கு Generated → Vector Math → Multiply (0.8, 15, 2.5) → Noise → Color Ramp → Base Color இணைக்கவும்.')])

model('clock','Table clock','மேசைக் கடிகாரம்','17.6 cm',r'\bclock\b|கடிகாரம்',[
(1,'Round case','கடிகார உடல்',
'Add a cylinder, radius 8 cm, depth 5.2 cm. R X 90, set Z to 9 cm. Round both edges with a 0.59 cm bevel. Numpad 1 should show a circle.',
'Radius 8 cm, Depth 5.2 cm Cylinder சேர்த்து R X 90 கொடுக்கவும். Z 9 cm வைக்கவும். இரு ஓரங்களையும் 0.59 cm Bevel செய்யவும். Numpad 1-ல் வட்டமாகத் தெரிய வேண்டும்.'),
(2,'Dial and bezel','முகப்பும் வளையமும்',
'Rotate a thin ivory disk and a gold Torus 90° around X. Center both at Z 9 cm. Disk radius 7.26 cm, depth 0.18 cm, Y −2.57 cm. Torus radii 7.39 and 0.24 cm, Y −2.59 cm.',
'கிரீம் தட்டையும் தங்க Torus-ஐயும் X அச்சில் 90° திருப்பவும். இரண்டிற்கும் Z 9 cm. தட்டுக்கு Radius 7.26 cm, Depth 0.18 cm, Y −2.57 cm. Torus ஆரங்கள் 7.39, 0.24 cm, Y −2.59 cm.'),
(3,'Mark the hours','மணி குறிகள்',
'Place a cube sized 0.25 × 0.075 × 1.02 cm at (0, −2.69, 15.24) cm. Set 3D cursor to (0, 0, 9) cm as pivot. Make 11 copies. Each time use Shift+D, right-click, R Y 30, Enter on the last copy for 12 marks in total.',
'0.25 × 0.075 × 1.02 cm Cube-ஐ (0, −2.69, 15.24) cm-ல் வைக்கவும். (0, 0, 9) cm-ல் 3D Cursor வைத்து Pivot ஆக்கவும். Shift+D, வலது கிளிக், R Y 30, Enter என்ற வரிசையை 11 முறை செய்தால் 12 குறிகள் வரும்.'),
(3,'Fill in the minutes','நிமிடக் குறிகள்',
'Add a smaller mark, 0.08 × 0.075 × 0.34 cm, at (0, −2.69, 15.6) cm. Rotate it 6° around the same Y pivot. Duplicate every 6° three more times. Select those four ticks and repeat the 30° pattern.',
'(0, −2.69, 15.6) cm-ல் 0.08 × 0.075 × 0.34 cm குறி வைக்கவும். அதே Pivot-ல் Y அச்சில் 6° திருப்பவும். மேலும் மூன்று நகல்களை 6° இடைவெளியில் வைக்கவும். இந்த நான்கையும் தேர்வு செய்து 30° முறையை மீண்டும் செய்யவும்.'),
(4,'Layer the hands','முட்கள்',
'Make three narrow boxes pointing up from the pivot, lengths 3.7, 5.5 and 6.1 cm. Use Y positions −2.84, −3 and −3.15 cm. Rotate around Y by −55°, 60° and 157°. Color the long second hand red. Cover the joint with a gold disk.',
'மையத்திலிருந்து மேலே 3.7, 5.5, 6.1 cm நீள முட்கள் அமைக்கவும். Y இடங்கள் −2.84, −3, −3.15 cm. Y அச்சில் முறையே −55°, 60°, 157° திருப்பவும். வினாடி முள்ளுக்கு சிவப்பு கொடுத்து மையத்தில் தங்கத் தட்டு வைக்கவும்.'),
(5,'Feet and finish','கால்களும் நிறமும்',
'Reset to Median Point. Add two brass feet at X ±4 cm, radius 0.68 cm, height 2.73 cm, Z 1.415 cm. Add thin rubber pads, a top button and rear cover. Inspect from the side for gaps between hands and dial.',
'Pivot-ஐ Median Point-க்கு மாற்றவும். X ±4 cm, Z 1.415 cm-ல் Radius 0.68 cm, உயரம் 2.73 cm கொண்ட இரு பித்தளைக் கால்கள் சேர்க்கவும். கீழே ரப்பர், மேலே பொத்தான், பின்புறம் மூடி வைக்கவும். பக்கவாட்டில் முட்கள் உரசாமல் இருப்பதைப் பார்க்கவும்.')])

for key,model_data in STUDIES.items():
    expand(key,model_data)

STUDIES.update(SIMPLE)

def plan(key,ta):
    return [dict(text=r['ta' if ta else 'en'],study=key) for r in STUDIES[key]['steps']]

def match(q):
    hits=[key for key,m in STUDIES.items() if re.search(m['pattern'],q,re.I)]
    return hits[0] if len(hits)==1 else None
