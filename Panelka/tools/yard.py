# Michael Susha aka Pirog, 2026
# Builds a yard among five-storey panel houses on a winter night and renders what
# the shader paints it from: not colors but light. Run it in Blender:
#   blender -b -P yard.py -- <folder for the raw passes> [samples]
# then pack.py makes the plates of them.
import math, random, sys
import bpy
import numpy as np

OUT, SAMPLES = sys.argv[sys.argv.index("--") + 1], int((sys.argv[sys.argv.index("--") + 2:] or ["96"])[0])
W, H = 1040, 416  # the plates, one pixel of the art each
EYE, TILT, LENS = 25.0, math.radians(8.8), math.radians(35)  # m up, down from level, the view from top to bottom
rnd = random.Random(1964)

GLASS, WALL = 1.0, 0.0


class Mesh:
    """Faces with, for each, its albedo, a window's number, what thing it is a
    part of, and where in the window its corners are."""

    def __init__(self):
        self.v, self.f, self.alb, self.a, self.b, self.things, self.windows = [], [], [], [], [], 0, 0

    def thing(self):
        self.things += 1
        return (self.things * 37 % 251 + 2) / 255

    def face(self, pts, alb, thing, window=0, uv=None):
        n = len(self.v)
        self.v += pts
        self.f.append(tuple(range(n, n + len(pts))))
        for i in range(len(pts)):
            k = alb[i] if isinstance(alb, tuple) else alb
            self.alb.append((k, k, k, 1))
            self.a.append((window / 255, thing, GLASS if window else WALL, 1))
            # How far off it is, for the haze.
            self.b.append((*(uv[i] if uv else (0, 0)), math.hypot(pts[i][0], pts[i][1]) / 2000, 1))


class Place:
    """Turned and moved: x along the front, y inward, z up."""

    def __init__(self, mesh, x, y, yaw=0.0):
        self.m, self.o, self.c, self.s = mesh, (x, y), math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(self, x, y, z):
        return (self.o[0] + x * self.c - y * self.s, self.o[1] + x * self.s + y * self.c, z)

    def quad(self, pts, *rest, **more):
        self.m.face([self.at(*p) for p in pts], *rest, **more)

    def box(self, x0, x1, y0, y1, z0, z1, alb, thing, floor=False):
        p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for side in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)) + (((3, 2, 1, 0),) if floor else ()):
            self.quad([p[i] for i in side], alb, thing)


BAY, STOREY, PLINTH = 3.1, 2.75, 1.0


