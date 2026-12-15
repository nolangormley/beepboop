# BEEPBOOP main board (rev 0.1, draft)

One PCB that replaces the hand-wired key matrix, the Pico, the JustBoom DAC, the speaker amp board
and the charger / protection / buck modules. A normal 40-pin Raspberry Pi (2B, 3B, 3B+ or 4)
plugs into it from underneath, like a HAT turned upside down. The Pi 5 is out of scope.

Status: **schematic complete, all parts placed, plane fan-out done, signal routing not started, not
yet fabricated.** Read [What to check before ordering](#what-to-check-before-ordering) first.

| File | What it is |
|---|---|
| `beepboop-main.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | KiCad 9 project. Root schematic plus 5 sheets: `pi`, `power`, `mcu`, `keys`, `audio`. |
| `beepboop.kicad_sym` | The three symbols KiCad's library lacks: PCM1808, HY2120, FS8205A. |
| `gen/` | Python that generates the schematic and the board from one netlist file, `gen/design.py`. See [Regenerating](#regenerating). |
| `renders/` | Top / bottom / 3D renders. |
| `reports/` | ERC and DRC reports for this revision. |
| `beepboop-main-schematic.pdf` | The schematic as a PDF. |
| `bom.csv` | Bill of materials grouped by value, with MPN / LCSC where known. |

## What is on it

```
 USB-C ──► BQ25887 2S boost charger ──► VBAT (6.0-8.4 V) ◄── 2S 18650 pack (JST-XH: B-, mid, B+)
   │                  (cell balancing)     │   5 A fuse, HY2120 + 2x FS8205A protection on B-
   │                                       ├──► TPS565208 buck ──► +5 V (5 A) ──► Pi 5V pins 2/4, amp, LDOs
   │                                       │       ▲ EN = power button OR Pi "hold" (soft power-off)
   └─ D+/D- ──► RP2040 (QMK) ◄── 5x6 MX matrix + 4 EC11 encoders
                   │  UART0 ──► Pi GPIO14/15     SWD + RUN ◄── Pi GPIO22/23/24 (reflash from the Pi)
                   └─ ADC: battery voltage + 3 aux inputs (pots / pedal)
 Pi I2S ◄──► PCM5122 DAC (clock master, 2 oscillators) ──► headphone / line out (JST to the panel jack)
          ◄── PCM1808 ADC ◄── line in (JST to the panel jack)
          ──► MAX98357A 3 W mono amp ──► speaker (muted when headphones are plugged in)
 Pi SPI0 ──► display header J2 (generic 2.2" ILI9341 SPI module, pin-for-pin), PWM backlight
```

## Mechanics: how it sits in the case

The board lives directly under the top panel, at MX switch height, so the switches solder straight
into it and clip into the existing removable switch plate.

| Item | Height above case bottom (z, mm) |
|---|---|
| Plate / panel top | 38.10 |
| Board top (switch housings sit on it) | 33.10 |
| Board bottom | 31.50 |
| Encoder body bottom (encoders hang under the board) | about 25.0 |
| Pi PCB top (any 40-pin Pi) | about 12.0 |

Outline, in case coordinates (x from the left outer face, y from the front outer face):

- **Key zone** x 15.0 to 251.6, y 15.2 to 71.5. It clears the plate's front, left and right screw
  pads. The back pads get a notch (x 59.66) and two slots (x 117.93, 199.57).
- **Band** x 105.5 to 262.5, y 71.5 to 128.5, right of the PiTFT, under the encoders and over the Pi.
  There is a notch for the back case boss at x 121.5.
- **USB-C tab** at the left wall, y 46.5 to 62.5.
- **Left open:** the speaker and the display keep their own bosses, and the board stops short of them.

### Case changes this board needs (case v4)

1. **Encoders:** they mount *under* the board, with the bushing coming up through a 7.5 mm hole in
   the board and through the panel. Make the panel holes plain 7.3 mm through-holes, with no 12 mm
   pocket and no tab slot. Use EC11E encoders with a **25 mm** shaft to keep today's knob height
   (20 mm shafts sit 5 mm lower). There is no panel nut: the 2 mounting tabs and 5 pins hold the encoder.
2. **Pi:** it now hangs about 19.5 mm under the board on the 2x20 socket plus one 2x20 stacking riser.
   Its USB / Ethernet end stays at the right wall, but about 6 mm higher than in v3. The I/O shield
   cut-outs (`io_shield_pi23` / `pi4`) move up to match.
3. **Mounting:** the Pi mounting holes take M2.5 male-female standoffs. The male end goes up through
   the board into 4 new M2.5 inserts in short bosses on the panel underside (1.95 mm tall). Four M2
   holes (H5 to H8, in the band) take matching M2 bosses. The key zone hangs from the switch plate
   through the switches.
4. **USB-C** moves up from the floor charger to z ≈ 29.9, centred at y 54.5 on the left wall. Make the
   wall cut-out at that height (12.5 x 7 mm for the plug overmold).
5. **Floor:** the charger, buck, BMS and ADC bays go away. Only the battery holders, the power
   button body and the Pi remain under the board.
6. **Back-wall jacks stay as they are.** The jacks wire to JST-PH headers J6 (headphone, 4 pins
   including the tip switch) and J7 (line in). The speaker wires to J5.

## Pin maps

### Pi 40-pin header (J1)

| Pi pin | BCM | Net | Use |
|---|---|---|---|
| 2, 4 | 5V | +5V | board powers the Pi (back-powering: never also plug in the Pi's own power port) |
| 1, 17 | 3V3 | +3V3_PI | pull-ups for the charger status lines |
| 3, 5 | 2, 3 | I2C_SDA / SCL | PCM5122 (0x4D) and BQ25887 (0x6B) |
| 7 | 4 | PWR_SW_SENSE | power button state, `gpio-shutdown` |
| 29 | 5 | PWR_HOLD | holds the buck on until halt, `gpio-poweroff` |
| 31 | 6 | HP_DET | headphones plugged in (high) |
| 8 / 10 | 14 / 15 | UART | to RP2040 GP1 / from GP0 (same link as the Pico build) |
| 12, 35, 38, 40 | 18, 19, 20, 21 | I2S | BCK, LRCK (both driven by the PCM5122), ADC data in, DAC data out |
| 19, 21, 23, 24, 22, 13 | 10, 9, 11, 8, 25, 27 | LCD | MOSI, MISO, SCK, CS, DC, RST |
| 32 | 12 | LCD_BL | backlight PWM (through Q1/Q2) |
| 33 | 13 | AMP_EN | speaker amp enable |
| 36 | 16 | CHG_INT | charger interrupt |
| 15, 16, 18 | 22, 23, 24 | RP_SWCLK / SWDIO / RUN | reflash or reset the RP2040 from the Pi |
| 26, 11, 37 | 7, 17, 26 | spare | on J3 (unpopulated 1x5 header) |

`/boot/config.txt` (or `/boot/firmware/config.txt`):

```
dtparam=i2c_arm=on
enable_uart=1
dtoverlay=hifiberry-dacplusadc      # PCM5122 master + PCM1808 (or hifiberry-dacplus for output only)
dtoverlay=gpio-shutdown,gpio_pin=4,active_low=1
dtoverlay=gpio-poweroff,gpiopin=5,active_low=1
dtoverlay=fbtft,spi0-0,ili9341,dc_pin=25,reset_pin=27,rotate=270,speed=48000000   # generic module, /dev/fb1
```

### Display (J2)

The board is built for the cheap generic 2.2" 240x320 ILI9341 SPI module (red PCB, 1x9 header, about
$5-8; the 2.4" version has the same header and works too, but needs a bigger window). J2 is in the
module's own pin order, so a straight 9-wire cable (or a 1x9 header) connects them:

| J2 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Module | VCC | GND | CS | RESET | DC | SDI | SCK | LED | SDO |
| Board | +3V3 | GND | GPIO8 | GPIO27 | GPIO25 | GPIO10 | GPIO11 | switched 3V3 (GPIO12 PWM) | GPIO9 |

Leave the module's touch pins (if it has them) and SD-card pins unconnected. The panel is the same
ILI934x family as the Adafruit PiTFT 2.2", so OTTO's framebuffer path is unchanged: only the overlay
line in config.txt changes. Check the module's mounting holes against the case before printing; they
differ from the PiTFT's.

A bare FPC panel (no module PCB) is a few dollars cheaper but needs a panel-specific FPC connector and
backlight circuit on this board, and the pinouts vary between sellers, so it wasn't used.

### RP2040 (U7)

Same as the Pico build, so the QMK keymap carries over. The one change is **encoder 4, which moves
from GP22/26/27 to GP22/23/24**. That frees the ADC pins. A bare RP2040 has GP23/24, which the Pico
uses internally.

| GPIO | Use |
|---|---|
| GP0 / GP1 | UART0 TX → Pi RXD, RX ← Pi TXD |
| GP2-GP6 | ROW0-ROW4 |
| GP7-GP12 | COL0-COL5 (ROW2COL, diodes on the column side, as in `hardware/wiring`) |
| GP13-15, 16-18, 19-21, 22-24 | encoders 1-4: A, B, switch |
| GP25 | status LED |
| GP26 / ADC0 | battery voltage, VBAT x 33/133 (8.4 V reads 2.08 V) |
| GP27-29 / ADC1-3 | J8 aux inputs (pots or an expression pedal, 0-3.3 V) |
| USB | to the USB-C port: a normal QMK keyboard and UF2 bootloader when plugged into a computer while running (hold BOOTSEL, SW31) |

Flashing from the Pi, with no case opening (openocd 0.12+):
`openocd -f interface/raspberrypi-native.cfg -c "adapter gpio swclk 22; adapter gpio swdio 23; adapter gpio srst 24" -f target/rp2040.cfg -c "program beepboop.elf verify reset exit"`

QMK change: in `keyboard.json`, set encoder 4 `pin_a` to `GP22` and `pin_b` to `GP23`, with the
switch on `GP24`.

## Power notes

- **Charger:** BQ25887 boosts USB 5 V to charge the 2S pack at 1.5 A (default), with 4.2 V per cell
  and its own cell balancing through the mid tap. The input limit is set to 1.48 A by R (ILIM = 750 Ω),
  and the CC pins advertise a 5 V sink (5.1 k). There is **no power path**: the system always runs
  from the pack, and the charger tops it up. With the system drawing current, charging may not reach
  "done" before the 12 h safety timer. That's harmless.
- **TS:** a fixed divider makes the charger see 25 °C. To get real temperature cut-off, swap the
  10 k (NTC stand-in) for a 103AT NTC taped to the cells.
- **Protection:** HY2120-CB (4.28 V over / 2.9 V under) with 2 FS8205A in parallel on the negative
  side. Board GND = pack P-.
- **Soft power:**
  - The latching button feeds the buck enable through a diode and a 100 k resistor.
  - The Pi keeps the buck enabled through PWR_HOLD until it has halted, and reads the button on
    PWR_SW_SENSE.
  - With no Pi software set up, the button simply switches the power.
- **Buck:** TPS565208, 5.02 V (56 k / 10 k), 5 A part. A Pi 4 under load plus the amp is about 3 A.
- **3.3 V:** two AP2112K. One is digital (RP2040, flash, oscillators, DAC/ADC logic, display). The
  other is analog, for the PCM5122 AVDD/CPVDD. The PCM1808 analog side runs on 5 V behind a ferrite.

## Audio notes

- **PCM5122:**
  - It is the I2S clock master, like a HiFiBerry DAC+ Pro.
  - It enables a 22.5792 MHz (44.1 kHz family) or 24.576 MHz (48 kHz family) tri-state oscillator
    through its GPIO3 / GPIO6.
  - Output is ground-centred line level through 470 Ω / 2.2 nF, the same as the JustBoom.
  - The 3.5 mm "HP" jack is therefore a strong line out. It is loud enough on most headphones, but
    it is not a dedicated headphone amp.
- **PCM1808:** slave, I2S, 512 fs from the same oscillators. Input is 3 Vpp max. For 2 Vrms sources,
  change the 1 k series resistors to 10 k and fit the 47 k shunts (DNP).
- **MAX98357A:** mono (L+R)/2 at 9 dB. AMP_EN (GPIO13) turns it on through 470 k. The headphone jack's
  tip switch pulls HP_DET high when a plug is in, and Q5 then holds SD_MODE low, so the speaker mutes
  in hardware even if the software forgets.

## What to check before ordering

These are design assumptions I could not verify from here. Each is cheap to check against the
datasheet, and most are 0 Ω / strap changes if they turn out wrong.

1. **BQ25887:** the inductor goes between PMID and SW, and the 44 µF sits on SNS. Check this against
   the typical application in TI SLUSD89, figure 69. Also check the I2C address (0x6B in the register
   map).
2. **PCM5122 MODE1 / MODE2 straps for I2C control:** both are fitted to GND (10 k), with DNP
   pull-up positions next to them. Also check pin 10 (VCOM/DEMP, 1 µF to GND).
3. **FS8205A pinout:** D on 1/8, S1 on 2/3, G1 on 4, G2 on 5, S2 on 6/7. The KiCad footprint is
   generic TSSOP-8.
4. **Encoder mechanics:** EC11E bushing length against the stack (board 1.6 + gap 1.95 + panel 3.05).
   Print a test strip first.
5. **Stacking height:** measure the real socket + riser and set the standoff length to match. USB
   tops on a Pi 2B/3/4 sit about 2.5 mm under the board.
6. **LCSC numbers:** only a few are filled in. Run JLC's BOM matcher by value for the passives.
   Search the ICs by MPN: BQ25887RGER, PCM5122PWR, PCM1808PWR, MAX98357AETE+T, TPS565208DDCR,
   W25Q16JVSSIQ, HY2120-CB, FS8205A, and the 2 oscillators.

## Routing status

- **Layers:** 4. In1 is a solid GND plane, In2 is a +5V plane, and F.Cu / B.Cu carry GND pours.
- **Parts:** all SMD parts are on the **bottom**, so JLC assembles one side. The switches, encoders,
  socket and headers are through-hole, to hand-solder.
- **Done:** every GND / +5V SMD pad already has a short stub and a via to its plane (`gen/fanout.py`),
  and IC exposed pads have via-in-pad.
- **Left to do:** the ~370 signal connections in the ratsnest. DRC currently shows no errors other
  than these unrouted nets, plus silkscreen warnings.
- **Autorouter:** Freerouting 2.1 got to about 75 unrouted connections, but in headless mode it ignored
  its pass and time limits and never wrote a session file. If you use it from the GUI, stop it by hand
  after about 10 passes and import the `.ses`.
- **Route these by hand first:**
  - the buck loop (U4, C16-C18, L2, output caps)
  - the charger loop (U2, L1, PMID and SNS caps)
  - the DAC outputs to J6
  - the USB pair (J9 → U1 → R27/R28 → U7)
  - the battery path J10 → F1 → VBAT / Q3-Q4 at 1 mm+ widths
- **Width suggestions:** 0.2 mm for logic. 0.4 mm+ for VBAT, USB_VBUS, PMID, SW and the speaker.

## Regenerating

Everything is generated from `gen/design.py` (parts, nets, placement in case coordinates). It runs in
the official KiCad 9 Docker image:

```sh
cd hardware/pcb
gen/build.sh build    # schematic + placed board + ERC/DRC into ./build (fan-out: gen/fanout.py, pours: gen/finish.py)
```

After you edit the KiCad files by hand in the GUI, treat those files as the source and stop
regenerating them. The generator is just a fast way to produce rev 0.1.

## Credits

The upstream OTTO "beta" hardware ([bitfieldaudio/otto-hardware](https://github.com/bitfieldaudio/otto-hardware))
had the same idea first: a Pi mounted face-down on a main board with an MCU for the keys. No files
from it are used here. All footprints and symbols come from the stock KiCad 9 libraries, plus the
three in `beepboop.kicad_sym`.
