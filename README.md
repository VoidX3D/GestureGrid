# GestureGrid

GestureGrid is a local-first smart-home controller that turns hand gestures into commands for four outputs: **LIGHT**, **FAN**, **LAMP**, and **ALARM**.

A laptop runs MediaPipe hand tracking on a webcam, recognises snaps, pinches, thumbs and taught poses, and sends commands over Wi-Fi to an ESP8266. The ESP8266 creates its own Wi-Fi access point, hosts a phone-friendly dashboard, and switches the outputs. No internet connection or cloud service is required.

## Features

- Gesture control: snap, double/triple pinch, thumb up/down, and teachable custom poses
- Optional microphone check for snaps, with automatic snap-profile learning
- ESP8266-hosted dashboard for phone control and live output status
- Local-only setup: laptop, phone and ESP8266 communicate on the ESP's Wi-Fi
- Hardware-free simulator for testing the dashboard and laptop app
- Live camera preview with FPS, microphone, hold-progress and output feedback
- Bundled MediaPipe gesture-recognition model
- Unit tests for snap detection, gestures and microphone click detection

## Gestures

| Gesture                           | Action                   |
| --------------------------------- | ------------------------ |
| Snap                              | Toggle **LIGHT**         |
| Double pinch (thumb + index)      | Toggle **FAN**           |
| Triple pinch                      | Toggle **LAMP**          |
| Thumb up / thumb down, held 0.8 s | All outputs on / all off |
| Your own pose, held 0.8 s         | Toggle that output       |

### Custom poses

1. Press **1-4** to choose LIGHT, FAN, LAMP or ALARM.
2. Hold the pose while moving slightly until the counter reaches `30/30`.
3. Hold the pose for 0.8 s to trigger the output.
4. Press **C** to clear all taught poses.

Pick poses that differ clearly from each other and from a relaxed hand. Taught poses are saved to `poses.json`.

### Snap detection and learning

- The detector measures the thumb-to-middle-finger gap (`touch`) and the middle-finger-to-thumb-base landing distance (`landing`), normalised by palm size.
- A snap is a quick close followed by a release and landing. Snaps closer than 0.8 s apart are ignored.
- With `--mic`, a sharp snap sound must arrive within 0.45 s of the visual snap.
- Press **L** after a real snap to tune the profile toward your hand; press **X** after a false trigger to make it stricter.
- Calibration is saved to `snap_profile.json`. Delete that file to reset to defaults.

### Keyboard controls

| Key         | Action                                                    |
| ----------- | --------------------------------------------------------- |
| `1`-`4`     | Teach a pose for LIGHT / FAN / LAMP / ALARM               |
| `C`         | Clear all taught poses                                    |
| `L`         | Learn the current snap                                    |
| `X`         | Make the snap detector stricter                           |
| `M`         | Toggle the microphone requirement (when a mic is enabled) |
| `Q` / `Esc` | Quit                                                      |

## Hardware and wiring

- Laptop with a webcam and (optionally) a microphone running Linux
- NodeMCU ESP8266 or compatible board
- Four outputs (LEDs for testing, or relays for real loads)
- Four 220-330 ohm resistors
- Optional 3.3 V active buzzer

![Wiring diagram](wiring.png)

| ESP8266 pin | Output | Notes                                                   |
| ----------- | ------ | ------------------------------------------------------- |
| D1          | LIGHT  | Relay channel: IN to D1, VCC to VIN, GND to GND         |
| D2          | FAN    | LED or relay channel                                    |
| D5          | LAMP   | LED or relay channel                                    |
| D6          | ALARM  | LED or relay channel                                    |
| D7          | Buzzer | Optional active buzzer, positive to D7, negative to GND |

For LED testing, connect each pin through a 220-330 ohm resistor to the LED, then to GND. If a relay channel is active-low, set its entry in `ACTIVE_LOW[]` to `true` in the sketch (the first entry is for LIGHT).

