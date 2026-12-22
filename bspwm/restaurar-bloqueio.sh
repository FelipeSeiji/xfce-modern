#!/bin/sh
set -e
xfconf-query -c xfce4-session -p /general/LockCommand -s 'xfce4-screensaver-command --lock'
xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Super>l' -s '/usr/bin/xfce4-screensaver-command --lock'
systemctl --user stop i3color-auto.service
rm -f "$HOME/.config/autostart/i3color-auto.desktop"
"$HOME/.local/opt/i3lock-color/modo" true