def pane(at, x, z, w, h, y, thing, number, mullions, alb=0.55, detail=True):
    """A window set into the wall: glass, a painted frame, a sill for the snow."""
    at.quad([(x, y + 0.10, z), (x + w, y + 0.10, z), (x + w, y + 0.10, z + h), (x, y + 0.10, z + h)], 0.035, thing, window=number, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    if not detail:
        return
    bar = 0.10
    for x0, x1, z0, z1 in [(x - bar, x, z, z + h), (x + w, x + w + bar, z, z + h), (x - bar, x + w + bar, z + h, z + h + bar)] + [(x + w * k - 0.045, x + w * k + 0.045, z, z + h) for k in mullions]:
        at.box(x0, x1, y - 0.03, y + 0.09, z0, z1, alb, thing)
    at.box(x - 0.16, x + w + 0.16, y - 0.20, y + 0.05, z - 0.12, z, alb, thing)


def house(mesh, x, y, yaw, bays, floors=5, detail=True, tone=0.30, back=False, numbered=None):
    """A panel house; its front is y = 0 and looks to -y."""
    at = Place(mesh, x, y, yaw)
    long_, deep, top = bays * BAY, 11.5, PLINTH + floors * STOREY
    body = mesh.thing()
    at.box(0.05, long_ - 0.05, 0.12, deep - 0.05, 0, top, tone * 0.45, body)  # what shows between the panels

    def number(want=None):
        mesh.windows += 1
        return numbered(mesh.windows) if numbered else (mesh.windows - 1) % 235 + 16

    seam = 0.07
    stair = [b for b in range(bays) if b % 7 == 3]
    balcony = {b for b in range(bays) if b % 7 in (1, 5)}
    glazed = {(b, f): rnd.random() < 0.5 for b in balcony for f in range(floors)}
    for b in range(bays):
        x0, x1 = b * BAY, (b + 1) * BAY
        at.box(x0, x1, -0.10, 0.1, 0, PLINTH, tone * 0.5, body)
        for f in range(floors):
            z0 = PLINTH + f * STOREY
            shade = tone * rnd.uniform(0.80, 1.18)
            # The panel around its window, four pieces of it.
            if b in stair:
                w, h, wx, wz = 1.3, 1.15, 0.9, -0.2 if f else 9
            elif b in balcony and f:
                w, h, wx, wz = 2.1, 1.55, 0.5, 0.75
            else:
                w, h, wx, wz = 1.55 if b % 2 else 1.85, 1.5, 0.75 if b % 2 else 0.62, 0.8
            lo, hi = z0 + seam, z0 + STOREY - seam
            wz0, wz1 = max(z0 + wz, lo), min(z0 + wz + h, hi)
            if wz > 5:
                at.quad([(x0 + seam, 0, lo), (x1 - seam, 0, lo), (x1 - seam, 0, hi), (x0 + seam, 0, hi)], shade, body)
                continue
            for a0, a1, b0, b1 in ((x0 + seam, x0 + wx, lo, hi), (x0 + wx + w, x1 - seam, lo, hi), (x0 + wx, x0 + wx + w, lo, wz0), (x0 + wx, x0 + wx + w, wz1, hi)):
                if b1 - b0 > 0.01:
                    at.quad([(a0, 0, b0), (a1, 0, b0), (a1, 0, b1), (a0, 0, b1)], shade, body)
            closed = b in balcony and f and glazed[(b, f)]
            if not closed:
                pane(at, x0 + wx, wz0, w, wz1 - wz0, 0.0, body, number(), (0.5,) if b in stair else (0.62,) if b % 2 else (0.36, 0.68), detail=detail)
            if b in balcony and f:
                rail = tone * rnd.choice((0.45, 0.8, 1.3, 0.6))
                thing = mesh.thing() if detail else body
                at.box(x0 + 0.15, x1 - 0.15, -1.05, 0.0, z0 + 0.02, z0 + 0.18, 0.3, thing, floor=True)
                at.box(x0 + 0.15, x1 - 0.15, -1.05, -0.98, z0 + 0.18, z0 + 1.05, rail, thing)
                for side in (x0 + 0.15, x1 - 0.22):
                    at.box(side, side + 0.07, -1.05, 0.0, z0 + 0.18, z0 + 1.05, rail, thing)
                if closed:
                    pane(at, x0 + 0.27, z0 + 1.10, BAY - 0.54, 1.30, -1.05, thing, number(), (0.25, 0.5, 0.75), detail=detail)
                    for side in (x0 + 0.15, x1 - 0.22):
                        at.box(side, side + 0.07, -1.0, 0.0, z0 + 1.05, z0 + 2.5, 0.10, thing)
                if closed or f == floors - 1:
                    at.box(x0 + 0.08, x1 - 0.08, -1.18, 0.0, z0 + 2.48, z0 + 2.60, 0.3, thing, floor=True)
        if b in stair and detail:
            # The way in: a door, its canopy, a bench.
            door = mesh.thing()
            at.box(x0 + 0.9, x0 + 2.2, -0.14, 0.02, 0.15, 2.35, 0.10, door)
            at.box(x0 + 0.5, x0 + 2.6, -1.9, 0.0, 2.55, 2.75, 0.3, door, floor=True)
            at.box(x0 + 0.55, x0 + 0.70, -1.8, -1.65, 0, 2.55, 0.25, door)
            at.box(x0 + 2.40, x0 + 2.55, -1.8, -1.65, 0, 2.55, 0.25, door)
            at.box(x0 + 3.0, x0 + 4.8, -2.4, -1.95, 0.42, 0.52, 0.2, door)
    # The blind ends, three panels wide, and the back.
    for end, out in ((0.0, -1), (long_, 1)):
        for k in range(3):
            for f in range(floors):
                y0, y1, z0 = k * deep / 3 + seam, (k + 1) * deep / 3 - seam, PLINTH + f * STOREY
                pts = [(end, y0, z0 + seam), (end, y1, z0 + seam), (end, y1, z0 + STOREY - seam), (end, y0, z0 + STOREY - seam)]
                at.quad(pts[::out], tone * rnd.uniform(0.78, 1.15), body)
        at.box(end - 0.05, end + 0.05, 0, deep, 0, PLINTH, tone * 0.5, body)
    # The roof: a rim, the vents, a hut over each stair, aerials.
    roof = mesh.thing()
    at.box(-0.25, long_ + 0.25, -0.30, deep + 0.2, top, top + 0.22, 0.3, roof, floor=True)
    for y0, y1 in ((-0.30, -0.08), (deep, deep + 0.2)):
        at.box(-0.25, long_ + 0.25, y0, y1, top + 0.22, top + 0.62, tone, roof)
    for x0, x1 in ((-0.25, -0.03), (long_ + 0.03, long_ + 0.25)):
        at.box(x0, x1, -0.3, deep + 0.2, top + 0.22, top + 0.62, tone, roof)
    for b in stair:
        thing = mesh.thing()
        cx = (b + 0.5) * BAY
        at.box(cx - 1.4, cx + 1.4, 4.2, 7.4, top + 0.2, top + 2.3, tone * 0.8, thing)
        at.box(cx - 1.6, cx + 1.6, 4.0, 7.6, top + 2.3, top + 2.5, 0.3, thing, floor=True)
        for dx in (-6.5, 6.5):
            vent = mesh.thing()
            at.box(cx + dx - 0.9, cx + dx + 0.9, 5.4, 6.1, top + 0.2, top + 1.5, tone * 0.7, vent)
            at.box(cx + dx - 1.05, cx + dx + 1.05, 5.25, 6.25, top + 1.5, top + 1.65, 0.3, vent, floor=True)
        if detail:
            for dx, tall in ((-3.2, 3.6), (4.4, 2.8)):
                mast = mesh.thing()
                at.box(cx + dx, cx + dx + 0.10, 3.0, 3.1, top, top + tall, 0.05, mast)
                for k in range(3):
                    at.box(cx + dx - 0.8 + k * 0.15, cx + dx + 0.9 - k * 0.15, 3.0, 3.07, top + tall - 0.3 - k * 0.4, top + tall - 0.22 - k * 0.4, 0.05, mast)
    return at


def tube(mesh, a, b, ra, rb, alb, thing, sides=5):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    d /= max(np.linalg.norm(d), 1e-6)
    u = np.cross(d, (0.3, 0.9, 0.2)); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    ring = lambda p, r: [tuple(p + r * (math.cos(t) * u + math.sin(t) * v)) for t in (2 * math.pi * k / sides for k in range(sides))]
    A, B = ring(a, ra), ring(b, rb)
    for k in range(sides):
        n = (k + 1) % sides
        mesh.face([A[k], A[n], B[n], B[k]], alb, thing)


def tree(mesh, x, y, tall, seed, limbs=6, thin=1.0, z=0.0, lean=(0, 0)):
    """A bare poplar or birch, snow lying along its boughs."""
    r, thing = random.Random(seed), mesh.thing()

    def grow(p, d, length, radius, depth):
        steps = 3
        for i in range(steps):
            q = tuple(p[k] + d[k] * length / steps for k in range(3))
            r1 = radius * (1 - 0.35 / steps)
            tube(mesh, p, q, radius, r1, 0.07, thing, 5 if radius > 0.05 else 3)
            p, radius = q, r1
            d = [d[k] + r.uniform(-0.16, 0.16) for k in range(3)]
            d[2] += 0.05
            n = math.sqrt(sum(c * c for c in d))
            d = [c / n for c in d]
            if depth and i:
                for _ in range(2 if depth > 1 else 2):
                    turn, out = r.uniform(0, 2 * math.pi), r.uniform(0.45, 0.85)
                    e = [d[0] * 0.75 + math.cos(turn) * out, d[1] * 0.75 + math.sin(turn) * out, d[2] * 0.75 + 0.12]
                    n = math.sqrt(sum(c * c for c in e))
                    grow(p, [c / n for c in e], length * r.uniform(0.55, 0.75), radius * 0.62, depth - 1)

    base = (x, y, z)
    up = (lean[0], lean[1], 1.0)
    top = tuple(base[k] + up[k] * tall * 0.30 for k in range(3))
    tube(mesh, base, top, 0.020 * tall * thin, 0.016 * tall * thin, 0.09, thing, 6)
    for i in range(limbs):
        turn = 2 * math.pi * (i / limbs + r.uniform(-0.05, 0.05))
        out = r.uniform(0.25, 0.75) if i else 0.05
        d = (math.cos(turn) * out + lean[0], math.sin(turn) * out + lean[1], 1.0)
        n = math.sqrt(sum(c * c for c in d))
        grow(top, [c / n for c in d], tall * r.uniform(0.34, 0.46), 0.011 * tall * thin, 3)


def fir(mesh, x, y, tall, seed):
    r, thing = random.Random(seed), mesh.thing()
    tube(mesh, (x, y, 0), (x, y, tall), 0.16, 0.02, 0.06, thing)
    rows = int(tall * 2.2)
    for i in range(rows):
        k = i / rows
        z, reach = 0.7 + (tall - 0.8) * k, (tall * 0.30) * (1 - k) ** 0.85 + 0.12
        for j in range(11):
            t = 2 * math.pi * (j / 11 + r.uniform(-0.03, 0.03)) + i * 0.7
            c, s, out, wide = math.cos(t), math.sin(t), reach * r.uniform(0.8, 1.1), 0.18 + 0.20 * reach
            tip, drop = (x + c * out, y + s * out), 0.38 * out
            a, b = (x + c * out * 0.55 - s * wide, y + s * out * 0.55 + c * wide), (x + c * out * 0.55 + s * wide, y + s * out * 0.55 - c * wide)
            mesh.face([(x, y, z + 0.25), (*b, z - drop * 0.4), (*tip, z - drop), (*a, z - drop * 0.4)], 0.06, thing)


def bush(mesh, x, y, size, seed):
    r, thing = random.Random(seed), mesh.thing()
    for _ in range(26):
        t, lift = r.uniform(0, 2 * math.pi), r.uniform(0.5, 1.4)
        end = (x + math.cos(t) * size * r.uniform(0.3, 1), y + math.sin(t) * size * r.uniform(0.3, 1), size * lift)
        tube(mesh, (x, y, 0), end, 0.05, 0.03, 0.08, thing, 3)
        tube(mesh, end, (end[0] + r.uniform(-0.3, 0.3), end[1] + r.uniform(-0.3, 0.3), end[2] + 0.25), 0.05, 0.02, 0.08, thing, 3)


lamps = []


def lamp(mesh, x, y, tall=7.5, arm=(1.2, 0.0), power=1.0):
    thing = mesh.thing()
    tube(mesh, (x, y, 0), (x, y, tall), 0.10, 0.07, 0.10, thing)
    end = (x + arm[0], y + arm[1], tall + 0.25)
    tube(mesh, (x, y, tall), end, 0.06, 0.06, 0.10, thing)
    at = Place(mesh, end[0], end[1])
    at.box(-0.42, 0.42, -0.24, 0.24, end[2] - 0.02, end[2] + 0.14, 0.2, thing, floor=True)
    # The glass of the lamp is a window that is always lit: number 1.
    at.box(-0.36, 0.36, -0.22, 0.22, end[2] - 0.42, end[2] - 0.02, 0.5, thing, floor=True)
    for i in range(len(mesh.a) - 24, len(mesh.a)):
        mesh.a[i] = (1 / 255, thing, GLASS, 1)
        mesh.b[i] = (0.5, 0.5, 0, 1)
    lamps.append((end[0], end[1], end[2] - 0.62, power))


def car(mesh, x, y, yaw, tone):
    at, thing = Place(mesh, x, y, yaw), mesh.thing()
    at.box(-2.0, 2.0, -0.8, 0.8, 0.25, 1.0, tone, thing)
    at.box(-1.05, 1.15, -0.72, 0.72, 1.0, 1.55, 0.04, thing)
    at.box(-0.95, 1.05, -0.74, 0.74, 1.55, 1.74, 0.8, thing)
    at.box(-2.0, -1.05, -0.8, 0.8, 1.0, 1.12, 0.8, thing)
    at.box(1.15, 2.0, -0.8, 0.8, 1.0, 1.12, 0.8, thing)
    for wx in (-1.3, 1.3):
        at.box(wx - 0.33, wx + 0.33, -0.84, 0.84, 0.0, 0.5, 0.02, thing)


def fence(mesh, pts):
    thing = mesh.thing()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        at = Place(mesh, x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0)))
        at.box(0, length, -0.05, 0.05, 0.62, 0.74, 0.22, thing)
        at.box(0, length, -0.04, 0.04, 0.25, 0.33, 0.22, thing)
        for k in range(int(length / 0.6) + 1):
            at.box(k * 0.6 - 0.05, k * 0.6 + 0.05, -0.05, 0.05, 0, 0.82, 0.22, thing)


