"""Builds a 120 s, 9:16 timing preview (12 scenes x 10 s) as an animated side-section diagram.
Usage: python3 make_timing_preview.py OUTPUT.mp4   (needs Pillow and ffmpeg)"""
import subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SCENE_S = 1080, 1920, 10, 10
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
f_big, f_mid, f_sm = ImageFont.truetype(F+"-Bold.ttf", 54), ImageFont.truetype(F+".ttf", 38), ImageFont.truetype(F+".ttf", 30)

SCENES = [
 ("Truck Arrival", "Grey pickup with loaded trailer drives in. Worker steps out and inspects the hillside.", "Real time"),
 ("Unloading Materials", "Timber, rebar, cement, pipes, membranes and glass sorted into separate piles.", "6x timelapse"),
 ("Hillside Excavation", "Compact excavator cuts into the slope; soil is hauled away. Worker checks levels.", "8x timelapse"),
 ("Foundation Preparation", "Gravel compacted, drainage pipe laid, formwork set and rebar grid tied.", "6x timelapse"),
 ("Concrete Foundation", "Mixer truck pours the slab; concrete vibrated, screeded, floated and cured.", "6x timelapse"),
 ("Concrete Walls", "Rebar, formwork and pours for the retaining walls. Lake side left open.", "8x timelapse"),
 ("Waterproofing & Drainage", "Membrane torched on, drainage board and pipe fitted, then layered backfill.", "6x timelapse"),
 ("Roof Construction", "Shoring, curved edge formwork, rebar and roof pour. Props removed after curing.", "8x timelapse"),
 ("Glass Facade", "Glazing robot sets floor-to-ceiling panels; each aligned, secured and sealed.", "6x timelapse"),
 ("Green Roof & Exterior", "Root barrier, drainage, soil and turf; stone path and oak terrace.", "8x timelapse"),
 ("Luxury Interior", "Oak floor and ceiling, kitchen, lighting, bathroom, bedroom and living room.", "6x timelapse"),
 ("Final Drone Reveal", "Worker relaxes with coffee by the truck as the drone rises and pulls back.", "Real time"),
]

def gy(x):  # ground height along the slope
    return 800 if x < 200 else 800 + 0.6 * (x - 200)

X0, X1, ROOF, FLOOR = 380, 760, gy(380), 1160
LAKE_Y = 1210
SHORE = int(200 + (LAKE_Y - 800) / 0.6)
lerp = lambda a, b, t: a + (b - a) * max(0, min(1, t))

