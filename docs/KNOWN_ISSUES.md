# Known issues

- **Power:** the Pi 2B browns out on a laptop dock's USB-C PD port. Use a dedicated 5V 3A supply
  and check `vcgencmd get_throttled` reads `0x0` before testing audio.
- **Audio device:** OTTO's default picks HDMI (`hw:0,0`) and aborts. Pass
  `-o '/AudioDriver/output_device="hw:snd_rpi_justboom_dac,0"'`.
- **Screen:** upstream's Pi UI backend uses the legacy Broadcom dispmanx API, which current
  Raspberry Pi OS no longer ships. The `pi2` board renders with Skia's raster backend to
  `/dev/fb1` instead (`OTTO_FBDEV`, `OTTO_FPS`).
- **Upstream:** bitfieldaudio/OTTO has had no commits since January 2023.
- **Matrix columns are mirrored (fixed in firmware, 2026-12-08):** the column wires were soldered in mirror order from the solder side, so C0 (L-keys) is on GP12 and C5 on GP7.
  `keyboard.json` lists the columns as GP12..GP7, and WIRING.md and the diagrams show the board as built.