def ground(mesh, x0, x1, y0, y1, step, paths=(), low=0.0):
    """Snow in soft drifts, darker where it is trodden."""
    thing = mesh.thing()
    wave = lambda x, y: 0.16 * math.sin(x * 0.31 + 1.7 * math.sin(y * 0.13)) + 0.13 * math.sin(y * 0.42 + 1.3 * math.sin(x * 0.21)) + 0.05 * math.sin(x * 1.3 + y * 0.9)

    def worn(x, y):
        best = 0.0
        for (ax, ay), (bx, by), wide in paths:
            t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
            d = math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
            best = max(best, 1 - max(0.0, d - wide) / 0.7)
        return max(best, 0.0)

    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    rough = lambda x, y: 0.5 + 0.5 * math.sin(x * 2.1 + 2.0 * math.sin(y * 0.7)) * math.sin(y * 1.7 + 1.5 * math.sin(x * 0.9))
    shade = [[0.80 - (0.22 + 0.14 * rough(x, y)) * worn(x, y) for x in xs] for y in ys]
    grid = [[(x, y, (wave(x, y) - 0.1) * (1 - worn(x, y)) - 0.10 * worn(x, y) - low) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            mesh.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], (shade[j][i], shade[j][i + 1], shade[j + 1][i + 1], shade[j + 1][i]), thing)


