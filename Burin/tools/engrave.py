# Michael Susha aka Pirog, 2026
# The engraver: turns a drawing's light and the way its lines should run into the
# phases of lines an even step apart, forking where they must. Their middles
# become strokes, as the light asks for them: see strokes.py.
import os, sys, math
import numpy as np
import cv2
from numba import njit, prange
import strokes

WORK = os.environ.get('BURIN_WORK') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')
os.makedirs(WORK, exist_ok=True)
PERIOD = 4.0          # px from line to line, where a material says 1


@njit(parallel=True, fastmath=True, cache=True)
def relax(re, im, wx, wy, seg, z, rounds, step):
    """Each point takes the phase its neighbours would hand it along the field."""
    h, w = re.shape
    for r in range(rounds * 2):
        for y in prange(h):
            for x in range((y + r) % 2, w, 2):
                if seg[y, x] == 0:
                    continue
                sr = si = 0.0
                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    v, u = y + dy, x + dx
                    if v < 0 or u < 0 or v >= h or u >= w or seg[v, u] != seg[y, x]:
                        continue
                    k = 1.0 / (1.0 + (30.0 * (z[v, u] - z[y, x]) / step) ** 2)
                    ax, ay, bx, by, bi = wx[y, x], wy[y, x], wx[v, u], wy[v, u], im[v, u]
                    if ax * bx + ay * by < 0:
                        bx, by, bi = -bx, -by, -bi
                    a = -0.5 * step * ((ax + bx) * dx + (ay + by) * dy)
                    c, s = math.cos(a), math.sin(a)
                    sr += k * (re[v, u] * c - bi * s)
                    si += k * (re[v, u] * s + bi * c)
                m = math.sqrt(sr * sr + si * si)
                if m > 1e-6:
                    re[y, x], im[y, x] = sr / m, si / m


