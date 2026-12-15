# Pi side of the Pico serial link (case v3.13)

The Pico sends its key presses over the Pi's UART (header pins 8 and 10). `beepboop-keys.py` turns them into a virtual keyboard, so OTTO doesn't need any change.

## Install (whole stack)

`make-bundle.sh` packs the OTTO binary, its resources and these files into `beepboop-pi-bundle.tar.gz`; `install.sh` installs it on the Pi.
Step-by-step test with expected output: [`../../docs/BRINGUP.md`](../../docs/BRINGUP.md).
```
firmware/pi/make-bundle.sh path/to/otto-armhf otto          # on the build machine
tar xzf beepboop-pi-bundle.tar.gz && sudo beepboop/install.sh   # on the Pi, then reboot
```

## Manual setup of the key bridge only (any model, 2B to 5):
```
sudo raspi-config nonint do_serial_cons 1    # no login console on the serial port
sudo raspi-config nonint do_serial_hw 0      # serial hardware on
sudo apt install python3-serial python3-evdev
sudo cp beepboop-keys.py /usr/local/bin/
sudo cp beepboop-keys.service /etc/systemd/system/
sudo systemctl enable --now beepboop-keys
sudo reboot
```
`/dev/serial0` always points at the header UART: the PL011 on a 2B, the mini UART on a 3/4 (fine at 115200 with `enable_uart=1`, which raspi-config sets), and UART0 on a Pi 5.

Test without the Pico: `python3 -c "import serial; serial.Serial('/dev/serial0',115200).write(bytes([0xB0,0x0B,0,0,4,0,0,0,0,4]))"` from a second shell presses `a` (and leaves it held until the next frame; send an all-zero frame `B0 0B 00 00 00 00 00 00 00 00` to release).
