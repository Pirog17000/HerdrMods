# Michael Susha aka Pirog, 2026
# Forged frames, spikes, ribbons, chains and scratches as plain svg paths: flat
# facets toned by how they face the lamp, up left, and held by an ink line.
# All sizes are px, y goes down; polygons run clockwise.
import math, random

INK = '#0c0806'
METAL = {
    'bronze': ('#120a06', '#3a2214', '#6f4627', '#a8733f', '#e3b878'),
    'steel': ('#0e1010', '#292c2a', '#555851', '#8a8b7e', '#d0cdb6'),
    'rust': ('#110906', '#33180d', '#643018', '#96522a', '#cc8a55'),
    'age': ('#14110c', '#2b2720', '#474238', '#686153', '#978c79'),
    'iron': ('#0a0908', '#1c1815', '#352d27', '#5d5046', '#a08d7a'),
    'silver': ('#121116', '#35323d', '#6a6674', '#a29dac', '#e8e3ec'),
    'brass': ('#140d05', '#46300f', '#80601f', '#b8923c', '#f0d68a'),
    'bone': ('#24140b', '#5d3f25', '#9a7a4f', '#cdb483', '#f0e2b8'),
    'old bone': ('#160d09', '#3c2617', '#6b4b2e', '#94744a', '#bfa376'),
}


def mix(a, b, k):
    p = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    q = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * k):02x}' for x, y in zip(p, q))


def tone(metal, v):
    stops = METAL[metal]
    v = min(max(v, 0), 1) * (len(stops) - 1)
    i = min(int(v), len(stops) - 2)
    return mix(stops[i], stops[i + 1], v - i)


def line(points, closed=True):
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in points) + ('Z' if closed else '')


