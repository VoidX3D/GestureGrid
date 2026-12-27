"""GestureGrid: snap to toggle. Keys: L learn my snap, X false trigger, Q quit."""
import argparse, time
import cv2
import ui
from devices.device import Light
from vision.recognizer import Recognizer
from vision.snap import SnapDetector

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--esp", help="ESP address, normally 192.168.4.1")
    ap.add_argument("--pin", default="2468", help="dashboard PIN")
    ap.add_argument("--mic", action="store_true", help="also require the snap sound")
    ap.add_argument("--camera", type=int, default=0)
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit("Cannot open camera")
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    mic = None
    if args.mic:
        from vision.mic import Mic
        mic = Mic()
    light, recognizer, snap = Light(args.esp, args.pin), Recognizer(hands=1), SnapDetector()
    name, fps, prev = "GestureGrid", 0.0, time.monotonic()
    pending, note, note_until = None, "", 0
    ui.open_window(name)
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            hands = recognizer.read(frame)
            now = time.monotonic()
            if not hands:
                snap.reset()
            elif snap.update(hands[0][2], now):
                pending = now
            if pending is not None:
                if mic is None:
                    light.toggle()
                    pending = None
                elif abs(mic.click - pending) < 0.35:
                    light.toggle()
                    snap.learn(now)          # seen and heard: safe to learn
                    pending = None
                elif now - pending > 0.35:
                    pending = None
            for _, _, points in hands:
                for x, y in points:
                    cv2.circle(frame, (int(x), int(y)), 3, ui.MINT, -1, cv2.LINE_AA)
            fps, prev = 0.9 * fps + 0.1 / max(now - prev, 1e-6), now
            view = ui.fit(frame, name)
            ui.chip(view, light.error or ("LIGHT ON" if light.on else "LIGHT OFF"), "tl",
                    ui.AMBER if light.on or light.error else ui.MUTED)
            ui.chip(view, f"{fps:.0f} FPS", "tr", ui.MUTED, 0.5)
            ready = snap.armed is not None
            ui.chip(view, note if now < note_until else "READY - SNAP!" if ready else "PRESS THUMB + MIDDLE",
                    "bl", ui.MINT if ready else ui.MUTED, 0.5)
            ui.chip(view, "L learn   X wrong", "br", ui.MUTED, 0.45)
            key = ui.show(name, view)
            if key is None:
                break
            if key == ord("l"):
                note, note_until = "LEARNED" if snap.learn(now) else "NO SNAP SEEN", now + 1.5
            elif key == ord("x"):
                snap.reject()
                note, note_until = "STRICTER NOW", now + 1.5
    finally:
        cap.release()
        recognizer.close()
        if mic:
            mic.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
