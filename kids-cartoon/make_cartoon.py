"""The Little Cat, Friendly Tiger & Clever Rabbit — a 2-minute 2D storybook cartoon, 16:9.

Renders every frame with Cairo (anti-aliased vector drawing), synthesizes gentle music,
birdsong, river sounds and character sounds, and encodes with ffmpeg.

Usage:
  python3 make_cartoon.py OUT.mp4                 # full 120 s, 3840x2160, 30 fps
  python3 make_cartoon.py OUT --stills 3 25 47    # export stills at those times (PNG)
  python3 make_cartoon.py OUT.mp4 --scale 1       # 1920x1080 instead of 4K
"""
import math, os, random, subprocess, sys, tempfile
from multiprocessing import Pool
import cairo
import numpy as np

BW, BH = 1920, 1080          # design units
FPS, TOTAL = 30, 120
SCALE = 2                    # 2 -> 3840x2160
GROUND = 860
GAP0, GAP1 = 4320, 4680      # river crossing (banks)
FONT = "Fredoka"

# ======================================================================= helpers
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

def kf(table, t):
    """Smoothly interpolate keyframes [(time, value), ...]."""
    if t <= table[0][0]: return table[0][1]
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            return lerp(v0, v1, ease((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return table[-1][1]

def inside(t, spans): return any(a <= t < b for a, b in spans)

def rgb(c, a=1.0):
    return (c[0] / 255, c[1] / 255, c[2] / 255, a)

def ell(cx, x, y, rx, ry, rot=0.0):
    cx.save(); cx.translate(x, y); cx.rotate(rot); cx.scale(rx, ry)
    cx.arc(0, 0, 1, 0, 2 * math.pi); cx.restore()

def fill(cx, c, a=1.0): cx.set_source_rgba(*rgb(c, a)); cx.fill()
def stroke(cx, c, w, a=1.0):
    cx.set_source_rgba(*rgb(c, a)); cx.set_line_width(w)
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND); cx.stroke()

def radial(cx, x, y, r, c0, c1, ox=-0.3, oy=-0.4):
    g = cairo.RadialGradient(x + ox * r, y + oy * r, r * 0.1, x, y, r * 1.1)
    g.add_color_stop_rgba(0, *rgb(c0)); g.add_color_stop_rgba(1, *rgb(c1)); return g

def rrect(cx, x, y, w, h, r):
    cx.new_sub_path()
    cx.arc(x + w - r, y + r, r, -math.pi / 2, 0); cx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cx.close_path()

# ======================================================================= palette
SKY_T, SKY_B = (120, 196, 240), (255, 238, 205)
CAT = dict(base=(255, 160, 60), dark=(226, 116, 30), light=(255, 206, 140), belly=(255, 236, 205))
TIG = dict(base=(250, 140, 40), dark=(214, 100, 20), light=(255, 196, 120), belly=(255, 250, 240))
BLUE, RED, PINK = (60, 130, 230), (226, 56, 60), (255, 150, 170)
INK = (52, 36, 30)

# ======================================================================= story data
# positions (world x) over time
KIT = [(0, 150), (5.5, 700), (8, 700), (12.5, 1250), (14.5, 1250), (19.5, 1900), (23, 2230), (35, 2230),
       (40, 2780), (43, 2950), (44.0, 2950), (44.6, 2840), (55, 2840), (60, 3660), (63, 4250), (81, 4240),
       (83, 3990), (84.5, 3990), (86.5, 4300), (87.5, 4300), (89.5, 3990), (90.5, 3990), (92.5, 4300),
       (93.5, 4300), (95.5, 3990), (96.5, 3990), (98.5, 4250), (103, 4250), (106.5, 4900), (120, 4900)]
RAB = [(0, 2380), (35, 2380), (40, 2920), (43, 3070), (44.0, 3070), (44.8, 2760), (55, 2760), (60, 3560),
       (63, 4120), (80.5, 4120), (82.5, 3940), (84, 3940), (85.5, 4345), (101.5, 4345), (104.5, 4790), (120, 4790)]
TIGX = [(0, 3270), (46, 3270), (48, 3120), (55, 3120), (60, 3470), (63, 3975), (82, 3975), (83.5, 3860),
        (84.5, 3860), (92, 4180), (96.5, 4180), (104.5, 4180), (109, 5030), (120, 5030)]
CAM = [(0, 560, 2.0), (19, 1760, 2.0), (23, 2300, 2.1), (34, 2310, 2.1), (40, 2860, 1.9), (43, 3000, 1.9),
       (55, 2990, 1.9), (60, 3700, 2.0), (63.5, 4250, 1.75), (79, 4330, 1.75), (82, 4200, 1.7), (99, 4210, 1.7),
       (102, 4440, 1.8), (109, 4820, 2.0), (120, 4830, 1.6)]

BUBBLES = [  # (speaker, start, end, text)
    ("kit", 7.0, 10.6, "Mmm... is there any food here?"),
    ("kit", 15.0, 18.4, "My tummy is rumbling!"),
    ("rab", 24.6, 27.6, "Hello! Are you hungry?"),
    ("kit", 30.8, 33.4, "Thank you! Yummy!"),
    ("rab", 33.6, 36.8, "Let's explore together!"),
    ("tig", 46.6, 51.0, "Hi! I'm Tiggy. I'm friendly!"),
    ("kit", 52.0, 55.2, "Hello, Tiggy! Let's be friends!"),
    ("kit", 64.0, 67.6, "Oh no! The bridge is broken!"),
    ("tig", 68.0, 71.4, "How can we cross the river?"),
    ("rab", 72.6, 76.8, "I have an idea! Let's fix it together!"),
    ("rab", 80.6, 83.4, "Let's collect branches!"),
    ("tig", 84.4, 87.4, "I'll bring the big one!"),
    ("kit", 100.4, 103.0, "We did it!"),
]

def mood(who, t):
    if who == "kit":
        if 23 <= t < 24.6 or 43.4 <= t < 44.0: return "surprised"
        if 44.0 <= t < 51.5: return "scared"
        if t < 26: return "hungry"
        if 28.6 <= t < 31: return "joy"
        if 64 <= t < 72.4: return "sad"
        if 99.5 <= t < 102 or t >= 109.5: return "joy"
        return "happy"
    if who == "rab":
        if 23 <= t < 24.6: return "surprised"
        if 44.0 <= t < 51.5: return "scared"
        if 64 <= t < 72.4: return "sad"
        if 99.5 <= t < 102 or t >= 109.5: return "joy"
        return "happy"
    if 64 <= t < 72.4: return "sad"
    if 99.5 <= t < 102 or t >= 109.5: return "joy"
    return "happy"

# ======================================================================= world scenery (built once)
R = random.Random(7)
FAR_TREES = [(x, R.uniform(0.8, 1.3), R.choice([(120, 186, 140), (110, 176, 150), (136, 196, 132)])) for x in range(-400, 4400, 70)]
MID_TREES = [(x + R.uniform(-30, 30), R.uniform(0.85, 1.25), R.choice([(70, 160, 90), (90, 176, 80), (60, 150, 100)]))
             for x in range(-300, 6000, 150)]
NEAR_TREES = [(x, s) for x, s in [(-80, 1.2), (520, 1.0), (980, 1.25), (1560, 1.1), (2020, 1.15), (3560, 1.2), (5200, 1.25), (5650, 1.0)]]
FLOWERS = [(x + R.uniform(-40, 40), R.choice([(255, 120, 160), (255, 210, 80), (190, 140, 255), (255, 255, 255), (120, 200, 255)]),
            R.uniform(0.8, 1.3)) for x in range(-200, 6400, 95) if not (GAP0 - 60 < x < GAP1 + 60)]
MUSHROOMS = [(860, 1.0), (1330, 0.8), (2620, 0.9), (3420, 0.85), (5380, 1.0)]
SPARKS = [(R.uniform(-400, 6400), R.uniform(250, 840), R.uniform(0, 6.28), R.uniform(0.4, 1.0)) for _ in range(130)]

def tree(cx, x, y, s, leaf, trunk=(140, 92, 60), fruit=None):
    cx.save(); cx.translate(x, y); cx.scale(s, s)
    rrect(cx, -16, -170, 32, 172, 12); fill(cx, trunk)
    rrect(cx, -6, -150, 8, 120, 4); fill(cx, (170, 118, 80), 0.6)
    for dx, dy, r in [(-70, -200, 80), (70, -205, 78), (0, -260, 100), (-30, -320, 70), (40, -315, 66)]:
        ell(cx, dx, dy, r, r * 0.92)
        cx.set_source(radial(cx, dx, dy, r, tuple(min(255, c + 40) for c in leaf), leaf)); cx.fill()
    if fruit:
        for dx, dy in [(-80, -190), (60, -230), (10, -290), (-20, -220), (90, -180)]:
            ell(cx, dx, dy, 9, 9); fill(cx, fruit)
    cx.restore()

def bush(cx, x, y, s, shake=0.0, col=(74, 164, 74)):
    cx.save(); cx.translate(x + shake, y); cx.scale(s, s)
    for dx, dy, r in [(-60, -40, 52), (60, -42, 50), (0, -70, 66), (-100, -18, 34), (100, -18, 34)]:
        ell(cx, dx, dy, r, r * 0.9); cx.set_source(radial(cx, dx, dy, r, (120, 206, 110), col)); cx.fill()
    for dx, dy in [(-50, -70), (30, -90), (70, -40), (-20, -30)]:
        ell(cx, dx, dy, 6, 6); fill(cx, (255, 130, 160))
    cx.restore()

def flower(cx, x, y, c, s, t):
    sway = math.sin(t * 1.6 + x * 0.05) * 3
    cx.move_to(x, y); cx.curve_to(x, y - 12 * s, x + sway, y - 20 * s, x + sway, y - 30 * s); stroke(cx, (70, 150, 60), 3 * s)
    for k in range(5):
        a = k * 2 * math.pi / 5 + t * 0.2
        ell(cx, x + sway + math.cos(a) * 7 * s, y - 30 * s + math.sin(a) * 7 * s, 6 * s, 6 * s); fill(cx, c)
    ell(cx, x + sway, y - 30 * s, 4.5 * s, 4.5 * s); fill(cx, (255, 200, 60))

def mushroom(cx, x, y, s):
    cx.save(); cx.translate(x, y); cx.scale(s, s)
    rrect(cx, -9, -30, 18, 30, 7); fill(cx, (250, 240, 225))
    cx.move_to(-32, -26); cx.curve_to(-30, -66, 30, -66, 32, -26); cx.close_path(); fill(cx, (230, 70, 70))
    for dx, dy, r in [(-14, -40, 5), (8, -48, 6), (18, -34, 4)]: ell(cx, dx, dy, r, r); fill(cx, (255, 255, 255))
    cx.restore()

# ======================================================================= characters
def eyes(cx, x, y, r, md, blink, look=0.0, iris=(70, 50, 40)):
    """Draw a pair of eyes at (x, y) and (x + 28*r/9, y)."""
    sep = 28 * r / 9
    for ex in (x, x + sep):
        if md == "joy":
            cx.move_to(ex - r, y + 2); cx.curve_to(ex - r * 0.5, y - r, ex + r * 0.5, y - r, ex + r, y + 2); stroke(cx, INK, r * 0.35)
            continue
        big = 1.18 if md in ("scared", "surprised") else 1.0
        h = r * 1.22 * big * (1 - 0.92 * blink)
        ell(cx, ex, y, r * big, h); fill(cx, (255, 255, 255))
        if h > r * 0.3:
            pr = r * (0.45 if md == "scared" else 0.78)
            cx.save(); ell(cx, ex, y, r * big, h); cx.clip()
            ell(cx, ex + look * r * 0.3, y + r * 0.1, pr, pr * 1.1); fill(cx, iris)
            ell(cx, ex + look * r * 0.3, y + r * 0.15, pr * 0.6, pr * 0.66); fill(cx, (20, 14, 12))
            ell(cx, ex + look * r * 0.3 + pr * 0.35, y - pr * 0.35, pr * 0.32, pr * 0.32); fill(cx, (255, 255, 255))
            ell(cx, ex + look * r * 0.3 - pr * 0.3, y + pr * 0.4, pr * 0.15, pr * 0.15); fill(cx, (255, 255, 255))
            if md == "sad":
                cx.rectangle(ex - r * 1.3, y - h * 1.2, r * 2.6, h * 0.75); fill(cx, (0, 0, 0), 0.0)
            cx.restore()
            ell(cx, ex, y, r * big, h); stroke(cx, INK, r * 0.14)
        if md in ("sad", "hungry"):
            d = -1 if ex == x else 1
            cx.move_to(ex - r * 0.9, y - r * 1.55 - d * r * 0.3); cx.line_to(ex + r * 0.9, y - r * 1.55 + d * r * 0.3); stroke(cx, INK, r * 0.22)
        if md in ("scared", "surprised"):
            cx.move_to(ex - r * 0.8, y - r * 1.8); cx.curve_to(ex - r * 0.3, y - r * 2.2, ex + r * 0.3, y - r * 2.2, ex + r * 0.8, y - r * 1.8)
            stroke(cx, INK, r * 0.2)

def mouth(cx, x, y, s, md):
    if md in ("scared", "surprised"):
        ell(cx, x, y + 4 * s, 4.5 * s, 5.5 * s); fill(cx, (120, 40, 50))
    elif md == "joy":
        cx.move_to(x - 9 * s, y); cx.curve_to(x - 8 * s, y + 13 * s, x + 8 * s, y + 13 * s, x + 9 * s, y); cx.close_path(); fill(cx, (150, 50, 60))
        ell(cx, x, y + 7 * s, 4 * s, 2.6 * s); fill(cx, (255, 130, 140))
    elif md in ("sad", "hungry"):
        cx.move_to(x - 6 * s, y + 6 * s); cx.curve_to(x - 3 * s, y + 1 * s, x + 3 * s, y + 1 * s, x + 6 * s, y + 6 * s); stroke(cx, INK, 2 * s)
    else:
        cx.move_to(x - 9 * s, y); cx.curve_to(x - 6 * s, y + 6 * s, x - 1 * s, y + 5 * s, x, y + 1 * s)
        cx.curve_to(x + 1 * s, y + 5 * s, x + 6 * s, y + 6 * s, x + 9 * s, y); stroke(cx, INK, 2.2 * s)

def feline(cx, t, phase, moving, md, blink, P, tiger=False, scarf=False, extra=None):
    """Kitten / tiger cub in local coordinates: feet at (0,0), facing +x."""
    base, dark, light, belly = P["base"], P["dark"], P["light"], P["belly"]
    sw = math.sin(phase) if moving else 0
    bob = abs(math.sin(phase)) * 4 if moving else math.sin(t * 2.2) * 1.2
    ell(cx, 0, 2, 50, 9); fill(cx, (30, 50, 20), 0.18)
    # tail
    tw = math.sin(t * 2.5) * 12 + (18 if md == "scared" else 0)
    cx.move_to(-34, -42 - bob); cx.curve_to(-66, -50, -74 + tw * 0.4, -86, -58 + tw, -112)
    stroke(cx, dark, 17 if md == "scared" else 13);
    cx.move_to(-34, -42 - bob); cx.curve_to(-66, -50, -74 + tw * 0.4, -86, -58 + tw, -112); stroke(cx, base, 10 if md != "scared" else 14)
    if tiger:
        for k in (0.35, 0.6, 0.85):
            px, py = lerp(-50, -58 + tw, k), lerp(-55, -112, k)
            cx.move_to(px - 7, py - 2); cx.line_to(px + 7, py + 2); stroke(cx, (40, 30, 30), 4)
    # legs (back pair darker)
    for i, (lx, ph) in enumerate([(-22, 0), (24, math.pi), (-14, math.pi), (30, 0)]):
        off = math.sin(phase + ph) * 9 * (1 if moving else 0)
        col = dark if i < 2 else base
        rrect(cx, lx - 8 + off, -32 - bob, 16, 32 + bob - abs(off) * 0.25, 8); fill(cx, col)
        ell(cx, lx + off + 2, -3, 11, 6); fill(cx, light if not tiger else belly)
    # body
    ell(cx, 0, -44 - bob, 44, 30); cx.set_source(radial(cx, 0, -44 - bob, 44, light, base)); cx.fill()
    ell(cx, 10, -34 - bob, 26, 14); fill(cx, belly, 0.9)
    if tiger:
        for k in range(4):
            x0 = -30 + k * 15
            cx.move_to(x0, -70 - bob); cx.curve_to(x0 + 6, -60 - bob, x0 + 2, -50 - bob, x0 + 8, -40 - bob); stroke(cx, (40, 30, 30), 4.5)
    if md == "scared":  # little shiver lines
        for k in range(3):
            cx.move_to(-56 - k * 2, -80 + k * 18); cx.line_to(-66 - k * 2, -76 + k * 18); stroke(cx, INK, 2, 0.6)
    # head
    hx, hy = 24, -96 - bob
    for ex, flip in ((hx - 22, -1), (hx + 22, 1)):   # ears
        ear = math.sin(t * 3 + flip) * 2
        cx.move_to(ex - 15, hy - 22); cx.line_to(ex + flip * 6 + ear, hy - (60 if not tiger else 52)); cx.line_to(ex + 15, hy - 26); cx.close_path()
        fill(cx, base);
        cx.move_to(ex - 8, hy - 26); cx.line_to(ex + flip * 5 + ear, hy - (50 if not tiger else 45)); cx.line_to(ex + 8, hy - 28); cx.close_path()
        fill(cx, PINK if not tiger else belly)
    ell(cx, hx, hy, 42, 38); cx.set_source(radial(cx, hx, hy, 42, light, base)); cx.fill()
    if tiger:
        for dx in (-14, 0, 14):
            cx.move_to(hx + dx, hy - 37); cx.line_to(hx + dx * 1.2, hy - 22); stroke(cx, (40, 30, 30), 4.5)
        for sx in (-1, 1):
            cx.move_to(hx + sx * 40, hy - 6); cx.line_to(hx + sx * 28, hy - 2); stroke(cx, (40, 30, 30), 4)
            cx.move_to(hx + sx * 41, hy + 6); cx.line_to(hx + sx * 30, hy + 6); stroke(cx, (40, 30, 30), 4)
        ell(cx, hx + 6, hy + 14, 24, 16); fill(cx, belly)
    else:
        for dx in (-8, 0, 8):
            cx.move_to(hx + dx, hy - 36); cx.line_to(hx + dx, hy - 27); stroke(cx, dark, 3.5)
        ell(cx, hx + 6, hy + 14, 20, 13); fill(cx, belly)
    ell(cx, hx - 14, hy + 10, 8, 5); fill(cx, (255, 120, 130), 0.45)
    ell(cx, hx + 30, hy + 10, 8, 5); fill(cx, (255, 120, 130), 0.45)
    eyes(cx, hx - 9, hy - 4, 10.5 if not tiger else 10, md, blink, look=0.4, iris=(90, 150, 70) if not tiger else (150, 110, 40))
    cx.move_to(hx + 2, hy + 6); cx.line_to(hx + 12, hy + 6); cx.line_to(hx + 7, hy + 12); cx.close_path(); fill(cx, (240, 110, 130))
    mouth(cx, hx + 7, hy + 13, 1.0, md)
    for sy, d in ((-1, 0), (1, 4)):
        cx.move_to(hx + 26, hy + 10 + d); cx.line_to(hx + 52, hy + 6 + d * 2 + sy * 2); stroke(cx, (90, 70, 60), 1.4, 0.8)
        cx.move_to(hx - 12, hy + 10 + d); cx.line_to(hx - 36, hy + 6 + d * 2 + sy * 2); stroke(cx, (90, 70, 60), 1.4, 0.8)
    if scarf:
        flap = math.sin(t * 5) * 6 + (10 if moving else 0)
        cx.move_to(hx - 34, hy + 26); cx.curve_to(hx - 10, hy + 40, hx + 20, hy + 40, hx + 36, hy + 26)
        stroke(cx, BLUE, 13)
        cx.move_to(hx - 30, hy + 30); cx.curve_to(hx - 44, hy + 40, hx - 54 - flap, hy + 46, hx - 66 - flap, hy + 40 + flap * 0.3)
        stroke(cx, (40, 106, 206), 11)
        for k in range(3):
            cx.move_to(hx - 20 + k * 18, hy + 30); cx.line_to(hx - 16 + k * 18, hy + 38); stroke(cx, (150, 196, 255), 2.2)
    if extra: extra(cx, hx, hy)

def rabbit(cx, t, phase, moving, md, blink, extra=None):
    hop = abs(math.sin(phase)) * 22 if moving else 0
    ell(cx, 0, 2, 40 - hop * 0.5, 8); fill(cx, (30, 50, 20), 0.18)
    y0 = -hop
    ell(cx, -38, -40 + y0, 14, 14); fill(cx, (255, 255, 255))           # tail
    ell(cx, -16, -10 + y0, 22, 11); fill(cx, (236, 236, 240))         # back foot
    ell(cx, 0, -46 + y0, 34, 38); cx.set_source(radial(cx, 0, -46 + y0, 38, (255, 255, 255), (226, 228, 236))); cx.fill()
    ell(cx, 8, -36 + y0, 18, 22); fill(cx, (255, 248, 250))
    # backpack
    rrect(cx, -46, -80 + y0, 30, 40, 9); fill(cx, RED)
    rrect(cx, -46, -80 + y0, 30, 14, 7); fill(cx, (190, 36, 44))
    ell(cx, -31, -66 + y0, 3, 3); fill(cx, (255, 220, 120))
    cx.move_to(-18, -78 + y0); cx.curve_to(0, -80 + y0, 12, -66 + y0, 10, -48 + y0); stroke(cx, (190, 36, 44), 5)
    ell(cx, 18, -10 + y0 * 0.6, 20, 9); fill(cx, (246, 246, 250))        # front foot
    ell(cx, 22, -40 + y0, 7, 12); fill(cx, (246, 246, 250))              # paw
    hx, hy = 14, -98 + y0
    droop = 0.9 if md in ("sad", "scared") else 0.0
    for k, (ex, base_a) in enumerate([(hx - 10, -0.25), (hx + 10, 0.15)]):
        a = base_a + math.sin(t * 2.4 + k) * 0.07 + droop * (-1.1 if k == 0 else -1.4) + (0.15 if moving else 0) * math.sin(phase)
        cx.save(); cx.translate(ex, hy - 24); cx.rotate(a)
        ell(cx, 0, -46, 13, 48); cx.set_source(radial(cx, 0, -46, 48, (255, 255, 255), (228, 230, 238))); cx.fill()
        ell(cx, 0, -44, 6.5, 36); fill(cx, (255, 182, 196))
        cx.restore()
    ell(cx, hx, hy, 34, 31); cx.set_source(radial(cx, hx, hy, 34, (255, 255, 255), (230, 232, 240))); cx.fill()
    ell(cx, hx - 14, hy + 10, 7, 4.5); fill(cx, (255, 120, 140), 0.45)
    ell(cx, hx + 26, hy + 10, 7, 4.5); fill(cx, (255, 120, 140), 0.45)
    eyes(cx, hx - 10, hy - 4, 9, md, blink, look=0.4, iris=(110, 70, 60))
    ell(cx, hx + 6, hy + 7, 5, 3.6); fill(cx, (255, 120, 150))
    mouth(cx, hx + 6, hy + 12, 0.85, md)
    if md not in ("scared", "surprised", "joy"):
        rrect(cx, hx + 3, hy + 13, 6, 6, 1.5); fill(cx, (255, 255, 255))
    if extra: extra(cx, hx, hy)

# ======================================================================= scenery drawing
def sky(cx, t, cam):
    g = cairo.LinearGradient(0, 0, 0, BH)
    g.add_color_stop_rgba(0, *rgb(SKY_T)); g.add_color_stop_rgba(0.75, *rgb(SKY_B)); cx.set_source(g); cx.paint()
    sx = 1560 - cam[0] * 0.02
    for k in range(7, 0, -1):
        ell(cx, sx, 170, 60 + k * 34, 60 + k * 34); fill(cx, (255, 244, 200), 0.07)
    ell(cx, sx, 170, 62, 62); fill(cx, (255, 248, 214))
    for k, (x0, y0, s) in enumerate([(200, 140, 1.0), (760, 230, 0.8), (1250, 110, 1.15), (1900, 200, 0.9), (2500, 130, 1.0)]):
        x = (x0 + t * (6 + k * 2) - cam[0] * 0.05) % 2600 - 300
        for dx, dy, r in [(0, 0, 44), (50, 8, 36), (-48, 10, 32), (20, -24, 34), (92, 16, 26)]:
            ell(cx, x + dx * s, y0 + dy * s, r * s, r * s * 0.85); fill(cx, (255, 255, 255), 0.92)
    for k in range(4):   # birds
        bx = (300 + k * 380 + t * (40 + k * 6)) % 2300 - 200; by = 260 + 50 * math.sin(t * 0.5 + k)
        f = math.sin(t * 8 + k * 2) * 7
        cx.move_to(bx - 12, by - f); cx.curve_to(bx - 6, by - 4, bx - 2, by - 2, bx, by)
        cx.curve_to(bx + 2, by - 2, bx + 6, by - 4, bx + 12, by - f); stroke(cx, (70, 70, 90), 2.6)

def layer(cx, cam, p):
    cx.save(); cx.translate(BW / 2, 640 + (GROUND - 640)); cx.scale(cam[2] ** p, cam[2] ** p)
    cx.translate(-cam[0] * p, -(GROUND))
    return cx

def hills(cx, cam):
    for p, col, amp, y0 in [(0.15, (150, 206, 186), 60, 640), (0.3, (120, 196, 150), 50, 700)]:
        cx.save(); layer(cx, cam, p)
        x0 = cam[0] * p - 1400 / cam[2]; x1 = cam[0] * p + 1400 / cam[2]
        cx.move_to(x0, 1200)
        x = x0
        while x <= x1:
            cx.line_to(x, y0 - amp * (0.6 * math.sin(x / 260 + p * 9) + 0.4 * math.sin(x / 110 + p * 3))); x += 20
        cx.line_to(x1, 1200); cx.close_path(); fill(cx, col)
        cx.restore()

def far_trees(cx, cam):
    cx.save(); layer(cx, cam, 0.45)
    for x, s, col in FAR_TREES:
        X = x * 1.6
        if abs(X - cam[0] * 0.45) > 1300 / cam[2]: continue
        tree(cx, X, 800, 0.55 * s, col, trunk=(150, 120, 100))
    cx.restore()

def river_back(cx, cam, t):
    # river flowing behind the path, from x=1950 onward
    x0, x1 = 1950, 7000
    g = cairo.LinearGradient(0, 790, 0, GROUND)
    g.add_color_stop_rgba(0, *rgb((90, 190, 235))); g.add_color_stop_rgba(1, *rgb((60, 150, 220)))
    cx.move_to(x0 + 60, 800); cx.curve_to(x0, 820, x0, 850, x0 + 20, GROUND + 4); cx.line_to(x1, GROUND + 4); cx.line_to(x1, 800); cx.close_path()
    cx.set_source(g); cx.fill()
    rrect(cx, x0 + 40, 776, x1 - x0, 28, 14); fill(cx, (100, 180, 80))
    for k in range(60):
        x = x0 + 60 + (k * 113 + t * 30) % (x1 - x0 - 60); y = 808 + (k * 17) % 44
        cx.move_to(x, y); cx.line_to(x + 26, y); stroke(cx, (220, 245, 255), 2.4, 0.7)
    for x in range(x0 + 80, x1, 46):  # reeds on the far bank
        cx.move_to(x, 790); cx.curve_to(x + 2, 770, x + 4 + math.sin(t + x) * 3, 760, x + 6, 748); stroke(cx, (70, 140, 60), 3)

def ground(cx, cam, t):
    x0 = cam[0] - 1400 / cam[2]; x1 = cam[0] + 1400 / cam[2]
    g = cairo.LinearGradient(0, GROUND, 0, 1300)
    g.add_color_stop_rgba(0, *rgb((120, 200, 90))); g.add_color_stop_rgba(1, *rgb((60, 140, 60)))
    for a, b in ((x0, GAP0), (GAP1, x1)):
        if b <= a: continue
        cx.rectangle(a, GROUND - 4, b - a, 600); cx.set_source(g); cx.fill()
        rrect(cx, a, GROUND - 6, b - a, 40, 18); fill(cx, (226, 196, 140))       # path
        for x in range(int(a // 60) * 60, int(b), 60):
            ell(cx, x + 20, GROUND + 14 + (x % 7), 6, 3); fill(cx, (200, 168, 116))
    # the river crossing
    wg = cairo.LinearGradient(0, GROUND, 0, 1300)
    wg.add_color_stop_rgba(0, *rgb((70, 170, 230))); wg.add_color_stop_rgba(1, *rgb((40, 110, 200)))
    cx.rectangle(GAP0, GROUND + 4, GAP1 - GAP0, 600); cx.set_source(wg); cx.fill()
    for k in range(30):
        x = GAP0 + (k * 37 + t * 50) % (GAP1 - GAP0); y = GROUND + 50 + (k * 23) % 240
        cx.move_to(x, y); cx.curve_to(x + 8, y - 4, x + 16, y + 4, x + 24, y); stroke(cx, (220, 245, 255), 2.4, 0.8)
    for x, d in ((GAP0, 1), (GAP1, -1)):
        cx.move_to(x, GROUND - 6); cx.curve_to(x + d * 10, GROUND + 40, x - d * 6, GROUND + 90, x + d * 4, 1300)
        cx.line_to(x - d * 40, 1300); cx.line_to(x - d * 40, GROUND - 6); cx.close_path(); fill(cx, (150, 104, 66))
        for k in range(4):
            ell(cx, x - d * 18, GROUND + 40 + k * 46, 10, 8); fill(cx, (120, 84, 54))

def bridge(cx, t):
    # posts and ropes
    for x in (GAP0 - 40, GAP0 + 20, GAP1 - 20, GAP1 + 40):
        rrect(cx, x - 7, GROUND - 74, 14, 96, 5); fill(cx, (150, 98, 56))
        ell(cx, x, GROUND - 74, 9, 6); fill(cx, (176, 122, 76))
    fixed = clamp((t - 86.5) / 11.5)
    for x in range(GAP0 - 50, GAP1 + 50, 22):
        broken = 4420 < x < 4580
        if broken and x - 4420 > fixed * 160 and t < 98.5: continue
        col = (190, 136, 84) if not broken else (166, 120, 70)
        rrect(cx, x, GROUND - 6, 19, 12, 3); fill(cx, col)
        cx.move_to(x + 4, GROUND); cx.line_to(x + 15, GROUND); stroke(cx, (150, 100, 60), 1.4)
    if t < 98.5:  # dangling broken planks
        for x, a in ((4410, 1.2), (4588, -1.25)):
            cx.save(); cx.translate(x, GROUND); cx.rotate(a); rrect(cx, 0, -6, 46, 12, 3); fill(cx, (176, 126, 76)); cx.restore()
    # rope rails
    cx.move_to(GAP0 - 40, GROUND - 70); cx.curve_to(GAP0 + 100, GROUND - 40, GAP1 - 100, GROUND - 40, GAP1 + 40, GROUND - 70)
    stroke(cx, (200, 170, 120), 4)

def big_branch(cx, t, tig_x):
    if t < 84.5: cx_, cy_, ln, a = 3740, GROUND + 4, 280, 0.0
    elif t < 92: cx_, cy_, ln, a = tig_x + 150, GROUND - 2, 280, -0.08
    elif t < 96.5:
        k = ease((t - 92) / 4.5); cx_, cy_, ln, a = lerp(4330, 4500, k), lerp(GROUND - 2, GROUND + 12, k), lerp(280, 430, k), lerp(-0.08, 0, k)
    else: cx_, cy_, ln, a = 4500, GROUND + 12, 430, 0.0
    cx.save(); cx.translate(cx_, cy_); cx.rotate(a)
    rrect(cx, -ln / 2, -10, ln, 20, 10); fill(cx, (130, 84, 50))
    cx.move_to(-ln / 2 + 10, -2); cx.line_to(ln / 2 - 10, -2); stroke(cx, (160, 108, 66), 2)
    for k in range(3):
        bx = -ln / 2 + 60 + k * ln / 3.2
        cx.move_to(bx, -8); cx.line_to(bx + 20, -30); stroke(cx, (130, 84, 50), 6)
        ell(cx, bx + 24, -36, 12, 8); fill(cx, (90, 170, 70))
    cx.restore()

def stick_pile(cx, t):
    taken = sum(1 for tt in (83.6, 90.0, 96.0) if t > tt)
    for k in range(3 - taken):
        cx.save(); cx.translate(3965, GROUND + 2 - k * 9); cx.rotate(0.1 * (k - 1))
        rrect(cx, -40, -5, 80, 10, 5); fill(cx, (156, 104, 62)); cx.restore()

def stick_in_paw(cx, hx, hy):
    cx.save(); cx.translate(hx + 30, hy + 52); cx.rotate(-0.2)
    rrect(cx, -36, -5, 72, 10, 5); fill(cx, (156, 104, 62)); cx.restore()

def carrot(cx, x, y, s, a=0.0):
    cx.save(); cx.translate(x, y); cx.rotate(a); cx.scale(s, s)
    cx.move_to(-6, 0); cx.line_to(6, 0); cx.line_to(0, 32); cx.close_path(); fill(cx, (255, 140, 40))
    for dx in (-4, 0, 4): cx.move_to(0, 0); cx.line_to(dx * 1.5, -12); stroke(cx, (70, 170, 60), 3)
    cx.restore()

def heart(cx, x, y, s, a=1.0):
    cx.save(); cx.translate(x, y); cx.scale(s, s)
    cx.move_to(0, 6); cx.curve_to(-14, -4, -8, -16, 0, -8); cx.curve_to(8, -16, 14, -4, 0, 6); fill(cx, (255, 90, 130), a)
    cx.restore()

def sparkle(cx, x, y, r, a):
    cx.move_to(x, y - r); cx.curve_to(x + r * 0.15, y - r * 0.15, x + r * 0.15, y - r * 0.15, x + r, y)
    cx.curve_to(x + r * 0.15, y + r * 0.15, x + r * 0.15, y + r * 0.15, x, y + r)
    cx.curve_to(x - r * 0.15, y + r * 0.15, x - r * 0.15, y + r * 0.15, x - r, y)
    cx.curve_to(x - r * 0.15, y - r * 0.15, x - r * 0.15, y - r * 0.15, x, y - r); fill(cx, (255, 250, 210), a)

# ======================================================================= frame
def char_state(table, t, default_face=1):
    x = kf(table, t); v = (kf(table, t + 0.05) - kf(table, t - 0.05)) / 0.1
    return x, abs(v) > 8, (1 if v > 0 else -1) if abs(v) > 8 else default_face

def face_of(who, t, v_face, moving):
    if moving: return v_face
    if who == "rab":
        if t < 23: return 1
        if 23 <= t < 35: return -1
        if 84 <= t < 85.5: return -1
        if 85.5 <= t < 99: return 1
        if 109.5 <= t: return -1 if int(t * 0.8) % 2 else 1
    if who == "tig":
        if 46 <= t < 58: return -1
        if 64 <= t < 80: return 1
        if 109.5 <= t: return -1
    if who == "kit":
        if 87.5 <= t < 88.5 or 93.5 <= t < 94.5: return 1
    return 1

def blink(t, seed):
    ph = (t + seed) % 3.7
    return clamp(1 - abs(ph - 0.08) / 0.08) if ph < 0.16 else 0.0

def text(cx, s, size, x, y, col=(60, 40, 40), align="center", outline=None, weight=cairo.FONT_WEIGHT_BOLD):
    cx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight); cx.set_font_size(size)
    ext = cx.text_extents(s)
    tx = x - ext.width / 2 - ext.x_bearing if align == "center" else x
    cx.move_to(tx, y)
    if outline:
        cx.text_path(s); cx.set_source_rgba(*rgb(outline[0])); cx.set_line_width(outline[1]); cx.set_line_join(cairo.LINE_JOIN_ROUND)
        cx.stroke_preserve(); cx.set_source_rgba(*rgb(col)); cx.fill()
    else:
        cx.set_source_rgba(*rgb(col)); cx.show_text(s)
    return ext

def bubble(cx, x, y, s, a):
    cx.save(); cx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cx.set_font_size(38)
    ext = cx.text_extents(s); w, h = ext.width + 60, 76
    bx = clamp(x - w / 2, 30, BW - w - 30); by = y - h - 30
    cx.translate(x, y); sc = 0.7 + 0.3 * ease(a * 1.5); cx.scale(sc, sc); cx.translate(-x, -y)
    rrect(cx, bx + 4, by + 6, w, h, 34); fill(cx, (0, 0, 0), 0.12 * a)
    cx.move_to(clamp(x - 14, bx + 30, bx + w - 50), by + h - 2); cx.line_to(x, y - 6); cx.line_to(clamp(x + 16, bx + 50, bx + w - 30), by + h - 2); cx.close_path()
    fill(cx, (255, 255, 255), a)
    rrect(cx, bx, by, w, h, 34); fill(cx, (255, 255, 255), a)
    cx.move_to(bx + 30, by + 50); cx.set_source_rgba(*rgb((70, 50, 60), a)); cx.show_text(s)
    cx.restore()

def render(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW * SCALE, BH * SCALE)
    cx = cairo.Context(surf); cx.scale(SCALE, SCALE)
    cam = (kf([(a, b) for a, b, _ in CAM], t), 0, kf([(a, c) for a, _, c in CAM], t))
    sky(cx, t, cam); hills(cx, cam); far_trees(cx, cam)
    cx.save(); layer(cx, cam, 0.7)
    for x, s, col in MID_TREES:
        X = x * 1.0
        if abs(X - cam[0] * 0.7) < 1500 / cam[2]: tree(cx, X, 830, 0.75 * s, col, trunk=(130, 96, 70))
    cx.restore()

    cx.save(); layer(cx, cam, 1.0)
    river_back(cx, cam, t)
    for x, s in NEAR_TREES:
        if abs(x - cam[0]) < 1500 / cam[2]: tree(cx, x, GROUND - 10, s, (60, 156, 70), fruit=(255, 90, 90) if x in (980, 3560) else None)
    ground(cx, cam, t)
    for x, s in MUSHROOMS: mushroom(cx, x, GROUND + 6, s)
    for x, c, s in FLOWERS:
        if abs(x - cam[0]) < 1400 / cam[2]: flower(cx, x, GROUND + 28 + (int(x) % 3) * 8, c, s, t)
    stick_pile(cx, t)
    shake = math.sin(t * 40) * 6 if 41 <= t < 45.5 else 0
    if t < 46.5:                                       # tiger peeking from the bush
        peek = clamp((t - 42.6) / 0.8) * 70 if t > 42.6 else 0
    big_branch(cx, t, kf(TIGX, t))
    bridge(cx, t)

    # characters
    kx, km, kf_ = char_state(KIT, t); rx, rm, rf = char_state(RAB, t); tx, tm, tf = char_state(TIGX, t)
    def jump(seed): return -abs(math.sin(t * 5 + seed)) * 40 if t >= 110 else (-abs(math.sin(t * 6 + seed)) * 26 if 99.6 <= t < 102 else 0)
    kmd, rmd, tmd = mood("kit", t), mood("rab", t), mood("tig", t)
    kjump = jump(0) - (30 * math.sin(math.pi * clamp((t - 44.0) / 0.6)) if 44.0 <= t < 44.6 else 0)

    def kit_extra(c, hx, hy):
        carrying = any(a <= t < b for a, b in ((83.6, 86.6), (90.0, 92.6), (96.0, 98.6)))
        if carrying: stick_in_paw(c, hx, hy)
        if 28.4 <= t < 31.0: carrot(c, hx + 40, hy + 26, 1.4 * (1 - clamp((t - 28.4) / 2.6) * 0.85), a=-2.0)

    def rab_extra(c, hx, hy):
        if 26.8 <= t < 28.4:
            k = clamp((t - 26.8) / 1.0); carrot(c, lerp(hx - 40, hx + 36, k), lerp(hy + 20, hy + 46, k), 1.4, a=-1.4)
        if 80.8 <= t < 82.4 or 85.6 <= t < 98.6:         # pointing / placing paw
            c.move_to(hx + 10, hy + 54); c.line_to(hx + 40, hy + 40 + math.sin(t * 8) * 4); stroke(c, (240, 240, 246), 12)

    def draw_char(kind, x, mv, face, md, jy, extra, seed, scale=1.0):
        cx.save(); cx.translate(x, GROUND + 4 + jy); cx.scale(face * scale, scale)
        if md == "scared": cx.translate(math.sin(t * 60) * 1.6, 0)
        ph = x / 11.0
        if kind == "kit": feline(cx, t, ph, mv, md, blink(t, seed), CAT, scarf=True, extra=extra)
        elif kind == "tig": feline(cx, t, ph * 0.8, mv, md, blink(t, seed), TIG, tiger=True, extra=extra)
        else: rabbit(cx, t, ph * 0.9, mv, md, blink(t, seed), extra=extra)
        cx.restore()

    # tiger behind the bush until he steps out
    if t < 46.5:
        cx.save(); cx.rectangle(tx - 400, 0, 800, GROUND - 30); cx.clip()
        draw_char("tig", tx, False, -1, "happy", 70 - (clamp((t - 42.6) / 0.8) * 70 if t > 42.6 else 0) + 60, None, 1.3, 1.3)
        cx.restore()
        bush(cx, 3270, GROUND + 10, 1.25, shake)
    else:
        bush(cx, 3270, GROUND + 10, 1.25, 0)
        ty = 0 if t > 47 else -30 * math.sin(math.pi * clamp((t - 46.5) / 0.5))
        draw_char("tig", tx, tm, face_of("tig", t, tf, tm), tmd, ty + jump(2), None, 1.3, 1.3)
    if t >= 20 or rx < cam[0] + 1200:
        draw_char("rab", rx, rm, face_of("rab", t, rf, rm), rmd, jump(1) - (24 * math.sin(math.pi * clamp((t - 44.0) / 0.8)) if 44 <= t < 44.8 else 0), rab_extra, 0.7)
    draw_char("kit", kx, km, face_of("kit", t, kf_, km), kmd, kjump, kit_extra, 0.0)

    # little effects in world space
    def mark(x, y, s, a):
        text(cx, s, 64, x, y, col=(255, 120, 60), outline=((255, 255, 255), 8))
    if 23 <= t < 24.4: mark(kx + 30, GROUND - 190, "!", 1); mark(rx + 20, GROUND - 260, "!", 1)
    if 43.3 <= t < 44.6: mark(kx + 30, GROUND - 200, "!", 1); mark(rx + 20, GROUND - 270, "!", 1)
    if 68 <= t < 72.2:
        for x, h in ((kx, 200), (rx, 270), (tx, 250)): mark(x + 20, GROUND - h - 6 * math.sin(t * 3 + x), "?", 1)
    if 72.2 <= t < 74.4:   # idea light bulb
        bx, by = rx + 10, GROUND - 290
        for k in range(8):
            a = k * math.pi / 4 + t
            cx.move_to(bx + math.cos(a) * 34, by + math.sin(a) * 34); cx.line_to(bx + math.cos(a) * 46, by + math.sin(a) * 46); stroke(cx, (255, 210, 60), 4)
        ell(cx, bx, by, 24, 26); fill(cx, (255, 236, 120)); rrect(cx, bx - 10, by + 22, 20, 14, 4); fill(cx, (160, 160, 170))
    for a, b, who in ((29.0, 31.5, "kit"), (52.0, 55.4, "all"), (110, 120, "all")):
        if a <= t < b:
            for k in range(6):
                ph = (t - a) * 0.6 + k / 6
                ph %= 1
                hx = (kx if who == "kit" else [kx, rx, tx][k % 3]) + 30 * math.sin(k * 2 + t * 2)
                heart(cx, hx + 20, GROUND - 180 - ph * 200, 1.4 + k % 2 * 0.4, a=1 - ph)
    if 96.8 <= t < 101:
        for k in range(14):
            sx = GAP0 + (k * 53) % (GAP1 - GAP0); sy = GROUND - 30 - (k * 37) % 90
            sparkle(cx, sx, sy, 10 + 6 * math.sin(t * 6 + k), 0.9)
    if t >= 109.5:  # petal confetti
        for k in range(70):
            px = cam[0] - 900 + (k * 97 + math.sin(t + k) * 40) % 1800; py = ((t - 109.5) * (90 + k % 5 * 20) + k * 61) % 900 + 60
            c = [(255, 140, 180), (255, 220, 90), (160, 210, 255), (200, 160, 255)][k % 4]
            ell(cx, px, py, 7, 4, rot=t * 3 + k); fill(cx, c)
    # magical floating sparkles
    for x, y, ph, s in SPARKS:
        if abs(x - cam[0]) < 1100 / cam[2]:
            a = 0.5 + 0.5 * math.sin(t * 2 + ph)
            sparkle(cx, x + 20 * math.sin(t * 0.4 + ph), y + 14 * math.sin(t * 0.7 + ph), 6 * s, a * 0.8)
    # butterflies
    for k in range(3):
        bx = cam[0] - 500 + k * 450 + 120 * math.sin(t * 0.5 + k); by = 600 + 60 * math.sin(t * 0.9 + k * 2)
        f = abs(math.sin(t * 12 + k))
        for d in (-1, 1):
            ell(cx, bx + d * 10 * f, by, 11 * f + 2, 14, rot=d * 0.3); fill(cx, [(255, 170, 60), (170, 120, 255), (90, 200, 255)][k])
        ell(cx, bx, by, 2.5, 9); fill(cx, INK)
    # foreground grass
    for x in range(int(cam[0] - 1400), int(cam[0] + 1400), 70):
        if GAP0 - 30 < x < GAP1 + 30: continue
        for j in range(4):
            xx = x + j * 9; sway = math.sin(t * 1.5 + xx * 0.1) * 5
            cx.move_to(xx, 1150); cx.curve_to(xx, 1100, xx + sway, 1080, xx + sway + 6 - j * 3, 1040 + (x * 7 + j * 13) % 40); stroke(cx, (60, 150, 60), 6)
    cx.restore()

    # speech bubbles (screen space)
    def screen(x, y):
        return ((x - cam[0]) * cam[2] + BW / 2, (y - GROUND) * cam[2] + GROUND)
    heads = {"kit": (kx + 24 * face_of("kit", t, kf_, km), GROUND - 170), "rab": (rx + 14 * face_of("rab", t, rf, rm), GROUND - 250),
             "tig": (tx + 30 * face_of("tig", t, tf, tm), GROUND - 220)}
    for who, a, b, s in BUBBLES:
        if a <= t < b:
            al = min(1, (t - a) / 0.25, (b - t) / 0.25)
            bubble(cx, *screen(*heads[who]), s, al)

    # sun rays + vignette
    for k in range(5):
        a0 = 2.1 + k * 0.16 + 0.03 * math.sin(t * 0.3 + k)
        cx.move_to(1560, -40); cx.line_to(1560 + math.cos(a0) * 2600, -40 + math.sin(a0) * 2600)
        cx.line_to(1560 + math.cos(a0 + 0.05) * 2600, -40 + math.sin(a0 + 0.05) * 2600); cx.close_path()
        fill(cx, (255, 248, 210), 0.07 + (0.06 if t > 100 else 0))
    v = cairo.RadialGradient(BW / 2, BH / 2, BH * 0.45, BW / 2, BH / 2, BH * 1.05)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0.1, 0.06, 0.02, 0.32); cx.set_source(v); cx.paint()

    # title & final message
    if 0.4 <= t < 6.0:
        a = min(1, (t - 0.4) / 0.6, (6.0 - t) / 0.6)
        cx.save(); cx.push_group()
        rrect(cx, 360, 330, 1200, 300, 60); fill(cx, (255, 255, 255), 0.55)
        text(cx, "The Little Cat,", 92, BW / 2, 440, col=(255, 140, 40), outline=((255, 255, 255), 14))
        text(cx, "Friendly Tiger & Clever Rabbit", 82, BW / 2, 560, col=(70, 130, 220), outline=((255, 255, 255), 14))
        cx.pop_group_to_source(); cx.paint_with_alpha(a); cx.restore()
    if t >= 112.0:
        a = min(1, (t - 112.0) / 1.0)
        cx.save(); cx.push_group()
        rrect(cx, 260, 110, 1400, 170, 60); fill(cx, (255, 255, 255), 0.6)
        text(cx, "True friendship makes", 74, BW / 2, 184, col=(240, 90, 120), outline=((255, 255, 255), 12))
        text(cx, "everything possible!", 74, BW / 2, 262, col=(240, 90, 120), outline=((255, 255, 255), 12))
        cx.pop_group_to_source(); cx.paint_with_alpha(a); cx.restore()
    fade = max(clamp(1 - t / 0.5), clamp((t - 119.0) / 1.0))
    if fade > 0: cx.set_source_rgba(0, 0, 0, fade); cx.paint()
    surf.flush()
    return surf

def frame_bytes(n):
    s = render(n / FPS)
    return bytes(s.get_data())

# ======================================================================= audio
SR = 48000
def tone(f, d, kind="bell", vol=0.2):
    n = int(SR * d); x = np.arange(n) / SR
    if kind == "bell":
        env = np.exp(-x * 3.2) * np.minimum(1, x * 200)
        w = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 2 * f * x) + 0.12 * np.sin(2 * np.pi * 3.01 * f * x)
    else:  # soft pad
        env = np.minimum(1, x * 2) * np.minimum(1, (d - x) * 2)
        w = np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * 2 * f * x + 0.3)
    return (w * env * vol).astype(np.float32)

