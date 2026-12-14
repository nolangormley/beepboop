# Known issues

The user manual has the full, current list with workarounds:
[`manual/MANUAL.md#known-issues`](manual/MANUAL.md#known-issues), and the prioritised
[TODO list](manual/MANUAL.md#todo). Short version:

- **Pitches:** the Pico keymap sends OTTO's 16 sequencer keys for all 17 keyboard keys, and OTTO maps
  those to white notes only, so every key plays a natural (C plays B, C# plays C ...). Fix: white keys
  send sequencer keys 1-9, black keys channel keys 0-6.
- **FN + F4 / F5** swapped against the keycaps until PR #3 is flashed.
- **Sound state isn't saved on the device:** OTTO writes `data/state.json` only on a clean exit (SIGINT);
  the power button cuts power and `systemctl stop` sends SIGTERM. Tape tracks are saved separately.
- **Hard power-off** with Linux running; keep a backup image of the SD card.
- **Speaker crackle** (MAX98357A): suspect long I2S wires / amp ground.
- **Screen:** this panel has a permanent vertical line (bond defect).
- **Power:** the Pi 2B browns out on weak supplies (a laptop dock's USB-C port gave `0x50005`).
  `vcgencmd get_throttled` must read `0x0`. On the device, 5 V goes into the GPIO header, which bypasses
  the Pi's polyfuse.
- **Audio device:** OTTO's default picks HDMI (`hw:0,0`) and aborts; `otto-run.sh` passes
  `-o '/AudioDriver/output_device="hw:snd_rpi_justboom_dac,0"'`.
- **Screen driver:** upstream's Pi UI backend uses the legacy dispmanx API, gone from current Raspberry
  Pi OS. The `pi2` board renders with Skia's raster backend to the PiTFT framebuffer instead
  (`OTTO_FBDEV`, `OTTO_FPS`).
- **Unbuilt OTTO screens:** FX1, FX2, SENDS, SEQUENCER, SAMPLER, MIXER, SETTINGS, EXTERNAL, SIGMA,
  OMEGA, TWIST 1/2.
- **No audio input** yet (the JustBoom is output-only).
- **Upstream:** bitfieldaudio/OTTO has had no commits since January 2023.