def smooth(points, closed=False):
    n = len(points)
    at = (lambda i: points[i % n]) if closed else (lambda i: points[min(max(i, 0), n - 1)])
    d = f'M{points[0][0]:.2f} {points[0][1]:.2f}'
    for i in range(n if closed else n - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += f'C{b[0] + (c[0] - a[0]) / 6:.2f} {b[1] + (c[1] - a[1]) / 6:.2f} {c[0] - (e[0] - b[0]) / 6:.2f} {c[1] - (e[1] - b[1]) / 6:.2f} {c[0]:.2f} {c[1]:.2f}'
    return d + ('Z' if closed else '')


def path(d, fill='none', stroke=None, width=1.0, alpha=1.0, more=''):
    s = f' stroke="{stroke}" stroke-width="{width:.2f}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ''
    o = f' opacity="{alpha:.2f}"' if alpha < 1 else ''
    return f'<path d="{d}" fill="{fill}"{s}{o}{more}/>'


def put(x, y, body, size=1.0, turn=0.0, flip=False):
    move = f'translate({x:.2f} {y:.2f})' + (f' rotate({turn:.1f})' if turn else '') + (f' scale({-size if flip else size:.3f} {size:.3f})' if size != 1 or flip else '')
    return f'<g transform="{move}">{body}</g>'


def svg(w, h, body, defs='', left=0, top=0):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{left} {top} {w} {h}">' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>'


def fade(name, stops, x1=0, y1=0, x2=0, y2=1):
    inner = ''.join(f'<stop offset="{p}" stop-color="{c}" stop-opacity="{a}"/>' for p, c, a in stops)
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{inner}</linearGradient>'


# ---- outlines ----

def box(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def cut(x, y, w, h, c):
    return [(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c), (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)]


def heater(w, h):
    """A shield around 0, 0: dipped at the top, hollow shoulders, a point below."""
    a, b = w / 2, h / 2
    right = [(0, -b), (a * 0.36, -b * 0.90), (a * 0.72, -b), (a, -b * 0.74), (a * 0.88, -b * 0.30), (a * 0.97, b * 0.14), (a * 0.78, b * 0.55), (a * 0.42, b * 0.85), (0, b)]
    return right + [(-x, y) for x, y in right[-2:0:-1]]


def inset(poly, d):
    n, out = len(poly), []
    for i in range(n):
        (px, py), (cx, cy), (qx, qy) = poly[i - 1], poly[i], poly[(i + 1) % n]
        la, lb = math.hypot(cx - px, cy - py), math.hypot(qx - cx, qy - cy)
        na, nb = (-(cy - py) / la, (cx - px) / la), (-(qy - cy) / lb, (qx - cx) / lb)
        mx, my = na[0] + nb[0], na[1] + nb[1]
        k = max(mx * na[0] + my * na[1], 0.35)
        out.append((cx + mx * d / k, cy + my * d / k))
    return out


# ---- iron ----

def blob(x, y, r, rng, flat=1.0, turn=0.0):
    n = rng.randint(6, 9)
    pts = []
    for i in range(n):
        a, q = i / n * math.tau, r * rng.uniform(0.55, 1.2)
        u, v = q * math.cos(a), q * math.sin(a) * flat
        pts.append((x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)))
    return smooth(pts, True)


def forged(poly, steps, metal, rng, wear=1.0, edge=1.3, seam=0.55, open_=()):
    """A frame along `poly`: rings, each [how far in, how high]. The facets
    between them are toned by the way they lean; ridges are rubbed bright.
    Sides listed in `open_` are left out, where a strip runs on."""
    rings = [inset(poly, d) for d, _ in steps]
    n, out, nicks = len(poly), [], []
    if edge:
        out.append(path(line(rings[0]), stroke=INK, width=edge * 2))
    for r in range(len(steps) - 1):
        (d0, z0), (d1, z1) = steps[r], steps[r + 1]
        wide = d1 - d0
        slope = (z1 - z0) / max(wide, 0.01)
        lean = slope / math.hypot(1, slope)
        for i in range(n):
            if i in open_:
                continue
            j = (i + 1) % n
            a, b, c, d = rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]
            dx, dy = b[0] - a[0], b[1] - a[1]
            long = math.hypot(dx, dy)
            if long < 0.01:
                continue
            ox, oy = dy / long, -dx / long
            v = 0.46 + 0.46 * lean * (ox * -0.55 + oy * -0.83)
            fill = tone(metal, v)
            out.append(path(line([a, b, c, d]), fill, fill, 0.25))
            # Along a long side the hammer left darker and lighter lengths.
            for _ in range(int(long * wide * 0.012 * wear) + (rng.random() < 0.5 * wear)):
                k, m = rng.random(), rng.uniform(0.2, 0.8)
                x = a[0] + dx * k + (d[0] - a[0]) * m
                y = a[1] + dy * k + (d[1] - a[1]) * m
                q = min(wide * 0.55, 3.2) * rng.uniform(0.5, 1.1)
                shade = tone(metal, v + rng.choice((-0.22, -0.16, 0.10)))
                nicks.append(path(blob(x, y, q * 1.8, rng, min(1.0, 0.45), math.atan2(dy, dx)), shade, alpha=0.75))
    out += nicks
    for r, ((d0, z0), ring) in enumerate(zip(steps, rings)):
        if r == 0:
            continue
        before = z0 - steps[r - 1][1]
        after = (steps[r + 1][1] - z0) if r + 1 < len(steps) else 0
        ridge = before > after
        for i in range(n):
            if i in open_:
                continue
            a, b = ring[i], ring[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            long = math.hypot(dx, dy)
            if not ridge:
                out.append(path(line([a, b], False), stroke=INK, width=seam, alpha=0.85))
                continue
            facing = (dy * -0.55 - dx * -0.83) / max(long, 0.01)
            out.append(path(line([a, b], False), stroke=tone(metal, 0.74 + 0.2 * facing), width=seam * 0.8, alpha=0.7))
            for _ in range(int(long * 0.05 * wear)):
                k, q = rng.random(), rng.uniform(1.5, 6)
                e = min(1, k + q / long)
                lift = rng.uniform(0.3, 0.75)
                m = (a[0] + dx * (k + e) / 2 - dy / long * lift, a[1] + dy * (k + e) / 2 + dx / long * lift)
                out.append(path(line([(a[0] + dx * k, a[1] + dy * k), (a[0] + dx * e, a[1] + dy * e), m]), tone(metal, 1.0), alpha=0.8))
    return ''.join(out)


def spike(x, y, turn, long, wide, metal, tip=None):
    """Its foot at x, y, pointing `turn` degrees; `tip` is what it was dipped in."""
    f = wide / 2
    a, b = (0.80, 0.30) if -45 <= ((turn + 180) % 360) - 180 <= 135 else (0.34, 0.76)
    body = path(line([(0, -f), (long, 0), (0, f)]), INK, INK, 1.7)
    body += path(line([(0, -f), (long, 0), (0, 0)]), tone(metal, a)) + path(line([(0, f), (long, 0), (0, 0)]), tone(metal, b))
    if tip:
        k = 0.45
        body += path(line([(long * k, -f * (1 - k)), (long, 0), (long * k, f * (1 - k)), (long * (k + 0.12), 0)]), tip, alpha=0.85)
    return put(x, y, body, turn=turn)


def rivet(x, y, r, metal='bronze'):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r + 0.6:.2f}" fill="{INK}"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{tone(metal, 0.36)}"/>'
            f'<circle cx="{x - r * 0.25:.2f}" cy="{y - r * 0.3:.2f}" r="{r * 0.58:.2f}" fill="{tone(metal, 0.68)}"/><circle cx="{x - r * 0.38:.2f}" cy="{y - r * 0.42:.2f}" r="{r * 0.24:.2f}" fill="{tone(metal, 1)}"/>')


