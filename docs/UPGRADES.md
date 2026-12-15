# Upgrades

BEEPBOOP was built to be hacked on. The first unit runs on a Raspberry Pi 2B, the slowest board
it could get away with, so almost every upgrade below is about giving it more headroom. Each section
says what's already prepared, what you'd need to buy or change, and what's untested.

## 1. Swap the Pi (3B+, 4 or 5)

The case takes any 85 x 56 mm Pi. The Pi's USB/Ethernet end sits against the right wall behind a
swappable printed I/O plate, like a PC motherboard: print the plate for your model
(`io_shield_pi23.stl`, `io_shield_pi4.stl` or `io_shield_pi5.stl`). Power comes in through the GPIO
5 V pins, audio comes from the DAC, and the Pico talks to the Pi over the header UART, so nothing
else plugs into the Pi. The step-by-step is in
[hardware/case/README.md, "Swapping the Pi"](../hardware/case/README.md#swapping-the-pi-2b---3b--3b--4--5).
The short version is to lift out the DAC (the screen and power wires stay soldered to it), unscrew
the Pi and drop the new one in.

- **Pi 3B+ / 4:** same 11 mm standoffs. Add a stick-on heatsink to the Pi 4, because it runs warm
  under the DAC.
- **Pi 5:**
  - Fit the Active Cooler, then replace the DAC standoffs with 17 mm M2.5 standoffs plus a 40-pin
    extension header. Set `pi_model = "5"` in `params.scad` to re-check clearances.
  - Add `usb_max_current_enable=1` to `config.txt`, because the Pi 5 can't detect a 5 A supply on
    the GPIO pins and otherwise limits its USB ports to 600 mA.
  - Check that the JustBoom overlay works on the Pi 5 before you commit to it (untested).
- **Power:** the 5 V buck is a TPS565201 board. The chip is rated 5 A, but check that the board
  you have (inductor, traces) really delivers 5 A before relying on it for a Pi 5. Two other parts
  limit current too:
  - The small 2S protection board trips at roughly 3-5 A. A Pi 5 under load pulls about 4 A or more
    from the pack, so swap in a 2S protection board rated 8-10 A.
  - The 12 mm LED pushbutton switches the whole pack current. Small pushbuttons like this are often
    rated only 2-3 A, which is plenty for a Pi 2B (under 1 A from the pack) but not for a Pi 5. Check
    its rating, or have it switch a MOSFET or the buck's enable pin instead.
- **Software:** the current build is 32-bit (armhf), cross-compiled; see
  [otto/BUILD.md](https://github.com/nolangormley/otto-pi/blob/pi2/cross-build/BUILD.md). It runs on
  any Pi with a 32-bit OS. For a 64-bit OS, build natively on the Pi 4/5 (it's fast enough) or add
  an aarch64 toolchain file next to the armhf one. On a faster Pi you can raise `OTTO_FPS` and drop
  the audio buffer size.
- **USB device mode (Pi 4/5 only):** the USB-C port on a Pi 4 or 5 can act as a USB *device*
  (the `dwc2` gadget driver), so BEEPBOOP could show up on a laptop as a USB-MIDI instrument or a
  drive full of recordings. The 2B can't do this. Two catches:
  - That port faces the back wall and has no panel extension yet. You'd need a short USB-C panel
    extension and a new back-wall cutout.
  - The Pi is powered through GPIO, so stop the laptop's 5 V from back-feeding into it. Use a cable
    or extension with VBUS cut, or put a diode in it.

## 2. Battery care

The pack is two Samsung 35E 18650 cells in series (2S, about 25 Wh) in a cradle salvaged from a
headlamp, charged over USB-C by an IP2326 2S charger. A 12 mm latching pushbutton with an LED
ring is the power switch; the charger sits on the pack side, so it charges with the switch off. Expect roughly 5-6 hours on the Pi 2B.

The 2S protection board guards against over-charge, over-discharge and shorts, but it does **not
balance** the cells. Over many cycles the two cells drift apart. Every few months, or whenever the
runtime drops noticeably:

1. Open the floor and measure each cell. They should be within about 0.05 V of each other.
2. If they've drifted, take the cells out and charge them on a hobby charger with a balance or
   per-cell mode, so both end up at the same voltage before you put them back in.

If you get tired of doing that, swap the protection board for a 2S BMS with balancing. They're the
same size class, and the wiring (B+ / BM / B- / P+ / P-) is identical.

## 3. Audio input

The JustBoom DAC is output-only, so there's no way to get sound in yet. Two options:

- **USB audio interface:** the easiest. Plug any class-compliant USB interface into one of the
  Pi's USB ports on the I/O plate. OTTO talks to audio through RtAudio, so you pick the device on the command line just
  like the DAC.
- **I2S ADC board:** neater, because it stays inside the case. It would share the I2S bus with the
  DAC, so look for a combined DAC+ADC HAT, or an ADC that can run as an I2S secondary alongside it.
  This needs a device-tree overlay and some testing.

Once there's an input, the fun idea is a **vocal harmonizer ("voicebox")**: sing into a mic and
OTTO pitch-shifts your voice to the notes you hold on the keys. On a Pi 2B that's probably too
heavy. On a Pi 4/5 it should be very doable.

## 4. Tape recorder extras

The 4-track tape recorder/looper is described in
[otto-pi issue #8](https://github.com/nolangormley/otto-pi/issues/8) and `docs/TAPE.md` in the OTTO
fork. These ideas didn't make the first version:

- varispeed (tape speed as pitch)
- reverse playback and scrubbing with an encoder
- cut, copy and paste of tape sections
- bouncing tracks down to free one up

## 5. Things that won't fit

- **Stereo speakers:** there's only room for the one small sealed speaker in the top-left corner.
  Over the Pi and DAC the case is full. For stereo, use the 3.5 mm output (headphones or a line cable).

## 6. Spare inputs: the PiTFT buttons

The Adafruit PiTFT 2.2" has four tactile buttons on its board, on Pi GPIO **17, 22, 23 and 27**.
In this build the screen is hand-wired rather than plugged into the header, so those four pins
aren't connected, and the case doesn't expose the buttons. (`pitft_buttons = true` in `params.scad`
adds holes and `stl/button_plungers_optional.stl` prints the plungers.) None of those GPIOs clash
with the DAC's I2S pins (18-21), so you can wire them up as extra inputs: a shift key, a panic
button, or a shortcut to the tape recorder. Read them with `libgpiod`. For a key that acts like
the others, the Pico's matrix is the better place.

## 7. Replace the screen

DMTR-1's panel has one stuck vertical line (see [KNOWN_ISSUES.md](KNOWN_ISSUES.md)).
The fix is a new Adafruit PiTFT 2.2" HAT Mini Kit, product 2315, about $25: https://www.adafruit.com/product/2315.
It's the same board, so nothing changes in software, and the mini kit ships with the header loose, which suits hand-wiring.

Wire it with the same 7 wires, with the Pi off:

| PiTFT pad | Signal | Pi header pin |
|---|---|---|
| MO | SPI MOSI | 19 |
| CK | SPI SCLK | 23 |
| C0 | SPI CE0 | 24 |
| 25 | DC (GPIO25) | 22 |
| 5v0 | 5 V, backlight | 4 |
| GND | ground | 9 |
| 3V3 (header pin 1) | 3.3 V logic | 1 |

Leave pin 12 (GPIO18) unconnected, because the DAC uses it.
Check the result with stage 4 of [BRINGUP.md](BRINGUP.md).
