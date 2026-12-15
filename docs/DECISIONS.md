# Decisions to make

Open questions about the build, each with its options and a recommendation. When one is decided,
set its status to **Decided**, record what was chosen and why, and leave it in place as a record.

Statuses: **Open** (not decided), **Leaning** (recommendation likely, not confirmed), **Decided**.

---

## 1. Audio input path

**Status:** Leaning (USB dongle)

**Question:** how does sound get into BEEPBOOP (for the tape recorder, sampling, a voicebox)?
The JustBoom DAC is output-only.

| Option | For | Against |
|---|---|---|
| **A. Pico ADC + MAX9814 mic preamp.** MAX9814 (electret mic + automatic gain) into the RP2040 ADC on GP28. The Pico sends it to the Pi as a USB audio device next to its key events. | Nearly free: the Pico is already there, and a MAX9814 board is about $5. The AGC makes a cheap mic usable. Lo-fi character suits the device. | RP2040 ADC is 12-bit but about 8-9 effective bits, noisy, with no line input. USB audio on the Pico is firmware work (TinyUSB UAC). Mono only. |
| **B. USB audio dongle.** A class-compliant USB interface in one of the Pi's USB ports (I/O plate). | Clean audio, line/mic in, works with OTTO's RtAudio today, no firmware. | An extra part that hangs off the case or takes up space inside. Uses a USB port. |
| **C. I2S ADC (e.g. PCM1808).** A stereo ADC board on the Pi's I2S bus. | Good quality, stays inside the case, stereo line in. | Has to share I2S clocks with the DAC (the PCM1808 needs a master clock the Pi header doesn't provide). Needs a custom device-tree overlay. Fiddly. |

**Sub-question:** add an onboard electret mic (panel hole + MAX9814 bay in the case)? This only
makes sense with option A, or with B/C plus a preamp.

**Recommendation:** **B, a USB audio dongle**, with the MAX9814 mic preamp as an optional extra
in the ADC floor bay for an onboard mic. The Pico will run QMK (see decision 9), which has no USB
audio, so option A would mean writing custom Pico firmware. The case (v3.17) has two 3.5 mm
PJ-324M jacks on the back wall, IN and headphones; the 1/4" jacks were dropped. The IN jack
connects to whichever input path is chosen.

## 2. One USB-C port for charging and data

**Status:** Open

**Status update (case v3.13):** the USB-A and RJ45 extensions are gone. The Pi's own ports now face
out through a printed I/O plate, which settles most of this question in favour of keeping the
Pi's ports.

**Question:** replace the Pi's ports with a single USB-C port, split inside into charge power (to
the 2S charger) and data (to the Pi)?

| Option | For | Against |
|---|---|---|
| **A. Single USB-C (split breakout).** | One clean port. Fewer extensions and less wiring inside. | The Pi 2B can only be a USB *host*, so the data side needs an OTG-style adapter to plug in a controller or stick, and it can't appear on a laptop. Loses wired Ethernet (Wi-Fi only for SSH). |
| **B. Keep USB-C charge + the Pi's own ports via the I/O plate (current, case v3.13).** | Works with the 2B as-is: plug in any USB device, wired SSH. | Three ports on the case. |

**Recommendation:** **B for now.** Single-port USB-C only pays off on a Pi 4/5, where the Pi can
act as a USB device (USB-MIDI or a drive on a laptop). Revisit if the Pi is swapped. See
[UPGRADES.md](UPGRADES.md).

## 3. Speaker and amp

**Status:** Decided: speaker in hand, mount calipered (case v3.15)

- **Speaker:** DWEII 3 W 8 ohm cavity speaker, listed as 27 x 30 x 15 mm, JST-PH2.0 lead version.
  The case's cradle and round grille are drawn around its measured dimensions.
- **Amp:** Adafruit PAM8302 2.5 W mono, fed through the 3.5 mm jack's switch contacts so headphones
  mute it. Check that it's ordered.

**Done (case v3.15):** the speaker arrived and was calipered; the mount uses the measured
dimensions. See the speaker section of [hardware/case/README.md](../hardware/case/README.md).

## 4. Power parts to buy

**Status:** Mostly decided (case v3.11)

| Part | Choice | Still to check |
|---|---|---|
| 2S USB-C charger | IP2326-based board | Measured and fitted (case v3.16). |
| 5 V / 5 A buck | **TPS565201 board** (case v3.11; earlier plan was the Pololu D36V50F5) | Board measured 19.45 x 15.6 mm and fitted (case v3.16). Whether the board really delivers 5 A, if a Pi 5 is ever fitted. A noisy buck can be heard on the audio output, so listen for whine. |
| Power switch | **12 mm metal latching pushbutton with LED ring** (3-6 V LED), 12.2 mm hole in the left wall | Its current rating. It switches the pack current: under 1 A for the Pi 2B, but about 4 A for a Pi 5. Body depth (26 mm assumed). Which supply the LED ring runs from (5 V after the buck fits its 3-6 V). |
| Fuse | Open: inline blade or polyfuse on P+ | Feeding 5 V in on the GPIO pins bypasses the Pi's own polyfuse, so the BMS trip is the only protection today. |

**Recommendation:** add a fuse (about 3 A for the Pi 2B) on P+ before the switch.

## 5. PiTFT buttons: desolder or keep clearance

