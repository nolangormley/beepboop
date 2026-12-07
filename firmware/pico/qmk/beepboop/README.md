# BEEPBOOP QMK firmware (Pico / RP2040). DRAFT

`keyboard.json` holds the hardware: rows GP2-GP6, columns GP7-GP12, **ROW2COL** diodes (band toward the column), and 4 encoders (A/B on GP13/14, 16/17, 19/20, 22/26). The encoder push switches are on GP15/18/21/27, read in `keymap.c`.

Build (not compiled here yet):
```
cp -r beepboop ~/qmk_firmware/keyboards/
qmk compile -kb beepboop -km default
```
Flash: hold BOOTSEL while plugging in the Pico (or hold L1 while plugging in, which is bootmagic), then copy the `.uf2` to the RPI-RP2 drive.

Keymap: see the comments in `keymaps/default/keymap.c`. Piano keys C to D#' are OTTO's seq/piano keys 0-15 in pitch order; E' = Shift. L1 Play, L2 Record, L3 Plus, L4 Minus, L5 Master, **L6 = Fn** (hold). F1-F7 = Arp, Synth, Envelope, Voices, FX1, FX2, Sends. Hold L6 for: white keys = channels 0-9, black keys = Page A-D / Sigma / Omega / Twist 1, L1 = Twist 2, F1-F7 = Slots / Sequencer / Sampler / Looper / Mixer / Settings / External.
