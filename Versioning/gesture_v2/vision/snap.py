"""Snap detector that learns your own snap and saves it."""
import json, math
from collections import deque
from pathlib import Path

PROFILE = Path(__file__).resolve().parents[1] / "snap_profile.json"
LIMITS = {"touch": (0.2, 0.6), "release": (0.4, 0.9), "landing": (0.5, 1.1)}

class SnapDetector:
    def __init__(self, path=PROFILE):
        self.path, self.t = path, {"touch": 0.35, "release": 0.6, "landing": 0.75}
        try:
            self.t.update(json.loads(path.read_text()))
        except (OSError, ValueError):
            pass
        self.history = deque(maxlen=30)   # (time, gap, landing)
        self.touch = self.armed = None
        self.last, self.gap, self.landing = -1e9, 0.0, 0.0

    def reset(self):
        self.touch = self.armed = None

    def update(self, p, now):
        size = math.dist(p[0], p[9]) or 1
        self.gap = math.dist(p[4], p[12]) / size
        self.landing = math.dist(p[12], p[2]) / size
        self.history.append((now, self.gap, self.landing))
        if self.gap < self.t["touch"]:
            self.touch = now if self.touch is None else self.touch
            if now - self.touch >= 0.05:
                self.armed = now
            return False
        self.touch = None
        if self.armed is None:
            return False
        if now - self.armed > 0.35:
            self.armed = None
        elif self.gap > self.t["release"] and self.landing < self.t["landing"]:
            self.armed = None
            if now - self.last > 0.8:
                self.last = now
                return True
        return False

    def _move(self, key, target):
        low, high = LIMITS[key]
        self.t[key] = min(high, max(low, 0.7 * self.t[key] + 0.3 * target))

    def learn(self, now):
        """Call right after a real snap: adapt to how it looked."""
        recent = [h for h in self.history if now - h[0] < 1.0]
        if not recent:
            return False
        start = min(range(len(recent)), key=lambda i: recent[i][1])
        after = recent[start:]
        low, high = recent[start][1], max(h[1] for h in after)
        if high - low < 0.3:
            return False                  # fingers never separated
        self._move("touch", low * 1.6)
        self._move("release", high * 0.75)
        self._move("landing", min(h[2] for h in after) * 1.25)
        self.path.write_text(json.dumps(self.t))
        return True

    def reject(self):
        """Call after a false trigger: become stricter."""
        self._move("touch", self.t["touch"] * 0.8)
        self._move("release", self.t["release"] * 1.2)
        self._move("landing", self.t["landing"] * 0.8)
        self.path.write_text(json.dumps(self.t))