def chain(points, link, metal='iron'):
    """Links along a smooth line, face on and edge on by turns."""
    dense = []
    n = len(points)
    for i in range(n - 1):
        a, b, c, e = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, n - 1)]
        for s in range(24):
            t = s / 24
            dense.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    dense.append(points[-1])
    out, over, gone, want, k = [], [], 0.0, 0.0, 0
    for p, q in zip(dense, dense[1:]):
        step = math.hypot(q[0] - p[0], q[1] - p[1])
        while gone + step >= want and step > 0:
            t = (want - gone) / step
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            turn = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            r = link * 0.62
            if k % 2 == 0:
                e = f'<ellipse rx="{r:.2f}" ry="{r * 0.62:.2f}" fill="none" stroke='
                out.append(put(x, y, f'{e}"{INK}" stroke-width="{link * 0.44:.2f}"/>{e}"{tone(metal, 0.52)}" stroke-width="{link * 0.24:.2f}"/>'
                               + path(f'M{-r:.2f} 0A{r:.2f} {r * 0.62:.2f} 0 0 1 {r * 0.3:.2f} {-r * 0.6:.2f}', stroke=tone(metal, 0.92), width=link * 0.10), turn=turn))
            else:
                over.append(put(x, y, path(line([(-r, 0), (r, 0)], False), stroke=INK, width=link * 0.46) + path(line([(-r, 0), (r, 0)], False), stroke=tone(metal, 0.42), width=link * 0.26)
                                + path(line([(-r * 0.7, -link * 0.05), (r * 0.5, -link * 0.05)], False), stroke=tone(metal, 0.85), width=link * 0.08), turn=turn))
            k += 1
            want += link * 0.86
        gone += step
    return ''.join(out + over)


# ---- cloth ----

PARCHMENT = ('#2b1d10', '#5a4226', '#8e7146', '#b99a66', '#dcc391')


