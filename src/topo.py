#!/usr/bin/python3
import fcntl
import os
import gi

from layouts import layouts, bounds
import cairo
import math

gi.require_version("Gtk", "3.0")
gi.require_version("Wnck", "3.0")
from gi.repository import Gtk, Gdk, GLib, Wnck  # noqa: E402

lock = open(os.environ["XDG_RUNTIME_DIR"] + "/encaixe-topo.lock", "w")
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    raise SystemExit
screen = Wnck.Screen.get_default()
screen.force_update()
display = Gdk.Display.get_default()
mouse = display.get_default_seat().get_pointer()
root = Gdk.get_default_root_window()

bar = Gtk.Window(type=Gtk.WindowType.POPUP)
bar.set_title("Encaixe superior")
bar.set_accept_focus(False)
bar.set_name("topo")
bar.set_resizable(False)
css = Gtk.CssProvider()
css.load_from_data(b"""
#topo {background:rgba(21,22,38,0.97);border-radius:18px; border:1px solid #565778; color:#e2e4ff;}
#topo button {background:#363c58;border:1px solid #626b90;border-radius:5px;padding:0;min-height:0;min-width:0;box-shadow:none;transition:background-color 135ms ease-out,border-color 135ms ease-out,box-shadow 135ms ease-out;}
#topo button.alvo {background:#9776ff;box-shadow:inset 0 0 9px rgba(220,202,255,0.45);border-color:#e2d6ff;}
#topo label {color:#dfdffc;font-size:10pt;}
""")
Gtk.StyleContext.add_provider_for_screen(bar.get_screen(), css, 800)
outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=14)
bar.add(outer)
row = Gtk.Box(spacing=14)
outer.add(row)
caption = Gtk.Label(label="Solte a janela em uma área")
outer.add(caption)
buttons = []
for title, rects in layouts:
    grid = Gtk.Grid(
        column_spacing=3, row_spacing=3, column_homogeneous=True, row_homogeneous=True
    )
    grid.set_size_request(112, 66)
    row.add(grid)
    for r in rects:
        b = Gtk.Button()
        grid.attach(b, *r)
        buttons.append((b, r, title))
outer.show_all()

preview = Gtk.Window(type=Gtk.WindowType.POPUP)
preview.set_title("Prévia de encaixe")
preview.set_accept_focus(False)
preview.set_app_paintable(True)
visual = bar.get_screen().get_rgba_visual()
if visual:
    for widget in (preview, bar):
        widget.set_visual(visual)
preview.connect("realize", lambda w: w.get_window().set_pass_through(True))
opened = False
level = alpha = 0.0
rect = dest = None
animating = False
last = 0


def paint(widget, cr):
    cr.set_operator(cairo.OPERATOR_SOURCE)
    cr.set_source_rgba(0, 0, 0, 0)
    cr.paint()
    if not rect or alpha <= 0:
        return True
    x, y, w, h = rect
    gap = 7 + 12 * (1 - alpha)
    x += gap
    y += gap
    w -= gap * 2
    h -= gap * 2
    r = 16
    for k, (cx, cy) in enumerate(
        ((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))
    ):
        cr.arc(cx, cy, r, (k - 1) * math.pi / 2, k * math.pi / 2)
    cr.close_path()
    cr.set_source_rgba(0.44, 0.36, 1, 0.18 * alpha)
    cr.fill_preserve()
    cr.set_line_width(2)
    cr.set_source_rgba(0.72, 0.67, 1, 0.92 * alpha)
    cr.stroke()
    return True


preview.connect("draw", paint)


def frame(widget, clock):
    global last, level, alpha, rect, animating
    now = clock.get_frame_time()
    dt = min(0.05, max(0, (now - last) / 1e6))
    last = now
    level = max(0, min(1, level + dt * (5 if opened else -8)))
    ease = 1 - (1 - level) ** 3
    bar.move(bx, by - round(34 * (1 - ease)))
    Gtk.Widget.set_opacity(bar, ease)
    alpha = max(0, min(1, alpha + dt * (8 if dest else -9)))
    if dest:
        rect = tuple(a + (b - a) * (1 - math.exp(-dt * 27)) for a, b in zip(rect, dest))
        if max(abs(a - b) for a, b in zip(rect, dest)) < 0.6:
            rect = dest
    if preview.get_visible():
        if alpha == 0 and not dest:
            preview.hide()
            rect = None
        else:
            preview.queue_draw()
    if not opened and level == 0:
        preview.hide()
        bar.hide()
        rect = None
        alpha = 0
        animating = False
        return False
    animating = not (
        opened
        and level == 1
        and ((dest and rect == dest and alpha == 1) or (not dest and alpha == 0))
    )
    return animating


