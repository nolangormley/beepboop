# Bring-up checklist: full stack on the Pi 2B

Goal: OTTO running on the Pi 2B with sound from the JustBoom, picture on the PiTFT, and the Pico's keys and encoders driving it over UART.
Each stage checks one part, so a failure points at one thing.
Nothing here has run on the hardware yet; write down what each stage prints.

## What you need

- `beepboop-pi-bundle.tar.gz` (OTTO binary built from otto-pi `pi2/bringup`, resources, installer, services).
- `firmware/pico/qmk/beepboop_default.uf2`.
- A dedicated 5 V / 3 A supply for the Pi (not the laptop dock).
- 4 jumpers for the Pico link and 7 for the PiTFT.

## Stage 0: Pico on the Mac (no Pi needed)

This proves the matrix, diodes and encoders before any Pi wiring.

1. Hold BOOTSEL on the Pico, plug it into the Mac, drag `beepboop_default.uf2` onto the `RPI-RP2` drive.
2. Open a text editor and press keys.
   - Piano keys need Alt, so on macOS they type odd characters (`œ`, `∑`...). Any character per key is a pass.
   - L1 types `p`, L5 `m`, L3/L4 move the cursor up/down, F1-F4 type `1`-`4`.
3. Turn each encoder one detent each way: blue `q`/`a`, green `w`/`s`, yellow `e`/`d`, red `r`/`f`.
4. Press each encoder knob: nothing visible in an editor (it sends Ctrl+Q... ). Skip it here; test it on the Pi in stage 3.

A dead row or column means a wiring or diode problem: check against `hardware/wiring/WIRING.md`.
Every key in a row doing nothing usually means a row wire; a whole column, a column wire.
Keys typing the wrong letter means the wiring and `matrix.json` disagree.

## Stage 1: Power and install

1. Power the Pi from the 3 A supply, with the JustBoom on and nothing else wired.
2. Copy and install:
   ```bash
   scp -i ~/.ssh/id_rsa_yas beepboop-pi-bundle.tar.gz beep@192.168.1.185:
   ```
   ```bash
   ssh -i ~/.ssh/id_rsa_yas beep@192.168.1.185 'tar xzf beepboop-pi-bundle.tar.gz && sudo beepboop/install.sh'
   ```
3. Check the first line it prints: `throttled=0x0`.
   Anything else is a power problem; fix that first.
4. Don't reboot yet if you want to wire the screen now (stage 4 needs the Pi off anyway).

The installer is safe to run again.
It turns off the serial login console, turns on SPI and the UART, adds the `pitft22` overlay to `config.txt`, installs OTTO in `/opt/beepboop/otto`, and enables two services: `beepboop-keys` (UART to virtual keyboard) and `beepboop-otto`.

## Stage 2: Sound

1. `sudo reboot`, then `journalctl -u beepboop-otto -f`.
2. Look for:
   - `Audio thread is running with real-time priority 70` (the RT fix works).
   - No `Audio over/underruns` lines while idle.
   - `otto-run: framebuffer none` is expected until the screen is wired.
3. Plug headphones into the JustBoom. Nothing plays until a key is pressed, so go on to stage 3.

If OTTO aborts with `pcm device ... won't open`, run `aplay -l` and check the card name is `snd_rpi_justboom_dac`.
To use another device, add `Environment=OTTO_AUDIO_DEVICE=hw:N,0` to the service with `sudo systemctl edit beepboop-otto`.

## Stage 3: Pico over UART

Wire with the Pi off:

| Pico | Pi header |
|---|---|
| GP0 (pin 1, TX) | pin 10 (GPIO15 RXD) |
| GP1 (pin 2, RX) | pin 8 (GPIO14 TXD) |
| GND (pin 3) | pin 6 |
| VSYS (pin 39) | pin 2 or 4 (5 V) for this test; the buck's 5 V in the case |

Don't also plug the Pico's USB into the Pi: OTTO would see every key twice.

1. Power on. `systemctl status beepboop-keys` should be `active (running)`.
2. `sudo evtest`, pick `BEEPBOOP keys (serial)`, press keys and turn encoders. Each one should print `EV_KEY` lines.
3. If evtest shows nothing, look at the raw bytes:
   ```bash
   sudo systemctl stop beepboop-keys beepboop-otto && python3 -c "import serial; s=serial.Serial('/dev/serial0',115200); [print(s.read(10).hex(' ')) for _ in iter(int, 1)]"
   ```
   Every key press should print a line starting `b0 0b`.
   - Nothing at all: TX/RX swapped, the serial console still owns the port (`ls -l /dev/serial0` should point at `ttyAMA0`), or no common GND.
   - Lines that don't start `b0 0b`: baud mismatch or a loose wire.
