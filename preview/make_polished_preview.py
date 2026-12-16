"""Polished 120 s, 9:16 animated preview of the underground glass house build (12 scenes x 10 s).

No text on screen. Camera moves per scene and ends with a drone-style pull-back.
Usage: python3 make_polished_preview.py OUTPUT.mp4   (needs Pillow and ffmpeg)
"""
import math, os, subprocess, sys, tempfile
from multiprocessing import Pool
from PIL import Image, ImageDraw

W, H, FPS, SS = 1080, 1920, 30, 2          # output size, frame rate, supersampling factor
SCENE_S, TOTAL_S, XF = 10, 120, 0.4        # scene length, total length, cross-fade seconds

# ---------------------------------------------------------------- helpers
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, t): return a + (b - a) * clamp(t)
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- world geometry (base units, ~20 units = 1 m)
X0, X1 = 360, 730                      # back wall / glass line
def gy(x):                              # natural ground line
    if x < 260: return 1090
    if x < 800: return 1090 + 0.3 * (x - 260)
    return 1252 + 1.0 * (x - 800)
LAKE_Y = 1360
SHORE = 800 + (LAKE_Y - 1252)
ROOF_TOP, ROOF_BOT = 1120, 1128
FLOOR_TOP, FLOOR_BOT = 1194, 1202
PIT = 1208                              # excavation floor (gravel)
GAP = 24                                # working gap behind back wall
PIT_FRONT = 260 + (PIT - 1090) / 0.3    # where the pit floor meets the slope

# colours
SKY_TOP, SKY_LOW = (122, 160, 196), (214, 228, 236)
SOIL, SOIL_DK, GRASS, GRASS_DK = (112, 86, 62), (92, 70, 52), (92, 138, 64), (70, 112, 50)
LAKE, LAKE_DK, LAKE_HI = (60, 186, 190), (40, 150, 160), (150, 222, 222)
CONC, CONC_WET, CONC_DK = (176, 176, 172), (128, 130, 132), (60, 62, 66)
TRUCK, TRUCK_DK, GLASS = (128, 132, 138), (92, 96, 102), (176, 220, 232)
OAK, OAK_DK, WARM = (196, 150, 98), (150, 108, 66), (246, 214, 160)
PINE, PINE_DK = (40, 84, 52), (30, 64, 42)

# ---------------------------------------------------------------- camera
CAMS = [  # (cx, cy, zoom) at scene start -> scene end
    ((150, 965, 3.4), (230, 975, 3.0)),
    ((215, 975, 3.3), (225, 977, 3.3)),
    ((520, 1055, 2.5), (535, 1063, 2.5)),
    ((520, 1090, 3.2), (535, 1093, 3.2)),
    ((470, 1070, 2.6), (520, 1080, 2.8)),
    ((545, 1065, 2.7), (548, 1067, 2.7)),
    ((380, 1075, 3.4), (470, 1075, 3.4)),
    ((610, 1065, 2.5), (595, 1060, 2.4)),
    ((720, 1090, 3.2), (705, 1085, 3.0)),
    ((520, 1010, 2.6), (545, 1030, 2.3)),
    ((470, 1077, 4.2), (640, 1077, 4.2)),
    ((240, 983, 4.2), (560, 1010, 1.3)),
]
def camera(i, f):
    a, b = CAMS[i]
    e = ease(f) if i == 11 else f
    cx, cy, z = (lerp(a[k], b[k], e) for k in range(3))
    hw, hh = W / (2 * z), H / (2 * z)
    return clamp(cx, hw, W - hw), clamp(cy, hh, H - hh), z

class Cam:
    def __init__(self, cx, cy, z): self.cx, self.cy, self.z = cx, cy, z
    def p(self, x, y): return (((x - self.cx) * self.z + W / 2) * SS, ((y - self.cy) * self.z + H / 2) * SS)
    def s(self, v): return max(1, v * self.z * SS)
    def pts(self, ps): return [self.p(x, y) for x, y in ps]

def poly(d, c, ps, fill): d.polygon(c.pts(ps), fill=fill)
def rect(d, c, x0, y0, x1, y1, fill, r=0):
    (a, b), (e, f) = c.p(min(x0, x1), min(y0, y1)), c.p(max(x0, x1), max(y0, y1))
    if r: d.rounded_rectangle([a, b, e, f], radius=c.s(r), fill=fill)
    else: d.rectangle([a, b, e, f], fill=fill)
