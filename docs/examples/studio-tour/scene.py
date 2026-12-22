"""The studio as a cabinet of rooms. One yellow marble, the idea, rolls through all of them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".claude" / "skills" / "zoom-deck" / "scripts"))
from diorama import *  # noqa: E402,F403

start()
PLY, YEL = paint("#d9b27c", .6, grain=.28), paint("#ffb000", .3)
WOOD, DARK, BRASS = paint("#a8713d", .55, grain=.35), paint("#23262b", .5), paint("#c8963e", .28, 1)
CREAM, PAPER, RED, BLUE, GREEN = paint("#efe6d2", .6), paint("#f7f3ea", .8), paint("#d8432b", .4), paint("#2f6fb0", .4), paint("#3c8a5a", .4)
DEEP, T = 880, 60
ROOMS = {  # x, y, w, wall colour
    "front": (500, 300, 1760, "#8f2a1b"), "reading": (2320, 300, 1760, "#1f5a43"), "drawing": (4140, 300, 1760, "#27508c"),
    "test": (500, 1320, 2100, "#6a2c4f"), "work": (2660, 1320, 3240, "#0f5560"),
    "control": (500, 2340, 2350, "#1d2440"), "bay": (2910, 2340, 2990, "#8c3512")}
RH = 960
# ---- wall the cabinet hangs on, and its key light
box(-3000, -3000, 12400, 9600, paint("#e9ece6", .9), d=DEEP + 60, deep=50, bevel=0)
light(-1200, -1900, -4200, 52000, "#fff1dc", 900, aim=(3200, 1800, 300))
light(8200, 2600, -3600, 14000, "#d6e6ff", 900, aim=(3200, 1800, 300))
# ---- cabinet
box(440, 240, 5520, T, PLY, deep=DEEP); box(440, 3300, 5520, T, PLY, deep=DEEP)
box(440, 300, T, 3000, PLY, deep=DEEP); box(5900, 300, T, 3000, PLY, deep=DEEP)
box(500, 1260, 5400, T, PLY, deep=DEEP, bevel=2); box(500, 2280, 5400, T, PLY, deep=DEEP, bevel=2)
for x, y in ((2260, 300), (4080, 300), (2600, 1320), (2850, 2340)):
    box(x, y, T, RH, PLY, deep=DEEP, bevel=2)
for x, y, w, c in ROOMS.values():
    p = paint(c, .75)
    box(x, y, w, RH, p, d=DEEP - 14, deep=30, bevel=0)
    for sx in (x, x + w - 5):
        box(sx, y, 5, RH, p, d=12, deep=DEEP - 20, bevel=0)
    light(x + w / 2, y + 60, 120, 330 * w / 1760, "#ffe6c4", 160, aim=(x + w / 2, y + 560, 800))
# ---- the rail and its marbles
R = 470
rail = [(560, 200, R), (528, 420, R), (520, 700, R), (650, 912, R), (2290, 960, R), (4110, 1015, R), (5700, 1062, R), (5850, 1200, R),
        (5850, 1720, R), (5600, 1945, R), (2630, 2030, R), (720, 2078, R), (552, 2200, R), (552, 2700, R), (740, 2935, R), (2880, 3010, R), (4330, 3058, R)]
for off in (-34, 34):
    tube([(x, y, d + off) for x, y, d in rail], 15, YEL)
for x, y in ((1310, 928), (3420, 994), (5330, 1050), (4300, 1987), (1240, 2066), (2360, 2993)):
    ball(x, y - 50, 62, paint("#ffc400", .12), R)
rod(560, 235, 50, 190, BRASS, R, top=170)
ball(570, 0, 70, paint("#ffc400", .12), R)
for x, y in ((1000, 917), (1850, 945), (2900, 978), (3700, 1002), (4600, 1030), (5480, 1055), (5000, 1968), (3300, 2012), (1700, 2055), (900, 2075), (1100, 2948), (1900, 2977), (3300, 3024)):
    f = {0: 1260, 1: 2280, 2: 3300}[int((y - 300) // 1020)]
    rod(x, f, 11, f - y - 6, BRASS, R)


def table(x, f, w, top, mat=WOOD, d=230, deep=260):
    box(x, f - top, w, 26, mat, d, deep)
    for a in (x + 16, x + w - 40):
        for b in (d + 14, d + deep - 40):
            box(a, f - top + 26, 24, top - 26, mat, b, 24, 3)


def book(x, f, d, h=None, w=None, lay=False):
    c = rnd.choice(("#d8432b", "#efe6d2", "#2f6fb0", "#e58b2a", "#23262b", "#7fb5a0", "#f0c9b0"))
    w, h = w or rnd.randint(26, 52), h or rnd.randint(150, 205)
    box(x, f - h, w, h, paint(c, .6), d, 150, 4)
    return w


# ---- front desk: every kind of rough idea lands here
f = 1260
table(1040, f, 860, 210, d=150, deep=300)
box(1055, f - 184, 830, 150, paint("#7d2a1c", .6), 165, 20)
for i in range(6):
    box(1075 + rnd.randint(-8, 8), f - 222 - i * 12, 210, 10, PAPER, 210, 150, 1, lean=rnd.randint(-9, 9))
for x, y, r, d in ((1330, 246, 38, 200), (1420, 240, 32, 170), (1395, 300, 30, 200), (1500, 250, 40, 250)):
    o = ball(x, f - y, r, PAPER, d)
    t = bpy.data.textures.new("crumple", "VORONOI"); t.noise_scale = .22
    m = o.modifiers.new("crumple", "DISPLACE"); m.texture, m.strength = t, -.16
    for poly in o.data.polygons: poly.use_smooth = False
rod(1690, f - 210, 52, 12, DARK, 230); ball(1690, f - 226, 42, BRASS, 230, .75); rod(1690, f - 256, 7, 16, BRASS, 230)
peg(850, f, "#ffd9c7", 200, 1.4); peg(2060, f, "#2f6fb0", 200, 1.3, hat="#23262b")
lamp(2090, 300, 60, "#efe6d2", 420, 42)
# ---- reading room: look along the shelf, then climb
for k, sh in enumerate((f - 30, f - 262)):
    box(2360, sh, 1080, 22, WOOD, 330, 190); x = 2385
    while x < 3390:
        x += book(x, sh, 350) + 3
        if rnd.random() < .1: x += 60
for x in (2350, 3430): box(x, f - 480, 26, 480, WOOD, 330, 190)
box(2350, f - 496, 1106, 24, WOOD, 330, 190)
for i, (w, c) in enumerate(((230, "#d8432b"), (200, "#efe6d2"), (215, "#2f6fb0"), (170, "#e58b2a"))):
    box(3560 + (230 - w) / 2, f - 48 * (i + 1), w, 44, paint(c, .6), 170, 170, 5, lean=rnd.randint(-12, 12))
peg(3675, f - 194, "#3c8a5a", 255, .9); peg(3920, f, "#e58b2a", 240, 1.35)
tube([(3230, f, 200), (3300, f - 520, 330)], 11, BRASS, False); tube([(3350, f, 200), (3420, f - 520, 330)], 11, BRASS, False)
for i in range(1, 7): tube([(3230 + 11.6 * i, f - 80 * i, 200 + 20 * i), (3350 + 11.6 * i, f - 80 * i, 200 + 20 * i)], 8, BRASS, False)
rod(2520, f - 40, 70, 16, BRASS, 150, face=True); rod(2520, f - 40, 56, 20, paint("#bfe3ea", .1), 146, face=True)
lamp(3900, 300, 60, "#d8432b", 420, 42)
# ---- drawing room: one plan, one colour per owner
table(4330, f, 1000, 200, d=120, deep=360)
box(4350, f - 214, 960, 10, PAPER, 130, 330, 1)
box(4395, f - 420, 870, 16, PAPER, 300, 250, 2, tilt=62)
for i, c in enumerate((RED, YEL, GREEN, BLUE)):
    box(4425 + i * 212, f - 424, 170, 14, c, 330, 170, 2, tilt=62)
    peg(4440 + i * 230, f - 212, ("#d8432b", "#ffb800", "#3c8a5a", "#2f6fb0")[i], 200, .55)
rod(5560, f, 95, 190, paint("#efe6d2", .4), 260, top=105)
for i, c in enumerate(("#d8432b", "#ffb800", "#2f6fb0", "#3c8a5a")):
    a = 5500 + i * 38
    rod(a, f - 110, 17, 300 + i % 2 * 50, paint(c, .4), 250 + i % 2 * 40, turn=(i - 1.5) * 7)
peg(5780, f, "#efe6d2", 240, 1.3, hat="#d8432b")
lamp(5740, 300, 60, "#ffb800", 420, 42)
# ---- workshop: four benches, four makers
f = 2280
SCREEN = None
for i, c in enumerate(("#d8432b", "#e58b2a", "#efe6d2", "#7fb5a0")):
    x = 3490 + i * 400
    table(x, f, 350, 170, d=170, deep=230)
    if i != 1: peg(x + 270, f - 170, c, 330, .86)
    tube([(x + 20, f - 170, 330), (x + 6, f - 320, 330), (x + 70, f - 385, 280)], 6, DARK); rod(x + 84, f - 345, 34, 46, DARK, 270, top=12); light(x + 84, f - 325, 260, 7, "#ffd9a0", 14)
x = 3490
box(x + 90, f - 250, 80, 80, BLUE, 230, 80); box(x + 110, f - 310, 60, 60, YEL, 240, 60, turn=0, lean=20); rod(x + 200, f - 170, 34, 60, RED, 220)
x = 3890  # the screen: flat, facing the viewer, 190 x 110
SX, SY, SD = x + 130, f - 330, 200
box(SX - 12, SY - 12, 214, 134, DARK, SD, 30, 8); box(SX, SY, 190, 110, paint("#0d1b2e", 1), SD - 3, 6, 0); rod(SX + 95, f - 170, 14, 40, DARK, SD + 20); rod(SX + 95, f - 170, 55, 8, DARK, SD + 20)
box(SX + 10, f - 180, 170, 10, CREAM, 180, 30, 3)
x = 4290
rod(x + 130, f - 170, 46, 70, CREAM, 230, top=40); rod(x + 130, f - 240, 20, 60, CREAM, 230, top=26); ball(x + 130, f - 320, 36, CREAM, 230)
x = 4690
for j in range(4): box(x + 90 + j * 32, f - 200 - j * 34, 28, 30 + j * 34, (RED, YEL, GREEN, BLUE)[j], 230, 60)
for j in range(5):  # tool wall to the left, outside the talk's frame
    tube([(2790 + j * 110, f - 620, 850), (2790 + j * 110, f - 470 - j % 2 * 60, 850)], 9, BRASS, False); box(2766 + j * 110, f - 650, 48, 50, (RED, CREAM, YEL, BLUE, DARK)[j], 820, 30)
table(2760, f, 520, 190, d=200, deep=300); rod(2900, f - 190, 70, 90, CREAM, 330); box(3040, f - 300, 170, 110, RED, 300, 120, 10)
peg(5230, f, "#ffd9c7", 260, 1.1); box(5440, f - 190, 230, 190, WOOD, 300, 230); box(5470, f - 300, 150, 110, CREAM, 330, 150, lean=12)
# ---- test lab: it has to survive the gate
tube([(980, f, 250), (980, f - 400, 250), (1130, f - 480, 250), (1380, f - 480, 250), (1530, f - 400, 250), (1530, f, 250)], 26, CREAM)
rod(1255, f - 330, 120, 40, CREAM, 230, face=True); rod(1255, f - 330, 102, 46, PAPER, 226, face=True)
for i in range(9):
    a = math.radians(210 - i * 30); rod(1255 + 82 * math.cos(a), f - 330 - 82 * math.sin(a), 7, 50, RED if i > 6 else DARK, 222, face=True)
tube([(1255, f - 330, 196), (1310, f - 385, 196)], 6, RED, False); rod(1255, f - 330, 14, 56, DARK, 215, face=True)
for i, c in enumerate((RED, YEL, GREEN)): ball(1160 + i * 95, f - 150, 24, paint(("#ff3b1f", "#ffb800", "#35d07f")[i], .3, glow=2.5 if i == 2 else .15), 215)
box(1110, f - 190, 290, 82, DARK, 235, 50, 10)
peg(1760, f, "#efe6d2", 200, 1.4); box(1845, f - 230, 110, 150, WOOD, 170, 14, 5, turn=6); box(1857, f - 215, 86, 122, PAPER, 162, 8, 1, turn=6)
for i in range(3): box(1872, f - 196 + i * 34, 50, 9, GREEN, 156, 6, 0, turn=6)
peg(2130, f, "#d8432b", 330, 1.05); box(2260, f - 170, 240, 170, WOOD, 300, 230); ball(2380, f - 214, 50, YEL, 400); box(2325, f - 226, 110, 24, CREAM, 345, 12, 2, turn=24)
peg(760, f, "#2f6fb0", 250, 1.3, hat="#efe6d2")
lamp(2440, 1320, 60, "#efe6d2", 420, 42)
# ---- control booth
f = 3300
box(860, f - 170, 1260, 170, WOOD, 210, 300); box(850, f - 262, 1280, 40, DARK, 250, 300, 8, tilt=38)
glow = ("#ff5a36", "#ffb800", "#35d07f", "#4aa8ff", "#efe6d2")
for r in range(3):
    for i in range(20):
        c = rnd.choice(glow); on = rnd.random() < .6
        box(890 + i * 60, f - 268 + r * 24 - 22, 34, 12, paint(c, .4, glow=2.2 if on else .1), 212 + 66 * (2 - r), 30, 3, tilt=38)
for i in range(4):
    x = 900 + i * 310; box(x, f - 505, 270, 170, DARK, 640, 40, 10); box(x + 12, f - 493, 246, 146, paint("#10203a", .5, glow=.6), 632, 10, 2)
    for j in range(5): box(x + 30 + j * 44, f - 370 - (h := rnd.randint(18, 95)), 28, h, paint(glow[(i + j) % 5], glow=1.4), 624, 8, 1)
peg(1330, f - 90, "#ffb800", 130, 1.05, hat="#d8432b"); rod(1330, f, 80, 95, RED, 130)
peg(2300, f, "#7fb5a0", 220, 1.35); peg(2590, f, "#d8432b", 300, 1.25)
# ---- loading bay: the idea leaves as a thing that runs
box(3640, f - 90, 900, 90, CREAM, 220, 380, 8)
for i in range(12): rod(3680 + i * 75, f - 92, 20, 330, BRASS, 400, face=True)
for x, y, w in ((3010, 0, 260), (3290, 0, 220), (3060, 260, 210)):
    box(x, f - y - w, w, w, WOOD, 330, w, 5, lean=rnd.randint(-8, 8))
peg(3480, f, "#2f6fb0", 180, 1.4)
cx, cy, d = 4880, f - 60, 200  # the car
box(cx, cy - 130, 520, 130, YEL, d, 250, 34); box(cx + 120, cy - 240, 260, 130, YEL, d + 20, 210, 36); box(cx + 145, cy - 218, 95, 80, paint("#bfe3ea", .08), d + 14, 6, 14); box(cx + 262, cy - 218, 95, 80, paint("#bfe3ea", .08), d + 14, 6, 14)
for a in (110, 410): rod(cx + a, cy, 64, 60, DARK, d + 20, face=True, bevel=10); rod(cx + a, cy, 30, 70, CREAM, d + 12, face=True)
ball(cx + 512, cy - 78, 20, paint("#fff3c4", glow=6), d + 40); rod(cx - 40, cy - 70, 10, 60, BRASS, d + 120, turn=90); rod(cx - 74, cy - 40, 34, 14, BRASS, d + 120, face=True); rod(cx - 74, cy - 104, 34, 14, BRASS, d + 120, face=True)
peg(5640, f, "#d8432b", 240, 1.3, hat="#efe6d2")
lamp(5700, 2340, 60, "#ffb800", 420, 42)
print("SCREEN PLOT", plot(SX, SY, 190, SD - 3))
shoot("#eaf0f2", .7, look="AgX - Punchy", exposure=.6)
