"""Light state: simulated, or on the ESP8266."""
import json, threading, time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

class Light:
    def __init__(self, esp=None, pin=""):
        self.url, self.pin = f"http://{esp}" if esp else None, pin
        self.states, self.error = [False] * 4, "CONNECTING" if esp else ""
        if esp:
            threading.Thread(target=self._watch, daemon=True).start()

    def _request(self, action):
        try:
            req = Request(f"{self.url}/api/{action}", headers={"X-Pin": self.pin},
                          method="GET" if action == "status" else "POST")
            with urlopen(req, timeout=2) as r:
                self.states = [bool(v) for v in json.load(r)["states"]]
            self.error = ""
        except HTTPError:
            self.error = "WRONG PIN / LOCKED"
        except OSError:
            self.error = "ESP OFFLINE"

    def _watch(self):
        while True:
            self._request("status")
            time.sleep(2 if not self.error else 5)

    def _send(self, action):   # in the background so the camera never freezes
        threading.Thread(target=self._request, args=(action,), daemon=True).start()

    def toggle(self, ch):
        if self.url:
            self._send(f"toggle?ch={ch}")
        else:
            self.states[ch] = not self.states[ch]

    def set_all(self, on):
        if self.url:
            self._send(f"all?on={int(on)}")
        else:
            self.states = [on] * 4
