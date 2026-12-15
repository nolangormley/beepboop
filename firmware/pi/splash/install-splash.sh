#!/bin/sh
# Installs the boot splash. Called by ../install.sh (sudo), or on its own:
#   sudo ./install-splash.sh            install binary, service and udev rule
#   sudo ./install-splash.sh FILE.png   ...and use FILE.png as the splash picture
set -eu
[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
echo "== boot splash"
install -m 755 "$here/beepboop-splash.armhf" /usr/local/bin/beepboop-splash
install -m 644 "$here/beepboop-splash@.service" /etc/systemd/system/
install -m 644 "$here/99-beepboop-splash.rules" /etc/udev/rules.d/
mkdir -p /etc/beepboop
img=${1:-$here/splash.png}
if [ -f "$img" ]; then
    install -m 644 "$img" /etc/beepboop/splash.png
    echo "   picture: /etc/beepboop/splash.png"
elif [ ! -f /etc/beepboop/splash.png ]; then
    echo "   no picture: using the built-in BEEPBOOP screen"
fi
systemctl daemon-reload
udevadm control --reload
