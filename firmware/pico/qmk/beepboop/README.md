# BEEPBOOP QMK firmware (Pico / RP2040)

`keyboard.json` holds the hardware: rows GP2-GP6, columns GP12-GP7 (C0 on GP12, as built), **ROW2COL** diodes (band toward the column), and 4 encoders (A/B on GP13/14, 16/17, 19/20, 22/26). The encoder push switches are on GP15/18/21/27, read in `keymap.c`.

Build (compiles cleanly against QMK master, Dec 7 2026, no warnings; a prebuilt `../beepboop_default.uf2` is next to this folder, untested on hardware):
```
cp -r beepboop ~/qmk_firmware/keyboards/
qmk compile -kb beepboop -km default
```
Flash: hold BOOTSEL while plugging in the Pico (or hold L1 while plugging in, which is bootmagic), then copy the `.uf2` to the RPI-RP2 drive.

Keymap: see the comments in `keymaps/default/keymap.c`. Piano keys C to D#' are OTTO's seq/piano keys 0-15 in pitch order; E' = Shift. L1 Play, L2 Record, L3 Plus, L4 Minus, L5 Master, **L6 = Fn** (hold). F1-F7 = Arp, Synth, Envelope, Voices, FX1, FX2, Sends. Hold L6 for: white keys = channels 0-9, black keys = Page A-D / Sigma / Omega / Twist 1, L1 = Twist 2, F1-F7 = Slots / Sequencer / Sampler / Looper / Mixer / Settings / External.

## Serial link to the Pi (case v3.13)
With the Pi's USB ports facing out through the I/O plate, the Pico talks to the Pi over UART instead of USB:

| Pico | Pi header |
|---|---|
| GP0 (pin 1, TX) | pin 10, GPIO15 RXD |
| GP1 (pin 2, RX) | pin 8, GPIO14 TXD |
| GND (pin 3) | pin 6 or any GND |
| VSYS (pin 39) | buck 5 V (not the Pi's 3V3) |

`keymap.c` copies every keyboard report onto UART0 at 115200 baud (10-byte frames, see the comment there), and still sends it over USB. So plugging the Pico into a computer works as a normal keyboard too, which is also how you flash it. Feeding 5 V into VSYS while USB is plugged in is fine: the Pico's VBUS diode keeps the two apart.
On the Pi, `firmware/pi/beepboop-keys.py` reads the frames and creates a virtual keyboard, so OTTO's existing evdev input sees the same keys as before.
`config.h`, `halconf.h` and `mcuconf.h` turn on the RP2040's UART0 driver (QMK's SIO driver).
QMK sets its USB host driver after `keyboard_post_init_user`, so `keymap.c` wraps the driver in `housekeeping_task_user`.
`NO_USB_STARTUP_CHECK` keeps QMK running when no USB host is attached.
Tested on the hardware on 2026-12-14: key frames arrive on the Pi's `/dev/serial0`.
