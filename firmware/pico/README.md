# Pico firmware: QMK

The Pico (RP2040) runs [QMK](https://qmk.fm), which supports the RP2040, a COL2ROW diode matrix
and rotary encoders. It shows up on the Pi as a USB keyboard. The keymap sends the same keys as
OTTO's desktop emulator ([`../../docs/emulator-keybinds.png`](../../docs/emulator-keybinds.png)),
so the same OTTO key handling works on the desktop and on the device.

Not written yet. Planned contents of this folder: a QMK keyboard definition (`keyboard.json`) and
a `keymaps/default/keymap.c`, built with `qmk compile` and flashed with the BOOTSEL UF2 drag-and-drop.

## Pin plan

The pins are fixed by the wiring in [`../../hardware/wiring/WIRING.md`](../../hardware/wiring/WIRING.md),
and the firmware must match it:

- Rows GP2-GP6, columns GP7-GP12, diodes 1N4148 COL2ROW
- Encoders E1-E4 CLK/DT/SW: GP13-15, GP16-18, GP19-21, GP22/26/27 (each SW is a direct pin, not a matrix key)
- Spare: GP0/GP1 (UART debug), GP28
- KY-040 boards powered from 3V3(OUT)

Machine-readable key map: [`../../hardware/wiring/matrix.json`](../../hardware/wiring/matrix.json).

## Open

On the Pi, OTTO needs an input part that reads the keyboard; the `pi2` board has none yet. See
[decision 9](../../docs/DECISIONS.md#9-pico-firmware).
