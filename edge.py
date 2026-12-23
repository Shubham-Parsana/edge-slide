import evdev
from evdev import ecodes as e

pad = evdev.InputDevice("/dev/input/event13")
xi, yi = pad.absinfo(e.ABS_X), pad.absinfo(e.ABS_Y)
edge = xi.max - (xi.max - xi.min) * 0.08  # rightmost 8%
step = (yi.max - yi.min) * 0.08           # distance for one step

x, y = xi.value, yi.value
touching = False
start = None       # y position of the last step
in_edge = False    # did the touch begin on the edge?

for event in pad.read_loop():
    if event.type == e.EV_ABS and event.code == e.ABS_X:
        x = event.value
    elif event.type == e.EV_ABS and event.code == e.ABS_Y:
        y = event.value
    elif event.type == e.EV_KEY and event.code == e.BTN_TOUCH:
        touching, start = bool(event.value), None
    elif event.type == e.EV_SYN and event.code == e.SYN_REPORT and touching:
        if start is None:
            start, in_edge = y, x >= edge
        elif in_edge and abs(y - start) >= step:
            print("UP" if y < start else "DOWN")
            start = y