def line(d, c, ps, fill, w): d.line(c.pts(ps), fill=fill, width=int(c.s(w)), joint="curve")
def circ(d, c, x, y, r, fill):
    a, b = c.p(x - r, y - r); e, f = c.p(x + r, y + r); d.ellipse([a, b, e, f], fill=fill)

SKY_COL = Image.new("RGB", (1, H))
for y in range(H):
    SKY_COL.putpixel((0, y), mix(SKY_TOP, SKY_LOW, (y / 1000) ** 1.3))

# ---------------------------------------------------------------- scenery
def scenery(d, c, t):
    sx, sy = 880, 240                                         # sun, upper right
    for k in range(6, 0, -1):
        circ(d, c, sx, sy, 40 + k * 28, mix(SKY_LOW, (250, 246, 232), 0.12 * (7 - k)))
    circ(d, c, sx, sy, 38, (255, 252, 240))
    for k, (cx0, cy0, sc) in enumerate([(120, 360, 1.0), (620, 470, 1.3), (980, 330, 0.8), (350, 610, 0.9)]):
        x = (cx0 + t * (4 + k)) % 1400 - 160                   # drifting clouds
        for dx, dy, r in [(0, 0, 40), (45, 8, 34), (-42, 10, 30), (20, -22, 30), (85, 14, 24)]:
            circ(d, c, x + dx * sc, cy0 + dy * sc, r * sc, (240, 244, 248))
    far = [(-50, 1000), (120, 760), (260, 860), (420, 690), (560, 820), (700, 640), (860, 800), (1000, 700), (1130, 820), (1130, 1000)]
    poly(d, c, far, (156, 172, 186))
    for px, py in [(420, 690), (700, 640), (1000, 700)]:       # snow caps
        poly(d, c, [(px, py), (px - 34, py + 44), (px - 10, py + 34), (px + 8, py + 48), (px + 36, py + 42)], (236, 240, 244))
    near = [(-50, 1010), (60, 880), (200, 950), (330, 840), (480, 960), (640, 870), (820, 960), (980, 860), (1130, 940), (1130, 1010)]
    poly(d, c, near, (112, 132, 140))
    rect(d, c, -50, 975, 1130, 1010, (196, 214, 222))         # valley mist
    poly(d, c, [(-50, 1000), (1130, 1000), (1130, 1950), (-50, 1950)], LAKE_DK)   # lake
    rect(d, c, -50, 1000, 1130, 1004, (150, 200, 206))
    for k in range(70):                                        # shimmer on distant lake
        x = (k * 97 + t * 6) % 1180 - 50; y = 1010 + (k * 37) % 420
        line(d, c, [(x, y), (x + 18, y)], LAKE_HI, 1.2)
    for k in range(60):                                        # far forest ridge on the left
        x = -40 + k * 9; b = 1080 - 18 * math.sin(k / 7)
        poly(d, c, [(x - 7, b), (x, b - 22 - (k * 13) % 9), (x + 7, b)], PINE_DK)
    for k in range(5):                                         # birds
        bx = (200 + k * 140 + t * 14) % 1300 - 100; by = 520 + 40 * math.sin(k + t * 0.3)
        fl = 4 * math.sin(t * 6 + k)
        line(d, c, [(bx - 8, by - fl), (bx, by), (bx + 8, by - fl)], (60, 66, 72), 1.5)

def ground(d, c, t):
    top = [(x, gy(x)) for x in range(-50, int(SHORE) + 1, 4)]
    poly(d, c, top + [(SHORE - 80, 1950), (-50, 1950)], SOIL)
    for k in range(1, 9):                                     # soil strata
        line(d, c, [(x, gy(x) + 40 * k + 6 * math.sin(x / 50 + k)) for x in range(-50, int(SHORE) - 20 * k, 20)], SOIL_DK, 2)
    line(d, c, top, GRASS, 7)
    for x in (30, 60, 820, 850, 880):                         # pines
        b = gy(x); h = 70 + (x * 7) % 25
        for k in range(3):
            poly(d, c, [(x - 20 + k * 4, b - k * h / 3.4), (x, b - h - 6 + k * 2), (x + 20 - k * 4, b - k * h / 3.4)], PINE if k % 2 else PINE_DK)
        rect(d, c, x - 3, b - 6, x + 3, b, (80, 60, 40))

