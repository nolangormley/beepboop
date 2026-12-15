# Boot splash

Shows a picture on the PiTFT from the moment its driver loads until OTTO draws its first screen.

- `99-beepboop-splash.rules`: udev starts `beepboop-splash@fbN.service` when a framebuffer named like
  the PiTFT (`ili9340`, `mi0283qt`, `yx240qv29`, same list as `otto-run.sh`) appears. No late boot
  ordering, so it shows a few seconds into boot.
- `beepboop-splash.c`: paints `/etc/beepboop/splash.png` and exits. Without a picture it draws the
  built-in screen (14-segment BEEPBOOP logo, unit name, OTTO credits) and sweeps a busy bar until an
  `otto` process exists, then shows *STARTING OTTO* and exits. The framebuffer keeps the last frame
  until OTTO overwrites it. Only libc plus the bundled public-domain `stb_image.h` (PNG only).
- `beepboop-splash.armhf`: static, stripped build of the above (runs on any Pi with an armhf-capable
  userland). Rebuild with `./build.sh` (needs `gcc-arm-linux-gnueabihf`).
- `install-splash.sh [FILE.png]`: installs binary, unit and rule (called by `../install.sh`).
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

On the Pi: `sudo systemctl start beepboop-splash@fb1` repaints it (add `--hold` to `ExecStart` with
`systemctl edit` to keep the built-in bar sweeping for testing).
