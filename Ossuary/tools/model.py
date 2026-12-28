# Michael Susha aka Pirog, 2026
# Ironwork and bone in relief: pieces are laid on a map of heights, lit by one
# lamp up left with its glints and hollows, and the light is traced into many
# thin tones. What comes out is still only paths. Sizes are px, y goes down.
import math, random
import numpy as np
import cv2
from ink import INK, path, tone, mix
from relief import curves, noise

FINE = 6                        # samples in a px
RAMP = {                        # deep shade to glint
    'iron': ('#0d0b09', '#201c17', '#37312a', '#514a3f', '#716858', '#9b9079', '#d6cbb0'),
    'bone': ('#140c07', '#38281a', '#64503a', '#92795a', '#b9a07a', '#d9c49b', '#fbf0d2'),
    'pale': ('#1a0f08', '#4d331e', '#86643f', '#b8925f', '#dbbb85', '#f0d9a8', '#fffae4'),
    'bronze': ('#120905', '#33190d', '#5f3519', '#8d5628', '#b97d42', '#dfae70', '#ffe7b8'),
}


def ramp(name, v):
    stops = RAMP[name]
    v = min(max(v, 0), 1) * (len(stops) - 1)
    i = min(int(v), len(stops) - 2)
    return mix(stops[i], stops[i + 1], v - i)


