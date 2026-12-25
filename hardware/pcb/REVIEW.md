# BEEPBOOP main board: design review notes (rev 0.2)

This page is for a reviewer who hasn't seen the project. The schematic is
[`beepboop-main-schematic.pdf`](beepboop-main-schematic.pdf). It opens in any PDF reader; KiCad isn't
needed. Net names are the same in the PDF, the KiCad files and this page.

## What the board is

BEEPBOOP is a handheld synth / groovebox built on OTTO, an open-source synth that runs on Linux on a
Raspberry Pi. This board is the whole electronics of the device except the Pi and the display:

- 30 MX key switches in a 5x6 diode matrix, plus 4 EC11 encoders with push switches. These are read
  by an RP2040 running QMK, which sends key events to the Pi over UART.
- A 2S Li-ion pack (2x 18650): a USB-C boost charger with cell balancing, protection, and a 5 V / 5 A
  buck that powers the Pi through its 5 V header pins.
- Audio from the Pi's I2S: a DAC with a headphone amp, and a 3 W class-D amp for the internal speaker.
- A header for a generic SPI TFT display.

The Pi (target: Pi Zero 2 WH; 2B / 3 / 4 also fit) plugs in from underneath through a 2x20 socket.
All SMD parts are on the bottom side for one-sided assembly at JLCPCB. The switches, encoders, socket
and connectors are through-hole and hand-soldered. It's a 4-layer board: In1 is a GND plane, In2 is
a +5 V plane, and the outer layers have GND pours.

A hand-wired prototype of the same circuit blocks, built from modules (Pico, JustBoom DAC, MAX98357A
breakout, 2S charger and BMS boards, a buck module), worked and was delivered. This board copies its
pin assignments, so the same firmware runs on both.

## How sure each block is

"Checked" means each pin's net and each strap was compared with the manufacturer's datasheet.

| Block | Parts | Status |
|---|---|---|
| Pi header, UART, SWD | J1 | Checked against the Pi pinout. Pins match the working prototype. |
| Key matrix, encoders | SW1-30, D6-D35, EN1-4 | Same rows, columns, diode direction and GPIOs as the prototype. |
| RP2040 core | U7, U8, Y1 | Follows the Raspberry Pi "Hardware design with RP2040" minimal circuit (Pico values). |
| USB-C | J9, U1 | 5.1 k Rd on CC1/CC2, USBLC6 ESD, 27 Ω series to the RP2040. Standard. |
| Charger | U2 BQ25887 | Pins and values checked (TI SLUSD89). See questions 1-3. |
| Protection | U3 HY2120-CB, Q3/Q4 8205A | Pins and values checked (HYCON datasheet). The 8205A uses the usual TSSOP-8 pinout. |
| Buck | U4 TPS565208 | Pins, feedback and EN checked. EN divider fixed in rev 0.2. See question 4. |
| 3.3 V | U5, U6 AP2112K | Standard. |
| DAC | U9 PCM5102A | Pins and straps checked. This is the HiFiBerry DAC circuit. |
| Headphone amp | U10 TPA6132A2 | New in rev 0.2. Values follow the datasheet. See question 5. |
| Speaker amp | U11 MAX98357A | Pins checked. Same as the prototype's breakout board. |
| Soft power | J11, D2, D3, R18-R21 | Logic checked on paper. See question 6. |
| Display | J2, Q1, Q2 | Pinout of the common red ILI9341 module. See question 7. |

## Changes in rev 0.2 (from this re-check)

Real bugs, now fixed:

1. **DAC control-mode straps were wrong:** both MODE pins were pulled low, which puts a PCM5122 in
   hardware mode, not I2C. That DAC is gone now (see 3), but this is the bug that prompted the re-check.
2. **The headphone jack was driven straight from the DAC's line output.** That output is specified
   for loads of 1 kΩ and up, so headphones would have been quiet and distorted. A TPA6132A2 headphone
   amp now sits between them.
3. **Buck enable divider was marginal.** TPS565208 EN needs 1.6 V minimum and has about 245 k to GND
   inside. The old 100 k / 47 k divider gave about 1.5 V at a 6 V pack. It's now 47 k / 100 k (over
   3 V at 6 V, 4.7 V at 8.4 V; EN is rated to 17 V).

Changes to match the working prototype:

4. Battery sense moved to GP28 with 120 k / 33 k from the switched pack, the divider the prototype
   firmware expects.
5. The key columns are in reverse GPIO order (C0 on GP12) and encoder 4 is on GP22/26/27, as in the
   prototype's `keyboard.json`.
6. Speaker on/off moved to Pi pin 37 (GPIO26), which OTTO drives. The headphone-detect circuit was
   removed.