def near():
    m = Mesh()
    street = [((-9, 30), (-15, 150), 3.4)]
    paths = street + [((-10, 71), (52, 47), 1.9), ((-3, 68), (-1.5, 40), 0.7), ((-12, 80), (-60, 66), 1.8), ((14, 62), (6, 52), 0.6)]
    ground(m, -92, 100, 34, 135, 0.75, paths)
    # The house of the agents, its corner toward the eye.
    house(m, 9.0, 81.0, -21, 21, numbered=lambda n: (n - 1) % 235 + 16)
    house(m, -70.0, 88.0, 14, 16, tone=0.26)
    house(m, 17, 121, 4, 18, tone=0.28, detail=False)
    # Garages along the left, one with its door open.
    for i in range(8):
        at, thing = Place(m, -56 + i * 3.7, 55.5 + i * 0.9, 13.5), m.thing()
        at.box(0, 3.45, 0, 6.0, 0, 2.35, 0.13 + 0.05 * (i % 3), thing)
        at.box(-0.1, 3.55, -0.15, 6.1, 2.35, 2.55, 0.3, thing, floor=True)
        at.box(0.4, 3.05, -0.06, 0.02, 0.1, 2.1, (0.10, 0.20, 0.07)[i % 3], thing)
        at.box(1.70, 1.76, -0.09, 0.02, 0.1, 2.1, 0.02, thing)
    # The playground: swings, a slide, a ladder of bars, a sandbox mushroom.
    t = m.thing()
    for x in (2.0, 5.4):
        for dx in (-0.8, 0.8):
            tube(m, (x, 53.0 + dx, 0), (x, 53.0, 2.6), 0.06, 0.06, 0.12, t, 4)
    tube(m, (2.0, 53.0, 2.6), (5.4, 53.0, 2.6), 0.06, 0.06, 0.12, t, 4)
    for x in (2.9, 4.4):
        for dx in (0, 0.55):
            tube(m, (x + dx, 53.0, 2.6), (x + dx, 53.0, 0.6), 0.03, 0.03, 0.1, t, 3)
        Place(m, x, 53.0).box(-0.05, 0.6, -0.2, 0.2, 0.55, 0.65, 0.2, t)
    t, at = m.thing(), Place(m, 10.5, 50.0, 24)
    at.quad([(0, 0, 0.3), (0, 0.9, 0.3), (3.4, 0.9, 2.2), (3.4, 0, 2.2)][::-1], 0.35, t)
    at.box(3.4, 4.4, 0, 0.9, 2.1, 2.25, 0.3, t, floor=True)
    for y in (0, 0.9):
        tube(m, at.at(3.45, y, 0), at.at(3.45, y, 3.2), 0.05, 0.05, 0.12, t, 4)
        tube(m, at.at(4.9, y, 0), at.at(4.35, y, 3.2), 0.05, 0.05, 0.12, t, 4)
    for k in range(5):
        tube(m, at.at(4.85 - 0.09 * k, 0, 0.4 + 0.4 * k), at.at(4.85 - 0.09 * k, 0.9, 0.4 + 0.4 * k), 0.04, 0.04, 0.12, t, 3)
    t = m.thing()
    tube(m, (16.5, 48.5, 0), (16.5, 48.5, 2.3), 0.10, 0.10, 0.18, t)
    for k in range(10):
        a, b = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        m.face([(16.5 + 1.6 * math.cos(a), 48.5 + 1.6 * math.sin(a), 2.0), (16.5 + 1.6 * math.cos(b), 48.5 + 1.6 * math.sin(b), 2.0), (16.5, 48.5, 2.75)], 0.2, t)
    for x0, x1, y0, y1 in ((14.6, 18.4, 46.7, 46.9), (14.6, 18.4, 50.1, 50.3), (14.6, 14.8, 46.7, 50.3), (18.2, 18.4, 46.7, 50.3)):
        Place(m, 0, 0).box(x0, x1, y0, y1, 0, 0.35, 0.18, t)
    # Someone out late, smoking under the lamp; the ember is number 2.
    t, at = m.thing(), Place(m, -1.4, 64.2, 20)
    at.box(-0.17, -0.02, -0.12, 0.12, 0, 0.85, 0.03, t)
    at.box(0.03, 0.18, -0.12, 0.12, 0, 0.85, 0.03, t)
    at.box(-0.27, 0.27, -0.17, 0.17, 0.80, 1.50, 0.045, t)
    at.box(-0.13, 0.13, -0.13, 0.13, 1.52, 1.80, 0.05, t)
    at.quad([(0.13, -0.30, 1.52), (0.27, -0.30, 1.52), (0.27, -0.30, 1.66), (0.13, -0.30, 1.66)], 0.05, t, window=2, uv=[(0.5, 0.5)] * 4)
    for x, y, yaw, tone in ((-1.5, 73.5, -20, 0.10), (6.5, 70.0, -21, 0.22), (28.5, 61.5, -21, 0.08), (-24, 76.5, 16, 0.16), (-41, 71.5, 14, 0.08), (37.0, 58.4, -21, 0.2)):
        car(m, x, y, yaw, tone)
    for x, y, tall, seed in ((-19.5, 74, 14, 5), (-31, 82, 12.5, 6), (-52, 78, 13, 8), (22.5, 57.5, 10.5, 14), (45.5, 52.5, 12, 11), (1.5, 104, 15, 12), (-6.5, 112, 15, 13), (-24, 112, 14, 15), (66, 52, 13, 16), (-72, 66, 14, 17)):
        tree(m, x, y, tall, seed)
    for x, y, tall, seed in ((-22, 57.5, 10.5, 1), (-17.2, 60.5, 6.5, 2), (33.5, 52.0, 8.5, 3), (56, 55, 11, 4), (-66, 58, 11, 7)):
        fir(m, x, y, tall, seed)
    for x, y, size, seed in ((12, 73.5, 1.2, 1), (15, 72.4, 1.0, 2), (24, 69.0, 1.3, 3), (33, 65.5, 1.1, 4), (-2, 48, 1.1, 5), (22.5, 50.5, 1.2, 6), (-26, 84, 1.3, 7), (-38, 80.5, 1.2, 8), (-15.6, 53, 1.0, 9)):
        bush(m, x, y, size, seed)
    fence(m, [(-0.5, 46.0), (-0.9, 57.5), (9.0, 58.3), (20.8, 53.8), (21.6, 44.5)])
    fence(m, [(-14.5, 47), (-16.3, 66), (-30, 63.0)])
    fence(m, [(29, 49.5), (43, 44.0), (60, 41)])
    lamp(m, -6.0, 60.5, arm=(-1.4, 0), power=1.0)
    lamp(m, 12.5, 65.5, arm=(0.5, -1.3), power=0.8)
    lamp(m, -10.0, 96.0, arm=(-1.4, 0), power=1.0)
    lamp(m, -34.0, 70.0, arm=(0.3, -1.3), power=0.8)
    lamp(m, 40.5, 54.8, arm=(-0.5, -1.3), power=0.8)
    lamp(m, -62.0, 63.0, arm=(0.3, -1.3), power=0.8)
    lamp(m, 68.0, 46.0, arm=(-0.5, -1.3), power=0.8)
    # Over the doors.
    for x0, y0, yaw, bays in ((9.0, 81.0, -21, 21), (-70.0, 88.0, 14, 16)):
        at = Place(m, x0, y0, yaw)
        for b in range(3, bays, 7):
            lamps.append((*at.at((b + 0.5) * BAY, -1.0, 2.4), 0.10))
    return m


