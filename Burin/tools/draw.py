# Michael Susha aka Pirog, 2026
# The range behind the wood, drawn flat, far to near: air, a far ridge, the
# massif, three depths of specks and twelve of firs, each with its own number of
# trees. A depth is only the band of the sheet it shows in.
#   python draw.py [plate...]
import os, sys, math
import numpy as np
import cv2

WORK = os.environ.get('BURIN_WORK') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')
os.makedirs(WORK, exist_ok=True)
H, W = 1560, 4087                      # a plate; the app cuts it for any window
MID = W / 2
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
ease = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))
blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)


def line(rng, cell, n=W, octaves=4, rough=0.5):
    """A wandering line."""
    out, k, a = np.zeros(n, np.float32), 1.0, 0.0
    for _ in range(octaves):
        g = rng.normal(0, 1, int(n / cell) + 5).astype(np.float32)[None]
        out += k * cv2.resize(g, (int(g.shape[1] * cell), 1), interpolation=cv2.INTER_CUBIC)[0][int(cell):int(cell) + n]
        a, k, cell = a + k, k * rough, max(cell / 2.1, 2)
    return out / a


class Sheet:
    """What has been drawn so far, far to near."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        z = lambda *s: np.zeros((H, W, *s), np.float32)
        self.a, self.b, self.alpha, self.z, self.flow, self.mat = z(), z(), z(), z() + 1e4, z(3), z()
        self.id = np.zeros((H, W), np.int32)
        self.count, self.axes, self.stops, self.held = 0, [], [], 0

    def depth(self):
        return 1000 - self.count

    def lay(self, box, mask, a=0.0, b=0.0, flow=None, period=1.0):
        """One shape in `box`: its tone in either light and the way its lines run."""
        self.count += 1
        m = mask > 0.5
        for to, v in ((self.a, a), (self.b, b), (self.z, self.depth()), (self.alpha, 1), (self.id, self.count)):
            to[box][m] = np.broadcast_to(v, m.shape)[m]
        f = np.zeros((*m.shape, 3), np.float32)
        if flow is not None:
            f[..., 0], f[..., 1] = flow[0], -np.asarray(flow[1])
            f /= np.linalg.norm(f, axis=-1, keepdims=True) + 1e-6
        self.flow[box][m] = f[m]
        self.mat[box][m] = period

    def stroke(self, points, light, dark):
        """Cuts of the burin, all of one length: n x k points of x, y, half width."""
        p = np.asarray(points, np.float32)
        n, k = p.shape[:2]
        rest = np.stack([np.full((n, k), self.depth() - 0.5), np.broadcast_to(np.asarray(light, np.float32).reshape(-1, 1), (n, k)), np.broadcast_to(np.asarray(dark, np.float32).reshape(-1, 1), (n, k))], -1)
        self.axes.append(np.concatenate([p, rest], -1).reshape(-1, 6))
        self.stops.append(self.held + k * np.arange(1, n + 1))
        self.held += n * k

    def save(self, name, band=(0, H)):
        extra = dict(axes=np.concatenate(self.axes), stops=np.concatenate(self.stops)) if self.axes else {}
        if self.axes:
            extra['axes'][:, 1] -= band[0]
        cut = slice(*band)
        np.savez(f'{WORK}/{name}.npz', top=band[0], tall=H, A=self.a[cut], B=self.b[cut], alpha=self.alpha[cut], z=self.z[cut], id=self.id[cut], flow=self.flow[cut], mat=self.mat[cut], **extra)
        print('DRAWN', name, self.count, flush=True)


ALL = (slice(0, H), slice(0, W))


# ---------------------------------------------------------------- rock

def lattice(rng, size=256):
    return rng.random((size, size)).astype(np.float32)


def value(g, x, y):
    """Smooth noise and its slopes."""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    u, v = (x - i).astype(np.float32), (y - j).astype(np.float32)
    du, dv = 30 * u * u * (u - 1) ** 2, 30 * v * v * (v - 1) ** 2
    su, sv = u ** 3 * (u * (u * 6 - 15) + 10), v ** 3 * (v * (v * 6 - 15) + 10)
    n = g.shape[0]
    a, b, c, d = g[j % n, i % n], g[j % n, (i + 1) % n], g[(j + 1) % n, i % n], g[(j + 1) % n, (i + 1) % n]
    k = a - b - c + d
    return a + (b - a) * su + (c - a) * sv + k * su * sv, du * (b - a + k * sv), dv * (c - a + k * su)


def rock(rng, x, y, octaves=8):
    """Worn rock: noise that lies smooth where it is already steep."""
    g = lattice(rng)
    h, amp, sx, sy = 0.0, 1.0, 0.0, 0.0
    for _ in range(octaves):
        v, dx, dy = value(g, x, y)
        c = 2 * v - 1
        back = np.sqrt(c * c + 0.004)                                 # sharp backs, a hair rounded
        sx, sy = sx - c / back * dx * amp, sy - c / back * dy * amp
        h = h + amp * (1 - back) / (1 + 0.8 * (sx * sx + sy * sy))
        amp *= 0.47
        x, y = 1.6 * x - 1.2 * y + 7.3, 1.2 * x + 1.6 * y + 3.1
    return h


def range_(name, seed, foot, crown, peaks, tone, period, rows=1100, scale=2.6):
    """A ridge seen from below: rows of a relief drawn near to far, each showing
    only above those before it. `peaks` are (where, how high, how broad)."""
    s = Sheet(seed)
    rng = s.rng
    cols = W // 2
    x = np.linspace(-1.31, 1.31, cols, dtype=np.float32)[None]
    d = np.linspace(0, 1, rows, dtype=np.float32)[:, None]             # 0 near, 1 the crest and past it
    top = sum(h * np.exp(-np.abs((x - at + 0.10 * (d - .7)) / wide) ** 1.25) for at, h, wide in peaks) + 0.20
    worn = rock(rng, x * scale + 40, d * scale * 0.75 + 11)
    lift = top * (0.16 + 0.84 * ease(0.0, 0.80, d)) * np.where(d > 0.80, 1 - 2.4 * (d - 0.80), 1)
    z = blur(lift * (0.36 + 0.80 * worn), 0.8)
    # Its highest peak reaches `crown`, whatever the noise made of it.
    tall = (foot - crown) / float((z + 0.10 * d).max())
    zx, zd = np.gradient(z, axis=1) / (x[0, 1] - x[0, 0]), np.gradient(z, axis=0) * rows / 1.25
    n = np.stack([-zx, -zd, np.full_like(z, 0.62)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = lambda v: np.clip(n @ (np.array(v, np.float32) / np.linalg.norm(v)), 0, 1)
    a, b = lit((-0.80, -0.22, 0.42)) ** 1.35, lit((0.74, -0.42, 0.40)) ** 1.35
    a, b = np.clip((a - 0.12) * 1.35, 0, 1), np.clip((b - 0.12) * 1.2, 0, 1)
    at = foot - (z * tall + d * 0.10 * tall)                           # rows' places on the sheet
    show, light, dark, fx, fy, far = (np.zeros((H, cols), np.float32) for _ in range(6))
    edge = np.full(cols, float(H), np.float32)
    ys = np.arange(H, dtype=np.float32)[:, None]
    for r in range(rows - 1):
        new = np.minimum(edge, at[r])
        hit = (ys >= new[None]) & (ys < edge[None])
        for to, v in ((light, a[r]), (dark, b[r]), (far, np.full(cols, d[r, 0])), (fx, zx[r]), (fy, zd[r])):
            to[hit] = np.broadcast_to(v, hit.shape)[hit]
        show[hit] = 1
        edge = new
    up = lambda v, how=cv2.INTER_LINEAR: cv2.resize(v, (W, H), interpolation=how)
    show, light, dark, far = up(show, cv2.INTER_NEAREST), up(light), up(dark), up(far)
    # Strokes fall down the rock: aside where it leans aside, else straight.
    gx, gy = up(blur(fx, 3)), up(blur(fy, 3))
    steep = np.hypot(gx, gy) + 0.3
    air = 0.30 + 0.70 * ease(foot + 10, foot - 0.55 * (foot - crown), Y)          # its foot stands in mist
    s.lay(ALL, show, light * tone * air, dark * tone * air, (-gx / steep * 0.9, np.ones_like(gx)), period)
    s.save(name)


def air():
    """Ruled sky, a pale disc low over the pass, long quiet clouds."""
    s = Sheet(2)
    rng = s.rng
    mx, my = MID + 0.30 * H, 0.255 * H
    far = np.hypot(X - mx, Y - my) / H
    glow = np.exp(-far / 0.42)
    cloud = np.zeros_like(X)
    for _ in range(34):
        cy, cx, wide, thick = rng.uniform(0.03, 0.56) * H, rng.uniform(0, W), rng.uniform(260, 1000), rng.uniform(5, 26)
        bend = 10 * np.sin((X - cx) / wide * 3 + rng.uniform(0, 6))
        cloud += rng.uniform(.4, 1) * np.exp(-((Y - cy - bend) / thick) ** 2 - ((X - cx) / wide) ** 2)
    cloud = np.clip(cloud, 0, 1)
    a = 0.05 + 0.50 * glow + 0.24 * cloud * (0.25 + glow)
    b = 0.10 + 0.26 * glow + 0.20 * cloud
    disc = far < 0.075
    a, b = np.where(disc, 1.0, a), np.where(disc, 0.9, b)
    s.lay(ALL, np.ones_like(X), a, b, (np.ones_like(X), 0 * X), 1.05)
    s.save('wood-air')


# ---------------------------------------------------------------- trees

def fir(s, x, foot, tall, light, wind=0.0):
    """A fir: tiers of boughs that droop and lift at the tip, white where the
    light finds them, a black body that hides what is behind."""
    rng = s.rng
    slim = rng.uniform(0.155, 0.235)
    tiers = max(3, int(np.clip(tall / np.interp(tall, (14, 60), (4.2, 7.5)), 3, 62) * rng.uniform(0.85, 1.15)))
    lean = rng.normal(0, 0.012) + wind
    k = (np.arange(tiers) + rng.uniform(0.15, 0.6, tiers)) / tiers     # 0 the tip, 1 the foot
    k = np.sort(np.clip(k, 0.02, 1))
    gaps = 1 - 0.55 * (rng.random((2, tiers)) < 0.13)                  # boughs lost
    reach = tall * slim * (0.06 + 0.94 * k ** 0.86) * rng.uniform(0.68, 1.16, (2, tiers)) * gaps
    y = foot - tall * (1 - k * 0.93)
    mid = x + lean * tall * (1 - k)
    drop = tall * 0.030 + reach * rng.uniform(0.20, 0.42, (2, tiers))
    # The body: tips and the hollows between them.
    pts = [(x + lean * tall, foot - tall)]
    for i in range(tiers):
        pts += [(mid[i] + reach[1, i], y[i] + drop[1, i]), (mid[i] + reach[1, i] * 0.42, y[i] + drop[1, i] * 0.72)]
    pts += [(x + tall * .012, foot), (x - tall * .012, foot)]
    for i in reversed(range(tiers)):
        pts += [(mid[i] - reach[0, i] * 0.42, y[i] + drop[0, i] * 0.72), (mid[i] - reach[0, i], y[i] + drop[0, i])]
    pts = np.array(pts, np.float32)
    x0, y0 = np.maximum(np.floor(pts.min(0)).astype(int) - 2, 0)
    x1, y1 = np.minimum(np.ceil(pts.max(0)).astype(int) + 3, (W, H))
    if x1 - x0 < 3 or y1 - y0 < 3:
        return
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(mask, [np.rint((pts - (x0, y0)) * 16).astype(np.int32)], 1, shift=4)
    s.lay((slice(y0, y1), slice(x0, x1)), mask)
    fine = float(np.interp(tall, (12, 34, 100, 260, 500), (0.50, 0.66, 0.85, 1.0, 1.9)))
    T = np.linspace(0, 1, 7)[None]
    for side in (0, 1):
        way = side * 2 - 1
        many = 1 if tall < 48 else 3 if tall < 200 else 4 if tall < 480 else 6
        for j in range(many):
            f = rng.uniform(0.50, 1.0, tiers)[:, None] if j else np.ones((tiers, 1))
            lift = rng.uniform(-0.6, 0.6, tiers)[:, None] * tall * 0.010 * (j > 0)
            r, dr = reach[side][:, None] * f, drop[side][:, None] * f
            bx = mid[:, None] + way * r * (0.06 + 0.94 * T)
            by = y[:, None] + lift + dr * (1.25 * T - 0.25 * T ** 3) + tall * 0.004 * j
            w = fine * (0.80 - 0.50 * T) * (1.25 if j == 0 else 0.8)
            on = rng.uniform(0.65, 1.0, tiers)
            deep = 0.55 + 0.45 * k                                      # the crown is darker inside
            s.stroke(np.stack([bx, by, np.broadcast_to(w, bx.shape)], -1), light * on * deep * (1.0 if side == 0 else 0.30), light * on * deep * (0.34 if side == 0 else 0.95))
        if tall > 150:
            # Twigs that hang from the boughs, thicker with needles the nearer.
            n = int(tiers * np.clip(tall / 34, 4, 30))
            i, u = rng.integers(0, tiers, n), rng.uniform(0.12, 1.0, n)
            r, dr = reach[side][i], drop[side][i]
            px, py = mid[i] + way * r * u, y[i] + dr * (1.25 * u - 0.25 * u ** 3)
            long = tall * rng.uniform(0.010, 0.030, n) * (1.15 - 0.5 * u)
            t = np.linspace(0, 1, 4)[None]
            q = np.stack([px[:, None] + way * long[:, None] * 0.55 * t, py[:, None] + long[:, None] * t ** 0.8, np.broadcast_to(fine * 0.52 * (1 - 0.7 * t), (n, 4))], -1)
            on = rng.uniform(0.35, 1.0, n) * (0.45 + 0.55 * u)
            s.stroke(q, light * on * (1.0 if side == 0 else 0.26), light * on * (0.30 if side == 0 else 0.95))
    if tall > 170:
        h = np.linspace(0, 1, 16)
        s.stroke(np.stack([x + lean * tall * h - tall * 0.003, foot - tall * h, fine * 0.7 * (1 - h) + 0.2], -1)[None], light * 0.7, light * 0.25)


def wood(name, seed, trees, tall, foot, below, light, mist, clear=0.0, clump=0.5):
    """One depth of the wood: `trees` of them, `tall` px give or take, on ground
    about `foot`. They stand in clumps; `clear` keeps the middle lower and more
    open. The ground hides what is behind down to `below`; mist lies on it."""
    s = Sheet(seed)
    rng = s.rng
    ground = H * foot + line(rng, 620, W, 4) * (38 + 0.10 * tall)
    thick = line(rng, 240, W, 3)                                       # where they crowd
    spots, last = [], {}
    for _ in range(trees * 40):
        if len(spots) == trees:
            break
        x = rng.uniform(-40, W + 40)
        i = int(np.clip(x, 0, W - 1))
        off = math.exp(-((x - MID - 0.05 * H) / H / 0.45) ** 2)
        if rng.random() > (1 - clump) + clump * ease(-0.5, 0.7, thick[i]) or rng.random() < clear * off:
            continue
        t = tall * (1 - 0.35 * clear * off) * float(np.exp(rng.normal(0, 0.24))) * (1 + 0.20 * float(np.clip(thick[i], -1, 1)))
        near = rng.uniform(-0.10, 0.16) * tall                         # nearer ones stand lower
        # Not in one another's place: only those close by are asked.
        cell = int(x // tall)
        if any(abs(x - q[0]) < 0.085 * (t + q[2]) and abs(near - q[3]) < 0.08 * tall for c in (cell - 1, cell, cell + 1) for q in last.get(c, ())):
            continue
        spots.append((x, ground[i] + near, t, near))
        last.setdefault(cell, []).append(spots[-1])
    for x, y, t, near in sorted(spots, key=lambda q: q[3]):
        fir(s, x, y, t, light * float(rng.uniform(0.72, 1.12)))
    # The ground they stand on, black, with mist ruled over it.
    d = Y - ground[None] - 0.10 * tall
    fog = mist * np.exp(-((d - 0.12 * tall) / (0.55 * tall + 6)) ** 2) * (0.55 + 0.45 * blur(line(rng, 420, W, 3)[None], 5)[0])[None]
    s.lay(ALL, d > 0, np.clip(fog, 0, 1), np.clip(fog * 0.8, 0, 1), (np.ones_like(X), np.gradient(ground)[None] * np.exp(-np.clip(d, 0, None) / 200)))
    top = max(0, int(min(q[1] - q[2] for q in spots)) - 6)
    s.save(name, (top, min(H, int(below))))
    print(name, 'trees', len(spots), flush=True)


# The depths, far to near: how many trees and how tall. The first three are
# specks, the rest firs; each stands lower on the sheet the taller it is.
DEPTHS = [(1150, 14), (900, 19), (720, 26), (600, 34), (500, 41), (420, 50), (350, 61), (290, 74), (235, 90), (190, 110), (150, 133), (118, 162), (92, 196), (70, 239), (52, 290)]


def depth(i):
    trees, tall = DEPTHS[i]
    foot = lambda t: 0.598 + 0.472 * t / 290
    k = i / (len(DEPTHS) - 1)
    # Down to where the next depth's own ground is sure to have begun.
    below = H if i + 2 >= len(DEPTHS) else H * foot(DEPTHS[i + 1][1]) + 1.1 * DEPTHS[i + 1][1] + 95
    wood(f'wood-{i + 1:02}', 100 + i * 7, trees, tall, foot(tall), below, 1.22 - 0.12 * k, 0.62 - 0.46 * k, clear=0.55 * max(0.0, k - 0.45) / 0.55, clump=0.35 + 0.2 * k)


PLATES = {
    'wood-air': air,
    'wood-ridge': lambda: range_('wood-ridge', 5, 0.600 * H, 0.130 * H, ((-1.05, .62, .34), (-.52, .50, .30), (.10, .34, .25), (.62, .58, .30), (1.10, .66, .30)), 0.85, 0.86, scale=3.4),
    'wood-massif': lambda: range_('wood-massif', 23, 0.690 * H, 0.085 * H, ((-.78, .72, .30), (-.36, .52, .20), (.20, .98, .30), (.52, .66, .20), (.98, .60, .30), (-1.25, .5, .25)), 1.15, 0.95, scale=2.3),
    **{f'wood-{i + 1:02}': (lambda i=i: depth(i)) for i in range(len(DEPTHS))},
}
if __name__ == '__main__':
    for which in sys.argv[1:] or PLATES:
        PLATES[which]()
