# Boot splash

Shows a picture on the PiTFT from the moment its driver loads until OTTO draws its first screen.

- `beepboop-splash.service`: `WantedBy=sysinit.target`, `DefaultDependencies=no`, so it starts at the
  very beginning of boot and runs `beepboop-splash --find`, which waits for a framebuffer named like
  the PiTFT (`ili9340`, `mi0283qt`, `yx240qv29`, same list as `otto-run.sh`). `Conflicts=` /
  `Before=shutdown.target`, so it never starts while the system goes down.
- `modules-load.conf` -> `/etc/modules-load.d/beepboop-splash.conf`: loads `spi_bcm2835` and
  `fb_ili9340` in systemd-modules-load, ahead of udev's coldplug, so the panel exists sooner.
- `beepboop-splash.c`: moves the text console (fbcon) off the panel, then paints
  `/etc/beepboop/splash.png` and exits. Without a picture it draws the built-in screen (green
  14-segment BEEPBOOP logo and unit name) and sweeps a busy bar (*BOOTING*, then *STARTING OTTO*
  once an `otto` process exists) until it sees OTTO's first frame land in the framebuffer (a few
  probe rows outside the bar change), then exits without drawing again.
  Only libc plus the bundled public-domain `stb_image.h` (PNG only).
- `beepboop-splash.armhf`: static, stripped build of the above (runs on any Pi with an armhf-capable
  userland). Rebuild with `./build.sh` (needs `gcc-arm-linux-gnueabihf`).
- `install-splash.sh [FILE.png]`: installs binary, unit and module list, adds
  `fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0` to `cmdline.txt` (backup `cmdline.txt.before-beepboop`),
  and removes the first version's udev rule and `beepboop-splash@.service`. Called by `../install.sh`.
- `splash.png` (optional): if present it is installed as `/etc/beepboop/splash.png`.

The picture: any PNG, 320 x 240 fits exactly (landscape, as OTTO's screens); other sizes are scaled
to fit with black borders. The panel is RGB565, so gradients band a little.

Preview on a desktop (no framebuffer needed):

```sh
cc -O2 -o beepboop-splash beepboop-splash.c -lm
./beepboop-splash --image none --ppm builtin.ppm          # built-in screen (mid-sweep)
./beepboop-splash --image none --final --ppm final.ppm    # its last frame
./beepboop-splash --image my.png --ppm mine.ppm           # what your PNG looks like after scaling
```

On the Pi: `sudo systemctl start beepboop-splash` repaints it; `sudo beepboop-splash --find --hold`
keeps the built-in bar sweeping for testing (Ctrl-C to stop).
