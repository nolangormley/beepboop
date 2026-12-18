# BEEPBOOP DMTR-1

![The top panel](img/top-panel.png)

BEEPBOOP is a handheld synthesizer and groovebox in the spirit of a pocket studio: a 30-key keyboard,
four knobs, a little colour screen, a speaker, a headphone jack and a battery that lasts an evening.
Inside is a Raspberry Pi running **OTTO**, the open-source synth workstation by Bitfield Audio, plus a
Raspberry Pi Pico that reads the keys and knobs. This unit is **DMTR-1**.

It is a hand-built, hackable instrument, not a finished product. Everything in it is documented here,
including what isn't done yet ([TODO](#todo)), so you can open it up, fix things and make it yours.

**At a glance**

| | |
|---|---|
| Sound engines | FM (4 operators), NUKE (2-oscillator analogue-style), DRUMS (808, acoustic and brush kits), PIANO (sampled upright), CHIPTUNE (8-bit), WAVETABLE, ORGAN (drawbars + rotary), PLUCK (plucked strings), GRAIN (granular) |
| Also | arpeggiator, voice modes (poly, mono, unison, duo), 10 sound slots, 4-track tape recorder / looper, TAKES (re-tempo and quantize recorded passes) |
| Keys | 30 MX switches: 17-note keyboard, 7 function keys, 6 control keys |
| Knobs | 4 push-button rotary encoders, colour-coded blue, green, yellow, red |
| Screen | 2.2" 320 × 240 colour TFT |
| Audio out | 3.5 mm headphone / line out (stereo, up to 2 Vrms), built-in 3 W speaker (switch it off on the MASTER screen) |
| Audio in | 3.5 mm jack fitted, **not connected yet** |
| Computer | Raspberry Pi 2 Model B (swappable for a 3, 4 or 5), JustBoom DAC HAT, 32-bit Raspberry Pi OS (Bookworm) |
| Ports (Pi) | Ethernet + 4 USB through a swappable I/O plate on the right side |
| Battery | 2 × 18650 Li-ion in series (2S, about 25 Wh), USB-C charging, roughly 5-6 h on the Pi 2B (estimate) |
| Size | 10.5 × 5.25 × 1.5 in (267 × 133 × 38 mm), 3D-printed |

**Contents**

