#!/usr/bin/python3
"""Monta uma cópia fora do perfil ativo. Use um diretório novo."""
import os
import subprocess
import sys
from pathlib import Path
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

src = Path(__file__).resolve().parent / 'perfil'
dest = Path(sys.argv[1]).resolve()
dest.mkdir()
home = Path.home()
for path in src.rglob('*'):
    if not path.is_file():
        continue
    out = dest / path.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text().replace('@HOME@', str(home)).replace('@NOME@', home.name)
    out.write_text(text)
    out.chmod(0o755 if os.access(path, os.X_OK) else 0o644)

def build(source, output, *flags):
    subprocess.run(['cc', '-O2', str(dest / source), '-o', str(dest / output), *flags], check=True)

for name, target in [('gtk-frame','bsp-gtk-frame'), ('mouse','mouse-bsp'), ('max','max-bsp')]:
    build(f'.config/bspwm/{name}.c', f'.local/bin/{target}', '-lX11',
          *(['-l:libXinerama.so.1'] if name == 'max' else []))
build('.local/opt/rofi/rolagem.c', '.local/opt/rofi/rolagem.so', '-shared', '-fPIC', '-ldl', '-lXi', '-lX11')
icons = dest / '.config/tint2/icons'
icons.mkdir(exist_ok=True)
theme = Gtk.IconTheme.get_default()
def save(name, *choices):
    for choice in choices:
        if theme.has_icon(choice):
            theme.load_icon(choice, 24, Gtk.IconLookupFlags.FORCE_SIZE).savev(str(icons / (name+'.png')), 'png', [], [])
            return
    raise RuntimeError(name)
save('notification','preferences-system-notifications','dialog-information')
save('audio-volume-high','audio-volume-high','audio-volume-high-symbolic')
for level in range(0,101,10):
    for suffix in ('','-charging'):
        name = f'battery-level-{level}{suffix}'
        save(name, name+'-symbolic', name, 'battery'+suffix, 'battery')
print(dest)
