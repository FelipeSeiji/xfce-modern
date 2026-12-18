#!/usr/bin/python3
"""Instalação por usuário. Execute dentro da sessão XFCE."""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
APP = Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share") / "xfce-modern"
STATE = APP / "estado.json"
CHANNEL = "xfce4-keyboard-shortcuts"
CSS = CONFIG / "gtk-3.0/gtk.css"


def desktop(command):
    return f"""[Desktop Entry]
Type=Application
Name=XFCE Modern
Exec={command}
OnlyShowIn=XFCE;
Terminal=false
"""


def set_key(api, key, value):
    if value is None:
        if api.PropertyExists(CHANNEL, key):
            api.ResetProperty(CHANNEL, key, False)
    else:
        api.SetProperty(CHANNEL, key, value)


def undo(api):
    state = json.loads(STATE.read_text())
    for key, (old, new) in state["keys"].items():
        current = (
            str(api.GetProperty(CHANNEL, key))
            if api.PropertyExists(CHANNEL, key)
            else None
        )
        if current == new:
            set_key(api, key, old)
    if "css" in state and CSS.exists():
        content = CSS.read_text()
        if state["css"] in content:
            content = content.replace(state["css"], "", 1)
            if content or state["had_css"]:
                CSS.write_text(content)
            else:
                CSS.unlink()
    for file in state["files"]:
        Path(file).unlink(missing_ok=True)
    STATE.unlink()
    print("Removido. Saia e entre novamente na sessão.")


def install(api, args):
    if STATE.exists():
        raise SystemExit("Já instalado. Remova a versão anterior primeiro.")
    if not re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(APP)):
        raise SystemExit(
            "Use um diretório XDG_DATA_HOME sem espaços ou caracteres especiais."
        )
    menu = f"/usr/bin/python3 {APP}/menu.py"
    keys = {"/commands/custom/<Super>z": menu}
    files = {APP / f.name: f.read_text() for f in (ROOT / "src").glob("*.py")}
    auto = CONFIG / "autostart"
    files[auto / "xfce-modern.desktop"] = desktop(f"/usr/bin/python3 {APP}/topo.py")
    if args.atalhos:
        keys.update(
            {
                "/commands/custom/<Super>Up": menu + " up",
                "/commands/custom/<Super>Down": menu + " down",
                "/xfwm4/custom/<Super>Left": "tile_left_key",
                "/xfwm4/custom/<Super>Right": "tile_right_key",
                "/xfwm4/custom/<Super>d": "show_desktop_key",
            }
        )
    superkey = "/commands/custom/Super_L"
    if api.PropertyExists(CHANNEL, superkey):
        if not shutil.which("xcape"):
            raise SystemExit("Instale xcape para preservar a tecla Super sozinha.")
        alternate = "/commands/custom/<Primary><Alt>space"
        original = str(api.GetProperty(CHANNEL, superkey))
        if (
            api.PropertyExists(CHANNEL, alternate)
            and str(api.GetProperty(CHANNEL, alternate)) != original
        ):
            raise SystemExit(
                "Ctrl+Alt+Espaço já está ocupado. Resolva o conflito no teclado do XFCE."
            )
        keys[alternate] = original
        keys[superkey] = None
        files[auto / "xfce-modern-super.desktop"] = desktop(
            'xcape -e "Super_L=Control_L|Alt_L|space"'
        )
    if args.picom:
        if not shutil.which("picom") or not shutil.which("systemctl"):
            raise SystemExit("Instale Picom 12+ e systemd de usuário.")
        version = subprocess.check_output(["picom", "--version"], text=True)
        if int(re.search(r"\d+", version).group()) < 12:
            raise SystemExit("Picom 12+ necessário.")
        if (
            subprocess.run(
                ["pgrep", "-u", str(os.getuid()), "-x", "picom"],
                stdout=subprocess.DEVNULL,
            ).returncode
            == 0
        ):
            raise SystemExit(
                "Já há um Picom ativo. Use somente o arquivo picom.conf como referência."
            )
        subprocess.run(
            ["systemctl", "--user", "show-environment"],
            stdout=subprocess.DEVNULL,
            check=True,
        )
        files[APP / "picom.conf"] = (ROOT / "picom.conf").read_text()
        files[CONFIG / "systemd/user/xfce-modern-picom.service"] = f"""[Unit]
Description=XFCE Modern Picom
[Service]
ExecStartPre=/usr/bin/xfconf-query -c xfwm4 -p /general/use_compositing -s false
ExecStartPre=/usr/bin/sleep 0.4
ExecStart=/usr/bin/env picom --config {APP}/picom.conf
ExecStopPost=/usr/bin/xfconf-query -c xfwm4 -p /general/use_compositing -s true
"""
        files[auto / "xfce-modern-picom.desktop"] = desktop(
            "systemctl --user start xfce-modern-picom.service"
        )
    state = {"files": list(map(str, files)), "keys": {}, "picom": args.picom}
    for path in files:
        if path.exists() or path.is_symlink():
            raise SystemExit(f"Arquivo existente preservado: {path}")
    for k, new in keys.items():
        old = (
            str(api.GetProperty(CHANNEL, k)) if api.PropertyExists(CHANNEL, k) else None
        )
        state["keys"][k] = [old, new]
        print(k, "→", new or "xcape")
    if args.bloqueio:
        if CSS.is_symlink():
            raise SystemExit("O CSS é um link. Integre o tema manualmente.")
        state["had_css"] = CSS.exists()
        state["css"] = (
            "\n/* xfce-modern: início */\n"
            + (ROOT / "temas/bloqueio.css").read_text()
            + "\n/* xfce-modern: fim */\n"
        )
    if args.verificar:
        print("Verificação concluída, sem alterações.")
        return
    APP.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2))
    try:
        for path, text in files.items():
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(text)
        if args.bloqueio:
            CSS.parent.mkdir(parents=True, exist_ok=True)
            with CSS.open("a") as f:
                f.write(state["css"])
        for k, v in keys.items():
            set_key(api, k, v)
        if args.picom:
            subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
    except Exception:
        undo(api)
        raise
    print("Instalado. Saia e entre novamente na sessão XFCE.")


def main():
    import dbus

    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("atalhos", "bloqueio", "picom", "remover", "verificar"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise SystemExit("Execute sem sudo.")
    api = dbus.Interface(
        dbus.SessionBus().get_object("org.xfce.Xfconf", "/org/xfce/Xfconf"),
        "org.xfce.Xfconf",
    )
    if args.remover:
        if args.verificar:
            parser.error("Escolha --remover ou --verificar.")
        if not STATE.exists():
            raise SystemExit("Nenhuma instalação encontrada.")
        picom = json.loads(STATE.read_text())["picom"]
        if picom:
            subprocess.run(
                ["systemctl", "--user", "stop", "xfce-modern-picom.service"], check=True
            )
        undo(api)
        if picom:
            subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        return
    if (
        os.getenv("XDG_SESSION_TYPE") != "x11"
        or "xfce" not in os.getenv("XDG_CURRENT_DESKTOP", "").lower()
    ):
        raise SystemExit("Use o XFCE no X11.")
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("Wnck", "3.0")
    gi.require_foreign("cairo")
    from gi.repository import Gtk

    Gtk.CssProvider().load_from_path(str(ROOT / "temas/bloqueio.css"))
    install(api, args)


if __name__ == "__main__":
    main()
