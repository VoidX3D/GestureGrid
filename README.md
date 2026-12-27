# GestureGrid (LED version)

Snap your fingers to switch a light on and off, or use the buttons on your phone.
Everything runs locally: no internet or cloud once installed.

## How it works

    Webcam -> Laptop (finds your hand, detects a snap) --Wi-Fi--> ESP8266 -> LED
    Phone browser -----------------------------------------Wi-Fi----^

- The **ESP8266** creates its own Wi-Fi, hosts the dashboard and holds the real light state.
- The **laptop** watches the camera and tells the ESP to toggle.
- The **phone** works even when the laptop is off.

### Snap detection
A pretrained MediaPipe model finds 21 points on one hand. The video is processed on the laptop.
Two distances are measured, divided by your palm size so distance from the camera matters less:

- **gap**: thumb tip to middle fingertip
- **landing**: middle fingertip to the base of the thumb

A snap is:
1. Gap below 0.35 (fingers pressed) for at least 0.05 s. The screen shows READY.
2. Within 0.35 s, gap above 0.6 and landing below 0.75 (finger hit the palm).

Snaps closer than 0.8 s apart are ignored. These are starting values that learning changes.

### Learning
- **L** just after a real snap moves the values toward how your snap looked.
- **X** after a false trigger makes them stricter.
- Changes are limited to safe ranges and saved in `snap_profile.json`. Delete it to reset.
- This adjusts three numbers; it does not retrain the AI model.

### Microphone (optional, `--mic`)
A snap counts only if a sharp sound is heard within 0.35 s. Confirmed snaps are learned
automatically. Other sharp noises can also count as the sound.

## Parts
- Laptop with Linux, a webcam and (optionally) a microphone
- NodeMCU ESP8266 and a data USB cable
- LED and a 220-330 ohm resistor

## Wiring
D1 -> resistor -> LED long leg. LED short leg -> GND.

## Setup

### Laptop (while you have internet)
    sudo apt install libportaudio2 python3-venv
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    wget -P models https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/latest/gesture_recognizer.task

### ESP8266
1. In Arduino IDE, add `https://arduino.esp8266.com/stable/package_esp8266com_index.json`
   under Preferences > Additional boards, then install **esp8266**.
2. Open `firmware/gesturegrid_esp/gesturegrid_esp.ino`. Change `WIFI_PASS` and `PIN`.
3. Choose board **NodeMCU 1.0** and your port, then Upload.

## Using it
1. Power the ESP. Join **GestureGrid** Wi-Fi on the laptop and phone
   (default password `snap-light-26`). Stay connected despite "no internet".
2. Phone: open `http://192.168.4.1` and enter the PIN (default `2468`).
3. Laptop, in the project folder:

        source .venv/bin/activate
        python3 main.py --esp 192.168.4.1 --pin 2468

4. Show one hand, press thumb and middle finger until READY, then snap.

| Option | Meaning |
|---|---|
| `--esp ADDRESS` | ESP to control. Without it, the light is only simulated on screen |
| `--pin PIN` | Must match the sketch |
| `--mic` | Also require the snap sound |
| `--camera 1` | Use another camera |

Keys: **L** learn, **X** wrong trigger, **Q** or **Esc** quit.

### Without hardware
    python3 sim_esp.py                          # terminal 1, then open http://127.0.0.1:8080
    python3 main.py --esp 127.0.0.1:8080        # terminal 2
The simulator uses PIN 2468 and has no lockout.

## Files
| File | Job |
|---|---|
| `main.py` | Camera loop and on-screen labels |
| `vision/recognizer.py` | Finds the hand |
| `vision/snap.py` | Detects and learns snaps |
| `vision/mic.py` | Listens for the click |
| `devices/device.py` | Talks to the ESP in the background |
| `ui.py` | Dark camera window |
| `web/dashboard.html` | Page used by the simulator |
| `firmware/.../dashboard.h` | Same page, stored on the ESP |
| `firmware/.../gesturegrid_esp.ino` | Wi-Fi, PIN check, light control |
| `sim_esp.py` | Pretend ESP |
| `tests/test_snap.py` | Snap tests |

If you edit the page, change both `dashboard.html` and `dashboard.h`.

## API
Every request needs the header `X-Pin`.

| Request | Action |
|---|---|
| `GET /api/status` | Light state and number of devices on the Wi-Fi |
| `POST /api/light/on` | On |
| `POST /api/light/off` | Off |
| `POST /api/light/toggle` | Switch over |

The laptop checks status about every 2 s, the phone every 1 s.

## Security
- Wi-Fi password plus PIN. Five wrong PINs lock everyone out for 30 s.
- Traffic is plain HTTP inside the password-protected Wi-Fi, and the phone remembers the PIN.
  Good for a demo, not for protecting anything important.

## Troubleshooting
| Problem | Try |
|---|---|
| No GestureGrid Wi-Fi | Check power and that the upload finished |
| Page will not load | Turn mobile data off; type `http://` in full |
| ESP OFFLINE | Join the laptop to GestureGrid |
| WRONG PIN / LOCKED | Check `--pin`; close other wrong-PIN pages, wait 30 s |
| Snaps missed | Good light, palm to camera, press L after each miss |
| False triggers | Press X, or delete `snap_profile.json` |
| Upload permission denied | `sudo usermod -a -G dialout $USER`, then log out and in |

## Tests
    python3 -m unittest tests.test_snap

## QR codes
    python3 make_qr.py YOUR_WIFI_PASSWORD YOUR_PIN
Print `qr_codes.png`. Scan 1 to join the Wi-Fi, then 2 to open the controls.
Anyone who can scan these can control the light.