def ribbon(w, h, sag, rng, tail=26, tones=PARCHMENT):
    """A banner around 0, 0, its middle `sag` lower than its ends, tails folded
    behind and forked."""
    deep, dark, mid, base, light = tones
    a = w / 2
    y = lambda x: sag * (1 - (x / a) ** 2) - sag / 2
    out = ''
    for s in (-1, 1):
        x0, x1 = s * (a - 13), s * (a + tail)
        t0, drop = y(a - 13), h * 0.36
        top = [(x0, t0 + drop), (s * (a + tail * 0.4), t0 + drop - 4), (x1, t0 + drop - 7)]
        low = [(s * (a + tail * 0.66), t0 + drop + h * 0.40), (x1 + s * 3, t0 + drop + h - 5), (s * (a + tail * 0.4), t0 + drop + h - 1), (x0, t0 + drop + h + 2)]
        d = line(top + low)
        out += path(d, mid, INK, 2.2) + path(line([top[0], top[1], low[2], low[3]]), dark, alpha=0.75)
        for _ in range(3):
            q, v = rng.uniform(0.35, 0.9), rng.uniform(0.2, 0.8)
            out += path(line([(s * (a + tail * q), t0 + drop + h * v - 3), (s * (a + tail * q - 9), t0 + drop + h * v - 1)], False), stroke=dark, width=0.6, alpha=0.8)
        # The fold between: the shadowed inside of the turn.
        out += path(line([(s * a, y(a)), (s * a, y(a) + h), (x0, t0 + drop + h + 2), (x0, t0 + drop)]), deep, INK, 1.4)
    xs = [-a + w * i / 40 for i in range(41)]
    ragged = lambda: rng.uniform(-0.5, 0.5) + (rng.uniform(1.0, 2.4) if rng.random() < 0.10 else 0)
    top, low = [(x, y(x) + ragged()) for x in xs], [(x, y(x) + h - ragged()) for x in xs]
    out += path(line(top + low[::-1]), base, INK, 2.2)
    out += path(line([(x, p + 1.1) for x, p in top[1:-1]], False), stroke=light, width=0.9, alpha=0.9)
    out += path(line([(x, p - 1.2) for x, p in low[1:-1]], False), stroke=mid, width=1.4, alpha=0.8)
    for s in (-1, 1):
        for i, (reach, al) in enumerate(((0.16, 0.35), (0.10, 0.45), (0.045, 0.5))):
            e = s * (a - w * reach)
            out += path(line([(s * a, y(a) + 1), (e, y(e) + 1), (e - s * 5, y(e) + h - 1), (s * a, y(a) + h - 1)]), mid if i < 2 else dark, alpha=al)
    for _ in range(int(w / 7)):
        x, v, q = rng.uniform(-a + 4, a - 4), rng.uniform(0.12, 0.88), rng.uniform(1.5, 8)
        out += path(line([(x, y(x) + h * v), (x + q, y(x) + h * v + rng.uniform(-1.5, 1.5))], False), stroke=rng.choice((mid, mid, light, dark)), width=rng.uniform(0.3, 0.8), alpha=0.55)
    return out


# ---- age ----

def worn(x, y, w, h, rng, much=1.0, light='#4a4136', dark='#000000'):
    """Blots, scratches and cracks over a rectangle."""
    out = []
    for _ in range(int(w * h / 900 * much)):
        q = rng.uniform(2, 11) * rng.uniform(0.5, 1.3)
        out.append(path(blob(x + rng.random() * w, y + rng.random() * h, q, rng, rng.uniform(0.35, 0.9), rng.uniform(0, 3)), rng.choice((light, dark, dark)), alpha=rng.uniform(0.05, 0.2)))
    for _ in range(int(w * h / 700 * much)):
        a, q = rng.gauss(-0.5, 0.35), rng.uniform(4, 26)
        px, py = x + rng.random() * w, y + rng.random() * h
        out.append(path(line([(px, py), (px + q * math.cos(a) * 0.5 + rng.uniform(-1, 1), py + q * math.sin(a) * 0.5), (px + q * math.cos(a), py + q * math.sin(a))], False), stroke=rng.choice((light, light, dark)), width=rng.uniform(0.25, 0.7), alpha=rng.uniform(0.2, 0.55)))
    return ''.join(out)


def crack(x, y, turn, long, rng, wide=1.2):
    pts, a = [(x, y)], turn
    while long > 0:
        q = rng.uniform(4, 13)
        a += rng.uniform(-0.6, 0.6) + (turn - a) * 0.3
        x, y, long = x + math.cos(a) * q, y + math.sin(a) * q, long - q
        pts.append((x, y))
    out = path(line([(p + 0.7, q + 0.9) for p, q in pts], False), stroke='#5a5042', width=wide * 0.6, alpha=0.45)
    n = len(pts)
    left = [(p + (1 - i / n) * wide * 0.5, q) for i, (p, q) in enumerate(pts)]
    out += path(line(left + pts[::-1]), '#050403', '#050403', 0.4)
    if n > 6:
        k = rng.randint(2, n - 3)
        out += crack(*pts[k], turn + rng.choice((-0.9, 0.9)), n * 2.6, rng, wide * 0.6)
    return out