def middle():
    m = Mesh()
    ground(m, -230, 240, 96, 345, 3.0, [((-12, 90), (-31, 360), 3.6)], 0.5)
    for x, y, yaw, bays, floors in ((-118, 150, 6, 20, 5), (-52, 146, -8, 9, 5), (-6, 158, 10, 19, 5), (62, 150, -12, 22, 5), (-150, 205, 0, 24, 5), (-68, 210, 8, 12, 9), (-10, 222, -5, 20, 5), (62, 214, 6, 13, 9), (115, 205, -8, 24, 5), (-120, 275, 5, 26, 9), (-14, 285, 0, 24, 5), (75, 280, -6, 28, 9)):
        house(m, x, y, yaw, bays, floors, detail=False, tone=rnd.uniform(0.22, 0.32))
    for i in range(30):
        x, y = rnd.uniform(-140, 150), rnd.uniform(134, 200)
        if abs(x + 18 + (y - 150) * 0.07) > 9:
            tree(m, x, y, rnd.uniform(11, 16), 100 + i, limbs=4, thin=1.7)
    for i in range(7):
        y = 138 + i * 27
        lamp(m, -9.5 - (y - 120) * 0.073, y, tall=9, arm=(-1.6, 0), power=2.2)
    for x, y in ((-88, 138), (-40, 141), (30, 145), (95, 136), (140, 140), (-130, 190), (45, 200), (120, 192)):
        lamp(m, x, y, tall=9, power=2.0)
    return m


