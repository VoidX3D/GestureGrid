import tempfile, unittest
from pathlib import Path
from vision.gestures import Pinch, Hold, Poses, shape

def hand(index):
    p = [(0, 0)] * 21
    p[5], p[17], p[9], p[4], p[8], p[12] = (20, -90), (-40, -80), (0, -100), (-40, -80), index, (20, -200)
    return p

SHUT, OPEN = hand((-35, -85)), hand((0, -190))

class GestureTest(unittest.TestCase):
    def test_pinch_count(self):
        for n in (2, 3):
            d, t, out = Pinch(), 0.0, []
            for _ in range(n):
                out += [d.update(SHUT, t), d.update(OPEN, t + 0.1)]
                t += 0.25
            out.append(d.update(OPEN, t + 0.7))
            self.assertEqual([x for x in out if x], [n])

    def test_hold_fires_once(self):
        h = Hold()
        self.assertEqual([h.update("1", t) for t in (0, 0.9, 1.5)], [None, "1", None])

    def test_taught_pose(self):
        p = Poses(Path(tempfile.mkdtemp()) / "p.json")
        p.save("2", [shape(OPEN)])
        self.assertEqual(p.match(OPEN), "2")
        self.assertIsNone(p.match([(x * 3, y) if i % 2 else (x, y - 80) for i, (x, y) in enumerate(OPEN)]))
