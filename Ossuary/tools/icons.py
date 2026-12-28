# Michael Susha aka Pirog, 2026
# The small signs of the interface as a smith would cut them: flat, in the color
# they are given, every stroke flared at its ends. 24 px squares.
import math
from ink import line


def blade(a, b, wide=2.3, flare=4.4, tail=None):
    """A stroke from `a` to `b` that opens out at its ends (`tail`: at its start)."""
    (x0, y0), (x1, y1) = a, b
    long = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / long, (y1 - y0) / long
    at = lambda u, v: (x0 + ux * u - uy * v, y0 + uy * u + ux * v)
    w, f, g = wide / 2, flare / 2, (flare if tail is None else tail) / 2
    k = min(3.0, long * 0.35)
    half = lambda s: [at(0, g * s), at(k * 0.45, (g + w) * 0.5 * s * 0.92), at(k, w * s), at(long - k, w * s), at(long - k * 0.45, (f + w) * 0.5 * s * 0.92), at(long, f * s)]
    return line(half(1) + [at(long + 0.0, 0)] + half(-1)[::-1] + [at(0, 0)])


def frame(x, y, w, h, t=2.2, c=2.0):
    """An iron frame, its corners cut."""
    o = [(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c), (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)]
    i = [(x + t, y + t), (x + t, y + h - t), (x + w - t, y + h - t), (x + w - t, y + t)]
    return line(o) + line(i)


def ring(x, y, r, q):
    c = lambda r, s: f'M{x - r} {y}A{r} {r} 0 1 {s} {x + r} {y}A{r} {r} 0 1 {s} {x - r} {y}Z'
    return c(r, 1) + c(q, 0)


def dart(x, y, turn, s=1.0):
    """An arrowhead with a hollow back, its point at x, y."""
    a = math.radians(turn)
    return line([(x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s) for u, v in ((0, 0), (-9, 5.6), (-6.2, 0), (-9, -5.6))])


def gear(n=8, r=10.6, q=7.6):
    pts = []
    for i in range(n):
        for k, d in ((-0.30, q), (-0.21, r), (0.21, r), (0.30, q)):
            a = (i + k) / n * math.tau
            pts.append((12 + d * math.sin(a), 12 - d * math.cos(a)))
    return line(pts) + 'M' + ring(12, 12, 1, 3.6).split('M')[2]