def far():
    m = Mesh()
    ground(m, -1500, 1500, 300, 1900, 45.0, low=0.9)
    r = random.Random(77)
    for row in range(11):
        y = 345 + row * 62 + row * row * 5
        x = -y * 1.0
        while x < y * 1.0:
            floors, bays = r.choice((5, 5, 5, 9, 9, 12)), r.choice((9, 14, 20, 24))
            if abs(x + 30 + (y - 330) * 0.075 + bays * BAY / 2) > bays * BAY / 2 + 9:
                at, thing = Place(m, x, y + r.uniform(-12, 12), r.uniform(-9, 9)), m.thing()
                long_, top = bays * BAY, 1 + floors * STOREY
                at.box(0, long_, 0, 12, 0, top, r.uniform(0.18, 0.32), thing)
                at.box(long_ * 0.4, long_ * 0.4 + 4, 4, 8, top, top + 2.4, 0.2, thing)
                for b in range(bays):
                    for f in range(floors):
                        m.windows += 1
                        x0, z0 = b * BAY + 0.5, 1 + f * STOREY + 0.6
                        at.quad([(x0, -0.05, z0), (x0 + 2.1, -0.05, z0), (x0 + 2.1, -0.05, z0 + 1.7), (x0, -0.05, z0 + 1.7)], 0.05, thing, window=r.randrange(16, 251), uv=[(0.5, 0.5)] * 4)
            x += bays * BAY + r.uniform(8, 34)
    # The heating plant: three striped stacks and two cooling towers.
    for x, y, tall, wide in ((205, 1010, 122, 5.6), (243, 1040, 108, 5.0), (278, 1000, 92, 4.4)):
        thing = m.thing()
        for k in range(9):
            a, b = k / 9, (k + 1) / 9
            tube(m, (x, y, tall * a), (x, y, tall * b), wide * (1 - 0.45 * a), wide * (1 - 0.45 * b), 0.42 if k % 2 else 0.13, thing, 12)
        # Its red lamps are number 3.
        for z in (0.985, 0.66):
            at = Place(m, x, y - wide * (1 - 0.45 * z) - 0.6)
            at.quad([(-1.3, 0, tall * z - 1.3), (1.3, 0, tall * z - 1.3), (1.3, 0, tall * z + 1.3), (-1.3, 0, tall * z + 1.3)], 0.05, thing, window=3, uv=[(0.5, 0.5)] * 4)
    for x, y in ((352, 1030), (430, 1060)):
        thing, rings = m.thing(), 8
        for k in range(rings):
            radius = lambda t: 21 + 15 * (1 - t) ** 2.0 + 3 * t ** 4
            tube(m, (x, y, 78 * k / rings), (x, y, 78 * (k + 1) / rings), radius(k / rings), radius((k + 1) / rings), 0.30, thing, 20)
    at, thing = Place(m, 160, 1000), m.thing()
    at.box(0, 150, 0, 40, 0, 34, 0.2, thing)
    at.box(20, 80, 0, 40, 34, 52, 0.22, thing)
    for i in range(16):
        y = 335 + i * i * 4.2 + i * 14
        lamp(m, -26 - (y - 330) * 0.075, y, tall=10, arm=(-1.6, 0), power=3.5)
    for i in range(46):
        y = r.uniform(340, 1000)
        lamp(m, r.uniform(-0.9, 0.9) * y, y, tall=10, power=3.5)
    return m