**Safety:** never connect a motor, bulb or mains voltage directly to an ESP8266 pin. Use a suitable relay module; mains wiring should be done by a qualified adult.

## Setup

### 1. Laptop

```bash
sudo apt install python3-venv libportaudio2 v4l-utils
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The gesture model is included at `models/gesture_recognizer.task`. If it is missing, download it:

```bash
wget -P models https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/latest/gesture_recognizer.task
```

### 2. ESP8266 firmware

Edit `WIFI_PASS` (8+ characters) and `PIN` at the top of `firmware/gesturegrid_esp/gesturegrid_esp.ino` before uploading. The defaults are:

- Wi-Fi network: `GestureGrid`
- Wi-Fi password: `snap-light-26`
- Dashboard PIN: `2468`

#### Arduino IDE

1. Add `https://arduino.esp8266.com/stable/package_esp8266com_index.json` under **Preferences > Additional boards manager URLs**.
2. Install the **esp8266** board package.
3. Open `firmware/gesturegrid_esp/gesturegrid_esp.ino`.
4. Select **NodeMCU 1.0 (ESP-12E Module)** and the serial port.
5. Upload.

#### Arduino CLI (alternative)

```bash
arduino-cli config add board_manager.additional_urls https://arduino.esp8266.com/stable/package_esp8266com_index.json
arduino-cli core update-index
arduino-cli core install esp8266:esp8266
arduino-cli compile --fqbn esp8266:esp8266:nodemcuv2 firmware/gesturegrid_esp
arduino-cli upload --fqbn esp8266:esp8266:nodemcuv2 -p /dev/ttyUSB0 firmware/gesturegrid_esp
```

The dashboard page is embedded in `firmware/gesturegrid_esp/dashboard.h`. If you edit `web/dashboard.html`, update `dashboard.h` too.

### 3. Run with the ESP8266

1. Power the ESP8266 and join the **GestureGrid** Wi-Fi from both the laptop and phone.
2. On the phone, open `http://192.168.4.1` and enter the PIN.
3. On the laptop:

```bash
source .venv/bin/activate
python3 main.py --esp 192.168.4.1 --pin 2468
```

### 4. Run without hardware

Start the simulator in one terminal:

```bash
python3 sim_esp.py
```

Then start the laptop app in another terminal:

```bash
python3 main.py --esp 127.0.0.1:8080
```

Open `http://127.0.0.1:8080` for the simulated dashboard (PIN `2468`).

### Exhibition shortcut

`run.sh` activates `.venv`, points at `192.168.4.1`, and filters noisy MediaPipe logs:

```bash
bash run.sh YOUR_PIN
bash run.sh 2468 --mic --mic-device 3
```

On exhibition day: power the ESP, join its Wi-Fi, then run the script. LIGHT = snap, FAN = double pinch, LAMP = triple pinch, ALARM = a pose taught with key `4`.

### QR codes

`make_qr.py` creates `qr_codes.png` with two codes: join the Wi-Fi and open the dashboard.

```bash
python3 make_qr.py YOUR_WIFI_PASSWORD YOUR_PIN
```

The checked-in `qr_codes.png` is an example generated with the script defaults (`ESPSmartHome` / `2468`), so regenerate it to match your sketch credentials.

## Command-line options

| Option           | Meaning                                                                   |
| ---------------- | ------------------------------------------------------------------------- |
| `--esp ADDRESS`  | ESP8266 address, normally `192.168.4.1`; omit to simulate outputs locally |
| `--pin PIN`      | Dashboard PIN, must match the sketch                                      |
| `--camera N`     | Camera index (default `0`)                                                |
| `--mic`          | Require a snap sound before accepting a snap                              |
| `--mic-device N` | Choose an input device and enable the microphone requirement              |
| `--list-mics`    | List audio input devices and exit                                         |

## HTTP API

Every request must include the `X-Pin` header.

