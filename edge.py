import evdev
from evdev import ecodes as e

pad = evdev.InputDevice("/dev/input/event13")
info = pad.absinfo(e.ABS_X)
edge = info.max - (info.max - info.min) * 0.08

print("max x =", info.max, " edge starts at", int(edge))

for event in pad.read_loop():
    if event.type == e.EV_ABS and event.code == e.ABS_X:
        if event.value >= edge:
            print("right edge", event.value)