def draw_scene(d, p):  # p = overall progress 0..12
    s = lambda i: max(0.0, min(1.0, p - i))  # progress of stage i
    # sky, mountains, lake
    for y in range(420, LAKE_Y):
        c = int(lerp(205, 235, (y - 420) / 870)); d.line([(0, y), (W, y)], fill=(c - 25, c - 5, c + 10))
    d.polygon([(250, LAKE_Y), (600, 640), (1000, LAKE_Y)], fill=(128, 140, 150))
    d.polygon([(600, LAKE_Y), (900, 560), (1080, 760), (1080, LAKE_Y)], fill=(110, 124, 136))
    d.rectangle([0, LAKE_Y, W, 1600], fill=(64, 190, 196))
    # hillside
    pts = [(x, gy(x)) for x in range(0, SHORE + 1, 5)]
    d.polygon(pts + [(SHORE + 60, 1600), (0, 1600)], fill=(86, 128, 62))
    d.polygon([(SHORE, LAKE_Y), (W, LAKE_Y), (W, 1600), (SHORE + 60, 1600)], fill=(64, 190, 196))
    d.line([(SHORE, LAKE_Y), (W, LAKE_Y)], fill=(150, 215, 220), width=3)
    d.rectangle([0, 1600, W, 1640], fill=(52, 150, 160))
    for x in (60, 120, 790, 830, 870):  # pines
        b = gy(x); d.polygon([(x - 22, b), (x, b - 90), (x + 22, b)], fill=(40, 80, 45))
    # excavation (stage 2)
    e = s(2)
    if e > 0:
        depth = lambda x: lerp(gy(x), FLOOR, e)
        d.polygon([(X0, gy(X0))] + [(x, gy(x)) for x in range(X0, X1 + 1, 10)] +
                  [(x, depth(x)) for x in range(X1, X0 - 1, -10)], fill=(120, 92, 66))
    if s(3) > 0:  # gravel + rebar
        d.rectangle([X0, FLOOR, lerp(X0, X1, s(3)), FLOOR + 14], fill=(160, 155, 145))
        for x in range(X0 + 10, int(lerp(X0, X1, s(3))), 22): d.ellipse([x, FLOOR - 6, x + 6, FLOOR], fill=(90, 50, 40))
    if s(4) > 0: d.rectangle([X0, FLOOR - 22, lerp(X0, X1, s(4)), FLOOR], fill=(150, 150, 150))
    if s(5) > 0:  # back wall
        d.rectangle([X0, lerp(FLOOR - 1, ROOF, s(5)), X0 + 24, FLOOR], fill=(140, 140, 140))
    if s(6) > 0:  # membrane + backfill line
        d.rectangle([X0 - 8, lerp(FLOOR - 1, ROOF, s(6)), X0, FLOOR], fill=(20, 20, 20))
    if s(7) > 0:  # roof + rounded fascia
        x = lerp(X0, X1 + 30, s(7)); d.rounded_rectangle([X0 - 8, ROOF, x, ROOF + 30], 12, fill=(55, 58, 62))
    if s(8) > 0:  # glass
        d.rectangle([X1 - 6, lerp(FLOOR - 22, ROOF + 30, s(8)), X1 + 6, FLOOR - 22], fill=(170, 215, 230), outline=(90, 130, 150))
    if s(9) > 0:  # grass roof, path
        d.rectangle([X0 - 8, ROOF - 16, lerp(X0, X1 + 20, s(9)), ROOF], fill=(90, 150, 60))
        if s(9) > 0.5: d.line([(220, gy(220)), (X0 - 10, ROOF - 2)], fill=(170, 165, 150), width=10)
    if s(10) > 0:  # interior warmth
        a = s(10); d.rectangle([X0 + 24, ROOF + 30, X1 - 6, FLOOR - 22], fill=(int(lerp(120, 230, a)), int(lerp(92, 190, a)), int(lerp(66, 130, a))))
        if a > 0.4: d.rectangle([X0 + 60, FLOOR - 70, X0 + 170, FLOOR - 22], fill=(150, 110, 70))
        if a > 0.7: d.rectangle([X0 + 220, FLOOR - 60, X0 + 330, FLOOR - 22], fill=(210, 205, 195))
    # truck + trailer
    tx = lerp(-260, 60, s(0) * 1.6) if p < 1 else 60
    d.rounded_rectangle([tx, 735, tx + 140, 790], 10, fill=(128, 132, 138)); d.rectangle([tx + 90, 705, tx + 135, 740], fill=(128, 132, 138))
    for wx in (tx + 25, tx + 110): d.ellipse([wx - 15, 778, wx + 15, 808], fill=(25, 25, 25))
    if p < 11:
        load = 1 - s(1)
        d.rectangle([tx - 110, 760, tx - 5, 790], fill=(90, 90, 90))
        if load > 0: d.rectangle([tx - 105, 760 - 35 * load, tx - 10, 760], fill=(180, 140, 90))
        if s(1) > 0:  # piles grow to the right of the truck
            for i, c in enumerate([(180, 140, 90), (110, 60, 50), (210, 205, 190), (240, 130, 40), (170, 215, 230)]):
                hgt = 26 * min(1, s(1) * 5 - i); bx = 220 + i * 30
                if hgt > 0 and p < 10: d.rectangle([bx, gy(bx) - hgt, bx + 22, gy(bx)], fill=c)
    # worker dot (yellow helmet during works)
    if p >= 0.6:
        if p >= 11: wx, wy = tx + 170, 790; d.rectangle([wx - 20, wy - 30, wx + 20, wy], fill=(140, 100, 60))
        else: wx = X0 + 120 if 2 <= p < 11 else 230; wy = (FLOOR - 22) if 4 <= p < 11 else gy(wx)
        hat = (230, 230, 230) if 2 <= p < 11 else (20, 20, 20)
        d.rectangle([wx - 7, wy - 40, wx + 7, wy], fill=(120, 120, 125)); d.ellipse([wx - 9, wy - 58, wx + 9, wy - 40], fill=hat)
    if 2 <= p < 3.2 or 6.5 <= p < 7:  # excavator
        ex = 600; d.rectangle([ex, gy(ex) - 40, ex + 70, gy(ex)], fill=(230, 180, 30)); d.line([(ex + 10, gy(ex) - 40), (ex - 60, gy(ex) - 100), (ex - 90, gy(ex) - 30)], fill=(200, 150, 20), width=9)
    if 4 <= p < 5 or 5.4 <= p < 6 or 7.5 <= p < 8:  # mixer truck
        d.rounded_rectangle([210, 712, 330, 790], 8, fill=(235, 235, 235)); d.ellipse([230, 700, 310, 760], fill=(200, 200, 200))

