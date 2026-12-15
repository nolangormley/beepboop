#!/usr/bin/env python3
"""beepboop-keys: Pico serial link -> virtual keyboard on the Pi.

The Pico (QMK) sends each USB keyboard report over UART as a 10-byte frame:
    0xB0 0x0B mods k0 k1 k2 k3 k4 k5 xor(mods..k5)
This turns the frames back into key presses on a uinput keyboard, so OTTO's evdev
input (and anything else) sees exactly what a USB-plugged Pico would have sent.

Needs: sudo apt install python3-serial python3-evdev
Run:   sudo python3 beepboop-keys.py [/dev/serial0]
"""
import sys
import serial
from evdev import UInput, ecodes as e

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/serial0"

# HID usage (keyboard page) -> Linux key code. Same table as the kernel's usbkbd driver.
HID = [0, 0, 0, 0, 30, 48, 46, 32, 18, 33, 34, 35, 23, 36, 37, 38,
       50, 49, 24, 25, 16, 19, 31, 20, 22, 47, 17, 45, 21, 44, 2, 3,
       4, 5, 6, 7, 8, 9, 10, 11, 28, 1, 14, 15, 57, 12, 13, 26,
       27, 43, 43, 39, 40, 41, 51, 52, 53, 58, 59, 60, 61, 62, 63, 64,
       65, 66, 67, 68, 87, 88, 99, 70, 119, 110, 102, 104, 111, 107, 109, 106,
       105, 108, 103, 69, 98, 55, 74, 78, 96, 79, 80, 81, 75, 76, 77, 71,
       72, 73, 82, 83, 86, 127, 116, 117, 183, 184, 185, 186, 187, 188, 189, 190,
       191, 192, 193, 194]
MODS = [e.KEY_LEFTCTRL, e.KEY_LEFTSHIFT, e.KEY_LEFTALT, e.KEY_LEFTMETA,
        e.KEY_RIGHTCTRL, e.KEY_RIGHTSHIFT, e.KEY_RIGHTALT, e.KEY_RIGHTMETA]


def keys_of(mods, codes):
    s = {MODS[i] for i in range(8) if mods & (1 << i)}
    s |= {HID[c] for c in codes if 0 < c < len(HID) and HID[c]}
    return s


def main():
    caps = {e.EV_KEY: sorted(set(c for c in HID if c) | set(MODS))}
    ui = UInput(caps, name="BEEPBOOP keys (serial)", vendor=0xFEED, product=0xB0B0)
    ser = serial.Serial(PORT, 115200, timeout=1)
    down = set()
    buf = bytearray()
    while True:
        buf += ser.read(ser.in_waiting or 1)
        while len(buf) >= 10:
            if buf[0] != 0xB0 or buf[1] != 0x0B:
                del buf[0]                      # resync
                continue
            f = buf[:10]
            x = 0
            for b in f[2:9]:
                x ^= b
            if x != f[9]:
                del buf[0]
                continue
            del buf[:10]
            now = keys_of(f[2], f[3:9])
            for k in sorted(down - now):
                ui.write(e.EV_KEY, k, 0)
            for k in sorted(now - down):
                ui.write(e.EV_KEY, k, 1)
            ui.syn()
            down = now


if __name__ == "__main__":
    main()
