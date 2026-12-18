#!/bin/sh
# Installs the boot splash. Called by ../install.sh (sudo), or on its own:
#   sudo ./install-splash.sh            install binary, service, early module load, console setting
#   sudo ./install-splash.sh FILE.png   ...and use FILE.png as the splash picture
set -eu
[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
cmdline=/boot/firmware/cmdline.txt
[ -f "$cmdline" ] || cmdline=/boot/cmdline.txt
echo "== boot splash"

# first version used a udev rule + template unit; remove it
rm -f /etc/udev/rules.d/99-beepboop-splash.rules /etc/systemd/system/beepboop-splash@.service
udevadm control --reload 2>/dev/null || true

install -m 755 "$here/beepboop-splash.armhf" /usr/local/bin/beepboop-splash
install -m 644 "$here/beepboop-splash.service" /etc/systemd/system/
install -m 644 "$here/modules-load.conf" /etc/modules-load.d/beepboop-splash.conf
mkdir -p /etc/beepboop
img=${1:-$here/splash.png}
if [ -f "$img" ]; then
    install -m 644 "$img" /etc/beepboop/splash.png
    echo "   picture: /etc/beepboop/splash.png"
elif [ ! -f /etc/beepboop/splash.png ]; then
    echo "   no picture: using the built-in BEEPBOOP screen"
fi

# Text console off the PiTFT from the start: fbcon=map:1 puts it on fb1 (HDMI, when there is
# one) instead of fb0 (the PiTFT); no blinking cursor. The splash also moves/unbinds it at runtime.
# plymouth.enable=0: Raspberry Pi OS's own splash (Plymouth) would draw on the PiTFT at boot
# and again at power-off.
if [ -f "$cmdline" ]; then
    cp -n "$cmdline" "$cmdline.before-beepboop"
    line=$(head -n1 "$cmdline" | sed -E 's/ ?fbcon=map:[0-9]+//g; s/ ?vt\.global_cursor_default=[0-9]+//g; s/ ?plymouth\.enable=[0-9]+//g')
    printf '%s fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0\n' "$line" > "$cmdline"
    echo "   $cmdline: fbcon=map:1 vt.global_cursor_default=0 plymouth.enable=0 (backup: $cmdline.before-beepboop)"
fi

systemctl daemon-reload
systemctl enable beepboop-splash.service