# ---------------------------------------------------------------- objects
def truck(d, c, x, roll, load, trailer=True):
    y = 1090
    if trailer:
        rect(d, c, x - 108, y - 18, x - 6, y - 12, TRUCK_DK)
        line(d, c, [(x - 6, y - 14), (x + 4, y - 14)], (40, 40, 40), 2)
        wheel(d, c, x - 58, y - 8, 7, roll)
        cols = [(196, 150, 98), (110, 64, 52), (214, 210, 196), (236, 128, 40), (30, 30, 34), (176, 220, 232)]
        for k, col in enumerate(cols):
            h = 12 * clamp(load * 6 - k)
            if h > 0: rect(d, c, x - 104 + k * 16, y - 18 - h, x - 91 + k * 16, y - 18, col)
    rect(d, c, x, y - 28, x + 58, y - 10, TRUCK)                       # bed
    rect(d, c, x, y - 18, x + 118, y - 10, TRUCK)                       # lower body
    poly(d, c, [(x + 60, y - 28), (x + 64, y - 40), (x + 92, y - 40), (x + 104, y - 27), (x + 118, y - 25), (x + 118, y - 14), (x + 60, y - 14)], TRUCK)
    poly(d, c, [(x + 68, y - 37), (x + 90, y - 37), (x + 99, y - 28), (x + 68, y - 28)], (60, 74, 86))
    line(d, c, [(x + 82, y - 37), (x + 82, y - 28)], TRUCK, 1.5)
    line(d, c, [(x + 2, y - 38), (x + 56, y - 38)], (30, 30, 30), 2)   # ladder rack
    for rx in (x + 4, x + 54): line(d, c, [(rx, y - 38), (rx, y - 28)], (30, 30, 30), 2)
    if load > 0 and trailer:
        rect(d, c, x + 6, y - 28 - 8 * load, x + 52, y - 28, (196, 150, 98))
    rect(d, c, x + 114, y - 24, x + 118, y - 20, (240, 236, 220))
    for wx in (x + 20, x + 96): wheel(d, c, wx, y - 8, 8.5, roll)

def wheel(d, c, x, y, r, roll):
    circ(d, c, x, y, r, (24, 24, 26)); circ(d, c, x, y, r * 0.55, (40, 40, 44))
    for k in range(5):
        a = roll / r + k * 2 * math.pi / 5
        line(d, c, [(x, y), (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a))], (90, 90, 96), 1)

def worker(d, c, x, y, ppe, walk=0.0, carry=None, sit=False, arm=None):
    shirt, pants = (128, 130, 134), (44, 46, 50)
    if sit:
        rect(d, c, x - 9, y - 16, x + 9, y - 14, OAK_DK)                  # chair seat
        line(d, c, [(x - 8, y - 14), (x - 8, y)], OAK_DK, 1.5); line(d, c, [(x + 8, y - 14), (x + 8, y)], OAK_DK, 1.5)
        line(d, c, [(x - 9, y - 16), (x - 11, y - 34)], OAK_DK, 2)
        line(d, c, [(x - 4, y - 17), (x + 8, y - 17), (x + 9, y)], pants, 4.5)
        rect(d, c, x + 7, y - 2, x + 13, y, (60, 44, 30))
        line(d, c, [(x - 5, y - 17), (x - 6, y - 33)], shirt, 7)
        line(d, c, [(x - 5, y - 30), (x + 3, y - 24), (x + 6, y - 28)], shirt, 3)
        rect(d, c, x + 5, y - 32, x + 9, y - 27, (240, 240, 236))         # mug
        for k in range(3):
            line(d, c, [(x + 7 + 2 * math.sin(walk * 2 + k), y - 34 - k * 4), (x + 7 + 2 * math.sin(walk * 2 + k + 1), y - 37 - k * 4)], (235, 235, 235), 0.8)
        hy = y - 38
    else:
        s = math.sin(walk) * 6
        for sgn in (1, -1):
            line(d, c, [(x, y - 17), (x + sgn * s * 0.8, y - 8), (x + sgn * s, y)], pants, 4.5)
            rect(d, c, x + sgn * s - 2, y - 2, x + sgn * s + 4, y, (60, 44, 30))
        line(d, c, [(x, y - 17), (x, y - 31)], shirt, 7)
        if ppe: line(d, c, [(x, y - 19), (x, y - 30)], (246, 128, 30), 7)
        if carry:
            rect(d, c, x - 9, y - 31, x + 11, y - 26, carry)
            line(d, c, [(x, y - 29), (x + 6, y - 27)], shirt, 3)
        elif arm is not None:
            line(d, c, [(x, y - 29), (x + 8 * math.cos(arm), y - 29 - 8 * math.sin(arm)), (x + 15 * math.cos(arm), y - 29 - 15 * math.sin(arm))], shirt, 3)
        else:
            line(d, c, [(x, y - 29), (x - s * 0.7, y - 21), (x - s * 0.9, y - 16)], shirt, 3)
        hy = y - 36
    circ(d, c, x if not sit else x - 6, hy, 4.2, (198, 152, 120))
    hx = x if not sit else x - 6
    if ppe:
        poly(d, c, [(hx - 5.5, hy - 1), (hx - 4.5, hy - 5), (hx, hy - 6.5), (hx + 4.5, hy - 5), (hx + 6.5, hy - 1)], (245, 245, 245))
    else:
        poly(d, c, [(hx - 4.5, hy - 1.5), (hx - 3.5, hy - 5), (hx + 3.5, hy - 5), (hx + 4.5, hy - 1.5), (hx + 8, hy - 1)], (22, 22, 24))

