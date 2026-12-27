"""Listens for the sharp click of a snap."""
import time
import numpy as np
import sounddevice as sd

class Mic:
    def __init__(self):
        self.floor, self.click = 0.02, -1e9
        self.stream = sd.InputStream(channels=1, blocksize=512, callback=self._audio)
        self.stream.start()

    def _audio(self, data, *_):
        peak = float(np.abs(data).max())
        if peak > max(0.15, self.floor * 6):
            self.click = time.monotonic()
        else:
            self.floor = 0.95 * self.floor + 0.05 * peak

    def close(self):
        self.stream.close()
