# Audio wiring: line out / headphones, speaker, line in

> **As built (2026-12-16):** the headphone mute (section 4) is not fitted. The amp's **SD** goes to
> **Pi pin 37 (GPIO26)** instead, and OTTO's MASTER screen switches the speaker on and off (green knob).
> OTTO pulls SD low to mute and leaves it high impedance to play. T-NC is not connected.

Supersedes the PAM8302 plan in hardware/case/README.md. The speaker amp is a **MAX98357A I2S** board, which takes
**digital** audio straight off the Pi's I2S pins. It does not take an analog feed from the jack, so
the old "feed the amp through the jack's NC contacts" trick can't work. Instead, the headphone jack's
tip switch drives the amp's SD (shutdown) pin through one transistor. That mutes the speaker in
hardware, with no software involved.

```
                      JustBoom DAC (HAT)                      MAX98357A
 Pi header ─ I2S ─┬─► PCM5122 ─► L / R / GND ─► HP jack       ▲
 GPIO18/19/21     └──────────────────────────────────────────┘ (listens to the same I2S stream)

 HP jack T-NC lug ──100k──┬──────────► NPN base
                          ├──1M──► 3V3          NPN emitter ─► GND
                          └──2.2µF─► GND        NPN collector ─► MAX98357A SD
```

## 1. Identify the PJ-324M lugs (do this first, for both jacks)
The 5 lugs are: **S** (sleeve/GND), **T** (tip/L), **R** (ring/R), **T-NC** and **R-NC**
(switch springs that touch T and R when nothing is plugged in, and lift off when a plug goes in).
Sellers number them differently, so check with a meter instead of trusting a drawing:
1. Plug any stereo 3.5 mm cable into the jack. Meter on continuity.
2. Plug tip → beeps to the **T** lug. Plug ring → **R** lug. Plug sleeve → **S** lug.
3. Pull the cable out. Of the 2 remaining lugs, the one that now beeps to T is **T-NC**; the one that
   beeps to R is **R-NC**. With the plug in, neither should beep to anything.
Mark them with a pen dot before mounting.

## 2. HP / line out jack (back wall, x72, labelled HP)
| PJ-324M lug | Wire to |
|---|---|
| **T** | JustBoom **left** output |
| **R** | JustBoom **right** output |
| **S** | JustBoom output **GND** |
| **T-NC** | one end of the **100 k** resistor (the mute detector, section 4) |
| **R-NC** | nothing |

Where to pick up the JustBoom outputs (it's a ground-centred line output behind 470 Ω, so it's fine
to solder to directly):
- If the RCA jacks are still on the board: solder to their pins on the **underside**. Centre pin =
  signal (the jack marked L or white = left, R or red = right), outer/shell pins = GND.
- If they're desoldered: use the empty pads the same way. Confirm with the meter: each signal pad
  beeps to the matching contact of the board's own 3.5 mm jack (tip = L, ring = R).
- Use thin shielded cable or a twisted trio (L, R, GND) and keep it away from the buck converter.

This one jack is both the headphone out and the line out (3.5 mm to RCA or 1/4" cable).
It's a strong line level (2 Vrms max), loud on most headphones; turn OTTO's volume down before
putting on headphones.

## 3. MAX98357A amp + speaker
| MAX98357A pin | Wire to |
|---|---|
| **Vin** | buck **5 V** out (same rail as the Pi) |
| **GND** | GND (buck GND / header pin 6 / 9 / 14) |
| **BCLK** | header **pin 12** (GPIO18) |
| **LRC** | header **pin 35** (GPIO19) |
| **DIN** | header **pin 40** (GPIO21) |
| **SD** | **collector** of the NPN (section 4) |
| **GAIN** | leave unconnected (9 dB). If the speaker is too quiet at full OTTO volume: 100 k from GAIN to GND = 15 dB |
| **+ / −** speaker terminals | the speaker's two tabs (+ to the marked/red tab). **Never connect either to GND**: the output is bridged |

- Pins 12, 35 and 40 are the JustBoom's own I2S pins. The amp just listens alongside the DAC (the
  JustBoom is the clock master), so **no config.txt or overlay change is needed**. Solder to the same
  GPIO breakout row you used for the PiTFT and power (odd pins are on the row nearer the HDMI side);
  if one of them isn't broken out, solder to the bottom of that Pi header pin instead.
- Pin 12 is free on this build: the PiTFT backlight PWM pin was never wired.
- The amp plays (L+R)/2 mono. Volume for the speaker = OTTO's volume. The JustBoom's ALSA "Digital"
  mixer does **not** change the speaker, because that volume lives inside the DAC chip.

**Check before wiring SD:** power the amp and measure SD to GND with nothing connected to it.
- About 0.3–0.8 V: good, the board has its own pull-up (Adafruit boards use 1 M to Vin).
- Below 0.16 V (amp stays silent): your board has no pull-up. Add **1 M from SD to Vin**.
- Above 1.4 V: it plays the left channel only. Works, but for a true mono mix add 100 k from SD to GND.

## 4. Headphone mute (the 5 small parts)
Solder these on a small piece of perfboard or dead-bug them on the amp, with heat-shrink:
| Part | From | To |
|---|---|---|
| 100 k resistor | HP jack **T-NC** lug | node **DET** |
| 1 M resistor | DET | **3V3** (header pin 1 or 17) |
| 2.2 µF cap (1 µF also OK; if electrolytic, + to DET) | DET | GND |
| NPN (2N3904, BC547, 2N2222, S8050…) **base** | DET | |
| NPN **emitter** | GND | |
| NPN **collector** | MAX98357A **SD** | |

How it works:
- **No plug:** T-NC touches the tip spring, which sits at the DAC's 0 V output. DET sits around
  0.3 V, the transistor is off, SD keeps its normal voltage, and the speaker plays. The 100 k + 2.2 µF
  filter the music out of DET, so loud bass can't flicker the mute.
- **Plug in:** T-NC lifts off. The 1 M pulls DET up, the transistor turns on, SD drops below 0.16 V,
  and the amp shuts down (it has its own pop suppression). Mute takes about half a second; un-mute
  about 0.2 s.
- The detector puts only a few µA on the line output, and only while nothing is plugged in, so the
  headphone/line signal is untouched.

**Test:** no plug: DET ≈ 0.3 V, SD ≈ 0.4 V, speaker plays. Plug in: DET ≈ 0.6 V, SD < 0.1 V, speaker
silent, headphones play.

## 5. Line IN jack (back wall, x24, labelled IN)
Nothing in the box can record yet: the JustBoom is output-only and OTTO has no input set up. For now:
- Mount the jack, identify its lugs (section 1), and solder 15 cm leads to **T** (L), **R** (R) and
  **S** (GND). Leave T-NC and R-NC empty. Heat-shrink the free ends and tuck them in the ADC bay.
- Or skip the jack and fit `hardware/case/stl/input_blanking_plug.stl`.

Later (see docs/DECISIONS.md #1): a class-compliant USB audio board with a **stereo line** input
(not a mono mic dongle) goes in the ADC bay, the three leads go to its line-in, and its USB cable
loops out to one of the Pi's ports on the I/O plate. It shows up as a second ALSA card.

## Shopping list
- 1 × NPN transistor (any small-signal type above), 1 × 100 k, 1 × 1 M, 1 × 1–2.2 µF capacitor.
  Plus 1 × 1 M for SD only if the check in section 3 says your board needs it.
- Nothing else for the output side. The line-in USB board can wait until there's software to use it.