1. [Quick start](#quick-start)
2. [A tour of the device](#a-tour-of-the-device)
3. [Controls and keymap](#controls-and-keymap)
4. [Features and screens](#features-and-screens)
5. [Power and battery](#power-and-battery)
6. [Connecting to a computer](#connecting-to-a-computer)
7. [The software](#the-software)
8. [Wiring reference](#wiring-reference)
9. [Opening it up](#opening-it-up)
10. [Troubleshooting](#troubleshooting)
11. [Known issues](#known-issues)
12. [TODO](#todo)
13. [Credits and licences](#credits-and-licences)

<!-- pagebreak -->

# Quick start

1. **Charge it.** Plug a USB-C charger into the port on the **left side**. It charges whether the unit
   is on or off. A full charge from empty takes a few hours (estimate).
2. **Switch it on.** Press the round metal button on the left side, next to the USB-C port, until it
   latches. Its ring lights up. The screen backlight comes on straight away, the BEEPBOOP boot screen
   appears a few seconds later, and OTTO's screen replaces it once OTTO has loaded.
3. **Play.** The two rows of square keys are the keyboard. OTTO opens on the **SYNTH** screen.
4. **Turn the knobs.** The four knobs change the four values shown at the bottom of the screen, in the
   same colours: blue, green, yellow, red from left to right.
5. **Headphones or an amp:** plug into the jack marked **HP** on the back. The speaker keeps playing:
   switch it off on the MASTER screen (green knob down).
   The output is a strong line level, so **turn the volume down first** (MASTER key, then the blue knob).
6. **Switch off:** hold **SHIFT + MASTER** (the arrow key and the speaker key) for 3 seconds. The screen
   says **SAVING**, then **OK TO SWITCH OFF**. Then press the power button.
   Just pressing the power button is safe too: the system is read-only and OTTO saves every few
   seconds, so you lose at most the last few seconds of changes (see [Switching off](#switching-off)).

<!-- pagebreak -->

# A tour of the device

![Assembled case](img/case-assembly_iso.png)

**Top panel** (from the left):

- **Speaker grille**, top left.
- **Screen**, with **DMTR-1** engraved above it.
- **Four knobs** under the **BEEPBOOP** lettering: 1 blue, 2 green, 3 yellow, 4 red. Turn them for
  values, press them for a click.
- **Vents** over the Raspberry Pi, top right.
- **Keys**: a 2 × 3 block of control keys on the left, a row of 7 round function keys, then 7 black
  and 10 white keys.

**Left side:** the **USB-C charge port** and the **power button** with its LED ring.

**Back:** two 3.5 mm jacks, **HP** (headphones / line out) and **IN** (line in, not connected yet).
Seen from behind, HP is on the left and IN on the right.

![Back wall, seen from behind](img/case-back_wall_outside.png)

**Right side:** the **I/O plate**, a printed plate with cut-outs for the Pi's own **Ethernet** and
**4 USB** ports. Each Pi model has its own plate (see [Opening it up](#opening-it-up)).

![The I/O plate corner](img/case-io_shield_corner.png)

**Underneath:** the floor plate (7 screws). The microSD card is reached through a slot in the floor,
under the Pi.

<!-- pagebreak -->

# Controls and keymap

![Keymap: big legends = key alone, orange = hold FN](img/keymap.svg)

Legends are engraved on the keycaps. The big legend is what the key does on its own; the small one
is what it does while you hold **FN** (the top-right key of the left block).

## Control keys (left block)

| Key | Alone | Notes |
|---|---|---|
| **MASTER** (speaker icon) | master screen: output volume | |
| **FN** | hold for the small legends | |
| **+ / −** | turn the selected knob up / down (keys-only mode, see below) | hold to repeat, faster after 1.5 s and 3 s |
| **SHIFT + (+ / −)** | keyboard octave up / down | |
| **PLAY** (▶) | tape play / stop, on any screen | SHIFT + PLAY = back to the start (or loop start) |
| **REC** (●) | tape record punch in / out on the armed track | SHIFT + REC = erase the armed track (only while stopped) |
| **SHIFT + MASTER**, held 3 s | save everything and shut down: wait for **OK TO SWITCH OFF**, then press the power button | |
| **FN + PLAY** | TWIST 2 | not built in OTTO yet |

**SHIFT** is the right-most white key (arrow legend). Hold it with another key or knob.

## Function row (round keys)

| Key | Alone | Hold FN |
|---|---|---|
| F1 (stairs) | **ARP**: arpeggiator | **SLOTS**: pick / copy sound slots |
| F2 (sine) | **SYNTH**: the synth's main screen. SHIFT + SYNTH = choose the engine | SEQUENCER (not built yet) |
| F3 (envelope) | **ENV**: envelope / modulation | **TAKES**: the tape's record screen |
| F4 (lines) | **VOICES**: voice mode, glide, legato | **LOOPER**: the tape screen * |
| F5 | FX1 (not built yet) | MIXER (not built yet) * |
| F6 | FX2 (not built yet) | SETTINGS (not built yet) |
| F7 (arrow) | SENDS (not built yet) | EXTERNAL (not built yet) |

\* The keycaps say FN + F4 = LOOPER and FN + F5 = MIXER. The Pico firmware flashed at the time of
writing has those two the other way round (FN + **F5** opens the tape). The fix is ready in a pull
request; see [TODO](#todo).

## Keyboard

| Keys | Alone | Hold FN |
|---|---|---|
| White keys C ... D | notes | **SLOT 0-8** (on the slots screen) |
| White key SHIFT | SHIFT | SLOT 9 (robot face) |
| Black keys C#, D#, F#, G# | notes | **PAGE A, B, C, D** (switch pages on screens that have them) |
| Black keys A#, C#, D# (right) | notes | SIGMA, OMEGA, TWIST 1 (not built yet) |

Before you rely on the note names: see **Pitches** under [Known issues](#known-issues). With the
current firmware every key plays a natural note (no sharps or flats).

## Knobs (encoders)

- Each detent is one step. Clockwise = up.
- Pressing a knob is a **click**: what it does depends on the screen (arm a tape track, toggle the
  arp, copy a slot).
- **SHIFT + knob** gives a second function on many screens (for example detune instead of ratio on
  the FM screen).

## Keys-only mode (knob stand-ins)

BEEPBOOP was tested before the knobs were fitted, so the keys can stand in for them. It is still on:

| Keys | Does |
|---|---|
| **+ / −** | turn the *selected* knob one step (the selected one is filled in at the bottom of the screen) |
| the key of the screen you're on (e.g. SYNTH on the synth screen) | select the next knob: blue, green, yellow, red |
| **SHIFT** + the key of the screen you're on | click the selected knob |
| **SHIFT + (+ / −)** | octave up / down |

The real knobs work at the same time. To give **+ / −** back to the octave, start OTTO with
`-o '/KeyEncoders/enabled=false'` (see [The software](#the-software)).

<!-- pagebreak -->

# Features and screens

Every screen has the same layout: a status bar on top (screen name, page tabs A-D, and the tape
transport and time), the content, and a legend at the bottom naming what the four knobs do, in their
colours. Many screens show a live scope of the output.

## Sound slots (FN + F1)

OTTO keeps **10 sound slots**, each a complete sound (engine, settings, arp, voices). The slots
screen appears on top of the current screen.

| Control | Does |
|---|---|
| FN + white key | select slot 0-9 |
| blue click | copy the selected slot; select another slot and click again to paste |
| green / yellow / red knob | change the slot's colour |

## Choosing an engine (SHIFT + SYNTH)

Turn the blue knob (or + / −) to pick an engine. The list, in order: **FM**, **ANALOGUE** (NUKE),
**DRUMS**, **PIANO**, **CHIPTUNE**, **WAVETABLE**, **ORGAN**, **PLUCK** and **GRAIN**. The engine belongs
to the current slot, so one slot can be a drum kit and another a synth.

## FM synth

4-operator FM. On the SYNTH screen, PAGE A-D (FN + C#, D#, F#, G#) pick the operator.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH | ALGORITHM | RATIO (SHIFT: DETUNE) | LEVEL (SHIFT: all levels) | SHAPE (SHIFT: all shapes) |
| ENV | ATTACK | DECAY | SUSTAIN | RELEASE |

## NUKE (analogue-style)

Two oscillators into a filter. On the SYNTH screen, pages A-D select the oscillator mode:
**PLAIN, RING MOD, SYNC, AM**.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH | OSC 2 | MIX | CUTOFF | RESONANCE |
| ENV page A (volume envelope) | ATTACK | DECAY | SUSTAIN | RELEASE |
| ENV page B (filter envelope) | ATTACK | DECAY | SUSTAIN | AMOUNT |
| ENV page C (LFO) | SPEED | SHAPE | FADE IN | FADE OUT |
| ENV page D (LFO targets) | PITCH | VOLUME | FILTER | OSC 2 |

## DRUMS

A sample-player drum machine with three kits, all CC0: **808** (synthesized), **ACOUSTIC** and
**BRUSHES** (from Karoryfer's Big Rusty Drums). Each key plays a pad by its note name, whatever the
octave:

| Note | 808 | ACOUSTIC | BRUSHES |
|---|---|---|---|
| C | kick | kick | kick |
| C# | rim | side stick | stick |
| D | snare | snare | brush snare |
| D# | clap | rimshot | mallet |
| E | cowbell | ride | brush ride |
| F | low tom | floor tom | floor tom |
| F# | closed hat | closed hat | closed hat |
| G | mid tom | low tom | low tom |
| G# | maracas | pedal hat | pedal hat |
| A | high tom | high tom | high tom |
| A# | open hat | open hat | open hat |
| B | cymbal | crash | crash |

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH (pads) | KIT | TUNE | DECAY (NAT = natural length) | LEVEL |
| ENV (mix) | VOLUME | TONE | DRIVE | PAD (select without playing) |
| VOICES (kits) | KIT | KIT | | |

The last pad you hit is the selected pad, so hit the snare, then turn TUNE to retune the snare.
Closed and pedal hats cut off a ringing open hat. You can add your own kits: see
`otto/docs/DRUMS.md`.

With the ARP on, holding pads rolls them at the ARP's TEMPO and RATE (see ARP below).

## PIANO

A sampled Kawai upright (FreePats, CC0), A0 to C8, with soft and hard sample layers. The keys always
play at the same velocity, so HARDNESS picks how hard they strike (up to 63 % plays the soft layer).
The sustain pedal is on the ENV screen: + puts it down, − lets it up. The samples (28 MB) load the
first time PIANO is picked, so the first note can take a moment.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH (88 keys + scope) | INSTR | HARDNESS | RELEASE | TONE (OPEN = no filter) |
| ENV (SHAPE) | VOLUME | DECAY (NAT = rings out) | PEDAL (ON / OFF) | TRANSPOSE (±24) |
| VOICES (instruments) | INSTR | INSTR | | |

More instruments: any folder in `/opt/beepboop/otto/data/instruments/` with an `instrument.json`
(see `otto/docs/PIANO.md`).

## CHIPTUNE

8-bit console sounds: pulse waves, a stepped triangle, noise and fast built-in chord arps, so one key
plays a whole chord. The envelope has 16 volume steps, like a 4-bit chip.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH page A (TONE) | WAVE: PULSE 12 / 25, SQUARE, TRIANGLE, NOISE, METAL | ARP (OFF, OCT, MAJ, MIN, ...) | SPEED (arp steps per second) | SWEEP (pitch slide) |
| SYNTH page B (WOBBLE) | VIBRATO | RATE | DELAY | PWM |
| ENV | ATTACK | DECAY | SUSTAIN (n/15) | RELEASE |

## WAVETABLE

Morphs between the eight waves of a bank. Pages A-D on the SYNTH screen pick the bank: **BASIC**
(sine to thin pulse), **VOCAL** (vowels), **SYNC** and **FOLD**.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH | WAVE (1.0-8.0) | DETUNE | CUTOFF | RESO |
| ENV page A (volume) | ATTACK | DECAY | SUSTAIN | RELEASE |
| ENV page B (wave envelope) | ATTACK | DECAY | SUSTAIN | AMOUNT |
| ENV page C (LFO) | SPEED | SHAPE | FADE IN | TO WAVE |
| ENV page D (more) | ENV>FILTER | LFO>FILTER | VIBRATO | SUB |

## ORGAN

A drawbar organ with percussion, key click, vibrato / chorus, drive and a rotary speaker. Page A on
the SYNTH screen flips the rotary between SLOW and FAST while you play.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH (drawbars) | DRAWBAR (16' to 1') | LEVEL (0-8) | PRESET (JAZZ, BALLAD, GOSPEL, ROCK, FULL, FLUTE, REED, CHURCH) | ROTARY: OFF / SLOW / FAST |
| ENV page A (percussion) | PERC: OFF / 2ND / 3RD | DECAY | PERC LVL | CLICK |
| ENV page B (tone) | VIBRATO: V1-V3, C1-C3 | DRIVE | ROT DEPTH | VOLUME |

## PLUCK

Plucked strings (Karplus-Strong). Pages A-D on the SYNTH screen pick the model: **GUITAR**, **HARP**,
**KALIMBA** (TONE becomes OVERTONE) and **SITAR**.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH | DECAY (ring time) | TONE | POSITION (where it's plucked) | HARDNESS |
| ENV | MUTE (damping on release; max = RING) | DOUBLE (12-string chorus) | VIBRATO | BODY |

## GRAIN

Plays a sound as a cloud of short overlapping grains, pitched by the keys. The VOICES screen picks the
source: built-in VOX, BELLS, STRINGS, WIND and MUSIC BOX, or any pass you recorded on the tape (marked
TAPE, see TAKES below). Any WAV dropped into `/opt/beepboop/otto/data/granular/` shows up too.

| Screen | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| SYNTH | POSITION | SIZE (10-800 ms) | DENSITY (grains per second) | SPRAY |
| ENV (shape) | ATTACK | RELEASE | SCAN (HOLD, or move through the sound) | SPREAD (random pitch) |
| VOICES (sources) | SOURCE | SOURCE | | |

Try: a pad from VOX with SIZE 200 ms, DENSITY 25, SPRAY 30 %, a long ATTACK and RELEASE.

## VOICES (F4)

| Blue | Green | Yellow | Red |
|---|---|---|---|
| MODE: POLY, MONO, UNISON, DUO | POLY: random, MONO: sub osc, UNISON: detune, DUO: interval | GLIDE | LEGATO / RETRIGGER |

## ARP (F1)

| Page | Blue | Green | Yellow | Red |
|---|---|---|---|---|
| A | STYLE: up, down, up-down, down-up, up-down inclusive, down-up inclusive, manual, chord, random | OCTAVE mode | TEMPO (40-300 BPM) | RATE: 1/4, 1/8, 1/8T, 1/16, 1/16T, 1/32 |
| B | STYLE | OCTAVE mode | TEMPO | LENGTH (note length) |

Click any knob to turn the arp on or off.

## MASTER (MASTER key)

Blue knob = output volume, for both the speaker and the headphone jack. It starts at full volume.
Green knob = **SPEAKER** on (up) / off (down). Off silences the built-in speaker; the headphone jack
keeps playing. Both are saved. With keys only: press MASTER again to select the green knob, then + / −.

## Tape recorder / looper (FN + F4, see the keymap note)

Four mono tracks, up to 6 minutes, recording what the synth plays. It doubles as a looper.

| Control | Does |
|---|---|
| PLAY | play / stop (any screen) |
| SHIFT + PLAY | back to the start (loop start if the loop is on) |
| REC | punch in / out on the armed track; starts playback if stopped |
| SHIFT + REC | erase the armed track (only while stopped, no undo) |
| blue / green / yellow / red knob | level of track 1 / 2 / 3 / 4 |
| knob click | arm that track |
| SHIFT + blue / green knob | move the play head 0.1 s / 2 s per step |
| SHIFT + blue click | loop start = here |
| SHIFT + green click | loop end = here, loop on, jump back to the start |
| SHIFT + yellow click | loop on / off |
| SHIFT + red click | overdub / replace |

**Making a loop:** arm a track (click its knob), press REC and play. At the end of the phrase press
SHIFT + green click: the loop closes and jumps back while still recording, so the next pass overdubs.
Press REC to stop recording. Arm another track and press REC again to layer on a separate track.

Tracks live in RAM and are saved as WAV files to `/opt/beepboop/otto/data/tape/track1.wav` ...
`track4.wav` two seconds after recording stops (and once a minute during long takes). Files are written
safely, so switching off can't leave a half-written track. Any 16-bit WAV dropped there loads at start.

## TAKES (FN + F3)

Every pass you record on the tape is also kept as a **take**: a clean copy of just what you played.
On the TAKES screen you can play a take on its own, change its tempo without changing its pitch,
quantize it, and send the result to any tape track. The original take is never changed.

| Knob | Turn | Click |
|---|---|---|
| blue | pick a take (the top row, TAPE, holds the tape's tempo and click) | play / stop the take, looped |
| green | the take's tempo (BPM) | back to the tempo it was played at |
| yellow | quantize: OFF, 1/4, 1/8, 1/8T, 1/16, 1/16T, 1/32 | strength: 100, 75, 50 % |
| red | where it goes: TRACK 1-4, or DELETE | do it (DELETE needs a second click within 3 s) |

A take goes onto the track at the loop start when the loop is on, otherwise at the play head, and
follows the tape's OVERDUB / REPLACE setting. To record in time, set the tempo on the TAPE row and turn
the click to REC. Takes are saved in `/opt/beepboop/otto/data/tape/takes/`. More: `otto/docs/TAKES.md`.

## MIDI

OTTO opens an ALSA MIDI input called **OTTO in**. A class-compliant USB MIDI keyboard plugged into
the I/O plate should be able to play it once connected with `aconnect` (untested; it's not
connected automatically).

<!-- pagebreak -->

# Power and battery

![Power chain](img/power.svg)

- **Battery:** two Samsung 35E 18650 cells in series (2S, 7.2 V nominal, 8.4 V full, about 25 Wh), in
  individual holders on the floor, glued and zip-tied.
- **Protection:** a 2S protection board guards against over-charge, over-discharge and shorts, and a
  5 A fuse sits on the pack's positive lead.
- **Charging:** USB-C, left side. The charger sits on the pack side of the switch, so it charges with
  the unit off. Playing while charging works, but charges slowly (the charger tops out around 15 W).
- **Runtime:** roughly 5-6 hours on the Pi 2B (worked out from the pack size and a 4 W draw; not
  measured yet).
- **Never** power the Pi from its own micro-USB port while the battery is connected: the 5 V rail is fed
  into the GPIO header, and two supplies would fight.

**Battery care.** The protection board does not balance the cells, so they can drift apart over many
cycles. Every few months, or when the runtime drops, open the floor and measure each cell: they
should be within about 0.05 V of each other. If not, charge them individually on a hobby charger
before putting them back. A balancing 2S BMS is a drop-in upgrade (same B+ / BM / B− / P+ / P−
wiring).

**Brown-outs.** If the Pi reboots by itself or the sound crackles under load, check
`vcgencmd get_throttled` over SSH. `0x0` is good; anything else means the 5 V rail is sagging.

## Switching off

The power button cuts the power with Linux running, so BEEPBOOP is built to survive that:

- **The system is read-only.** The SD card's system partition is mounted read-only (Raspberry Pi OS
  overlay file system), so a power cut can't corrupt it. Changes to the system are kept in memory and
  are gone after a restart.
- **Your data has its own partition.** Sounds, settings and recordings are on a separate writable
  partition mounted at `/data` (`/data/otto`). OTTO saves its state every 3 seconds when something
  changed, and the tape saves a track 2 seconds after recording stops. Every file is written to a
  temporary file first and then renamed, so a power cut keeps either the old or the new version.
- **Shut down with the keys** when you can: hold **SHIFT + MASTER** for 3 seconds. OTTO saves the
  state, the tape and the takes, shows **OK TO SWITCH OFF**, and Linux halts. The picture stays on
  the screen; press the power button.
- **Low battery:** with the battery sense fitted (see [Power](#power) in the wiring reference) and
  switched on, BEEPBOOP saves and shuts down by itself when the pack stays under 6.4 V (3.2 V per
  cell) for 30 seconds. Charge it, then switch off and on again.

What can still be lost: changes from the last 3 seconds, and a recording that is still being written
when the power goes.

<!-- pagebreak -->

# Connecting to a computer

- **Ethernet (easiest):** plug a cable from a laptop straight into the Ethernet port on the I/O plate.
  No router needed: `ssh beep@beepboop.local` works over link-local addressing on macOS, Linux and
  Windows 10+.
- **Wi-Fi:** the Pi 2B has no built-in Wi-Fi, so it uses a USB Wi-Fi dongle on the I/O plate. To join a
  new network, SSH in over Ethernet and run `sudo nmtui`.
- **USB:** the Pi 2B can only be a USB *host*, so it can't show up on a laptop over USB. Use its USB
  ports for a MIDI keyboard, a USB stick, a USB audio interface or a regular keyboard (any USB
  keyboard drives OTTO with the same keys as the Pico).

Login: user **`beep`**, password: ______________________

<!-- pagebreak -->

# The software

## What runs at boot

| Service | What it does |
|---|---|
| `beepboop-keys` | reads the Pico's key frames from the serial port (`/dev/serial0`, 115200 baud) and turns them into a virtual keyboard called *BEEPBOOP keys (serial)*. It also reads the battery voltage and does the low-battery shutdown (settings in `/etc/default/beepboop`) |
| `beepboop-splash` | the boot screen (see below); starts first thing in boot, waits for the screen driver, exits once OTTO runs. Never runs at shutdown |
| `beepboop-otto` | starts OTTO from `/opt/beepboop/otto` through `/opt/beepboop/otto-run.sh`, which finds the screen's framebuffer and sends audio to the JustBoom (`hw:snd_rpi_justboom_dac,0`) |

Useful commands:

```sh
systemctl status beepboop-otto beepboop-keys
journalctl -u beepboop-otto -f            # OTTO's log, live
sudo systemctl restart beepboop-otto       # restart OTTO
sudo evtest                                # watch key presses (pick "BEEPBOOP keys (serial)")
vcgencmd get_throttled                     # power health, want 0x0
cat /run/beepboop/battery                  # pack voltage in mV (needs the battery sense)
beepboop-readonly status                   # is the system read-only?
```

Files: OTTO's sounds and state are in `/data/otto/` (`state.json`, `tape/`, `drums/`,
`instruments/`, `granular/`), on the writable data partition. Without a data partition OTTO uses
`/opt/beepboop/otto/data/`. Its settings are in `/opt/beepboop/otto/ottoconf.json`. Extra options go in the service:
`sudo systemctl edit beepboop-otto`, then for example
`Environment=OTTO_AUDIO_DEVICE=hw:1,0` or a new `ExecStart=` with `-o '/KeyEncoders/enabled=false'`.

`/boot/firmware/config.txt` has a `# BEEPBOOP` block with the screen overlay
(`dtoverlay=pitft22,rotate=270,...`). The serial console is off and the UART is on, so the Pico can
use it.

## Changing the system (read-only root)

The system partition is read-only, so `apt install`, `install.sh` or editing files outside `/data`
only lasts until the next restart. To make a lasting change:

```sh
sudo beepboop-readonly off && sudo reboot     # writable again
# ... install or change things ...
sudo beepboop-readonly on && sudo reboot      # read-only again
```

`install.sh` refuses to run while the system is read-only. `/data` stays writable in both modes.

**Battery shutdown settings** are in `/etc/default/beepboop` (`BATTERY_SHUTDOWN=1` switches it on;
`BATTERY_SCALE` calibrates the reading against a meter). Change them with the system writable, then
`sudo systemctl restart beepboop-keys`.

## Boot screen

As soon as the screen driver loads (it is loaded early, from `/etc/modules-load.d/beepboop-splash.conf`),
`/usr/local/bin/beepboop-splash` paints the boot screen. With no
picture installed it draws the built-in one below: the green 14-segment logo and the unit name, with
a bar that sweeps while Linux boots. Once OTTO is starting it reads *STARTING OTTO* and keeps
sweeping until OTTO draws its first screen. If OTTO hasn't started after two minutes it reads
*NO OTTO - SEE MANUAL* (see Troubleshooting).

![Built-in boot screen](img/splash-builtin.png)

**Your own picture:** any PNG works; 320 x 240 fills the screen exactly (other sizes are scaled to
fit, with black borders). The panel is 16-bit colour, so smooth gradients band slightly. Install it
with the root writable (if the read-only root from the power-off update is on, run `sudo beepboop-readonly off && sudo reboot` first):

```sh
sudo cp my-splash.png /etc/beepboop/splash.png     # back to the built-in screen: sudo rm it
sudo systemctl start beepboop-splash                # preview it now (OTTO redraws over it)
```

The Linux text console and Raspberry Pi OS's own splash (Plymouth) are kept off the screen:
`cmdline.txt` has `fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0` (the console goes to
HDMI when there is one), and the splash moves or unbinds the console again at start in case the
screen ends up as a different framebuffer.

A picture is painted once and the program exits, so it costs nothing after boot. Files:
`firmware/pi/splash/` in the beepboop repo; a picture saved there as `splash.png` ships in the
next install bundle.

## Where the code lives

| Repo | What |
|---|---|
| `github.com/nolangormley/beepboop` | this device: case, wiring, Pico firmware, Pi scripts, these docs. OTTO is a git submodule in `otto/` |
| `github.com/nolangormley/otto-pi` | the OTTO fork: Pi 2B build (`pi2` board), screen driver, key input, tape and takes, the extra engines, UI |
| `github.com/bitfieldaudio/OTTO` | upstream OTTO (no commits since January 2023) |

## Updating OTTO

OTTO is cross-compiled for 32-bit ARM on an x86-64 Linux machine with Docker (the Pi 2B is too small
to build Skia, and Apple Silicon Macs can't run 32-bit ARM). Full steps: `otto/BUILD.md`. In short:

```sh
docker build -t otto-xbuild scripts/xbuild
docker run --rm -v "$PWD":/src -w /src otto-xbuild sh -c '
  cmake -S . -B build-armhf -G Ninja -DOTTO_BOARD=pi2 \
    -DCMAKE_TOOLCHAIN_FILE=cmake/toolchains/armhf-linux-gnueabihf.cmake \
    -DCMAKE_BUILD_TYPE=Release -DOTTO_BUILD_TESTS=OFF &&
  ninja -C build-armhf otto_exec &&
  arm-linux-gnueabihf-strip -o build-armhf/otto-armhf build-armhf/bin/otto'
```

Then pack and install it with the bundle scripts in `firmware/pi/`:
`make-bundle.sh path/to/otto-armhf otto` on the build machine, copy
`beepboop-pi-bundle.tar.gz` to the Pi, and run `tar xzf beepboop-pi-bundle.tar.gz && sudo beepboop/install.sh`.
The installer is safe to re-run and keeps your `data/` folder.

To try OTTO on a desktop without the device, build the default (emulator) board on Linux; its key
map is in `docs/emulator-keybinds.png`.

## Reflashing the Pico (keys and knobs)

The Pico runs [QMK](https://qmk.fm). Source: `firmware/pico/qmk/beepboop/` (`keyboard.json` is the
hardware, `keymaps/default/keymap.c` the keymap and the serial link).

```sh
cp -r firmware/pico/qmk/beepboop ~/qmk_firmware/keyboards/
qmk compile -kb beepboop -km default
```

1. Open the floor and plug the Pico into a computer with a micro-USB cable while holding its
   **BOOTSEL** button (or hold the **PLAY** key while plugging in).
2. Copy the `.uf2` file onto the `RPI-RP2` drive that appears.
3. Unplug and close up. Don't leave the Pico's USB plugged into the Pi: OTTO would see every key twice.

While plugged into a computer the Pico also works as a normal USB keyboard, which is a handy test.

<!-- pagebreak -->

# Wiring reference

Everything inside, as built. Source files: `hardware/wiring/` and `docs/manual/gen_diagrams.py`
(which draws these diagrams).

## Overview

![System overview](img/system.svg)

## Raspberry Pi header

The JustBoom DAC is stacked on the Pi. Every other connection is soldered to the JustBoom's
unpopulated **P2** GPIO breakout, which repeats the Pi header pin for pin. That way the Pi can be
lifted out without desoldering anything.

![Pi header map](img/pi-header.svg)

| Pin | Signal | Goes to |
|---|---|---|
| 1 | 3V3 | PiTFT 3V3 |
| 2 | 5 V | **buck 5 V output (this powers the Pi)** |
| 4 | 5 V | PiTFT 5V (backlight) |
| 6 | GND | buck GND |
| 8 | GPIO14 TXD | Pico GP1 (RX) |
| 10 | GPIO15 RXD | Pico GP0 (TX) |
| 12 | GPIO18 I2S BCLK | JustBoom (on the HAT) + MAX98357A BCLK |
| 19 | GPIO10 MOSI | PiTFT MOSI |
| 22 | GPIO25 | PiTFT DC |
| 23 | GPIO11 SCLK | PiTFT SCLK |
| 24 | GPIO8 CE0 | PiTFT CS |
| 35 | GPIO19 I2S LRCLK | JustBoom + MAX98357A LRC |
| 37 | GPIO26 | MAX98357A SD (speaker on / off: OTTO pulls it low to mute) |
| 40 | GPIO21 I2S DOUT | JustBoom + MAX98357A DIN |
| any GND | GND | Pico GND, amp GND (pin 34 or 39, close to the I2S pins) |

The JustBoom also uses I2C (pins 3, 5) and its ID EEPROM (27, 28) through the stacking header.

## Screen (Adafruit PiTFT 2.2", product 2315)

Not stacked: hand-wired with 7 leads from the PiTFT's labelled breakout row (**5V0, GND, MO, CK, C0,
25**, plus 3V3 from its header pin 1) to the JustBoom's P2 (table above). The panel is mounted turned
180° (header edge toward the back wall), hence `rotate=270` in `config.txt`.

- **Not wired:** MISO, pin 12 (backlight PWM: the backlight stays on through the board's own pull-up),
  the ID EEPROM pins 27/28 (would clash with the JustBoom's), and the 4 PiTFT buttons.
- Driver: the `pitft22` overlay (fbtft `fb_ili9340`); OTTO draws to it with Skia's CPU renderer.

## Pico, keys and knobs

![Pico pin map](img/pico.svg)

| Pico | Goes to |
|---|---|
| GP0 (pin 1) | Pi pin 10 (RXD) |
| GP1 (pin 2) | Pi pin 8 (TXD) |
| GND (pin 3) | Pi GND |
| VSYS (pin 39) | buck 5 V |
| GP2-GP6 | matrix rows R0-R4 |
| GP12, GP11, GP10, GP9, GP8, GP7 | matrix columns C0-C5 (as built: C0, the L-key band, is on GP12) |
| GP13 / GP14 / GP15 | encoder 1 (blue) CLK / DT / SW |
| GP16 / GP17 / GP18 | encoder 2 (green) CLK / DT / SW |
| GP19 / GP20 / GP21 | encoder 3 (yellow) CLK / DT / SW |
| GP22 / GP26 / GP27 | encoder 4 (red) CLK / DT / SW |
| GP28 / AGND | battery sense: 120 kΩ from the switched pack voltage (buck VIN), 33 kΩ to AGND, optional 100 nF to AGND |
| 3V3 OUT (pin 36) / GND (pin 38) | all four KY-040 encoder boards (+ / GND). **Never 5 V.** |

**Serial link:** QMK copies every keyboard report onto UART0 at 115200 baud, 8N1, as a 10-byte frame:
`B0 0B mods k0 k1 k2 k3 k4 k5 xor`, where `xor` is the XOR of `mods` to `k5`. `beepboop-keys` on
the Pi checks the frame and replays it as key presses.
Once a second the Pico also sends its battery reading: `B0 0C lo hi 00 00 00 00 00 xor`, the
10-bit GP28 reading (0-1023 = 0-3.3 V at the pin). The Pi multiplies it by `BATTERY_SCALE` (15.0) to
get the pack voltage in millivolts.

### Key matrix

5 rows × 6 columns, one 1N4148 diode per switch, **ROW2COL**: current flows row → switch → diode
→ column, with the diode's black band toward the column wire.

| | C0 GP12 | C1 GP11 | C2 GP10 | C3 GP9 | C4 GP8 | C5 GP7 |
|---|---|---|---|---|---|---|
| **R0** GP2 | PLAY | C | E | G | B | D' |
| **R1** GP3 | REC | D | F | A | C' | SHIFT |
| **R2** GP4 | + | C# | D# | F# | A# | C#' |
| **R3** GP5 | − | FN | F2 SYNTH | G# | F5 FX1 | D#' |
| **R4** GP6 | MASTER | F1 ARP | F3 ENV | F4 VOICES | F6 FX2 | F7 SENDS |

![Matrix rows, solder side (as built)](img/matrix_rows_solder_side.png)

![Matrix rows, top view](img/matrix_rows_top_view.png)

**Test a key with a meter:** diode mode, red on the row, black on the column, press the key: about
0.6 V. Open with the key up or the leads reversed.

### What each key sends

The Pico types ordinary keyboard keys, the same ones OTTO's desktop emulator uses, so any USB
keyboard can stand in for it:

| OTTO control | Key |
|---|---|
| blue / green / yellow / red knob +1 | `q` / `w` / `e` / `r` |
| blue / green / yellow / red knob −1 | `a` / `s` / `d` / `f` |
| knob clicks | `Ctrl` + `q` / `w` / `e` / `r` |
| ARP, SYNTH, ENV, VOICES | `1`, `2`, `3`, `4` |
| FX1, FX2, SENDS, SLOTS | `5`, `6`, `7`, `8` |
| PLAY, MASTER | `p`, `m` |
| PAGE A-D | `z`, `x`, `c`, `v` |
| + / − | `Up` / `Down` |
| SHIFT | `Left Shift` |
| SEQUENCER, SAMPLER, LOOPER, MIXER | `F1`, `F2`, `F3`, `F4` |
| REC, SETTINGS, EXTERNAL | `F5`, `F6`, `F7` |
| SIGMA, OMEGA, TWIST 1, TWIST 2 | `F8`, `F9`, `F10`, `F11` |
| sequencer/piano keys 0-15 | `Alt` + `q` ... `p`, `c`, `v`, `b`, `n`, `m`, `,` |
| channel keys 0-9 | `Alt` + `3`, `4`, `6`, `7`, `8`, `s`, `d`, `g`, `h`, `j` |

## Audio

![Audio wiring](img/audio.svg)

| Part | Pin | Goes to |
|---|---|---|
| HP jack (PJ-324M) | T / R / S | JustBoom left / right / GND (from the pads of its removed RCA jacks) |
| | T-NC | nothing |
| | R-NC | nothing |
| MAX98357A | Vin / GND | buck 5 V / GND |
| | BCLK / LRC / DIN | header pins 12 / 35 / 40 |
| | SD | Pi pin 37 (GPIO26) |
| | GAIN | open (9 dB); 100 kΩ to GND gives 15 dB |
| | + / − | speaker (never to GND: bridged output) |
| IN jack | T / R / S | 15 cm leads, not connected (no input hardware yet) |

The amp listens to the same I2S stream as the JustBoom, so speaker volume = OTTO's volume. The
JustBoom's ALSA "Digital" mixer changes only the headphone jack.

Full soldering guide: `hardware/wiring/AUDIO.md`.

## Power

| From | To |
|---|---|
| cell 1 − | BMS B− |
| cell 1 + / cell 2 − (series link) | BMS BM |
| cell 2 + | BMS B+ |
| BMS P+ / P− | charger BAT+ / BAT−, and the pack output |
| BMS P+ | 5 A fuse → power switch C/NO → buck VIN |
| buck VIN (switched pack +) | 120 kΩ → Pico GP28; 33 kΩ GP28 → Pico AGND (battery sense: 8.4 V gives 1.81 V) |
| BMS P− | buck GND |
| buck 5 V out (set to 4.9 V) | P2 pin 2 (+ pin 6 GND), Pico VSYS, MAX98357A Vin, switch LED + |

<!-- pagebreak -->

# Opening it up

![Exploded view](img/case-exploded.png)

- **Keys:** the switch plate comes out from the top: 9 M2 countersunk screws around its edge. The
  matrix wires have slack to the Pico, so you can lift it out without opening the floor.
- **Everything else:** 7 M3 screws hold the floor. Lower it carefully: the Pi stack, the Pico and the
  battery come with it.

![Inside](img/case-internals.png)

![Power bays on the floor](img/case-power_bays.png)

**Swapping the Pi** (for a 3B+, 4 or 5): unscrew the floor, lift off the JustBoom (the screen and power
wires stay soldered to its breakout), unplug the Pico's 4 serial wires, swap the Pi, fit the matching
I/O plate (`hardware/case/stl/io_shield_pi23.stl`, `io_shield_pi4.stl` or `io_shield_pi5.stl`), and
close up. A Pi 5 needs a low stick-on heatsink (no Active Cooler: no room), `usb_max_current_enable=1`
in `config.txt`, and a check that the 5 V buck really delivers 5 A. The 32-bit OTTO build runs on any
of them with a 32-bit OS; a 64-bit OS needs a rebuild. More in `docs/UPGRADES.md`.

**Printing parts:** all STLs and OpenSCAD sources are in `hardware/case/`; keycaps (resin) are in the
project files. The case prints in PLA on a 256 mm bed without splitting.

<!-- pagebreak -->

# Troubleshooting

| Symptom | Check |
|---|---|
| Nothing lights when switched on | Charge it. Then the fuse, and the protection board (most latch off after a short until the charger is connected). |
| Screen lit but blank / white | OTTO hasn't started: `journalctl -u beepboop-otto -b`. White with backlight = DC (pin 22) or CS (pin 24) loose. |
| Boot screen says *NO OTTO - SEE MANUAL* | OTTO didn't start within two minutes: `journalctl -u beepboop-otto -b` |
| No boot screen, OTTO appears later | `journalctl -b -u beepboop-splash`; `ls /sys/class/graphics/` and `cat /sys/class/graphics/fb*/name` should show the `ili9340` panel |
| Picture upside down | swap `rotate=270` for `rotate=90` in the `# BEEPBOOP` block of `/boot/firmware/config.txt`, reboot |
| Keys do nothing | `systemctl status beepboop-keys`; `sudo evtest` on *BEEPBOOP keys (serial)*. Still nothing: stop both services and dump the raw serial port (below). |
| One row or column of keys dead | a row / column wire or a diode: see the matrix table |
| Keys typed twice | the Pico's USB is plugged into the Pi as well as the serial link. Unplug the USB. |
| No sound from the jack | `aplay -l` should list `snd_rpi_justboom_dac`; check the MASTER volume |
| No sound from the speaker | SPEAKER OFF on the MASTER screen? Measure the amp's SD pin (Pi pin 37): about 0.4 V or more = on, under 0.16 V = muted |
| Crackle from the speaker | see Known issues: the amp's I2S wires and grounding |
| Random reboots, glitches under load | `vcgencmd get_throttled` should be `0x0`; otherwise the 5 V rail sags |
| Can't reach `beepboop.local` | a VPN on the laptop can block the local network; turn it off or allow local network access |

Raw serial dump (each key press should print a line starting `b0 0b`):

```sh
sudo systemctl stop beepboop-keys beepboop-otto
python3 -c "import serial; s=serial.Serial('/dev/serial0',115200); [print(s.read(10).hex(' ')) for _ in iter(int, 1)]"
```

Nothing at all: TX/RX swapped, no common ground, or the serial console still owns the port. Lines that
don't start `b0 0b`: a loose wire or the wrong baud rate.

<!-- pagebreak -->

# Known issues

- **Pitches (keymap).** OTTO maps its 16 "sequencer" keys to white notes (B, C, D ... C) and its 10
  "channel" keys to the black notes in between. The Pico keymap sends the 16 sequencer keys for the
  17 keyboard keys in chromatic order, so every key, black or white, plays a natural note:
  C plays B, C# plays C, D plays D, D# plays E, and so on up to D#' = C. No sharps or flats are
  reachable from the keyboard. The fix is in the keymap (white keys → sequencer keys, black keys
  → channel keys). Found by reading the code; confirm by ear.
- **FN + F4 / F5** are swapped against the keycaps (LOOPER is on FN + F5) until the keymap pull request
  is flashed.
- **Hard power-off** loses up to 3 seconds of sound changes, and a recording that is being saved at
  that moment. See [Switching off](#switching-off). Keep a backup image of the card anyway.
- **Speaker crackle** that doesn't change with volume: under investigation. Likely the long, thin
  BCLK / LRC / DIN wires to the amp or its ground return. Shorten them (under 10 cm), twist each with
  a ground wire, and ground the amp at header pin 34 or 39.
- **Screen line.** This panel has a permanent thin vertical line (a factory bond defect). A new Adafruit
  2315 panel fixes it.
- **Many OTTO screens aren't built yet:** FX1, FX2, SENDS, SEQUENCER, MIXER, SETTINGS,
  EXTERNAL, SIGMA, OMEGA, TWIST 1/2. Those keys do nothing.
- **No audio input.** The JustBoom is output-only. The IN jack has leads only.
- **Tape:** mono, records the internal synth only, punch-in in replace mode can click, no undo,
  no varispeed or reverse yet.
- **Default audio device.** Run by hand, OTTO picks HDMI and aborts. `otto-run.sh` passes the JustBoom.
- **Power:** feeding 5 V into the GPIO pins bypasses the Pi's polyfuse; the BMS and the fuse are the
  only protection.
- **Upstream:** bitfieldaudio/OTTO has been idle since January 2023, so everything new is in the fork.

<!-- pagebreak -->

# TODO

In rough priority order, with the pull request number where one is waiting.

**Before it ships**

1. **Flash the merged Pico firmware.** The serial-link fix (beepboop PR #10), the as-built column
   order (#5) and the keymap fixes below are all in `main` now. Rebuild from `main` and flash.
2. **Fix the pitches** (Known issues): white keys send sequencer keys 1-9, black keys channel keys
   0-6, so C to D#' plays C3 to D#4 chromatically. Check by ear, and check that the drum pads land on
   the right keys.
3. **FN + F4 = LOOPER, FN + F5 = MIXER** to match the caps: merged (beepboop PR #3), check it after flashing.
4. **Make it safe to switch off:** add the data partition and switch the read-only system on
   ([Switching off](#switching-off), `docs/BRINGUP.md`), flash the battery-sense Pico firmware, fit the
   GP28 divider, check `/run/beepboop/battery` against a meter, then set `BATTERY_SHUTDOWN=1`.
5. **Finish the audio wiring:** HP jack and MAX98357A (`hardware/wiring/AUDIO.md`; the speaker switch on Pi pin 37 replaces its mute circuit,
   beepboop PR #8), and sort out the speaker crackle.
6. **Check power before closing the case:** `vcgencmd get_throttled` = `0x0` under load, on battery.
7. **Set up the network** for the new owner (Wi-Fi, SSH key), and fill in the login on the
   [Connecting](#connecting-to-a-computer) page.
8. **Point the `otto/` submodule at otto-pi `main`.** The open pull requests were merged on
   2026-12-15, and the Pi runs that `main`.
9. **Decide whether to turn off keys-only mode** now that the knobs are in (gives + / − back to the
   octave).

**Later**

10. **Soft power-off button:** have the button ask Linux to shut down (a GPIO line plus a power-hold
    switch or the buck's EN pin), so SHIFT + MASTER isn't needed.
11. **Audio input:** a stereo line-in USB audio board in the floor's ADC bay, wired to the IN jack and
    looped out to a USB port (docs/DECISIONS.md #1). Then sampling and recording external audio.
12. **Build the missing screens:** sequencer, sampler, effects (FX1 / FX2 / SENDS), mixer, settings.
    (TAKES now sits on the SAMPLER key.)
13. **Tape extras:** varispeed, reverse, scrubbing with the knobs, cut / paste, bouncing tracks.
14. **MIDI:** auto-connect USB MIDI keyboards to "OTTO in".
15. **Open decisions** in `docs/DECISIONS.md`: single USB-C port (#2), PiTFT buttons (#5), offering the
    fixes upstream (#6), the repo licence (#7).
16. **Replace the lined screen** (Adafruit 2315) if it bothers you.
17. **Custom PCB:** a HAT-style main board that replaces the hand wiring is drafted (beepboop PR #7).
18. **Pi 5 I/O plate:** its port positions are a guess; check against a real board.

<!-- pagebreak -->

# Credits and licences

- **OTTO** is by Bitfield Audio and the OTTO contributors (github.com/bitfieldaudio/OTTO), licensed
  CC BY-NC-SA 4.0 (no commercial use). The `otto/` submodule keeps that licence and its credits.
  BEEPBOOP is an independent enclosure and fork, with no OTTO branding copied.
- **Drum kits:** 808 synthesized for this project; ACOUSTIC and BRUSHES from Karoryfer Samples' *Big
  Rusty Drums*, all CC0.
- **Piano:** FreePats *Upright Piano KW*, CC0. The GRAIN sources and the wavetables are synthesized
  for this project.
- **Adafruit PiTFT 2.2"** board files © Adafruit, CC BY-SA.
- **QMK** firmware, GPL-2.0.
- Case, wiring, firmware and docs in the beepboop repo: see its `LICENSE`.
