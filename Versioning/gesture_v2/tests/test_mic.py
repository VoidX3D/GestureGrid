import unittest
import numpy as np
from vision.mic import ClickDetector

class MicTest(unittest.TestCase):
    def test_click_not_voice(self):
        d, t = ClickDetector(), np.arange(256) / 48000
        d.feed(0.3 * np.sin(2 * np.pi * 200 * t), 1.0)
        self.assertLess(d.click, 0)
        x = np.zeros(256); x[100] = 0.5
        d.feed(x, 2.0)
        self.assertEqual(d.click, 2.0)