def excavator(d, c, x, t):
    y = gy(x)
    rect(d, c, x - 40, y - 10, x + 40, y, (40, 40, 42), r=5)
    rect(d, c, x - 30, y - 34, x + 32, y - 10, (232, 178, 30), r=3)
    rect(d, c, x - 30, y - 50, x - 4, y - 34, (232, 178, 30))
    rect(d, c, x - 27, y - 48, x - 7, y - 36, (60, 74, 86))
    ph = t * 2 * math.pi / 2.6
    a1 = math.radians(150 + 14 * math.sin(ph)); a2 = math.radians(235 + 25 * math.sin(ph + 1))
    p0 = (x - 10, y - 30); p1 = (p0[0] + 70 * math.cos(a1), p0[1] - 70 * math.sin(a1))
    p2 = (p1[0] + 55 * math.cos(a2), p1[1] - 55 * math.sin(a2))
    line(d, c, [p0, p1], (220, 166, 26), 7); line(d, c, [p1, p2], (220, 166, 26), 5)
    poly(d, c, [(p2[0] - 8, p2[1] - 4), (p2[0] + 6, p2[1] - 6), (p2[0] + 4, p2[1] + 8), (p2[0] - 6, p2[1] + 6)], (60, 60, 62))

def dumper(d, c, x, full):
    y = gy(x)
    rect(d, c, x - 26, y - 8, x + 26, y, (40, 40, 42), r=4)
    poly(d, c, [(x - 26, y - 8), (x - 30, y - 28), (x + 8, y - 28), (x + 8, y - 8)], (236, 120, 30))
    rect(d, c, x + 10, y - 26, x + 24, y - 8, (236, 120, 30))
    if full: poly(d, c, [(x - 28, y - 28), (x - 12, y - 38), (x + 6, y - 28)], SOIL)

def mixer(d, c, t):
    x, y = -70, 1090
    rect(d, c, x, y - 24, x + 180, y - 12, (220, 220, 222))
    rect(d, c, x + 140, y - 60, x + 180, y - 24, (236, 236, 238))
    rect(d, c, x + 146, y - 56, x + 168, y - 40, (60, 74, 86))
    poly(d, c, [(x + 10, y - 30), (x + 30, y - 72), (x + 120, y - 62), (x + 132, y - 30)], (210, 210, 212))
    for k in range(4):
        off = (t * 30 + k * 28) % 112
        line(d, c, [(x + 18 + off, y - 34), (x + 30 + off * 0.9, y - 66)], (170, 170, 174), 3)
    for wx in (x + 20, x + 50, x + 160): wheel(d, c, wx, y - 8, 9, t * 0)

def pump_hose(d, c, tx, ty, t):
    pts = [(lerp(90, tx, k / 20), lerp(1030, ty - 70, k / 20) - 110 * math.sin(math.pi * k / 20)) for k in range(21)]
    line(d, c, pts, (40, 40, 44), 4)
    line(d, c, [pts[-1], (tx, ty - 4)], (40, 40, 44), 4)
    for k in range(4):
        yy = ty - 4 + ((t * 40 + k * 3) % 10)
        circ(d, c, tx + math.sin(t * 5 + k), yy, 2.4, CONC_WET)

