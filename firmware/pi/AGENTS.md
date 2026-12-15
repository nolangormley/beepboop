# firmware/pi

Pi-side software for BEEPBOOP, outside OTTO itself.

- `beepboop-keys.py` + `.service`: reads the Pico's 10-byte UART frames on `/dev/serial0` and replays key frames (`B0 0B`) on a uinput keyboard, which OTTO's evdev input reads. Battery frames (`B0 0C`) go to `/run/beepboop/battery`; a low pack sends OTTO SIGUSR1 (save and power off) when `/etc/default/beepboop` (`beepboop.default`) allows it.
- `otto-run.sh`: finds the PiTFT framebuffer by driver name, sets the JustBoom as audio output, and starts OTTO from `/opt/beepboop/otto` with its data in `/data/otto` (the data partition) when that exists.
- `beepboop-otto.service`: runs `otto-run.sh` with RT priority limits; `@USER@` is filled in by `install.sh`. OTTO's exit status 10 (SHIFT + MASTER, or SIGUSR1) powers the Pi off.
- `beepboop-readonly`: switches the Raspberry Pi OS overlay file system (read-only root) on or off.
- `sd/add-data-partition.sh`: run on an SD card image in a privileged container; shrinks the root and adds an empty partition 3 with its `/data` fstab line. `sd/format-data-partition.sh` (on the Pi) formats it (label `bbdata`) and copies OTTO's data to `/data/otto`.
- `make-bundle.sh` (build machine) packs binary, OTTO resources/data and these files; `install.sh` (Pi) installs them, sets `config.txt`, copies new data files to `/data/otto` and enables both services. It refuses to run while the root is read-only.
