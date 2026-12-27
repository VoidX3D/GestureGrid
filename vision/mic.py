"""Hears the sharp click of a snap."""
import time
import numpy as np

class ClickDetector:
    def __init__(self):
        self.floor, self.level, self.click = 0.01, 0.0, -1e9

    def feed(self, samples, now):
        # differences between samples keep sharp clicks and suppress voices
        peak = float(np.abs(np.diff(samples)).max())
        self.level = max(peak, self.level * 0.9)
        if peak > max(0.08, self.floor * 5):
            self.click = now
        else:
            self.floor = 0.97 * self.floor + 0.03 * peak

class Mic(ClickDetector):
    def __init__(self, device=None):
        super().__init__()
        import sounddevice as sd
        self.name = sd.query_devices(device, "input")["name"]
        self.stream = sd.InputStream(device=device, channels=1, blocksize=256, latency="low",
                                     callback=lambda data, *_: self.feed(data[:, 0], time.monotonic()))
        self.stream.start()

    def close(self):
        self.stream.close()
