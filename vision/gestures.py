"""Pinch counting, held gestures, taught poses and smoothing."""
import json, math
from pathlib import Path

POSES = Path(__file__).resolve().parents[1] / "poses.json"

class Smoother:
    """Steady when the hand is still, quick when it moves."""
    def __init__(self):
        self.p = None

    def __call__(self, pts):
        if self.p is None:
            self.p = pts
        size = math.dist(pts[0], pts[9]) or 1
        out = []
        for (x, y), (px, py) in zip(pts, self.p):
            a = min(1.0, 0.35 + 4 * math.dist((x, y), (px, py)) / size)
            out.append((px + a * (x - px), py + a * (y - py)))
        self.p = out
        return out

class Pinch:
    """Counts thumb+index pinches. Returns 2 or 3 once the series ends."""
    def __init__(self):
        self.closed, self.count, self.last, self.seen = False, 0, 0.0, 0.0

    def update(self, p, now):
        if p:
            self.seen = now
            # two palm measurements, so a tilted hand still works
            size = max(math.dist(p[0], p[9]), 1.2 * math.dist(p[5], p[17])) or 1
            index, middle = math.dist(p[4], p[8]) / size, math.dist(p[4], p[12]) / size
            if not self.closed and index < 0.3 and middle - index > 0.25:
                self.closed, self.count, self.last = True, self.count + 1, now
            elif self.closed and index > 0.42:
                self.closed, self.last = False, now
        elif now - self.seen > 0.3:      # forgive a few lost frames
            self.closed, self.count = False, 0
        if self.count and not self.closed and (self.count >= 3 or now - self.last > 0.6):
            n, self.count = self.count, 0
            return min(n, 3) if n > 1 else None

class Hold:
    """Fires once when the same label is held long enough."""
    def __init__(self, seconds=0.8):
        self.seconds, self.label, self.since, self.done = seconds, None, 0.0, False
        self.progress = 0.0

    def update(self, label, now):
        if label != self.label:
            self.label, self.since, self.done = label, now, False
        self.progress = min(1.0, (now - self.since) / self.seconds) if label and not self.done else 0.0
        if self.progress >= 1:
            self.done = True
            return label

def shape(p):
    size = math.dist(p[0], p[9]) or 1
    return [((x - p[0][0]) / size, (y - p[0][1]) / size) for x, y in p]

class Poses:
    """Nearest-neighbour matcher for poses you record yourself."""
    def __init__(self, path=POSES):
        self.path, self.data = path, {}
        try:
            self.data = json.loads(path.read_text())
        except (OSError, ValueError):
            pass

    def save(self, key, samples):
        if samples is None:
            self.data = {}
        else:
            self.data[key] = samples
        self.path.write_text(json.dumps(self.data))

    def match(self, p):
        s, best, found = shape(p), 0.18, None
        for key, samples in self.data.items():
            for sample in samples:
                d = sum(map(math.dist, s, sample)) / len(s)
                if d < best:
                    best, found = d, key
        return found
