# BEEPBOOP

A handheld, OP-1-style synth and groovebox built around a Raspberry Pi, a JustBoom DAC,
an Adafruit PiTFT 2.2" screen and a Raspberry Pi Pico that scans the keys and encoders.
The software is a fork of [OTTO](https://github.com/bitfieldaudio/OTTO) by Bitfield Audio.
This unit is **DMTR-1**.

## Layout

| Path | What it is |
|---|---|
| [`otto/`](otto) | OTTO, as a git submodule of [nolangormley/otto-pi](https://github.com/nolangormley/otto-pi). All synth/UI code, the Pi 2B cross-build and its `BUILD.md` live there. |
| [`hardware/case/`](hardware/case) | 3D-printed enclosure: OpenSCAD sources, STLs, renders, print and assembly notes. |
| [`hardware/pcb/`](hardware/pcb) | Main board (KiCad 9, draft): Pi HAT-style carrier with the key matrix, RP2040 (QMK), PCM5122 DAC + PCM1808 ADC + speaker amp, 2S USB-C charging. |
| [`hardware/wiring/`](hardware/wiring) | Key matrix (5x6, ROW2COL), encoder and Pico GPIO plan, `matrix.json` / `matrix.csv`. |
| [`hardware/reference/`](hardware/reference) | Third-party board files (Adafruit PiTFT 2.2" rev B, CC BY-SA). |
| [`firmware/pico/`](firmware/pico) | Pico firmware (QMK) for the key matrix and encoders. |
| [`firmware/pi/`](firmware/pi) | Pi-side service that turns the Pico's serial key frames into a virtual keyboard. |
| [`docs/`](docs) | Project docs: optimization plan, known issues, repo admin scripts. |

## User manual

[`docs/manual/MANUAL.md`](docs/manual/MANUAL.md) (printable: [`BEEPBOOP-manual.pdf`](docs/manual/BEEPBOOP-manual.pdf)):
controls and keymap, every screen, power and battery, wiring diagrams, software, troubleshooting,
known issues and the TODO list.

## Getting started

```sh
git clone --recurse-submodules https://github.com/nolangormley/beepboop
# or, in an existing clone:
git submodule update --init
```

Then follow [`otto/BUILD.md`](https://github.com/nolangormley/otto-pi/blob/pi2/cross-build/BUILD.md)
for the desktop build and the Pi 2B cross-build, and [`hardware/case/README.md`](hardware/case/README.md)
to print the case.

## How the two repos fit together

- **beepboop** (this repo) holds everything that is specific to this device: case, wiring, firmware, docs.
- **otto-pi** is the OTTO fork. Its `main` mirrors upstream; fixes are branches with PRs into
  `fix/desktop-build`, and the Pi board support is on `pi2/cross-build`. The submodule here
  tracks `pi2/cross-build`.
- General OTTO fixes (build bit-rot, audio, performance) stay small and self-contained in
  otto-pi so they can be offered upstream to bitfieldaudio/OTTO.

To move the submodule to a newer OTTO commit:

```sh
cd otto && git fetch && git checkout origin/pi2/cross-build && cd ..
git add otto && git commit -m "otto: bump to <sha>"
```

## Status (December 2026)

1. Desktop build: done
2. Pi 2B build and audio through the JustBoom DAC: done
3. Screen (PiTFT 2.2" on /dev/fb1): in progress
4. Pico firmware: QMK in firmware/pico/qmk (compiles, untested on hardware); Pi-side serial bridge in firmware/pi
5. Case and docs: case v3.7 printing
3. Screen (PiTFT 2.2" on /dev/fb1): done
4. Pico firmware: QMK, keys and encoders over the serial link to the Pi: working (latest fix not committed yet, see the manual's TODO)
5. Case and docs: case v3.20 built; speaker / headphone wiring in progress; user manual in `docs/manual/`

## Credits and licence

OTTO is © Bitfield Audio and the OTTO contributors, licensed
[CC BY-NC-SA 4.0](https://github.com/nolangormley/otto-pi/blob/main/LICENSE) (no commercial use).
The `otto/` submodule keeps that licence and its credits. The Adafruit PiTFT board files are
© Adafruit, CC BY-SA. Licence for the rest of this repo: see [`LICENSE`](LICENSE).
