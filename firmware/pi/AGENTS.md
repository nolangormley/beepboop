# firmware/pi

Pi-side software for BEEPBOOP, outside OTTO itself.

- `beepboop-keys.py` + `.service`: reads the Pico's 10-byte UART frames on `/dev/serial0` and replays key frames (`B0 0B`) on a uinput keyboard, which OTTO's evdev input reads. Battery frames (`B0 0C`) go to `/run/beepboop/battery`; a low pack sends OTTO SIGUSR1 (save and power off) when `/etc/default/beepboop` (`beepboop.default`) allows it.
- `otto-run.sh`: finds the PiTFT framebuffer by driver name, sets the JustBoom as audio output, and starts OTTO from `/opt/beepboop/otto` with its data in `/data/otto` (the data partition) when that exists.
- `beepboop-otto.service`: runs `otto-run.sh` with RT priority limits; `@USER@` is filled in by `install.sh`. OTTO's exit status 10 (SHIFT + MASTER, or SIGUSR1) powers the Pi off.
- `beepboop-readonly`: switches the Raspberry Pi OS overlay file system (read-only root) on or off.
- `sd/add-data-partition.sh`: run on an SD card image in a privileged container; shrinks the root and adds an empty partition 3 with its `/data` fstab line. `sd/format-data-partition.sh` (on the Pi) formats it (label `bbdata`) and copies OTTO's data to `/data/otto`.
- `make-bundle.sh` (build machine) packs binary, OTTO resources/data and these files; `install.sh` (Pi) installs them, sets `config.txt`, copies new data files to `/data/otto` and enables both services. It refuses to run while the root is read-only.
- `splash/`: boot splash on the PiTFT (`beepboop-splash.c`, static armhf build committed as `beepboop-splash.armhf`, rebuilt with `splash/build.sh`). `beepboop-splash.service` (sysinit, DefaultDependencies=no, conflicts with shutdown.target) waits for the PiTFT framebuffer, moves fbcon off it, paints `/etc/beepboop/splash.png` (or a built-in screen that sweeps until OTTO's first frame changes the framebuffer) and exits. `install-splash.sh` also loads the panel driver early (modules-load.d) and adds `fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0` to cmdline.txt.
