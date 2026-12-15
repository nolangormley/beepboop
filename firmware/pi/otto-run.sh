#!/bin/sh
# Start OTTO on the BEEPBOOP Pi: pick the PiTFT framebuffer and the JustBoom DAC.
# Installed as /opt/beepboop/otto-run.sh and started by otto.service.
set -eu
cd /opt/beepboop/otto

# The PiTFT is the framebuffer whose driver name matches the ILI9340 panel
# (fbtft "fb_ili9340", or the DRM driver "mi0283qt"/"yx240qv29" with the overlay's drm option).
fbdev=none
for name in /sys/class/graphics/fb*/name; do
    [ -e "$name" ] || continue
    case "$(cat "$name")" in
        *ili9340*|*mi0283qt*|*yx240qv29*) fbdev=/dev/$(basename "$(dirname "$name")") ;;
    esac
done
export OTTO_FBDEV="${OTTO_FBDEV:-$fbdev}"
echo "otto-run: framebuffer $OTTO_FBDEV"

exec ./otto -o "/AudioDriver/output_device=\"${OTTO_AUDIO_DEVICE:-hw:snd_rpi_justboom_dac,0}\"" "$@"