def frame(t):
    im = Image.new("RGB", (W, H), (18, 20, 22)); d = ImageDraw.Draw(im)
    i = min(11, int(t // SCENE_S)); f = (t - i * SCENE_S) / SCENE_S
    # final drone: zoom out
    if i == 11:
        draw_scene(d, 11 + f)
        z = 1.35 - 0.35 * f; sub = im.crop((0, 420, W, 1640)); cw, ch = int(W / z), int(1220 / z)
        sub = sub.crop(((W - cw) // 2, (1220 - ch) // 2 + int(80 * (1 - f)), (W + cw) // 2, (1220 + ch) // 2 + int(80 * (1 - f)))).resize((W, 1220))
        im.paste(sub, (0, 420))
    else:
        draw_scene(d, i + min(1, f * 1.1))
    title, desc, speed = SCENES[i]
    d.text((60, 90), f"SCENE {i + 1:02d}", font=f_mid, fill=(150, 200, 205))
    d.text((60, 140), title.upper(), font=f_big, fill=(245, 245, 245))
    d.text((60, 215), f"{i * 10 // 60}:{i * 10 % 60:02d}–{(i + 1) * 10 // 60}:{(i + 1) * 10 % 60:02d}   ·   {speed}", font=f_sm, fill=(190, 190, 190))
    for k, line in enumerate(textwrap.wrap(desc, 46)): d.text((60, 280 + k * 44), line, font=f_sm, fill=(220, 220, 220))
    # timeline
    for k in range(12):
        x0 = 60 + k * 80; col = (64, 190, 196) if k < i else ((120, 220, 225) if k == i else (60, 62, 66))
        d.rectangle([x0, 1720, x0 + 72, 1740], fill=col)
    d.rectangle([60 + i * 80, 1720, 60 + i * 80 + int(72 * f), 1740], fill=(64, 190, 196))
    d.text((60, 1760), f"{int(t) // 60}:{int(t) % 60:02d} / 2:00", font=f_sm, fill=(200, 200, 200))
    d.text((60, 1820), "TIMING PREVIEW — not final footage", font=f_sm, fill=(130, 130, 130))
    return im

out = sys.argv[1] if len(sys.argv) > 1 else "timing_preview.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "120",
                       "-vf", "fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "medium",
                       "-c:a", "aac", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for n in range(120 * FPS): ff.stdin.write(frame(n / FPS).tobytes())
ff.stdin.close(); sys.exit(ff.wait())