def glazing_robot(d, c, x, lift, tilt):
    y = gy(x)
    rect(d, c, x - 22, y - 9, x + 22, y, (40, 40, 42), r=4)
    rect(d, c, x - 16, y - 26, x + 18, y - 9, (210, 50, 40))
    mx, my = x - 14, y - 26 - 50 * lift
    line(d, c, [(x - 10, y - 26), (mx, my)], (70, 70, 74), 4)
    a = math.radians(90 * tilt)                              # 0 = lying flat, 90 = upright
    cxp, cyp = mx - 6, my + 34 * math.sin(a)
    dx, dy = 34 * math.cos(a), 34 * math.sin(a)
    line(d, c, [(cxp - dx, cyp - dy), (cxp + dx, cyp + dy)], (120, 170, 190), 4)
    line(d, c, [(cxp - dx, cyp - dy), (cxp + dx, cyp + dy)], GLASS, 2)
    circ(d, c, mx - 3, my, 3, (40, 40, 44))

# ---------------------------------------------------------------- the build
def build(d, c, p, t):
    s = lambda k: clamp(p - k)
    e = s(2)
    if e > 0:                                                # excavation cavity
        xa, xb = X0 - GAP, PIT_FRONT
        xs = [xa + (xb - xa) * k / 40 for k in range(41)]
        bot = lambda x: lerp(gy(x), PIT, e) if x < X0 + 2 else min(gy(x), lerp(gy(x), PIT, e))
        poly(d, c, [(x, gy(x)) for x in xs] + [(x, bot(x)) for x in reversed(xs)], (66, 50, 38))
        line(d, c, [(xa, gy(xa)), (xa, bot(xa))], SOIL_DK, 2)
    if s(3) > 0:                                             # gravel, drain, rebar
        xr = lerp(X0, PIT_FRONT, s(3))
        rect(d, c, X0 - GAP, PIT, xr, PIT + 5, (170, 166, 156))
        circ(d, c, X0 - GAP / 2, PIT - 3, 3, (40, 40, 40))
        if p < 5:
            for x in range(int(X0) + 4, int(xr), 9): circ(d, c, x, PIT - 3, 1.2, (120, 60, 40))
            rect(d, c, X0 - 2, PIT - 10, X0, PIT, OAK_DK);
            if s(3) > 0.8: rect(d, c, X1 - 2, FLOOR_TOP, X1, PIT, OAK_DK)
    if s(4) > 0:                                             # slab + front plinth
        xr = lerp(X0, X1, s(4))
        col = mix(CONC_WET, CONC, s(4) * 1.3 - 0.3)
        rect(d, c, X0, FLOOR_TOP, xr, PIT, col)
        if s(4) > 0.6:
            poly(d, c, [(PIT_FRONT, PIT)] + [(x, gy(x)) for x in range(int(PIT_FRONT), X1 + 1, 6)] + [(X1, FLOOR_TOP), (PIT_FRONT, FLOOR_TOP)], col)
    if s(5) > 0:                                             # back wall with formwork while rising
        top = lerp(FLOOR_TOP, ROOF_BOT, s(5))
        rect(d, c, X0, top, X0 + 10, FLOOR_TOP, CONC)
        if s(5) < 0.95: rect(d, c, X0 + 10, top - 6, X0 + 13, FLOOR_TOP, (200, 160, 110)); rect(d, c, X0 - 3, top - 6, X0, FLOOR_TOP, (200, 160, 110))
        if s(5) > 0.5:                                       # interior partition (bathroom core)
            rect(d, c, X0 + 120, lerp(FLOOR_TOP, ROOF_BOT, (s(5) - 0.5) * 2), X0 + 126, FLOOR_TOP, (200, 196, 188))
    if s(6) > 0:                                             # membrane, drainage board, backfill
        rect(d, c, X0 - 3, lerp(PIT, ROOF_BOT, s(6) * 1.6), X0, PIT, (20, 20, 22))
        if s(6) > 0.35:
            for yy in range(int(lerp(PIT, ROOF_BOT, (s(6) - 0.35) * 2)), PIT, 4): circ(d, c, X0 - 5, yy, 1.2, (60, 60, 64))
        if s(6) > 0.6:
            fill = lerp(PIT, gy(X0 - GAP), (s(6) - 0.6) / 0.4)
            poly(d, c, [(X0 - GAP - 1, fill), (X0 - 6, fill), (X0 - 6, PIT + 5), (X0 - GAP - 1, PIT + 5)], (150, 120, 88))
    if s(7) > 0:                                             # roof
        if p < 8.05:
            for x in range(X0 + 30, X1, 34): line(d, c, [(x, ROOF_BOT), (x, FLOOR_TOP)], (200, 120, 40), 1.6)
        xr = lerp(X0 - GAP, X1 + 18, s(7))
        rect(d, c, X0 - GAP, ROOF_TOP, xr, ROOF_BOT, mix(CONC_WET, CONC, s(7) * 1.4 - 0.4))
        if s(7) > 0.85:
            rect(d, c, X1 + 2, ROOF_TOP - 6, X1 + 20, ROOF_BOT + 6, CONC_DK, r=6)
            rect(d, c, X0 - GAP, ROOF_TOP - 1, X1 + 10, ROOF_TOP + 1, CONC_DK)
    if s(10) > 0:                                            # interior fit-out
        a = s(10)
        rect(d, c, X0 + 10, ROOF_BOT, X1, FLOOR_TOP, mix((96, 92, 88), WARM, a))
        rect(d, c, X0 + 10, FLOOR_TOP - 3, lerp(X0 + 10, X1, a * 2), FLOOR_TOP, OAK)
        if a > 0.25:
            for x in range(X0 + 14, int(lerp(X0 + 10, X1, (a - 0.25) * 2.5)), 6): line(d, c, [(x, ROOF_BOT + 1), (x + 3, ROOF_BOT + 1)], OAK_DK, 2)
        rect(d, c, X0 + 120, ROOF_BOT, X0 + 126, FLOOR_TOP - 3, (226, 220, 210))
        items = [(0.35, X0 + 20, 40, 18, (232, 230, 226)), (0.45, X0 + 70, 34, 14, (90, 92, 96)),
                 (0.55, X0 + 150, 60, 12, (214, 208, 196)), (0.65, X0 + 260, 70, 9, (236, 232, 222)),
                 (0.75, X0 + 140, 18, 30, (250, 250, 250))]
        for thr, tx, wdt, hgt, col in items:
            k = (a - thr) / 0.1
            if k > 0:
                x = lerp(X0 + 12, tx, ease(k))
                rect(d, c, x, FLOOR_TOP - 3 - hgt, x + wdt, FLOOR_TOP - 3, col, r=2)
        if a > 0.85:
            for lx in (X0 + 40, X0 + 180, X0 + 300):
                line(d, c, [(lx, ROOF_BOT), (lx, ROOF_BOT + 14)], (40, 40, 40), 0.8)
                circ(d, c, lx, ROOF_BOT + 16, 4, (255, 236, 190))
    if s(8) > 0.55 or p >= 9:                                # glass
        g = 1.0 if p >= 9 else (s(8) - 0.55) / 0.45
        rect(d, c, X1 - 2, lerp(FLOOR_TOP, ROOF_BOT, g), X1 + 2, FLOOR_TOP, GLASS)
        if g > 0.9: line(d, c, [(X1, ROOF_BOT + 6), (X1, FLOOR_TOP - 4)], (240, 250, 252), 0.8)
    if s(9) > 0:                                             # green roof, path, terrace
        k = s(9)
        rect(d, c, X0 - GAP, ROOF_TOP - lerp(0, 3, k * 3), lerp(X0 - GAP, X1 + 2, k * 2), ROOF_TOP, (30, 30, 30))
        if k > 0.3: rect(d, c, X0 - GAP, ROOF_TOP - 6, lerp(X0 - GAP, X1 + 2, (k - 0.3) * 2.5), ROOF_TOP - 3, SOIL)
        if k > 0.55:
            xr = lerp(X0 - GAP, X1 + 2, (k - 0.55) * 2.5)
            rect(d, c, X0 - GAP, ROOF_TOP - 8, xr, ROOF_TOP - 5, GRASS)
            for x in range(int(X0 - GAP), int(xr), 3): line(d, c, [(x, ROOF_TOP - 7), (x + 1, ROOF_TOP - 10 - (x % 3))], GRASS_DK, 0.7)
        if k > 0.4:
            for j, x in enumerate(range(240, int(lerp(240, X0 - GAP, (k - 0.4) * 2)), 12)):
                rect(d, c, x, gy(x) - 2, x + 9, gy(x) + 1, (168, 164, 154), r=1)
        if k > 0.7:
            xt = lerp(X1 + 4, X1 + 70, (k - 0.7) / 0.3)
            rect(d, c, X1 + 4, FLOOR_TOP - 2, xt, FLOOR_TOP + 2, OAK)
            for x in range(X1 + 20, int(xt), 22): line(d, c, [(x, FLOOR_TOP + 2), (x, gy(x))], OAK_DK, 1.6)

