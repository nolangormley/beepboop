# firmware/pi

Pi-side software for BEEPBOOP, outside OTTO itself.

- `beepboop-keys.py` + `.service`: reads the Pico's 10-byte UART frames on `/dev/serial0` and replays them on a uinput keyboard, which OTTO's evdev input reads.
- `otto-run.sh`: finds the PiTFT framebuffer by driver name, sets the JustBoom as audio output, and starts OTTO from `/opt/beepboop/otto`.
- `beepboop-otto.service`: runs `otto-run.sh` with RT priority limits; `@USER@` is filled in by `install.sh`.
- `make-bundle.sh` (build machine) packs binary, OTTO resources/data and these files; `install.sh` (Pi) installs them, sets `config.txt` and enables both services.
- `splash/`: boot splash on the PiTFT (`beepboop-splash.c`, static armhf build committed as `beepboop-splash.armhf`, rebuilt with `splash/build.sh`). `beepboop-splash.service` (sysinit, DefaultDependencies=no, conflicts with shutdown.target) waits for the PiTFT framebuffer, moves fbcon off it, paints `/etc/beepboop/splash.png` (or a built-in screen that sweeps until OTTO's first frame changes the framebuffer) and exits. `install-splash.sh` also loads the panel driver early (modules-load.d) and adds `fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0` to cmdline.txt.
