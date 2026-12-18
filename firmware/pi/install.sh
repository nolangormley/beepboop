#!/bin/sh
# BEEPBOOP Pi installer. Run on the Pi from the unpacked bundle:  sudo ./install.sh
# Idempotent: safe to run again after a new bundle.
set -eu
[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
if [ "$(findmnt -n -o FSTYPE /)" = overlay ]; then
    echo "the root is read-only: run  sudo beepboop-readonly off && sudo reboot  first, then install again"
    exit 1
fi
here=$(cd "$(dirname "$0")" && pwd)
user=${SUDO_USER:-beep}
config=/boot/firmware/config.txt
[ -f "$config" ] || config=/boot/config.txt

echo "== power: $(vcgencmd get_throttled 2>/dev/null || echo unknown) (want throttled=0x0)"

echo "== packages"
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-serial python3-evdev evtest

echo "== UART: no login console, serial hardware on (Pico link on pins 8/10)"
raspi-config nonint do_serial_cons 1
raspi-config nonint do_serial_hw 0
echo "== SPI on (PiTFT)"
raspi-config nonint do_spi 0

echo "== $config: PiTFT overlay"
sed -i '/^# BEEPBOOP begin/,/^# BEEPBOOP end/d' "$config"
cat >> "$config" <<CONF
# BEEPBOOP begin
[all]
dtoverlay=pitft22,rotate=270,speed=32000000,fps=30
# BEEPBOOP end
CONF

echo "== OTTO -> /opt/beepboop/otto"
mkdir -p /opt/beepboop/otto
install -m 755 "$here/otto/otto" /opt/beepboop/otto/otto
rm -rf /opt/beepboop/otto/resources
cp -r "$here/otto/resources" /opt/beepboop/otto/
# Keep the user's presets and recordings if data already exists.
[ -d /opt/beepboop/otto/data ] || cp -r "$here/otto/data" /opt/beepboop/otto/
chown -R "$user:$user" /opt/beepboop/otto
# With a data partition, OTTO uses /data/otto (see otto-run.sh). Add new shipped files, keep the user's.
if findmnt -n /data >/dev/null; then
    echo "== data partition: /data/otto"
    mkdir -p /data/otto
    cp -rn "$here/otto/data/." /data/otto/
    chown -R "$user:$user" /data/otto
fi
install -m 755 "$here/pi/otto-run.sh" /opt/beepboop/otto-run.sh

echo "== services"
install -m 755 "$here/pi/beepboop-keys.py" /usr/local/bin/beepboop-keys.py
install -m 755 "$here/pi/beepboop-readonly" /usr/local/bin/beepboop-readonly
# Settings (battery shutdown): keep the user's file
[ -f /etc/default/beepboop ] || install -m 644 "$here/pi/beepboop.default" /etc/default/beepboop
install -m 644 "$here/pi/beepboop-keys.service" /etc/systemd/system/
sed "s/@USER@/$user/" "$here/pi/beepboop-otto.service" > /etc/systemd/system/beepboop-otto.service
usermod -aG audio,input,video,gpio "$user"
systemctl daemon-reload
systemctl enable beepboop-keys.service beepboop-otto.service

sh "$here/pi/splash/install-splash.sh"

echo "== done. Reboot to load the PiTFT overlay and free the UART:  sudo reboot"
