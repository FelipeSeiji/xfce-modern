"""Mantém a barra Tint2 acessível sobre janelas maximizadas no Bspwm.

Execute com python3 corrigir-barra.py em uma sessão X11 que já usa
bspwmrc em shell e barra-tint2.service no systemd do usuário.
Não instala nem substitui o painel padrão do XFCE.
Use --aplicar para atualizar os arquivos e reiniciar a barra ativa.
Sem argumentos, mostra apenas as diferenças.
"""
import argparse
import difflib
import re
import shutil
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--aplicar', action='store_true')
args = parser.parse_args()
config = Path.home() / '.config'
panel = config / 'tint2/tint2rc'
startup = config / 'bspwm/bspwmrc'
rc = startup.read_text()
if not rc.startswith(('#!/bin/sh', '#!/bin/bash', '#!/usr/bin/env bash')):
    raise SystemExit('O bspwmrc precisa ser um script de shell.')
hook = 'systemctl --user --no-block try-restart barra-tint2.service'
if hook not in rc.splitlines():
    rc = rc.rstrip() + '\n# Reposiciona a barra caso o XFCE já a tenha iniciado antes do Bspwm.\n' + hook + '\n'

tint = panel.read_text()
for key, value in [('panel_dock', '1'), ('panel_layer', 'top')]:
    pattern = rf'(?m)^[ \t]*{key}[ \t]*=.*$'
    tint, count = re.subn(pattern, f'{key} = {value}', tint)
    if not count:
        tint = f'{key} = {value}\n' + tint

changes = {}
for path, new in [(panel, tint), (startup, rc)]:
    old = path.read_text()
    if old != new:
        changes[path] = new
        print(''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                           str(path), str(path) + ' (novo)')))
if args.aplicar and changes:
    subprocess.run(['systemctl', '--user', 'cat', 'barra-tint2.service'],
                   check=True, stdout=subprocess.DEVNULL)
    for path in changes:
        backup = path.with_name(path.name + '.antes-tint2')
        if backup.exists() or backup.is_symlink():
            raise SystemExit(f'Backup já existente em {backup}')
        shutil.copy2(path, backup)
    for path, new in changes.items():
        path.write_text(new)
    subprocess.run(hook.split(), check=True)
