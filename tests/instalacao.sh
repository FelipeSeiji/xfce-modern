#!/bin/bash
# Apenas a sessão D-Bus privada recebe alterações do Xfconf.
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
trap 'rm -rf -- "$sandbox"' EXIT
export HOME="$sandbox" XDG_CONFIG_HOME="$sandbox/.config" XDG_DATA_HOME="$sandbox/.local/share" XDG_CACHE_HOME="$sandbox/.cache"
export GIO_USE_VFS=local XDG_SESSION_TYPE=x11 XDG_CURRENT_DESKTOP=XFCE
dbus-run-session -- bash -eu <<'TEST'
mkdir -p "$XDG_CONFIG_HOME/gtk-3.0"
echo "/* original */" > "$XDG_CONFIG_HOME/gtk-3.0/gtk.css"
key=/commands/custom/Super_L
channel=xfce4-keyboard-shortcuts
xfconf-query -c "$channel" -p "$key" -n -t string -s xfce4-popup-whiskermenu
/usr/bin/python3 instalar.py --verificar --atalhos --bloqueio
test ! -e "$XDG_DATA_HOME/xfce-modern/estado.json"
/usr/bin/python3 instalar.py --atalhos --bloqueio
test -f "$XDG_DATA_HOME/xfce-modern/topo.py"
grep -q 'xfce-modern: início' "$XDG_CONFIG_HOME/gtk-3.0/gtk.css"
xfconf-query -c "$channel" -p '/commands/custom/<Super>z' | grep -q menu.py
desktop-file-validate "$XDG_CONFIG_HOME"/autostart/*.desktop
/usr/bin/python3 instalar.py --remover
test "$(xfconf-query -c "$channel" -p "$key")" = xfce4-popup-whiskermenu
test "$(cat "$XDG_CONFIG_HOME/gtk-3.0/gtk.css")" = "/* original */"
test ! -e "$XDG_CONFIG_HOME/autostart/xfce-modern.desktop"
TEST
