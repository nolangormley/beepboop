# Pico firmware (not started)

The Pico scans the 5x6 key matrix and the four EC11 encoders and sends events to the Pi.

The pin plan is fixed by the wiring in [`../../hardware/wiring/WIRING.md`](../../hardware/wiring/WIRING.md)
and must match it:

- Rows GP2-GP6, columns GP7-GP12, diodes 1N4148 COL2ROW
- Encoders E1-E4 CLK/DT/SW: GP13-15, GP16-18, GP19-21, GP22/26/27
- KY-040 boards powered from 3V3(OUT)

Machine-readable key map: [`../../hardware/wiring/matrix.json`](../../hardware/wiring/matrix.json).

Open decisions: transport to the Pi (USB MIDI vs USB serial vs UART on the GPIO header) and
language (C SDK, CircuitPython, or Rust/embassy).
