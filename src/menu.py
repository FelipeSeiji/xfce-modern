#!/usr/bin/python3
import gi
import sys
import signal

from layouts import layouts, bounds

gi.require_version("GdkX11", "3.0")
from gi.repository import GdkX11  # noqa: E402

gi.require_version("Gtk", "3.0")
gi.require_version("Wnck", "3.0")
from gi.repository import Gdk, Gtk, GLib, Wnck  # noqa: E402

signal.signal(signal.SIGINT, signal.SIG_DFL)
screen = Wnck.Screen.get_default()
screen.force_update()
target = screen.get_active_window()
if not target or target.get_window_type() not in (
    Wnck.WindowType.NORMAL,
    Wnck.WindowType.DIALOG,
):
    sys.exit()
mode = sys.argv[1] if len(sys.argv) > 1 else "menu"


def quit_later():
    GLib.timeout_add(150, Gtk.main_quit)
    Gtk.main()


if mode in ("up", "down"):
    if mode == "up":
        target.maximize()
    elif target.is_maximized():
        target.unmaximize()
    else:
        target.minimize()
    quit_later()
    sys.exit()
x, y, w, h = target.get_geometry()
area = (
    Gdk.Display.get_default()
    .get_monitor_at_point(x + w // 2, y + h // 2)
    .get_workarea()
)
win = Gtk.Window()
win.set_title("Organizar janelas")
win.set_decorated(False)
win.set_keep_above(True)
win.set_skip_taskbar_hint(True)
win.set_skip_pager_hint(True)
win.set_resizable(False)
win.set_name("organizar")
css = Gtk.CssProvider()
css.load_from_data(b"""
#organizar {background:#151625;color:#f2f2ff;border:1px solid #545576;}
#organizar button {background:#343952;border:1px solid #575e83;border-radius:5px;min-width:0;min-height:0;padding:0;box-shadow:none;transition:background-color 140ms ease;}
#organizar button:hover,#organizar button:focus {background:#8b77f6;border-color:#c3baff;}
#organizar label {color:#c5c8e2;font-size:10pt;}
#organizar #title {font-weight:bold;font-size:13pt;color:white;}
""")
Gtk.StyleContext.add_provider_for_screen(win.get_screen(), css, 800)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15, margin=20)
win.add(box)
title = Gtk.Label(label="Organizar janela", xalign=0)
title.set_name("title")
box.add(title)
grid = Gtk.Grid(column_spacing=20, row_spacing=14)
box.add(grid)

busy = False


def choose(button, r):
    global busy
    busy = True
    win.hide()
    if target.is_fullscreen():
        target.set_fullscreen(False)
    target.unmaximize()

    def move():
        if not Wnck.Window.get(target.get_xid()):
            return False
        target.set_geometry(
            Wnck.WindowGravity.STATIC, Wnck.WindowMoveResizeMask(15), *bounds(area, r)
        )
        target.activate(GdkX11.x11_get_server_time(Gdk.get_default_root_window()))
        return False

    GLib.timeout_add(105, move)
    GLib.timeout_add(290, Gtk.main_quit)


for n, (label, rects) in enumerate(layouts):
    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    layout = Gtk.Grid(
        column_spacing=4, row_spacing=4, column_homogeneous=True, row_homogeneous=True
    )
    layout.set_size_request(148, 84)
    for r in rects:
        btn = Gtk.Button()
        btn.connect("clicked", choose, r)
        layout.attach(btn, *r)
    panel.add(layout)
    panel.add(Gtk.Label(label=label))
    grid.attach(panel, n % 3, n // 3, 1, 1)
box.add(Gtk.Label(label="Escolha uma posição   ·   Esc para fechar", xalign=0))
win.connect(
    "key-press-event",
    lambda _, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False,
)
win.connect("focus-out-event", lambda *_: None if busy else Gtk.main_quit())
win.connect("destroy", lambda *_: Gtk.main_quit())
win.show_all()
width, height = win.get_size()
win.move(area.x + (area.width - width) // 2, area.y + 32)
win.present()
Gtk.main()
