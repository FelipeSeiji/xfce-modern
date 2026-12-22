#!/usr/bin/python3
import os, unicodedata, sys
from pathlib import Path
from gi.repository import Gio
home=Path.home()
base=home/'.local/opt/rofi/usr'
apps=[a for a in Gio.AppInfo.get_all() if a.should_show() and a.get_id()]
labels={"firefox.desktop":"Firefox","thunderbird.desktop":"Thunderbird","mintinstall.desktop":"Aplicativos","xfce4-taskmanager.desktop":"Tarefas","blueman-adapters.desktop":"Bluetooth","mintsysadm.desktop":"Administração","nm-connection-editor.desktop":"Conexões de rede","xfce-wmtweaks-settings.desktop":"Ajustes de janelas"}
def row(a):
 icon=a.get_icon()
 name=icon.get_names()[0] if isinstance(icon,Gio.ThemedIcon) else icon.get_file().get_path() if isinstance(icon,Gio.FileIcon) else 'application-x-executable'
 return labels.get(a.get_id(),a.get_name()).replace('\n',' ')+'\0icon\x1f'+(name or 'application-x-executable')+'\x1fmeta\x1f'+a.get_id()+" "+a.get_name()
import tempfile
target=Path(sys.argv[1])
def ordem(a):
 nome=labels.get(a.get_id(),a.get_name()).casefold()
 return ("".join(c for c in unicodedata.normalize("NFD",nome) if not unicodedata.combining(c)),nome,a.get_id())
apps.sort(key=ordem)
with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
 tmp=Path(tmp)
 (tmp/'ids').write_text('\n'.join(a.get_id() for a in apps)+'\n')
 (tmp/'lista').write_text('\n'.join(map(row,apps))+'\n')
 for f in ('ids','lista'):os.replace(tmp/f,target/f)
