"""Thumbnail poster for the cartoon, drawn with the same character code as the video.

Usage: python3 make_thumbnail.py   -> thumbnail_1920x1080.png, thumbnail_1280x720.png, thumbnail_3840x2160.png
"""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_cartoon as mc
from make_cartoon import ell, fill, stroke, rrect, radial, text, heart, sparkle, tree, bush, flower, mushroom, feline, rabbit

def poster(scale):
    W, H = 1920, 1080
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * scale, H * scale)
    cx = cairo.Context(s); cx.scale(scale, scale)
    t = 3.3  # animation time used for poses (tails, ears, flowers)

    # sky and sunburst behind the friends
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *mc.rgb((110, 190, 245))); g.add_color_stop_rgba(0.8, *mc.rgb((255, 238, 200))); cx.set_source(g); cx.paint()
    sx, sy = 960, 720
    for k in range(24):
        a0 = k * 2 * math.pi / 24
        cx.move_to(sx, sy); cx.line_to(sx + math.cos(a0) * 2000, sy + math.sin(a0) * 2000)
        cx.line_to(sx + math.cos(a0 + 0.13) * 2000, sy + math.sin(a0 + 0.13) * 2000); cx.close_path()
        fill(cx, (255, 252, 230), 0.22 if k % 2 else 0.0)
    for k in range(6, 0, -1):
        ell(cx, sx, sy, 140 + k * 60, 140 + k * 60); fill(cx, (255, 246, 205), 0.09)

    # hills, trees, river and bridge
    for col, y0, amp, ph in [((150, 210, 180), 760, 50, 0.0), ((110, 194, 120), 820, 40, 2.0)]:
        cx.move_to(0, H)
        for x in range(0, W + 21, 20): cx.line_to(x, y0 - amp * math.sin(x / 230 + ph))
        cx.line_to(W, H); cx.close_path(); fill(cx, col)
    tree(cx, 110, 900, 1.5, (60, 156, 70), fruit=(255, 90, 90))
    tree(cx, 1830, 900, 1.45, (70, 166, 80), fruit=(255, 90, 90))
    tree(cx, 330, 880, 0.9, (90, 176, 80)); tree(cx, 1610, 880, 0.95, (60, 150, 100))
    rrect(cx, -20, 900, W + 40, 60, 20); fill(cx, (90, 180, 235))
    for k in range(18):
        x = (k * 113) % W; y = 915 + (k * 17) % 30
        cx.move_to(x, y); cx.line_to(x + 34, y); stroke(cx, (225, 245, 255), 3, 0.8)
    g2 = cairo.LinearGradient(0, 950, 0, H)
    g2.add_color_stop_rgba(0, *mc.rgb((120, 204, 90))); g2.add_color_stop_rgba(1, *mc.rgb((70, 150, 60)))
    cx.rectangle(0, 950, W, 140); cx.set_source(g2); cx.fill()
    for x in range(-20, W, 24):  # little bridge planks along the bottom
        rrect(cx, x, 952, 21, 14, 3); fill(cx, (190, 136, 84))
    bush(cx, 470, 980, 1.0); bush(cx, 1470, 985, 1.05)
    for k in range(14):
        x = 60 + k * 140; flower(cx, x, 1050, [(255, 120, 160), (255, 210, 80), (190, 140, 255), (120, 200, 255)][k % 4], 1.6, t + k)
    mushroom(cx, 250, 1040, 1.4); mushroom(cx, 1720, 1046, 1.2)

    # the three friends, big
    def draw(fn, x, y, sc, face=1, **kw):
        cx.save(); cx.translate(x, y); cx.scale(face * sc, sc); fn(cx, t, 0.0, False, blink=0.0, **kw); cx.restore()
    cx.save(); cx.translate(540, 1000); cx.scale(3.2, 3.2); feline(cx, t, 0, False, "joy", 0, mc.TIG, tiger=True); cx.restore()
    cx.save(); cx.translate(1430, 1000); cx.scale(-3.1, 3.1); rabbit(cx, t, 0, False, "happy", 0); cx.restore()
    cx.save(); cx.translate(1000, 1030); cx.scale(3.3, 3.3); feline(cx, t, 0, False, "happy", 0, mc.CAT, scarf=True); cx.restore()

    # hearts and sparkles
    for x, y, sz in [(300, 520, 2.6), (1640, 500, 2.4), (1180, 440, 1.8), (760, 470, 1.6), (1500, 650, 1.8), (420, 700, 1.6)]:
        heart(cx, x, y, sz)
    for x, y, r in [(220, 380, 22), (1720, 360, 20), (980, 400, 16), (560, 610, 14), (1420, 560, 16), (1840, 700, 14), (90, 640, 14)]:
        sparkle(cx, x, y, r, 0.95)

    # title
    rrect(cx, 150, 30, 1620, 330, 70); fill(cx, (255, 255, 255), 0.55)
    text(cx, "The Little Cat,", 150, W / 2, 175, col=(255, 130, 30), outline=((255, 255, 255), 22))
    text(cx, "The Little Cat,", 150, W / 2, 175, col=(255, 130, 30), outline=((150, 70, 20), 6))
    text(cx, "Friendly Tiger & Clever Rabbit", 104, W / 2, 312, col=(50, 120, 225), outline=((255, 255, 255), 20))
    text(cx, "Friendly Tiger & Clever Rabbit", 104, W / 2, 312, col=(50, 120, 225), outline=((20, 50, 120), 5))
    # ribbon tagline
    rrect(cx, 700, 372, 520, 70, 35); fill(cx, (240, 80, 120))
    text(cx, "A Story of Friendship", 44, W / 2, 421, col=(255, 255, 255))
    s.flush()
    return s

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    poster(1).write_to_png(os.path.join(here, "thumbnail_1920x1080.png"))
    poster(2).write_to_png(os.path.join(here, "thumbnail_3840x2160.png"))
    from PIL import Image
    Image.open(os.path.join(here, "thumbnail_1920x1080.png")).convert("RGB").resize((1280, 720), Image.LANCZOS).save(os.path.join(here, "thumbnail_1280x720.png"), optimize=True)
