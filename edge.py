import subprocess
import evdev
from evdev import ecodes as e

SPEED = 1.0      # 1.0 = full touchpad height covers 0-100%
SMOOTH = 0.5     # lower is smoother but slower (0.1 to 1.0)
SINK = "@DEFAULT_AUDIO_SINK@"

devices = (evdev.InputDevice(p) for p in evdev.list_devices())
pad = next((d for d in devices if "Touchpad" in d.name), None)
if pad is None:
    raise SystemExit("Touchpad not found")
xi, yi = pad.absinfo(e.ABS_X), pad.absinfo(e.ABS_Y)
edge = xi.max - (xi.max - xi.min) * 0.08
height = yi.max - yi.min

def get_volume():
    out = subprocess.check_output(["wpctl", "get-volume", SINK], text=True)
    return float(out.split()[1]) * 100

def set_volume(percent):
    return subprocess.Popen(["wpctl", "set-volume", SINK, f"{percent:.1f}%"])

x, y = xi.value, yi.value
touching, in_edge, start = False, False, None
proc = None

for event in pad.read_loop():
    if event.type == e.EV_ABS and event.code == e.ABS_X:
        x = event.value
    elif event.type == e.EV_ABS and event.code == e.ABS_Y:
        y = event.value
    elif event.type == e.EV_KEY and event.code == e.BTN_TOUCH:
        if not event.value and in_edge and target != sent:
            if proc:
                proc.wait()
            proc = set_volume(target)   # apply the final position
        touching, in_edge, start = bool(event.value), False, None
    elif event.type == e.EV_SYN and event.code == e.SYN_REPORT and touching:
        if start is None:
            start, smooth_y, in_edge = y, y, x >= edge
            if in_edge:
                base = target = sent = get_volume()
        elif in_edge:
            smooth_y += SMOOTH * (y - smooth_y)
            raw = base + (start - smooth_y) / height * 100 * SPEED
            target = min(100, max(0, raw))
            base += target - raw        # respond at once when reversing
            busy = proc is not None and proc.poll() is None
            if abs(target - sent) >= 0.5 and not busy:
                proc, sent = set_volume(target), target