4. With frames arriving, `sudo systemctl start beepboop-keys beepboop-otto`, play piano keys and listen.

## Stage 4: Screen

Wire the 7 PiTFT jumpers with the Pi off, using the table in otto-pi `BUILD.md`, section 3 (5V, 3V3, GND, MOSI pin 19, SCLK pin 23, CE0 pin 24, DC pin 22).
Leave pin 12 (GPIO18) and pins 27/28 unconnected.

1. Power on. The backlight should come on at once (it's pulled up on the PiTFT).
2. Check the driver:
   ```bash
   ls /dev/fb* && cat /sys/class/graphics/fb*/name
   ```
   One of them should say `fb_ili9340`.
3. Noise test (stop OTTO first): `sudo systemctl stop beepboop-otto && cat /dev/urandom | sudo tee /dev/fb1 > /dev/null`. The screen should fill with static.
4. `sudo systemctl start beepboop-otto`. The journal should show `otto-run: framebuffer /dev/fbN` and `fbdev: /dev/fbN 320x240 16bpp`.
   N is 1 when the HDMI framebuffer exists and 0 when it doesn't; `otto-run.sh` finds the panel by name either way, so use that N in the noise test too.

If the picture is upside down, swap `rotate=270` and `rotate=90` in the `# BEEPBOOP` block of `/boot/firmware/config.txt` and reboot.
If no `fb_ili9340` appears, the kernel may lack the fbtft driver: add `,drm` to the `dtoverlay=pitft22` line and reboot (`otto-run.sh` also finds the DRM panel).
White screen with backlight: DC (pin 22) or CE0 (pin 24) is miswired.

## Stage 5: Safe to switch off

This adds a writable data partition for OTTO and makes the system partition read-only, so the power button can cut the power at any time.
It rewrites the partition table and the start of the card, so back the card up first.

1. Back up the card on the Mac (SD card reader; find the card with `diskutil list`, here `disk4`):
   ```bash
   diskutil unmountDisk /dev/disk4
   sudo dd if=/dev/rdisk4 of=beepboop-backup.img bs=4m status=progress
   ```
   Keep this image: `sudo dd if=beepboop-backup.img of=/dev/rdisk4 bs=4m` restores the card.
2. Make room for the data partition in a copy of the image (root shrinks to 10 GB, the rest becomes `/data`):
   ```bash
   cp -c beepboop-backup.img beepboop-data.img
   docker run --rm --privileged -v "$PWD":/work -w /work debian:bookworm \
     sh firmware/pi/sd/add-data-partition.sh beepboop-data.img 10G
   ```
   The root must fit: check `df -h /` on the Pi first (4.8 GB used on 2026-12-15).
   The script prints how many MiB at the start of the image changed (about 10.5 GB).
3. Write only that part back, with the count it printed, and put the card back in the Pi:
   ```bash
   diskutil unmountDisk /dev/disk4
   sudo dd if=beepboop-data.img of=/dev/rdisk4 bs=1m count=<MiB> status=progress
   ```
   Then on the Pi, format `/data` and move OTTO's data onto it: `sudo sh beepboop/pi/sd/format-data-partition.sh`.
   `findmnt /data` should show `LABEL=bbdata`.
4. Install the bundle (`sudo beepboop/install.sh`; the journal should then show `otto-run: data in /data/otto`), then switch the read-only system on:
   ```bash
   sudo beepboop-readonly on && sudo reboot
   beepboop-readonly status      # read-only root now: on
   ```
5. Test: change a sound, wait 5 s, pull the power, switch on. The change should still be there.
   Then hold SHIFT + MASTER for 3 s: the screen should say SAVING, then OK TO SWITCH OFF, and the Pi halts (the green LED stops blinking).
6. Battery sense (after the GP28 divider is fitted and the battery firmware is flashed): `cat /run/beepboop/battery` should match a meter on the pack within about 0.1 V.
   Adjust `BATTERY_SCALE` in `/etc/default/beepboop` if not, then set `BATTERY_SHUTDOWN=1` (with the system writable: `sudo beepboop-readonly off` first).

## What to send back

- `vcgencmd get_throttled`
- `journalctl -u beepboop-otto -b --no-pager | tail -40`
- Which stage failed, and what it printed.