class Model:
    """A sheet `w` by `h` px, all of it air until something is laid on it."""

    def __init__(self, w, h, seed=5):
        self.w, self.h = w, h
        self.shape = (int(h * FINE), int(w * FINE))
        self.z = np.zeros(self.shape, np.float32)
        self.hit = np.zeros(self.shape, bool)
        self.of = np.zeros(self.shape, np.uint8)      # which material
        self.kinds = []
        self.rng = random.Random(seed)
        y, x = np.mgrid[0:self.shape[0], 0:self.shape[1]].astype(np.float32)
        self.x, self.y = (x + 0.5) / FINE, (y + 0.5) / FINE

    def lay(self, z, mask, kind, over=True):
        """Puts a piece on: on top of what is there, or only where it is higher."""
        if kind not in self.kinds:
            self.kinds.append(kind)
        take = mask if over else mask & (~self.hit | (z > self.z))
        self.z = np.where(take, z, self.z).astype(np.float32)
        self.of[take] = self.kinds.index(kind)
        self.hit |= mask

    def mask(self, poly):
        m = np.zeros(self.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array(poly) * FINE * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
        return m.astype(bool)

    def depth(self, mask):
        """How far in from the edge, px."""
        return cv2.distanceTransform(cv2.copyMakeBorder(mask.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / FINE

    def plate(self, poly, high, bevel, kind='iron', base=0.0, inlay=None, over=True):
        """A forged plate: a round bevel, then a flat; `inlay` px in it steps up."""
        m = self.mask(poly)
        d = self.depth(m)
        k = np.clip(d / bevel, 0, 1)
        z = base + high * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1))
        if inlay:
            z += 0.9 * np.clip((d - inlay) / 0.5, 0, 1) - 0.5 * np.exp(-((d - inlay + 0.3) / 0.35) ** 2)
        self.lay(z, m, kind, over)
        return m

    def ridge(self, poly, steep, most, kind='iron', base=0.0, over=True):
        """A blade: it rises to a sharp line along its middle."""
        m = self.mask(poly)
        self.lay(base + np.minimum(self.depth(m) * steep, most), m, kind, over)

    def rivet(self, x, y, r, kind='iron'):
        q = np.hypot(self.x - x, self.y - y)
        self.z -= 0.9 * np.exp(-((q - r * 1.35) / (r * 0.28)) ** 2) * self.hit
        m = q < r
        under = float(self.z[min(int(y * FINE), self.shape[0] - 1), min(int(x * FINE), self.shape[1] - 1)])
        self.lay(under + 1.15 * np.sqrt(np.clip(r * r - q * q, 0, None)), m, kind)

    def ring(self, x, y, r, wide, high, kind='iron', beads=0, base=0.0):
        q, a = np.hypot(self.x - x, self.y - y), np.arctan2(self.y - y, self.x - x)
        k = (q - (r - wide / 2)) / (wide / 2)
        z = base + high * np.sqrt(np.clip(1 - k * k, 0, 1))
        if beads:
            cut_ = np.abs(((a / math.tau * beads) % 1) - 0.5) * 2         # 1 between two beads
            z -= high * 0.55 * np.clip((cut_ - 0.72) / 0.28, 0, 1) ** 2 * np.clip(1 - np.abs(k), 0, 1) ** 0.5
        self.lay(z, np.abs(k) <= 1, kind)

    def dish(self, x, y, r, deep, kind='iron', base=0.0):
        q = np.hypot(self.x - x, self.y - y)
        self.lay(base - deep * (1 - (q / r) ** 2), q < r, kind)

    def head(self, shape, x, y, wide, kind='bone', base=0.0, high=1.0):
        """A skull of `relief.skull`, `wide` px, its middle at x, y."""
        z, n = shape
        rows, cols = np.where(~np.isnan(z))
        k = wide * FINE / (cols.max() - cols.min())
        low = np.nanmin(z)
        solid = cv2.resize((~np.isnan(z)).astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
        up = cv2.resize(np.where(np.isnan(z), low, z).astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
        up = cv2.GaussianBlur(up, (0, 0), max(0.6, k * 0.8)) - low
        px = wide * n / (cols.max() - cols.min())                         # px in a unit of its own
        top = int(round(y * FINE - (rows.max() + rows.min()) / 2 * k))
        left = int(round(x * FINE - (cols.max() + cols.min()) / 2 * k))
        whole, there = np.zeros(self.shape, np.float32), np.zeros(self.shape, bool)
        r0, c0 = max(top, 0), max(left, 0)
        r1, c1 = min(top + up.shape[0], self.shape[0]), min(left + up.shape[1], self.shape[1])
        whole[r0:r1, c0:c1] = up[r0 - top:r1 - top, c0 - left:c1 - left] * px * high
        there[r0:r1, c0:c1] = solid[r0 - top:r1 - top, c0 - left:c1 - left] > 0.5
        self.lay(base + whole, there, kind)
        return there

    # ---- what years do to it ----

    def near(self, x, y, r):
        """The part of the sheet within `r` px of a place."""
        cut = lambda v, n: slice(max(0, int((v - r) * FINE)), max(0, min(n, int((v + r) * FINE) + 1)))
        return cut(y, self.shape[0]), cut(x, self.shape[1])

    def dents(self, many, small=1.2, big=4.5, deep=0.42, where=None):
        """The marks of the hammer."""
        spots = np.argwhere(self.hit if where is None else where)
        for _ in range(many):
            y, x = spots[self.rng.randrange(len(spots))] / FINE
            r = self.rng.uniform(small, big)
            s = self.near(x, y, r * 1.9)
            q = (self.x[s] - x) ** 2 + (self.y[s] - y) ** 2
            self.z[s] -= self.rng.uniform(0.4, 1) * deep * np.exp(-q / (r * r * 0.5)) * self.hit[s]

    def scars(self, many, long=(3, 14), turn=0.0, spread=0.6, deep=0.5, where=None):
        """Scratches, each a groove with a lifted lip."""
        spots = np.argwhere(self.hit if where is None else where)
        for _ in range(many):
            y, x = spots[self.rng.randrange(len(spots))] / FINE
            a, l = turn + self.rng.gauss(0, spread), self.rng.uniform(*long) / 2
            s = self.near(x, y, l + 2)
            dx, dy = self.x[s] - x, self.y[s] - y
            u = dx * math.cos(a) + dy * math.sin(a)
            v = -dx * math.sin(a) + dy * math.cos(a) + 0.02 * u * u * self.rng.uniform(-1, 1)
            k = np.clip(1 - (np.abs(u) / l) ** 2, 0, 1) * (self.hit if where is None else where)[s]
            self.z[s] -= deep * k * (np.exp(-(v / 0.32) ** 2) - 0.45 * np.exp(-((v - 0.6) / 0.35) ** 2))

    def crack(self, x, y, turn, long, deep=0.8, where=None):
        """A thin crooked line, as a seam of the skull."""
        k = np.zeros(self.shape, np.uint8)
        while long > 0:
            step = self.rng.uniform(0.6, 1.5)
            turn += self.rng.uniform(-0.75, 0.75) * 0.8
            to = (x + math.cos(turn) * step, y + math.sin(turn) * step)
            cv2.line(k, (int(x * FINE), int(y * FINE)), (int(to[0] * FINE), int(to[1] * FINE)), 1, max(1, int(FINE * 0.30)))
            (x, y), long = to, long - step
        soft = cv2.GaussianBlur(k.astype(np.float32), (0, 0), FINE * 0.12)
        self.z -= deep * soft * (self.hit if where is None else where)

    def grain(self, much=0.10, where=None):
        rng = np.random.default_rng(self.rng.randrange(1 << 30))
        rough = noise(self.shape, FINE, rng) + 0.7 * noise(self.shape, FINE * 3, rng) + 0.8 * noise(self.shape, FINE * 9, rng)
        self.z += rough * much * (self.hit if where is None else where)

    # ---- the lamp ----

    def light(self, gloss):
        size = FINE
        z = np.where(self.hit, self.z, -1.5).astype(np.float32)
        g = cv2.GaussianBlur(z, (0, 0), size * 0.16) * FINE
        gy, gx = np.gradient(g)
        n = 1 / np.sqrt(gx * gx + gy * gy + 1)
        lx, ly, lz = -0.50, -0.62, 0.605
        lum = np.clip((-gx * lx - gy * ly + lz) * n, 0, 1)
        hx, hy, hz = lx, ly, lz + 1
        hl = math.sqrt(hx * hx + hy * hy + hz * hz)
        bright = np.clip((-gx * hx - gy * hy + hz) * n / hl, 0, 1)
        # Hollows: darker the more stands around them, near and far.
        shut = np.ones(self.shape, np.float32)
        for r, k in ((0.7, 0.9), (2.0, 2.4), (5.0, 7.0)):
            shut *= np.clip(1 - np.maximum(cv2.GaussianBlur(z, (0, 0), size * r) - z, 0) / k, 0.12, 1)
        edge = np.clip((z - cv2.GaussianBlur(z, (0, 0), size * 0.55)) * 0.9, 0, 0.30)     # rubbed ridges
        shine = np.zeros(self.shape, np.float32)
        for i, kind in enumerate(self.kinds):
            much, tight = gloss.get(kind, (0.5, 22))
            shine += (self.of == i) * much * bright ** tight
        return np.clip(0.07 + 0.66 * lum * shut + edge * 0.8 * shut + shine * shut, 0, 1), gx * n, gy * n

    def draw(self, tones=12, gloss=None, outline=1.0, bounce=None, least=14, tight=0.9, shadow=True, at=(0.0, 0.0)):
        """All of it as one svg group."""
        lit, gx, gy = self.light(gloss or {'iron': (0.42, 26), 'bone': (0.36, 14), 'pale': (0.34, 14), 'bronze': (0.55, 24)})
        lit = cv2.GaussianBlur(lit.astype(np.float32), (0, 0), FINE * 0.10)
        k = 1 / FINE
        body = curves(self.hit, k, at, 4, 0.7)
        out = ''
        if shadow:
            out += f'<path transform="translate(1.4 2)" d="{body}" fill="#000" stroke="#000" stroke-width="2.2" stroke-linejoin="round" opacity=".38"/>'
        out += f'<path d="{body}" fill="{INK}" stroke="{INK}" stroke-width="{outline * 2:.2f}" stroke-linejoin="round"/>'
        for i, kind in enumerate(self.kinds):
            mine = (self.of == i) & self.hit
            # One px under its neighbour, or the ink would show between them.
            wide = cv2.dilate(mine.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & self.hit
            out += f'<path d="{curves(wide, k, at, 4, 0.7)}" fill="{ramp(kind, 0.02)}" fill-rule="evenodd"/>'
            for t in range(1, tones):
                d = curves((lit > t / tones) & wide, k, at, least, tight)
                if d:
                    out += f'<path d="{d}" fill="{ramp(kind, (t + 0.4) / tones)}" fill-rule="evenodd"/>'
        if bounce:
            # A glow from below on what looks down and right.
            low = np.clip(-gx * 0.55 - gy * 0.75 - 0.25, 0, 1) * self.hit
            for level, a in ((0.12, 0.16), (0.28, 0.20), (0.42, 0.22)):
                d = curves(low > level, k, at, least, tight)
                if d:
                    out += f'<path d="{d}" fill="{bounce}" fill-rule="evenodd" opacity="{a}"/>'
        return out