stack = lambda y: line([(12, y - 5), (22, y), (12, y + 5), (2, y)])
under = lambda y: line([(2, y), (12, y + 5), (22, y), (22, y + 2.6), (12, y + 7.6), (2, y + 2.6)])
# Shapes run clockwise, holes the other way.
ICONS = {
    'plus': blade((12, 2.5), (12, 21.5), 2.6, 6) + blade((2.5, 12), (21.5, 12), 2.6, 6),
    'close': blade((4, 4), (20, 20), 2.6, 5.4) + blade((20, 4), (4, 20), 2.6, 5.4),
    'min': blade((3, 12), (21, 12), 2.8, 6),
    'max': frame(3.5, 3.5, 17, 17, 2.6, 3),
    'restore': frame(2.5, 7, 14.5, 14.5, 2.4, 2.4) + line([(7.5, 5), (7.5, 2.5), (19, 2.5), (21.5, 5), (21.5, 16.5), (19, 16.5), (19, 5)]),
    'clock': line([(4, 2), (20, 2), (20, 5), (4, 5)]) + line([(4, 19), (20, 19), (20, 22), (4, 22)]) + line([(5.5, 6), (18.5, 6), (13.4, 12), (18.5, 18), (5.5, 18), (10.6, 12)]) + line([(8.8, 16.6), (15.2, 16.6), (12, 13.4)]),
    'layers': stack(7.4) + under(12.2) + under(16.2),
    'sidebar': frame(2, 3.5, 20, 17, 2.2, 3) + line([(6, 7.5), (9.6, 7.5), (9.6, 16.5), (6, 16.5)]),
    'settings': gear(),
    'monitor': frame(2, 3, 20, 13.5, 2.2, 2.6) + line([(10.4, 16.5), (13.6, 16.5), (14.6, 19), (18, 19.4), (18, 21.8), (6, 21.8), (6, 19.4), (9.4, 19)]),
    'server': frame(2.5, 3, 19, 8, 2, 2) + frame(2.5, 13, 19, 8, 2, 2) + line([(6.4, 6), (9, 6), (9, 8), (6.4, 8)]) + line([(6.4, 16), (9, 16), (9, 18), (6.4, 18)]),
    'chevron-down': dart(12, 18.5, 90, 1.35),
    'chevron-right': dart(18.5, 12, 0, 1.35),
    'pin': line([(12.2, 2.4), (21.6, 11.8), (18.6, 12.6), (14.4, 16.6), (13.8, 20.4), (3.6, 10.2), (7.4, 9.6), (11.4, 5.4)]) + line([(7.6, 14.6), (9.4, 16.4), (2, 22)]),
    'pin-off': line([(12.2, 2.4), (21.6, 11.8), (18.6, 12.6), (14.4, 16.6), (13.8, 20.4), (3.6, 10.2), (7.4, 9.6), (11.4, 5.4)]) + line([(3.6, 1.6), (22.4, 20.4), (20.4, 22.4), (1.6, 3.6)]),
    'branch': blade((6.5, 22), (6.5, 6), 2.4, 2.4, 5) + dart(6.5, 1.6, -90, 0.8) + blade((7, 15.5), (15.6, 8.6), 2.4, 2.4, 2.4) + dart(19.6, 5.2, -39, 0.8),
    'check': line([(2.4, 12.4), (5.8, 9.6), (9.8, 14.6), (18.6, 3.6), (22, 5.8), (10.2, 20.8)]),
    'file': line([(4, 2), (14.6, 2), (20, 7.4), (20, 22), (17.4, 20.8), (14.7, 22), (12, 20.8), (9.3, 22), (6.6, 20.8), (4, 22)]) + line([(7, 8.4), (7, 10.6), (13, 10.6), (13, 8.4)]) + line([(7, 13.4), (7, 15.6), (17, 15.6), (17, 13.4)]),
    'search': ring(9.8, 9.8, 7.8, 5.0) + blade((14.6, 14.6), (21.4, 21.4), 3.0, 5.4, 3),
    'zoom': dart(21.5, 2.5, -45, 0.95) + dart(2.5, 21.5, 135, 0.95) + blade((14.5, 9.5), (9.5, 14.5), 2.4, 2.4),
    'unzoom': dart(13.2, 10.8, 135, 0.95) + dart(10.8, 13.2, -45, 0.95) + blade((18, 6), (21, 3), 2.4, 4.4, 2.4) + blade((6, 18), (3, 21), 2.4, 4.4, 2.4),
    'split-right': frame(2, 3.5, 20, 17, 2.2, 3) + line([(10.9, 5), (13.1, 5), (13.1, 19), (10.9, 19)]),
    'split-down': frame(2, 3.5, 20, 17, 2.2, 3) + line([(3.5, 10.9), (20.5, 10.9), (20.5, 13.1), (3.5, 13.1)]),
    'quill': line([(21.6, 2.4), (20.4, 9.4), (13.6, 15.4), (8.2, 16.2), (4.2, 21.6), (2.6, 21.2), (7.4, 14.6), (8.6, 9.4), (14.6, 3.6)]) + line([(16.6, 7.0), (10.4, 13.0), (11.2, 13.8), (17.4, 7.8)]),
    'expand': dart(12, 12, 0, 1.1) + dart(21, 12, 0, 1.1),
}


def write(folder):
    for name, d in ICONS.items():
        with open(f'{folder}/{name}.svg', 'w', encoding='utf8', newline='\n') as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="currentColor" d="{d}"/></svg>')