def branches():
    """Boughs of a poplar right at the window, in its upper corners."""
    m = Mesh()
    tree(m, 13.4, 15.5, 15, 31, limbs=6, thin=0.75, z=14.5, lean=(-0.10, 0.0))
    tree(m, -14.6, 16.5, 15, 36, limbs=6, thin=0.75, z=13.5, lean=(0.08, 0.0))
    return m


def material(name, build):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    build(nodes, links, out)
    return mat


def snowy(nodes, links, out):
    # Snow lies on whatever faces up.
    base = nodes.new("ShaderNodeVertexColor"); base.layer_name = "alb"
    normal, xyz, ramp, mix = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeSeparateXYZ"), nodes.new("ShaderNodeMapRange"), nodes.new("ShaderNodeMix")
    links.new(normal.outputs["Normal"], xyz.inputs[0])
    ramp.interpolation_type = "SMOOTHSTEP"
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.30, 0.62
    links.new(xyz.outputs["Z"], ramp.inputs["Value"])
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (0.82, 0.82, 0.82, 1)
    # What is lighter than wood is snow already, trodden or not.
    given, more = nodes.new("ShaderNodeSeparateColor"), nodes.new("ShaderNodeMath")
    more.operation = "LESS_THAN"; more.inputs[1].default_value = 0.40
    links.new(base.outputs["Color"], given.inputs[0]); links.new(given.outputs[0], more.inputs[0])
    both = nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
    links.new(ramp.outputs[0], both.inputs[0]); links.new(more.outputs[0], both.inputs[1])
    links.new(both.outputs[0], mix.inputs[0]); links.new(base.outputs["Color"], mix.inputs[6])
    shade = nodes.new("ShaderNodeBsdfDiffuse")
    links.new(mix.outputs[2], shade.inputs["Color"]); links.new(shade.outputs[0], out.inputs[0])