def phases(dx, dy, period, seg, z, seed):
    """The phase whose level lines run along (dx, dy), `period` px apart."""
    k = 2 * math.pi / period
    wx, wy = -dy * k, dx * k
    flip = np.where(wy + 0.35 * wx < 0, -1.0, 1.0).astype(np.float32)
    wx, wy = (wx * flip).astype(np.float32), (wy * flip).astype(np.float32)
    rng = np.random.default_rng(seed)
    re = im = None
    for step, rounds in ((8, 60), (4, 40), (2, 30), (1, 22)):
        off = step // 2
        ax, ay, s, d = (v[off::step, off::step].copy() for v in (wx, wy, seg, z))
        if re is None:
            a = rng.uniform(0, 2 * math.pi, ax.shape).astype(np.float32)
            re, im = np.cos(a), np.sin(a)
        else:
            # Each coarse point hands its phase to the four it stands for.
            H, W = ax.shape
            iy = np.minimum(np.arange(H) // 2, re.shape[0] - 1)
            ix = np.minimum(np.arange(W) // 2, re.shape[1] - 1)
            oy = (np.arange(H) * step + off) - (iy * step * 2 + step)
            ox = (np.arange(W) * step + off) - (ix * step * 2 + step)
            a = ax * ox[None] + ay * oy[:, None]
            r, i = re[iy][:, ix], im[iy][:, ix]
            c, n = np.cos(a), np.sin(a)
            re, im = (r * c - i * n).astype(np.float32), (r * n + i * c).astype(np.float32)
        relax(re, im, ax, ay, s, d, rounds, float(step))
    return re, im


def soft(v, sigma):
    return cv2.GaussianBlur(v, (0, 0), sigma)


def within(v, mask, sigma):
    """A blur that takes nothing from outside the mask."""
    m = soft(mask, sigma) + 1e-4
    return soft(v * (mask[..., None] if v.ndim == 3 else mask), sigma) / (m[..., None] if v.ndim == 3 else m)


def field(p, solid):
    """Which way lines run: along the drawing's `flow`, level where it has none."""
    fx, fy = p['flow'][..., 0], -p['flow'][..., 1]
    k = np.hypot(fx, fy)
    has = (k > 0.02).astype(np.float32) * solid
    u, v = fx / (k + 1e-6), fy / (k + 1e-6)
    q = within(np.stack([u * u, u * v, v * v], -1).astype(np.float32), has, 2.2)
    turn = 0.5 * np.arctan2(2 * q[..., 1], q[..., 0] - q[..., 2])
    turn = np.where(has > 0, turn, 0)
    return np.cos(turn).astype(np.float32), np.sin(turn).astype(np.float32)


def engrave(name, file, gamma=1.0, punch=0.0, black=0.0, seed=1):
    """Cuts the drawing `name` into `file`. `punch` sets light against the dark
    beside it, `black` is what counts as none."""
    p = dict(np.load(f'{WORK}/{name}.npz'))
    solid = (p['alpha'] > 0.5).astype(np.float32)
    seg = np.where(solid > 0, p['id'] + 1, 0).astype(np.int32)
    z = np.where(solid > 0, p['z'], 0).astype(np.float32)
    rel = np.log(np.maximum(z, 1e-3)).astype(np.float32) * solid
    dx, dy = field(p, solid)
    step = within(p['mat'], solid, 2.0) * PERIOD
    step = np.clip(step, 2.9, 12).astype(np.float32)
    # A hand is never quite even.
    h, w = solid.shape
    rng = np.random.default_rng(seed)
    wob = cv2.resize(rng.normal(0, 1, (h // 48 + 2, w // 48 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = 0.05 * wob
    dx, dy = dx * np.cos(t) - dy * np.sin(t), dx * np.sin(t) + dy * np.cos(t)
    c1, s1 = phases(dx, dy, step, seg, rel, seed)
    tones = []
    for v in (p['A'], p['B']):
        v = v / (1 + 0.35 * v)                       # shoulders, not clipping
        v = np.power(v, gamma)
        # Light against dark, near and far: the eye reads the plate by it.
        v = v + punch * (v - within(v, solid, 14.0)) + 0.5 * punch * (v - within(v, solid, 3.0))
        v = np.clip((v - black) / (1 - black), 0, None)
        tones.append(np.clip(v, 0, 1))
    # Things in front stand out: what is just behind an edge goes dark.
    back = cv2.dilate(-rel - (1 - solid) * 1e3, np.ones((3, 3)), iterations=3) + rel
    halo = soft((np.clip((back - 0.03) * 12, 0, 1) * solid).astype(np.float32), 0.8)
    tones = [v * (1 - 0.85 * halo) for v in tones]
    q, stops = strokes.trace(c1, s1, seg)
    x, y = q[:, 0], q[:, 1]
    wide = strokes.at(step, x, y)
    q, wide = strokes.burin(q, stops, [strokes.at(v, x, y) for v in tones], wide)
    parts = [np.column_stack([q] + wide)]
    ends = [stops]
    axes = strokes_dense(p['axes'], p['stops']) if 'axes' in p else None
    if axes:
        # Single cuts bring their light; what stands before them hides them.
        a, stops = axes
        x, y = a[:, 0], a[:, 1]
        inside = (x > 0) & (y > 0) & (x < w - 1) & (y < h - 1)
        there = strokes.at(np.where(solid > 0, z, 1e4), x, y)
        clear = inside & (a[:, 3] < there)
        r = [np.where(clear, a[:, 2] * a[:, c], 0) for c in (4, 5)]
        parts.append(np.column_stack([a[:, :2]] + r))
        ends.append(stops + len(q))
    pts, stops = strokes.split(np.concatenate(parts).astype(np.float32), np.concatenate(ends))
    # The shape that hides what is behind it.
    body = cv2.morphologyEx((solid * 255).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3)))
    rings = [cv2.approxPolyDP(r, 0.7, True) for r in cv2.findContours(body, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)[0] if cv2.contourArea(r) > 6]
    return strokes.pack(file, (h, w), int(p['top']), int(p['tall']), pts, stops, rings)


def strokes_dense(a, stops):
    """Axes with a point at least every 3 px."""
    out, ends, n, i = [], [], 0, 0
    for j in stops:
        q = a[i:j]
        i = j
        if q[:, 0].max() < 0 or q[:, 1].max() < 0:
            continue
        far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(q[:, 0]), np.diff(q[:, 1])))])
        m = max(3, int(far[-1] / 3) + 1)
        u = np.linspace(0, far[-1], m)
        out.append(np.column_stack([np.interp(u, far, q[:, c]) for c in range(q.shape[1])]))
        n += m
        ends.append(n)
    return (np.concatenate(out), np.array(ends)) if out else None