**Status:** Open

**Question:** the PiTFT 2.2" has four tactile buttons that this build doesn't use.

| Option | For | Against |
|---|---|---|
| **A. Desolder them.** | Flatter board, simpler panel, no accidental presses. | Permanent. Loses four free inputs (GPIO 17/22/23/27). |
| **B. Keep them, leave clearance.** | Reversible. `pitft_buttons = true` + `button_plungers_optional.stl` can expose them later. | Needs case clearance under the panel. |

**Recommendation:** **B.** It costs nothing and keeps the option open
([UPGRADES.md](UPGRADES.md#6-spare-inputs-the-pitft-buttons)).

## 6. Upstream OTTO pull requests

**Status:** Open

**Question:** offer general fixes back to bitfieldaudio/OTTO?

Candidates (from nolangormley/otto-pi): #3 output-only audio crash, #2 skip silent voices,
#6 Nuke control-rate, #7 real-time audio priority, #5 lean dependencies, #1 otto_bench,
#4 OTTO_SKIA_GPU, plus the build bit-rot fixes on `fix/desktop-build`.

- Needs a real GitHub fork of bitfieldaudio/OTTO first (otto-pi was created standalone, not as a
  fork). Then push clean, rebased branches there.
- Upstream has had no commits since January 2023, so a merge isn't likely. The PRs would still
  help anyone else trying to build it.

**Recommendation:** open the build fixes and #3 first, since they're the most useful to others.
Nothing goes upstream without the owner's OK.

## 7. Licence for this repo

**Status:** Leaning

**Question:** which licence covers the case, wiring, firmware and docs?

| Option | For | Against |
|---|---|---|
| **CC BY-NC-SA 4.0** (current `LICENSE`) | Matches OTTO. Simple: one licence for the whole project. | Non-commercial. CC licences are a poor fit for firmware code. |
| CC BY-NC-SA for hardware/docs + MIT/GPL for firmware | Proper software licence for code. | Two licences to explain. |
| CERN-OHL for hardware | Designed for hardware. | Less familiar. |

**Recommendation:** keep CC BY-NC-SA 4.0 for now. Revisit when Pico firmware exists.

## 8. Tape recorder PR

**Status:** Open

**Question:** when does the 4-track tape recorder (otto-pi branch `claude/project-thread-icrb4i`,
issue #8) get a PR?

**Recommendation:** after it's tested on the Pi 2B for CPU headroom and underruns alongside the
synths. Open it against `fix/desktop-build` like the other PRs.

## 9. Pico firmware

**Status:** Decided: **QMK** on the Pico (RP2040)

QMK supports the RP2040, ROW2COL and COL2ROW diode matrices and rotary encoders out of the box, so the 5x6
matrix and the four encoders become a keyboard definition plus a keymap. The keymap sends the same
keys as OTTO's desktop emulator ([emulator-keybinds.png](emulator-keybinds.png)). See
[firmware/pico/](../firmware/pico).

**How OTTO on the Pi reads the keys: decided (option A, plus a serial link).** OTTO got an
evdev input part, which is otto-pi PR #11 (`pi2/evdev-input`). Since case v3.13, the Pi's USB ports face
out through the I/O plate, so the Pico talks to the Pi over UART (GP0/GP1 to header pins 10/8). It
also still sends over USB. On the Pi, [`firmware/pi/beepboop-keys.py`](../firmware/pi) turns the
UART frames into a virtual keyboard, so OTTO sees the same keys as from a plugged-in keyboard.
Untested on hardware.
**Still open: how OTTO on the Pi reads those keys.** The emulator gets its keys from its desktop
window, and the Pi build (`boards/pi2`) has no window and no input part yet.

| Option | For | Against |
|---|---|---|
| **A. evdev controller in otto-pi.** A new `boards/parts/controller/evdev` reads the USB keyboard from `/dev/input` and reuses the emulator's key map. | QMK stays a plain keyboard. Any USB keyboard can drive OTTO on the Pi for testing. Small, self-contained C++ part. | New code in otto-pi. |
| **B. QMK sends MIDI.** OTTO already takes MIDI in through the ALSA sequencer. | No new OTTO input code for notes. | MIDI only covers notes. The function keys and encoders need a custom mapping on both sides. |

**Recommendation:** **A.** The evdev part fits next to the existing controller parts and keeps the
QMK side trivial.

## 10. Custom main board

**Status:** Decided (Dec 12, 2026)

**Question:** keep hand-wiring a Pi + JustBoom DAC + Pico + power modules, or make one PCB?

**Decided:** one main board, Pi HAT-style. Any 40-pin Pi plugs in underneath; the Pi 5 is out of
scope because of cost. A Compute Module carrier was costed and dropped: a normal Pi keeps the board
compatible with whatever Pi is to hand. The board carries:
- the MX key matrix with diodes on the board
- an RP2040 running the existing QMK firmware, with its ADC used for the battery and 3 aux inputs
- a PCM5122 DAC, a PCM1808 line-in ADC and a MAX98357A amp
- a 2S USB-C charger, battery protection and a 5 V buck

This also settles decision 1 in favour of option C (an I2S ADC). The PCM1808's master clock comes
from the DAC's own oscillators. Design, case changes and open checks:
[hardware/pcb/README.md](../hardware/pcb/README.md).
