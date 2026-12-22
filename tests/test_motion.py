import math, unittest
from rookvision.motion import mesh

class MotionTest(unittest.TestCase):
    def test_geometry(self):
        faces=mesh(.5)
        self.assertGreater(len(faces),100)
        self.assertEqual(faces,sorted(faces,key=lambda f:f[0]))
        for z,xy,color in faces:
            self.assertEqual(len(xy),8)
            self.assertTrue(all(math.isfinite(v) for v in [z]+xy))
            self.assertRegex(color,r'^#[0-9a-f]{6}$')
    def test_motion(self):
        self.assertNotEqual(mesh(.3),mesh(.8))
        self.assertNotEqual(mesh(.3),mesh(.3,.2))
    def test_deterministic(self):
        self.assertEqual(mesh(.3),mesh(.3))
