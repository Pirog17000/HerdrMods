# Michael Susha aka Pirog, 2026
# A skull cut from distance fields, as a map of heights, and the tracing of a
# mask into smooth curves. `model.py` lights them.
import functools, math
import numpy as np
import cv2


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def grid(lo, hi, n):
    ax = [np.linspace(lo[i], hi[i], round((hi[i] - lo[i]) * n), dtype=np.float32) for i in range(3)]
    return np.meshgrid(*ax, indexing='ij')


def ball(p, c, r):
    return (np.sqrt(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3))) - 1) * min(r)


def rod(p, a, b, r):
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    d = b - a
    h = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / float(d @ d), 0, 1)
    return np.sqrt(sum((p[i] - a[i] - d[i] * h) ** 2 for i in range(3))) - r


def heights(f, lo, hi):
    """How high the shape stands at each place, NaN beside it; row 0 is the top."""
    n = f.shape[2]
    solid = f < 0
    top = n - 1 - np.argmax(solid[:, :, ::-1], axis=2)
    hit = solid.any(axis=2)
    i, j = np.indices(top.shape)
    a, b = f[i, j, top], f[i, j, np.minimum(top + 1, n - 1)]
    z = top + np.where(b > a, -a / np.maximum(b - a, 1e-6), 0)
    z = lo[2] + z / (n - 1) * (hi[2] - lo[2])
    return np.where(hit, z, np.nan).T[::-1]


@functools.lru_cache(None)
def skull(jaw=True, n=96):
    lo, hi = (-0.80, -1.12 if jaw else -0.80, -0.2), (0.80, 0.92, 1.0)
    p = grid(lo, hi, n)
    x, y, z = p
    s = (np.abs(x), y, z)
    f = ball(p, (0, 0.30, 0.02), (0.60, 0.53, 0.72))
    f = smin(f, ball(p, (0, 0.14, 0.40), (0.47, 0.34, 0.40)), 0.14)
    f = smin(f, ball(p, (0, -0.24, 0.30), (0.47, 0.34, 0.42)), 0.12)
    f = smax(f, -ball(s, (0.80, 0.06, 0.52), (0.26, 0.30, 0.36)), 0.12)
    f = smin(f, rod(s, (0.10, 0.00, 0.82), (0.42, 0.07, 0.64), 0.075), 0.08)
    f = smin(f, rod(s, (0.24, -0.34, 0.70), (0.48, -0.20, 0.42), 0.085), 0.09)
    f = smin(f, ball(p, (0, -0.44, 0.47), (0.29, 0.22, 0.32)), 0.09)
    f = smax(f, -ball(s, (0.47, -0.52, 0.62), (0.13, 0.17, 0.24)), 0.08)
    if jaw:
        f = smin(f, ball(p, (0, -0.86, 0.48), (0.27, 0.13, 0.26)), 0.07)
        f = smin(f, rod(s, (0.24, -0.86, 0.46), (0.43, -0.62, 0.22), 0.090), 0.09)
        f = smin(f, rod(s, (0.43, -0.62, 0.22), (0.46, -0.28, 0.14), 0.085), 0.08)
        f = smin(f, ball(p, (0, -0.68, 0.36), (0.29, 0.22, 0.20)), 0.03)
    c, k = math.cos(0.34), math.sin(0.34)
    ex, ey = s[0] - 0.235, y + 0.135
    eye = (ex * c + ey * k + 0.235, -ex * k + ey * c - 0.135, z)
    f = smax(f, -ball(eye, (0.235, -0.135, 0.78), (0.178, 0.140, 0.60)), 0.03)
    nose = smin(ball(s, (0.055, -0.41, 0.82), (0.060, 0.080, 0.36)), ball(p, (0, -0.31, 0.82), (0.042, 0.12, 0.36)), 0.03)
    f = smax(f, -nose, 0.015)
    for i in range(4):
        tx, tz = 0.037 + i * 0.074, 0.775 - i * i * 0.019
        f = smin(f, rod(s, (tx, -0.565, tz), (tx, -0.665, tz), 0.036), 0.010)
        if jaw:
            f = smin(f, rod(s, (tx, -0.745, tz - 0.02), (tx, -0.81, tz - 0.02), 0.033), 0.010)
    return heights(f, lo, hi), n


# ---- tracing ----

def noise(shape, cell, rng):
    small = rng.random((shape[0] // cell + 3, shape[1] // cell + 3)).astype(np.float32)
    big = cv2.resize(small, None, fx=cell, fy=cell, interpolation=cv2.INTER_CUBIC)
    return big[:shape[0], :shape[1]] - 0.5


def curves(mask, scale, at, least=12, tight=0.9):
    """The edges of a mask as one path of smooth curves, holes and all."""
    big = cv2.copyMakeBorder(mask.astype(np.uint8), 2, 2, 2, 2, cv2.BORDER_CONSTANT)
    found, _ = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in found:
        if abs(cv2.contourArea(c)) < least or len(c) < 8:
            continue
        p = c[:, 0].astype(np.float32) - 2
        k = cv2.getGaussianKernel(9, 2.0)[:, 0]
        ring = np.vstack([p[-4:], p, p[:4]])
        p = np.stack([np.convolve(ring[:, i], k, 'valid') for i in (0, 1)], 1)
        q = cv2.approxPolyDP(p[:, None].astype(np.float32), tight, True)[:, 0]
        if len(q) < 3:
            continue
        q = q * scale + np.array(at)
        m = len(q)
        d = [f'M{q[0][0]:.1f} {q[0][1]:.1f}']
        for i in range(m):
            a, b, c2, e = q[i - 1], q[i], q[(i + 1) % m], q[(i + 2) % m]
            span = np.linalg.norm(c2 - b)

            def hold(v):
                # A handle never longer than a third of the piece it bends.
                l = np.linalg.norm(v)
                return v * min(1.0, span * 0.36 / l) if l > 1e-6 else v
            u, w = b + hold((c2 - a) / 6), c2 - hold((e - b) / 6)
            d.append(f'C{u[0]:.1f} {u[1]:.1f} {w[0]:.1f} {w[1]:.1f} {c2[0]:.1f} {c2[1]:.1f}')
        out.append(''.join(d) + 'Z')
    return ''.join(out)