def animate():
    global animating, last
    if not animating:
        last = GLib.get_monotonic_time()
        animating = True
        bar.add_tick_callback(frame)


def reveal(g):
    global opened, bx, by
    opened = True
    bx = g.x + (g.width - bar.get_preferred_size()[1].width) // 2
    by = g.y + 8
    if not bar.get_visible():
        Gtk.Widget.set_opacity(bar, 0)
        bar.move(bx, by - 34)
        bar.show_all()
    bar.get_window().raise_()
    animate()


def dismiss():
    global opened
    if opened:
        opened = False
        highlight(None)
        animate()


def zone(hit):
    global dest, rect
    dest = None
    if hit and visual and bar.get_screen().is_composited():
        a = monitor.get_workarea()
        i, j, w, h = hit[1]
        dest = (a.width * i / 12, a.height * j / 6, a.width * w / 12, a.height * h / 6)
        if rect is None:
            rect = dest
        if not preview.get_visible():
            preview.move(a.x, a.y)
            preview.resize(a.width, a.height)
            preview.show()
            bar.get_window().raise_()
    animate()


polling = False
selected = None
monitor = None


def pointer():
    _, x, y, mask = root.get_device_position(mouse)
    return x, y, bool(mask & Gdk.ModifierType.BUTTON1_MASK)


def highlight(hit):
    global selected
    if selected == hit:
        return
    if selected:
        selected[0].get_style_context().remove_class("alvo")
    selected = hit
    zone(hit)
    if hit:
        hit[0].get_style_context().add_class("alvo")
    caption.set_text(
        hit[2] + "  ·  Solte para encaixar" if hit else "Solte a janela em uma área"
    )


def place(xid, r, a):
    win = screen.get_active_window()
    if not win or win.get_xid() != xid:
        return False
    win.unmaximize()

    def apply():
        win = screen.get_active_window()
        if not win or win.get_xid() != xid:
            return False
        win.set_geometry(
            Wnck.WindowGravity.STATIC, Wnck.WindowMoveResizeMask(15), *bounds(a, r)
        )
        return False

    GLib.timeout_add(35, apply)
    return False


def tick():
    global polling, monitor
    x, y, down = pointer()
    active = screen.get_active_window()
    if not active or active.get_xid() != drag or active.is_minimized():
        dismiss()
        polling = False
        return False
    if not opened and down:
        monitor = display.get_monitor_at_point(x, y)
        g = monitor.get_geometry()
        if y <= g.y + 24 and abs(x - g.x - g.width // 2) <= min(260, g.width // 5):
            reveal(g)
    if opened:
        bw, bh = bar.get_size()
        if y > by + bh + 38 or x < bx - 36 or x > bx + bw + 36:
            dismiss()
        else:
            hit = None
            for item in buttons:
                b = item[0]
                u, v = b.translate_coordinates(bar, 0, 0)
                if (
                    u <= x - bx < u + b.get_allocated_width()
                    and v <= y - by < v + b.get_allocated_height()
                ):
                    hit = item
                    break
            highlight(hit)
    if not down:
        if selected:
            GLib.timeout_add(22, place, drag, selected[1], monitor.get_workarea())
        dismiss()
        polling = False
        return False
    return True


def moved(win):
    global polling, drag
    xid = win.get_xid()
    prev = tuple(win.get_geometry())
    old = geos.get(xid, prev)
    geos[xid] = prev
    if polling or prev[:2] == old[:2] or win.is_fullscreen() or not win.is_active():
        return
    x, y, down = pointer()
    if not down or not (
        prev[0] - 10 <= x <= prev[0] + prev[2] + 10
        and prev[1] - 36 <= y <= prev[1] + 100
    ):
        return
    drag = xid
    polling = True
    GLib.timeout_add(9, tick)


geos = {}


def register(screen, win):
    if win.get_window_type() == Wnck.WindowType.NORMAL:
        geos[win.get_xid()] = tuple(win.get_geometry())
        win.connect("geometry-changed", moved)


def remove(screen, win):
    geos.pop(win.get_xid(), None)


screen.connect("window-opened", register)
screen.connect("window-closed", remove)


def start():
    for win in screen.get_windows():
        register(screen, win)


start()
Gtk.main()
