"""GestureGrid. Keys: M mic on/off, 1-4 teach a pose, C clear poses, L learn snap, X wrong snap, Q quit."""
import argparse, time
import cv2
import cli
import ui
from vision.camera import Camera
from devices.device import Light
from vision.recognizer import Recognizer
from vision.snap import SnapDetector
from vision.gestures import Smoother, Pinch, Hold, Poses, shape

NAMES = ["LIGHT", "FAN", "LAMP", "ALARM"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--esp", help="ESP address, normally 192.168.4.1")
    ap.add_argument("--pin", default="2468")
    ap.add_argument("--mic", action="store_true", help="snaps also need the sound")
    ap.add_argument("--mic-device", type=int, help="number from --list-mics")
    ap.add_argument("--list-mics", action="store_true")
    ap.add_argument("--camera", type=int, default=0)
    args = ap.parse_args()
    if args.list_mics:
        import sounddevice
        print(sounddevice.query_devices())
        return
    cli.banner()
    recognizer = Recognizer(hands=1)
    cli.status("Model", True, "loaded")
    cam = Camera(args.camera)
    cli.status("Camera", cam.size == (1280, 720), f"{cam.size[0]}x{cam.size[1]}")
    cli.status("Exposure", cam.locked, "steady 30 fps" if cam.locked else "run: sudo apt install v4l-utils")
    mic = None
    if args.mic or args.mic_device is not None:
        try:
            from vision.mic import Mic
            mic = Mic(args.mic_device)
            cli.status("Mic", True, mic.name)
        except Exception as e:   # keep running with the camera only
            cli.status("Mic", False, f"off: {e}")
    use_mic = mic is not None
    light, snap = Light(args.esp, args.pin), SnapDetector()
    cli.status("Output", True, args.esp or "simulated")
    print(cli.paint("90", "  Click the video window, then press Q to quit.\n"))
    seen, ai_fps, last_error = 0.0, 0.0, ""
    prev = time.monotonic()
    shown = list(light.states)
    smooth, pinch, hold, poses = Smoother(), Pinch(), Hold(), Poses()
    record, samples, pending = None, [], None
    note, until = "", 0.0
    ui.open_window("GestureGrid")
    try:
        while True:
            if cam.stamp == seen:          # wait for a new frame
                time.sleep(0.005)          # not waitKey: that would swallow key presses
                if time.monotonic() - cam.stamp < 1:
                    continue
            if cam.frame is None:
                continue
            seen, stamp = cam.stamp, cam.stamp
            frame = cv2.flip(cam.frame, 1)
            hands = recognizer.read(frame)
            now = time.monotonic()
            ai_fps, prev = 0.9 * ai_fps + 0.1 / max(now - prev, 1e-3), now
            label, count, pts = None, None, None

            def say(text):
                nonlocal note, until
                note, until = text, now + 1.5
                cli.event(text)

            if hands:
                name, score, raw = hands[0]
                pts = smooth(raw)
                if record:
                    samples.append(shape(pts))
                    if len(samples) >= 30:
                        poses.save(record, samples)
                        say(f"POSE {record} SAVED")
                        record, samples = None, []
                else:
                    if snap.update(raw, now):
                        pending = stamp
                    before = pinch.count
                    count = pinch.update(raw, now)
                    if pinch.count > before:
                        say(f"PINCH {pinch.count}")
                    custom = poses.match(pts)
                    if pinch.closed or snap.armed is not None:
                        label = None
                    elif custom:
                        label = custom
                    elif score > 0.65 and name in ("Thumb_Up", "Thumb_Down"):
                        label = name
            else:
                smooth.p = None
                snap.reset()
                count = pinch.update(None, now)

            if pending is not None:
                heard = use_mic and abs(mic.click - pending) < 0.45
                if heard or not use_mic:
                    if heard:
                        snap.learn(now)
                    light.toggle(0)
                    say("SNAP -> LIGHT")
                    pending = None
                elif now - pending > 0.45:
                    say("SNAP SEEN, NOT HEARD")
                    pending = None
            if count:
                light.toggle(count - 1)
                say(f"{'DOUBLE' if count == 2 else 'TRIPLE'} PINCH -> {NAMES[count - 1]}")
            fired = hold.update(label, now)
            if fired in ("Thumb_Up", "Thumb_Down"):
                light.set_all(fired == "Thumb_Up")
                say("ALL ON" if fired == "Thumb_Up" else "ALL OFF")
            elif fired:
                light.toggle(int(fired) - 1)
                say(f"POSE -> {NAMES[int(fired) - 1]}")

            for x, y in pts or []:
                cv2.circle(frame, (int(x), int(y)), 3, ui.MINT, -1, cv2.LINE_AA)
            view = ui.fit(frame, "GestureGrid")
            if light.error != last_error:
                last_error = light.error
                cli.event(last_error or "ESP CONNECTED")
            mic_text = f"MIC {'|' * min(12, int(mic.level * 60))}" if use_mic else "MIC OFF"
            ui.chip(view, f"cam {cam.fps:.0f}  ai {ai_fps:.0f} fps   {mic_text}", "tr", ui.MUTED, 0.5)
            current = list(light.states)
            for i, on in enumerate(current):     # includes phone changes
                if on != shown[i]:
                    cli.event(f"{NAMES[i]} is now {'ON' if on else 'OFF'}")
            shown = current
            state = "  ".join(f"{n}:{'ON' if on else 'off'}" for n, on in zip(NAMES, current))
            ui.chip(view, light.error or state, "tl", ui.AMBER)
            bottom = (f"SHOW POSE {record}  {len(samples)}/30" if record else note if now < until
                      else f"HOLD {int(hold.progress * 100)}%" if hold.progress else "READY")
            ui.chip(view, bottom, "bl", ui.MINT, 0.5)
            ui.chip(view, "M mic  1-4 teach  C  L  X", "br", ui.MUTED, 0.45)
            key = ui.show("GestureGrid", view)
            if key is None:
                break
            if key == ord("m") and mic:
                use_mic = not use_mic
                say("MIC ON" if use_mic else "MIC OFF")
            elif key in map(ord, "1234"):
                record, samples = chr(key), []
            elif key == ord("c"):
                poses.save(None, None)
                say("POSES CLEARED")
            elif key == ord("l"):
                say("LEARNED" if snap.learn(now) else "NO SNAP SEEN")
            elif key == ord("x"):
                snap.reject()
                say("STRICTER NOW")
    finally:
        cam.close()
        recognizer.close()
        if mic:
            mic.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