| Method | Endpoint           | Description                                      |
| ------ | ------------------ | ------------------------------------------------ |
| `GET`  | `/api/status`      | Returns `{"states":[0,0,0,0],"activeClients":N}` |
| `POST` | `/api/toggle?ch=0` | Toggle output `0`-`3` (LIGHT, FAN, LAMP, ALARM)  |
| `POST` | `/api/all?on=1`    | Turn all outputs on (`1`) or off (`0`)           |

```bash
curl -H 'X-Pin: 2468' http://192.168.4.1/api/status
curl -X POST -H 'X-Pin: 2468' 'http://192.168.4.1/api/toggle?ch=1'
```

`activeClients` is the number of devices connected to the ESP8266's Wi-Fi access point.

## Security notes

- The ESP8266 uses a WPA2 Wi-Fi access point with the password in the sketch. Change the default password before use.
- Traffic is plain HTTP inside the local Wi-Fi network, and the dashboard stores the PIN in browser local storage.
- Five wrong PIN attempts lock the dashboard for 30 seconds.
- Change the default PIN and Wi-Fi password before using the project anywhere public.
- This is a local demo/DIY system, not hardened for untrusted networks or critical devices.

## Project layout

| Path                                           | Purpose                                                           |
| ---------------------------------------------- | ----------------------------------------------------------------- |
| `main.py`                                      | Main loop: camera, gestures, microphone, display and ESP commands |
| `cli.py`                                       | Coloured terminal output                                          |
| `ui.py`                                        | OpenCV window and on-video status chips                           |
| `vision/camera.py`                             | Threaded 1280x720 MJPG camera capture and exposure lock           |
| `vision/recognizer.py`                         | MediaPipe hand landmark and gesture recognizer                    |
| `vision/snap.py`                               | Snap detector and calibration profile                             |
| `vision/gestures.py`                           | Pinch counter, hold detector, pose recorder and smoothing         |
| `vision/mic.py`                                | Snap click detector                                               |
| `devices/device.py`                            | HTTP client for the ESP8266 (or local simulation)                 |
| `web/dashboard.html`                           | Dashboard source                                                  |
| `firmware/gesturegrid_esp/gesturegrid_esp.ino` | ESP8266 Wi-Fi AP, API and output control                          |
| `firmware/gesturegrid_esp/dashboard.h`         | Dashboard embedded in firmware                                    |
| `sim_esp.py`                                   | Local ESP8266 simulator for testing without hardware              |
| `make_qr.py`                                   | Generate QR codes for Wi-Fi and dashboard access                  |
| `run.sh`                                       | Exhibition-day launch helper                                      |
| `tests/`                                       | Unit tests                                                        |
| `Versioning/`                                  | Historical v1 and v2 source snapshots                             |
| `models/gesture_recognizer.task`               | MediaPipe gesture model                                           |

## Tests

```bash
source .venv/bin/activate
python -m unittest discover -s tests -t .
```

If `pytest` is installed, `pytest -q` also runs the same root test suite. `pytest.ini` excludes the historical snapshots under `Versioning/`.

## Versions and git history

The repository keeps each project stage in its own commit:

| Tag        | What it contains                                                                                                                                                                      |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `v1`       | GestureGrid (LED version): snap toggles one light, ESP8266 access point, phone dashboard, optional mic snap check and snap learning                                                   |
| `v2`       | GestureGrid 2 snapshot: four outputs, double/triple pinch, thumbs up/down, taught poses, camera thread, simulator and expanded tests                                                  |
| `v2-final` | Current final release: named outputs (LIGHT/FAN/LAMP/ALARM), improved pinch handling and tests, updated dashboard, wiring diagram, exhibition runner, bundled model and complete docs |

The historical snapshots are also kept in `Versioning/geature_v1` and `Versioning/gesture_v2` for reference.

## Credits and license

- Gesture recognition uses the MediaPipe Gesture Recognizer model from Google's MediaPipe model gallery.
- Project code and documentation are released under the [MIT License](LICENSE).