def telling(layer):
    def build(nodes, links, out):
        say, glow = nodes.new("ShaderNodeVertexColor"), nodes.new("ShaderNodeEmission")
        say.layer_name = layer
        links.new(say.outputs["Color"], glow.inputs["Color"]); links.new(glow.outputs[0], out.inputs[0])
    return build


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    snow, tell_a, tell_b = material("snow", snowy), material("a", telling("a")), material("b", telling("b"))
    layers, lights = {}, {}
    for name, build in (("near", near), ("middle", middle), ("far", far), ("branches", branches)):
        lamps.clear()
        m = build()
        data = bpy.data.meshes.new(name)
        data.from_pydata(m.v, [], m.f)
        for key in ("alb", "a", "b"):
            data.color_attributes.new(key, "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(getattr(m, key), "f").ravel())
        data.materials.append(snow)
        data.update()
        layers[name] = bpy.data.objects.new(name, data)
        scene.collection.objects.link(layers[name])
        lights[name] = []
        for x, y, z, power in lamps:
            light = bpy.data.lights.new("lamp", "POINT")
            light.energy, light.shadow_soft_size = 620 * power, 0.25
            lights[name].append(bpy.data.objects.new("lamp", light))
            lights[name][-1].location = (x, y, z)
            scene.collection.objects.link(lights[name][-1])
        print(name, len(m.f), "faces", m.windows, "windows", len(lamps), "lamps", flush=True)

    camera = bpy.data.cameras.new("eye")
    camera.sensor_fit, camera.angle_y, camera.clip_end = "VERTICAL", LENS, 5000
    camera.sensor_height = 24
    camera.angle_y = LENS
    eye = bpy.data.objects.new("eye", camera)
    eye.location, eye.rotation_euler = (0, 0, EYE), (math.pi / 2 - TILT, 0, 0)
    scene.collection.objects.link(eye)
    scene.camera = eye
    sun = bpy.data.lights.new("sky", "SUN")
    sun.energy, sun.angle = 1.1, math.radians(24)
    moon = bpy.data.objects.new("sky", sun)
    moon.rotation_euler = (math.radians(38), math.radians(-34), 0)
    scene.collection.objects.link(moon)
    world = bpy.data.worlds.new("night")
    scene.world = world
    world.use_nodes = True

    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "OPTIX"
        scene.cycles.device = "GPU"
    except Exception as e:
        print("no gpu:", e)
    r = scene.render
    r.resolution_x, r.resolution_y, r.film_transparent = W, H, True
    r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR", "32"
    scene.view_settings.view_transform = "Raw"
    scene.cycles.max_bounces = 3
    view = scene.view_layers[0]
    back = world.node_tree.nodes["Background"]

    def shot(name, kind):
        path = f"{OUT}/{name}_{kind}.exr"
        r.filepath = path
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(path)
        image.colorspace_settings.name = "Non-Color"
        pixels = np.empty(W * H * 4, "f")
        image.pixels.foreach_get(pixels)
        np.save(f"{OUT}/{name}_{kind}.npy", pixels.reshape(H, W, 4)[::-1])

    # Where the smoke comes from: what it leaves, in px of the plates.
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    bpy.context.view_layer.update()
    seen = lambda x, y, z: world_to_camera_view(scene, eye, Vector((x, y, z)))
    smoke = []
    for x, y, z, wide in ((205, 1010, 122, 3.0), (243, 1040, 108, 2.8), (278, 1000, 92, 2.4), (352, 1030, 78, 22), (430, 1060, 78, 22)):
        a, b = seen(x, y, z), seen(x + wide, y, z)
        smoke.append([a.x * W, (1 - a.y) * H, (b.x - a.x) * W])
    np.save(f"{OUT}/smoke.npy", np.array(smoke + [[0, (1 - seen(0, 1e6, EYE).y) * H, 0]]))

    for name, thing in layers.items():
        for other, o in layers.items():
            # Boughs at the window throw no shadow on the yard.
            o.hide_render = other != name and (other == "branches" or name == "branches")
            o.visible_camera = other == name
        for kind in ("cold", "warm", "a", "b"):
            view.material_override = {"a": tell_a, "b": tell_b}.get(kind)
            lit = kind in ("cold", "warm")
            scene.cycles.samples = SAMPLES if lit else 1
            scene.cycles.use_denoising = lit
            scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS" if lit else "BOX"
            scene.cycles.filter_width = 1.3 if lit else 0.01
            back.inputs[0].default_value, back.inputs[1].default_value = (1, 1, 1, 1), 0.42 if kind == "cold" else 0.0
            moon.hide_render = kind != "cold"
            for some in lights.values():
                for o in some:
                    o.hide_render = kind != "warm"
            shot(name, kind)
        print("done", name, flush=True)


main()