def put(buf, t, sig):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[: j - i]

def midi(m): return 440 * 2 ** ((m - 69) / 12)

def audio(path):
    n = SR * TOTAL; L = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)
    # --- gentle music: 100 bpm, 4-chord loop, music-box melody
    beat = 0.6; bar = beat * 4
    happy = [(60, [48, 55, 64]), (57, [45, 52, 60]), (53, [41, 48, 57]), (55, [43, 50, 59])]
    sad = [(57, [45, 52, 60]), (53, [41, 48, 57]), (50, [38, 45, 53]), (52, [40, 47, 56])]
    melody = [0, 4, 7, 9, 7, 4, 2, 4, 0, 2, 4, 7, 9, 12, 9, 7]
    scale_pent = {0: 0, 2: 2, 4: 4, 7: 7, 9: 9, 12: 12}
    t = 0.4; k = 0
    while t < TOTAL - 1.5:
        prog = sad if 61.5 <= t < 72.5 else happy
        root, chord = prog[k % 4]
        lvl = 0.5 if 41 <= t < 51 else 1.0
        for m in chord: put(L, t, tone(midi(m), bar, "pad", 0.035 * lvl))
        for b in range(8):
            if (b + k) % 3 == 2 and not (t > 100): continue
            note = root + 12 + scale_pent[melody[(k * 8 + b) % 16]] - (3 if prog is sad and melody[(k * 8 + b) % 16] == 4 else 0)
            put(L, t + b * beat / 2, tone(midi(note), 1.2, "bell", 0.05 * lvl))
        t += bar; k += 1
    # --- forest ambience: soft wind + birds
    wind = np.cumsum(rng.standard_normal(n).astype(np.float32)); wind -= np.convolve(wind, np.ones(4800) / 4800, "same")
    L += 0.0035 * wind / (np.abs(wind).max() + 1e-6) * 6
    for _ in range(90):
        bt = rng.uniform(0, TOTAL - 1); f0 = rng.uniform(2600, 4200); reps = rng.integers(2, 5)
        for r in range(reps):
            d = 0.09; x = np.arange(int(SR * d)) / SR
            sig = np.sin(2 * np.pi * (f0 * x + 900 * x * x / d * 0.5 + 15 * np.sin(2 * np.pi * 30 * x))) * np.sin(np.pi * x / d) ** 2
            put(L, bt + r * 0.13, (0.03 * sig).astype(np.float32))
    # --- river: filtered noise rising as we approach the water
    w = rng.standard_normal(n).astype(np.float32)
    w = np.convolve(w, np.ones(24) / 24, "same")
    tt = np.arange(n) / SR
    level = np.interp(tt, [0, 18, 24, 60, 64, 98, 106, 120], [0.0, 0.02, 0.08, 0.08, 0.2, 0.2, 0.12, 0.08])
    L += w * level * 0.35
    # --- character sounds
    def meow(at, pitch=1.0, vol=0.09):
        d = 0.55; x = np.arange(int(SR * d)) / SR
        f = pitch * (520 + 380 * np.sin(np.pi * x / d) ** 1.5 - 120 * x / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * x / d) ** 0.8
        put(L, at, (vol * sig).astype(np.float32))
    for at in (6.6, 16.0, 23.1, 31.0, 52.1, 64.2, 100.5, 111.0): meow(at)
    def rawr(at):  # small friendly cub "mrrrow"
        d = 0.8; x = np.arange(int(SR * d)) / SR
        f = 180 + 120 * np.sin(np.pi * x / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.6 + 0.4 * np.sin(2 * np.pi * 28 * x)
        sig = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * am * np.sin(np.pi * x / d)
        put(L, at, (0.08 * sig).astype(np.float32))
    for at in (46.7, 84.5, 111.4): rawr(at)
    def squeak(at):
        meow(at, pitch=2.1, vol=0.05)
    for at in (23.0, 24.7, 72.7, 80.7, 110.6): squeak(at)
    for at in list(np.arange(29.0, 31.5, 0.4)) + list(np.arange(52.0, 55.0, 0.5)) + list(np.arange(110, 118, 0.6)):  # heart pops
        put(L, at, tone(1600 + rng.uniform(-200, 300), 0.18, "bell", 0.02))
    for at in (41.0, 41.6, 42.3, 43.0):  # bush rustle
        put(L, at, (rng.standard_normal(int(SR * 0.4)).astype(np.float32) * np.hanning(int(SR * 0.4)).astype(np.float32) * 0.05))
    for i, m in enumerate([72, 76, 79, 84, 88]):  # "we did it" jingle
        put(L, 99.8 + i * 0.12, tone(midi(m), 1.0, "bell", 0.07)); put(L, 109.6 + i * 0.12, tone(midi(m), 1.0, "bell", 0.07))
    for at in (86.6, 92.6, 98.6): put(L, at, tone(220, 0.12, "bell", 0.06))  # sticks placed
    put(L, 96.4, tone(110, 0.4, "bell", 0.12))                               # big branch thunk
    # fade, stereo, write
    env = np.minimum(1, tt / 1.0) * np.minimum(1, (TOTAL - tt) / 1.5)
    L *= env
    L /= max(1.0, np.abs(L).max() / 0.85)
    st = np.stack([L, np.roll(L, 240) * 0.96], axis=1)
    pcm = (st * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())

# ======================================================================= main
if __name__ == "__main__":
    args = sys.argv[1:]
    out = args[0]
    if "--scale" in args: SCALE = int(args[args.index("--scale") + 1])
    if "--stills" in args:
        for ts in args[args.index("--stills") + 1:]:
            render(float(ts)).write_to_png(f"{out}_{float(ts):06.1f}.png")
        sys.exit(0)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "audio.wav"); audio(wav)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                               "-s", f"{BW * SCALE}x{BH * SCALE}", "-r", str(FPS), "-i", "-", "-i", wav,
                               "-c:v", "libx264", "-preset", "faster", "-crf", "22", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(frame_bytes, range(TOTAL * FPS), chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); sys.exit(ff.wait())
