"""Light state: simulated, or on the ESP8266."""
import threading, time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

class Light:
    def __init__(self, esp=None, pin=""):
        self.url, self.pin = f"http://{esp}" if esp else None, pin
        self.on, self.error = False, "CONNECTING" if esp else ""
        if esp:
            threading.Thread(target=self._watch, daemon=True).start()

    def _request(self, action):
        try:
            req = Request(f"{self.url}/api/{action}", headers={"X-Pin": self.pin},
                          method="GET" if action == "status" else "POST")
            with urlopen(req, timeout=2) as r:
                self.on = b'"lightOn":true' in r.read().replace(b" ", b"")
            self.error = ""
        except HTTPError:
            self.error = "WRONG PIN / LOCKED"
        except OSError:
            self.error = "ESP OFFLINE"

    def _watch(self):
        while True:
            self._request("status")
            time.sleep(2 if not self.error else 5)

    def toggle(self):
        if self.url:   # in the background so the camera never freezes
            threading.Thread(target=self._request, args=("light/toggle",), daemon=True).start()
        else:
            self.on = not self.on
