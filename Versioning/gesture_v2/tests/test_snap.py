import tempfile, unittest
from pathlib import Path
from vision.snap import SnapDetector

def hand(thumb, middle):
    p = [(0, 0)] * 21
    p[9], p[2], p[4], p[12] = (0, -100), (-40, -40), thumb, middle
    return p

TOUCH = hand((-30, -130), (-20, -140))
DONE = hand((-90, -100), (-20, -60))
OPEN = hand((-90, -60), (0, -200))

class SnapTest(unittest.TestCase):
    def setUp(self):
        self.d = SnapDetector(Path(tempfile.mkdtemp()) / "p.json")
        self.d.update(TOUCH, 0)
        self.d.update(TOUCH, 0.1)

    def test_snap_once(self):
        self.assertTrue(self.d.update(DONE, 0.15))
        self.assertFalse(self.d.update(DONE, 0.2))

    def test_opening_hand_is_not_a_snap(self):
        self.assertFalse(self.d.update(OPEN, 0.15))

    def test_learning_saves_profile(self):
        self.d.update(DONE, 0.15)
        self.assertTrue(self.d.learn(0.2))
        self.assertTrue(self.d.path.exists())