Simplifications (lower cost, fewer hard-to-source parts):

7. **PCM5142 (clock master, I2C) → PCM5102A (I2S slave, no I2C).** The two audio oscillators and the
   PCM1808 line-in ADC went with it. The line-in was never wired on the prototype.
8. Two extra mounting holes (H9, H10) fit the Pi Zero 2 W's hole pattern.

## Open questions for the reviewer

In rough order of how much they worry me:

1. **BQ25887 inductor placement.** The board has L1 between PMID and SW, and the 44 µF on SNS, with
   BAT going to the pack. The datasheet text says SW is "the switched side of the inductor", but I
   couldn't read the other end from the typical-application figure. Please confirm against figure 69
   of SLUSD89.
2. **BQ25887 with no power path.** The system load (buck input) sits directly on BAT, so the charger
   sees the load as part of its charge current. Termination may never trigger while the device is on.
   The 12 h safety timer then ends the charge. Is that acceptable, or is it worth a different charger?
3. **USB input current.** ILIM is set to 1.48 A (750 Ω) with PSEL low, behind a 5.1 k sink, so a
   default 500 mA USB port will be pulled below its rating. The charger's input-voltage DPM should
   back it off. Is that enough, or should PSEL be tied high (500 mA) with an option to raise it?
4. **Buck output capacitance.** TI recommends 20-68 µF on the output. The board has 3x 22 µF 1206
   (about 35-40 µF after DC-bias derating), plus whatever the Pi has on its 5 V rail. Is the total
   still inside the range? This matters most with a Pi 3/4.
5. **TPA6132A2 grounds.** The exposed pad goes to GND (the datasheet allows GND or floating, never a
   supply), and SGND (pin 15) is tied to the same GND net as PGND. The datasheet wants SGND to be the
   headphone jack's ground. Is one solid GND plane good enough here, or should SGND get its own trace
   to J6 pin 3?
6. **Soft power.** A latching button feeds the buck EN through a diode. The Pi holds EN high through a
   second diode (PWR_HOLD, GPIO5 with `gpio-poweroff`) until it has halted. GPIO5 defaults to pull-up
   at boot, but that pull-up is about 50 k against the 100 k EN pull-down, so EN only gets about 1.1 V
   from it, which is below threshold. That's fine as long as `gpio-poweroff` drives it actively high.
   Please sanity-check the sequence: on, switch off → shutdown → GPIO5 low → buck off.
7. **Display backlight.** Q2 (P-FET) switches 3.3 V straight to the module's LED pin. On the common
   red modules that pin drives the LED through a small resistor or a transistor; the current depends
   on the module. This is fine if it's under about 100 mA (U5 is a 600 mA LDO).
8. **Pi back-feeding.** The board feeds +5 V into Pi pins 2/4, bypassing the Pi's input protection.
   Plugging in the Pi's own USB power at the same time would put two supplies in parallel. Is a diode
   or ideal-diode worth adding?
9. **Battery connector current.** JST-XH is rated 3 A. A Pi 4 at full load plus the speaker can pull
   about 3.5 A from a low pack. With the Zero 2 W it's under 2 A.
10. **Crystal load caps.** Y1 is a JLC basic 12 MHz 3225 crystal with the Pico's 15 pF caps. If its
    load capacitance is 20 pF, the caps should be about 27-33 pF. USB tolerance makes this low-risk.

## Things not yet done

- Routing: 1 connection is still open (ENC1_B, see README, Routing), plus one 0.025 mm clearance
  error at the crystal lead. The RP2040 block was moved over the Pi for routing room, with a +3V3
  island in the In2 (+5V) layer. To keep the pin rows free, the RP2040's decoupling is not one cap
  per pin: the cap for IOVDD pins 1 / 10 sits about 11 mm away on the +3V3 island (C31 at the
  corner is the nearest one to pin 1), the 1u on VREG_VOUT/DVDD sits at the bottom-right corner, and
  the IOVDD 22 cap is below the RUN parts. Please say whether that is acceptable.
  Please look at the buck and charger loops, which an autorouter doesn't optimise.
- JLC stock check for this BOM. The PCM5102A had good stock in December. The TPA6132A2 is LCSC C69901. The RP2040 passives are now 0402 (C1525, C52923, C1548, C11702, C25744).
- Nothing has been simulated. No board has been built.

## Datasheets used

- PCM5102A / PCM5122 (TI SLAS859, SLAS763), TPA6132A2 (TI SLOS666), BQ25887 (TI SLUSD89),
  TPS565208 (TI SLVSDB5), MAX98357A (Analog Devices), HY2120 (HYCON DS-HY2120), AP2112 (Diodes),
  RP2040 datasheet and "Hardware design with RP2040" (Raspberry Pi).