# ---------------------------------------------------------------- per-scene action
def stage(i, f):
    return i + ease((f - 0.06) / 0.86) if i < 11 else 11 + ease(f / 0.2)

def actors(d, c, i, f, t):
    ppe = 3 <= i + 1 <= 11
    tx, roll, load, trailer = 120, 0, 1.0, True
    if i == 0:
        k = ease(f / 0.42); tx = lerp(-300, 120, k); roll = tx * 1.0
        if f < 0.42:
            for j in range(6):
                dx = (t * 40 + j * 9) % 50
                circ(d, c, tx - 115 - dx, 1086 - dx * 0.25, 3 + dx * 0.12, (200, 186, 160))
    if i == 1: load = 1 - ease(f / 0.9)
    if i >= 2: load = 0
    if i == 11: trailer = False
    if i in (4, 5, 7): mixer(d, c, t)
    truck(d, c, tx, roll, load, trailer)
    if i == 1:                                               # material piles grow
        pass
    if 1 <= i <= 9:
        k = ease(f / 0.9) if i == 1 else 1
        used = clamp((i - 2) / 8)
        cols = [(196, 150, 98), (110, 64, 52), (214, 210, 196), (236, 128, 40), (30, 30, 34), (176, 220, 232)]
        for j, col in enumerate(cols):
            h = 10 * clamp(k * 6 - j) * (1 - used * (0.5 + 0.08 * j))
            bx = 246 + j * 15
            if h > 0.5: rect(d, c, bx, gy(bx) - h, bx + 12, gy(bx), col)
    # ---- worker
    if i == 0:
        if f > 0.45:
            k = clamp((f - 0.5) / 0.35); x = lerp(215, 300, k)
            worker(d, c, x, gy(x), False, walk=k * 18 if k < 1 else 0, arm=(0.4 if f > 0.88 else None))
    elif i == 1:
        ph = (f * 5) % 1; x = lerp(200, 300, ph * 2 if ph < 0.5 else 2 - ph * 2)
        worker(d, c, x, gy(x), False, walk=t * 9, carry=((196, 150, 98) if ph < 0.5 and f < 0.92 else None))
    elif i == 2:
        x = 318; worker(d, c, x, gy(x), True, arm=0.2 + 0.2 * math.sin(t))
        excavator(d, c, 690, t)
        ph = (f * 2.2) % 1
        dx = lerp(600, -60, ph); dumper(d, c, dx, ph < 0.9)
    elif i == 3:
        x = 420 + 180 * (0.5 - 0.5 * math.cos(f * 2 * math.pi * 1.5)); worker(d, c, x, PIT, True, walk=t * 8)
    elif i == 4:
        x = lerp(390, 700, f); pump_hose(d, c, min(x + 20, X1 - 6), FLOOR_TOP, t)
        worker(d, c, x, FLOOR_TOP, True, walk=t * 6, arm=-0.3)
    elif i == 5:
        x = 400 + 60 * abs(math.sin(f * 4)); worker(d, c, x, FLOOR_TOP, True, walk=t * 7, arm=1.0 if (t % 0.6) < 0.3 else 0.6)
        if 0.35 < f < 0.6: pump_hose(d, c, X0 + 5, ROOF_BOT, t)
    elif i == 6:
        y = PIT; x = X0 - GAP / 2
        worker(d, c, x, min(y, lerp(PIT, gy(X0 - GAP), clamp((f - 0.6) / 0.4) * 0.999)) if f < 0.98 else gy(x), True, arm=1.2)
        if f > 0.55: excavator(d, c, 250, t)
    elif i == 7:
        x = lerp(420, 700, (f * 1.5) % 1) if f < 0.9 else 560
        worker(d, c, x, ROOF_TOP if f > 0.25 else FLOOR_TOP, True, walk=t * 7)
        if 0.45 < f < 0.8: pump_hose(d, c, lerp(X0, X1, (f - 0.45) / 0.35), ROOF_TOP, t)
    elif i == 8:
        k = clamp((f - 0.1) / 0.45)
        if f < 0.6: glazing_robot(d, c, lerp(860, X1 + 26, ease(k)), lift=ease(k), tilt=ease(k))
        else: glazing_robot(d, c, lerp(X1 + 26, 860, ease((f - 0.6) / 0.4)), lift=0, tilt=0)
        worker(d, c, X1 + 46, gy(X1 + 46), True, arm=1.4 if f > 0.4 else 0.3)
    elif i == 9:
        x = 380 + 300 * f; worker(d, c, x, ROOF_TOP - 8 if f > 0.4 else ROOF_TOP - 3, True, walk=t * 6)
    elif i == 10:
        x = X0 + 30 + 300 * f; worker(d, c, x, FLOOR_TOP - 3, True, walk=t * 6)
    elif i == 11:
        worker(d, c, 260, 1090, False, sit=True, walk=t)

