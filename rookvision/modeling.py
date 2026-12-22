"""Hand-authored Blender practice cards for retrieval and on-screen guidance."""
import re

CARDS = [
    (r'\b(crate|wooden box)\b|மரப்பெட்டி', 'Slatted crate', [
        ('Start with a cube at the origin. N > Item > Dimensions = 2, 0.10, 0.42. Ctrl+A > Scale. This is one board. Set Location Y to -0.95 and Z to 0.21.', 'Cube சேர்த்து Dimensions 2, 0.10, 0.42 வைக்கவும். Ctrl+A > Scale அழுத்தி Location Y -0.95, Z 0.21 அமைக்கவும்.'),
        ('Modifiers > Array. Set Count 4, Relative Offset X 0 and Z 1.10. Add a Bevel of 0.015 with 2 segments. Shift+D Y 1.9 copies this wall to the back.', 'Array modifier-ல் Count 4, Relative Offset X 0, Z 1.10. Bevel 0.015, Segments 2 வைக்கவும். Shift+D Y 1.9 மூலம் பின்புறத்தை உருவாக்கவும்.'),
        ('Duplicate one wall, rotate Z by 90°, scale local X by 0.9 (S X X 0.9) and set Location X 0.95, Y 0. Shift+D X -1.9 closes the other side.', 'ஒரு சுவரை நகலெடுத்து R Z 90, S X X 0.9 செய்யவும். Location X 0.95, Y 0 வைக்கவும். Shift+D X -1.9 செய்யவும்.'),
        ('Add a cube floor measuring 1.8, 1.8, 0.10 centered at Z 0.05. Inspect from above with Numpad 7. Assign a brown material with roughness 0.6.', 'அடியில் 1.8, 1.8, 0.10 அளவில் Cube சேர்த்து Z 0.05 வைக்கவும். Numpad 7 மூலம் சரிபார்த்து பழுப்பு நிற material கொடுக்கவும்.')]),
    (r'\b(normals?|face orientation|inside out)\b', 'Face orientation', [
        ('Enable Viewport Overlays > Face Orientation. Inspect the outside of a closed mesh for unexpected red faces.', 'Viewport Overlays > Face Orientation இயக்கி மூடிய வடிவத்தின் வெளியில் சிவப்பு முகங்கள் உள்ளதா பாருங்கள்.'),
        ('On a copy, enter Edit Mode, A then Shift+N for Recalculate Outside. With an open surface, select only the wrong faces and use Alt+N > Flip if needed.', 'நகலில் Edit Mode > A > Shift+N அழுத்தவும். திறந்த மேற்பரப்பில் தவறான முகங்களை மட்டும் தேர்வு செய்து Alt+N > Flip செய்யவும்.'),
        ('Orbit the model. If shading is still broken, check for internal faces and negative scale using ROOK > Inspect active mesh.', 'மாதிரியைச் சுற்றிப் பார்க்கவும். ROOK > Inspect active mesh மூலம் scale மற்றும் edges சரிபார்க்கவும்.')]),
    (r'\b(house|cottage|cabin)\b', 'Gabled house', [
        ('Start with a cube, S Y 1.5, then Ctrl+A > Scale. Enter Edit Mode.', 'Cube சேர்த்து S Y 1.5 அழுத்தவும். Ctrl+A > Scale செய்து Edit Mode செல்லவும்.'),
        ('Ctrl+R over the top front horizontal edge. Click then right-click to center the cut. Press 2, deselect, and select only the new middle edge on the roof.', 'மேல் முன் விளிம்பில் Ctrl+R செய்து click, பிறகு right-click செய்யவும். 2 அழுத்தி கூரையின் புதிய நடு edge மட்டும் தேர்வு செய்யவும்.'),
        ('G Z 0.8 makes the ridge. Check the triangular silhouette from the front. Return to Object Mode and use flattened cubes for door and window frames.', 'G Z 0.8 மூலம் கூரையை உயர்த்தவும். முன்புறம் சரிபார்த்து Object Mode-ல் மெல்லிய cubes மூலம் கதவு, ஜன்னல் சேர்க்கவும்.')]),
    (r'\b(helmet|mask)\b', 'Symmetrical shell', [
        ('Start with a UV sphere. In front view enter Edit Mode, Alt+Z for X-Ray. Select the bottom third with B and remove those vertices on this new sphere.', 'UV Sphere சேர்த்து முன்புறம் Edit Mode-ல் Alt+Z அழுத்தவும். கீழ் மூன்றில் ஒரு பகுதியை B மூலம் தேர்வு செய்து அந்த vertices நீக்கவும்.'),
        ('Turn off X-Ray. Use face select to open a visor on the front only. Use proportional editing (O) and G to adjust the silhouette in side view.', 'X-Ray அணைத்து முன்புறத்தில் மட்டும் visor திறப்பை உருவாக்கவும். O மற்றும் G மூலம் பக்கவாட்டை மாற்றவும்.'),
        ('Add Solidify with inward thickness about 3% of the radius and a small Bevel. Inspect the rim and opening from below.', 'Solidify thickness ஆரத்தின் 3% உள்ளே வைத்து சிறிய Bevel சேர்க்கவும். கீழிருந்து விளிம்பைப் பார்க்கவும்.')]),
    (r'\b(mug|cup|coffee mug)\b|கோப்பை', 'Ceramic mug', [
        ('Object Mode > Shift+A > Mesh > Cylinder. Set 48 vertices in F9. Scale Z by 1.15, then Ctrl+A > Scale.', 'Shift+A > Mesh > Cylinder சேர்க்கவும். F9-ல் 48 vertices வைக்கவும். S Z 1.15 செய்து Ctrl+A > Scale அழுத்தவும்.'),
        ('Tab > 3 for face selection. Select only the top face. I 0.10 makes the rim. E Z -2.15 leaves a 0.15 base.', 'Tab > 3 அழுத்தி மேல் முகத்தை மட்டும் தேர்வு செய்யவும். I 0.10 பிறகு E Z -2.15 கொடுத்தால் அடியில் 0.15 இருக்கும்.'),
        ('Object Mode > Shift+A > Curve > Bezier. In front view shape a C on the side. Curve Data > Geometry > Bevel > Depth 0.10. Place both ends inside the wall.', 'Object Mode-ல் Bezier Curve சேர்த்து முன்புறப் பார்வையில் C போல வளைக்கவும். Bevel Depth 0.10 வைத்து இரு முனைகளையும் சுவருக்குள் வைக்கவும்.'),
        ('On the cup add Bevel, Amount 0.025, Segments 3. Inspect the rim in side view. The handle remains a separate editable curve.', 'கோப்பையில் Bevel Amount 0.025, Segments 3 வைக்கவும். பக்கவாட்டில் விளிம்பைப் பாருங்கள். கைப்பிடியைத் தனியாக மாற்றலாம்.')]),
    (r'\b(bottle|flask|vase)\b|பாட்டில்', 'Bottle profile', [
        ('Add a 32-sided cylinder. In Edit Mode select only its top face. E Z 0.4 then S 0.4 creates a shoulder.', '32 பக்க Cylinder சேர்க்கவும். Edit Mode-ல் மேல் முகத்தை மட்டும் தேர்வு செய்து E Z 0.4 பிறகு S 0.4 அழுத்தவும்.'),
        ('E Z 0.6 builds the neck. E Z 0.08 then S 1.12 makes a lip. Delete only the top face using X > Only Faces.', 'E Z 0.6 மூலம் கழுத்து உருவாக்கவும். E Z 0.08 பிறகு S 1.12 செய்யவும். X > Only Faces மூலம் மேல் முகத்தை மட்டும் நீக்கவும்.'),
        ('In Object Mode add Solidify, thickness 0.04 inward. Enable Even Thickness. Follow with a small Bevel. Check the neck for overlaps.', 'Object Mode-ல் Solidify thickness 0.04 உள்ளே அமைக்கவும். Even Thickness மற்றும் சிறிய Bevel சேர்த்து கழுத்துப் பகுதியைச் சரிபார்க்கவும்.')]),
    (r'\b(chair|stool|table)\b|நாற்காலி|மேசை', 'Furniture blockout', [
        ('Add a cube for the seat or tabletop. N > Item > Dimensions = 2, 2, 0.16. Set Location Z to 2. Ctrl+A > Scale.', 'Cube சேர்த்து N > Item > Dimensions-ல் 2, 2, 0.16 வைக்கவும். Location Z 2 அமைத்து Ctrl+A > Scale செய்யவும்.'),
        ('Add a leg cube with dimensions 0.16, 0.16, 1.92 at (0.8, 0.8, 0.96). Apply its scale. Shift+D X -1.6 duplicates the other leg.', 'காலுக்கு 0.16, 0.16, 1.92 அளவில் Cube சேர்க்கவும். இடம் (0.8, 0.8, 0.96). Scale apply செய்து Shift+D X -1.6 அழுத்தவும்.'),
        ('Select both legs. Shift+D Y -1.6 creates the rear pair. For a chair add a vertical back panel over one pair. Check ground contact with Numpad 1.', 'இரண்டு கால்களையும் தேர்வு செய்து Shift+D Y -1.6 அழுத்தவும். நாற்காலிக்கு பின்புறப் பலகை சேர்க்கவும். Numpad 1 மூலம் தரையைச் சரிபார்க்கவும்.')]),
    (r'\b(bevel|chamfer|rounded edges)\b|பெவல்', 'Clean bevels', [
        ('Select the mesh. N > Item > Scale. For uneven scale on a simple unrigged object, apply Ctrl+A > Scale in Object Mode on a copy.', 'Mesh தேர்வு செய்து N > Item > Scale பார்க்கவும். Scale சீராக இல்லையெனில் rig இல்லாத நகலில் Object Mode > Ctrl+A > Scale செய்யவும்.'),
        ('Modifiers (wrench) > Add Modifier > Bevel. Try 3 segments and Amount about 1% of the smallest dimension. Enable Clamp Overlap.', 'Modifiers > Add Modifier > Bevel சேர்க்கவும். Segments 3, Amount சிறிய அளவின் 1% வைத்து Clamp Overlap தேர்வு செய்யவும்.'),
        ('Use Angle to spare flat seams. If one corner pinches, check short edges and coincident vertices there before increasing the width.', 'Angle பயன்படுத்தவும். மூலை சுருங்கினால் அங்குள்ள சிறிய edges மற்றும் ஒரே இடத்தில் உள்ள vertices-ஐச் சரிபார்க்கவும்.')]),
    (r'\b(retopo\w*|topology|edge flow|pinching)\b', 'Retopology', [
        ('Keep the sculpt intact. Add a plane as a new object, enter Edit Mode and align one quad over the surface.', 'Sculpt-ஐ மாற்றாமல் தனியாக Plane சேர்க்கவும். Edit Mode-ல் ஒரு quad-ஐ மேற்பரப்பில் வைக்கவும்.'),
        ('Enable face snapping and project onto the sculpt. Extrude boundary edges in strips. Use a Shrinkwrap modifier targeting the sculpt with a small positive offset.', 'Face snapping இயக்கி edges-ஐ extrude செய்யவும். Shrinkwrap target-ல் sculpt தேர்வு செய்து சிறிய positive offset வைக்கவும்.'),
        ('Route closed loops around bending areas. Keep poles off creases. Test a temporary subdivision level and inspect the silhouette.', 'வளையும் இடங்களில் சுற்றி loops உருவாக்கவும். மடிப்புகளில் poles தவிர்க்கவும். Subdivision வைத்து வெளிப்புற வடிவத்தைச் சரிபார்க்கவும்.')])
]


def card(question, tamil=False):
    for pattern, title, rows in CARDS:
        if re.search(pattern, question, re.I):
            return title, '\n'.join(f'{i}. {row[int(bool(tamil))]}' for i,row in enumerate(rows,1))
    return '', ''

