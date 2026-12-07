# Pico firmware: QMK

The Pico (RP2040) runs [QMK](https://qmk.fm), which supports the RP2040, ROW2COL and COL2ROW diode matrices
and rotary encoders. It shows up on the Pi as a USB keyboard. The keymap sends the same keys as
OTTO's desktop emulator ([`../../docs/emulator-keybinds.png`](../../docs/emulator-keybinds.png)),
so the same OTTO key handling works on the desktop and on the device.

**Draft, not compiled yet:** [`qmk/beepboop/`](qmk/beepboop) holds the keyboard definition
(`keyboard.json`) and `keymaps/default/keymap.c`. To build, copy `qmk/beepboop` into
`qmk_firmware/keyboards/`, run `qmk compile -kb beepboop -km default`, then hold BOOTSEL while
plugging in the Pico and drag the `.uf2` onto it. See [`qmk/beepboop/README.md`](qmk/beepboop/README.md).

## Pin plan

The pins are fixed by the wiring in [`../../hardware/wiring/WIRING.md`](../../hardware/wiring/WIRING.md),
and the firmware must match it:

- Rows GP2-GP6, columns GP7-GP12, diodes 1N4148 **ROW2COL** (cathode band on the column side). Set `"diode_direction": "ROW2COL"` in `keyboard.json` (or `#define DIODE_DIRECTION ROW2COL` in an older `config.h`): QMK then drives the columns low one at a time and reads the rows with pull-ups.
- Encoders E1-E4 CLK/DT/SW: GP13-15, GP16-18, GP19-21, GP22/26/27 (each SW is a direct pin, not a matrix key)
- Spare: GP0/GP1 (UART debug), GP28
- KY-040 boards powered from 3V3(OUT)

Machine-readable key map: [`../../hardware/wiring/matrix.json`](../../hardware/wiring/matrix.json).

## Open

On the Pi, OTTO needs an input part that reads the keyboard; the `pi2` board has none yet. See
[decision 9](../../docs/DECISIONS.md#9-pico-firmware).