def render(t, cam):
    i = min(11, int(t // SCENE_S)); f = (t - i * SCENE_S) / SCENE_S
    c = Cam(*cam)
    hc, wc = H * SS, W * SS
    y0 = c.cy - H / (2 * c.z); y1 = c.cy + H / (2 * c.z)
    im = SKY_COL.resize((wc, hc), box=(0, y0, 1, y1))
    d = ImageDraw.Draw(im)
    scenery(d, c, t); ground(d, c, t)
    build(d, c, stage(i, f), t)
    actors(d, c, i, f, t)
    return im.reduce(SS)

def frame(n):
    t = n / FPS
    i = min(11, int(t // SCENE_S)); f = (t - i * SCENE_S) / SCENE_S
    im = render(t, camera(i, f))
    dt = t - i * SCENE_S
    if i > 0 and dt < XF:                                   # cross-fade from previous camera
        prev = render(t, camera(i - 1, 1.0))
        im = Image.blend(prev, im, ease(dt / XF))
    return im.tobytes()

def audio(path):
    gate = lambda a, b: f"between(t,{a},{b})"
    mach = "+".join(gate(a, b) for a, b in [(20, 30), (40, 50), (52, 56), (64, 70), (74, 78), (81, 88)])
    hammer = "+".join(gate(a, b) for a, b in [(31, 39), (50, 60), (70, 74), (96, 100), (101, 109)])
    engine = f"{gate(0, 5)}*(0.6+0.4*sin(t*3))"
    graph = (
        "anoisesrc=c=pink:a=0.12:d=120,lowpass=f=500,volume=0.5[wind];"
        "anoisesrc=c=brown:a=0.2:d=120,highpass=f=120,lowpass=f=900,volume=0.25[lake];"
        "aevalsrc='0.05*sin(2*PI*(2900+700*sin(2*PI*11*t))*t)*lt(mod(t*1.3\\,6.1)\\,0.16)+0.04*sin(2*PI*(3600+500*sin(2*PI*17*t))*t)*lt(mod(t*0.9+2\\,7.3)\\,0.12)':s=48000:d=120[birds];"
        f"anoisesrc=c=brown:a=0.5:d=120,lowpass=f=180,volume='0.6*({mach})':eval=frame[mach];"
        f"aevalsrc='0.3*random(0)*lt(mod(t\\,0.55)\\,0.025)*({hammer})':s=48000:d=120[ham];"
        f"anoisesrc=c=brown:a=0.5:d=120,lowpass=f=140,volume='0.7*{engine}':eval=frame[eng];"
        "[wind][lake][birds][mach][ham][eng]amix=inputs=6:normalize=0,afade=t=in:d=1.5,afade=t=out:st=117:d=3,alimiter=limit=0.9[a]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-filter_complex", graph, "-map", "[a]", "-ar", "48000", "-ac", "2", "-t", "120", path], check=True)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "polished_preview.mp4"
    only = [float(a) for a in sys.argv[2:]]                  # optional: times to export as stills
    if only:
        for tt in only:
            Image.frombytes("RGB", (W, H), frame(int(tt * FPS))).save(f"{out}_{tt:05.1f}.png")
        sys.exit(0)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav"); audio(wav)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(frame, range(TOTAL_S * FPS), chunksize=8): ff.stdin.write(b)
        ff.stdin.close(); sys.exit(ff.wait())
