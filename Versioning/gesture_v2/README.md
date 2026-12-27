# GestureGrid 2
Four outputs controlled by gestures and by the ESP-hosted dashboard.

| Gesture | Action |
|---|---|
| Snap | Toggle output 1 |
| Double pinch (thumb + index) | Toggle output 2 |
| Triple pinch | Toggle output 3 |
| Thumb up / down, held 0.8 s | All on / all off |
| Your own pose, held 0.8 s | Toggle that output |

Teach a pose: press 1-4, hold the pose while moving slightly until 30/30. C clears all poses.
Pick poses that differ clearly from each other and from a relaxed hand.
L learns your snap, X makes it stricter.

## Wiring
D1, D2, D5, D6 -> each through its own 220-330 ohm resistor -> LED -> GND.
D7 -> optional small 3.3 V active buzzer (+), buzzer (-) -> GND.
Relay for output 1: IN -> D1, VCC -> VIN, GND -> GND, and set the first ACTIVE_LOW to true.
Never connect a motor or bulb directly to a pin. Mains wiring is for a qualified adult.

## Run
Set WIFI_PASS and PIN in the sketch, upload, join the GestureGrid Wi-Fi, then
`python3 main.py --esp 192.168.4.1 --pin 2468`. Add --mic to require the snap sound.
Laptop setup: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`,
and put gesture_recognizer.task in models/.
No hardware: run `python3 sim_esp.py`, then use `--esp 127.0.0.1:8080`.
QR codes: `python3 make_qr.py PASSWORD PIN`.

## Camera and mic
    sudo apt install v4l-utils libportaudio2
    python3 main.py --list-mics
    python3 main.py --mic --mic-device NUMBER
"cam" is the camera rate, "ai" is how often recognition runs. The mic bar should jump when you
snap; press M to switch the sound requirement off.
