# Michael Susha aka Pirog, 2026
# From phases to strokes: every line of a plate as a curve that knows how wide
# it is in either light, and the file of them the app cuts at any size.
import struct, zlib, math
import numpy as np
import cv2
from numba import njit

UNIT = 8            # steps in a px for places
FINE = 40           # and for half widths


@njit(cache=True)
def crossings(re, im, seg):
    """Marching squares on the middles of the lines: im = 0 where re > 0. Each
    segment joins two grid edges, numbered 2 * i for the one to the right of
    pixel i and 2 * i + 1 for the one below it."""
    h, w = re.shape
    out = np.empty((h * w // 2, 2), np.int64)
    n = 0
    e = np.empty(4, np.int64)
    for y in range(h - 1):
        for x in range(w - 1):
            s = seg[y, x]
            if s == 0 or seg[y, x + 1] != s or seg[y + 1, x] != s or seg[y + 1, x + 1] != s:
                continue
            i, k = y * w + x, 0
            for (ay, ax, by, bx, q) in ((y, x, y, x + 1, 2 * i), (y, x, y + 1, x, 2 * i + 1), (y, x + 1, y + 1, x + 1, 2 * (i + 1) + 1), (y + 1, x, y + 1, x + 1, 2 * (i + w))):
                if (im[ay, ax] > 0) != (im[by, bx] > 0) and re[ay, ax] + re[by, bx] > 0:
                    e[k] = q
                    k += 1
            if k == 2 and n < len(out):
                out[n, 0], out[n, 1] = e[0], e[1]
                n += 1
    return out[:n]


@njit(cache=True)
def chain(ends, count):
    """Segments joined end to end: the edges in order, and where each run ends."""
    link = np.full((count, 2), -1, np.int64)
    for s in range(len(ends)):
        for q in ends[s]:
            if link[q, 0] < 0:
                link[q, 0] = s
            elif link[q, 1] < 0:
                link[q, 1] = s
    used = np.zeros(len(ends), np.uint8)
    order = np.empty(len(ends) * 2 + 2, np.int64)
    stops = np.empty(len(ends) + 1, np.int64)
    n = m = 0
    for loops in (0, 1):
        for s0 in range(len(ends)):
            if used[s0]:
                continue
            start = -1
            for q in ends[s0]:
                if link[q, 1] < 0 or link[q, 0] == link[q, 1]:
                    start = q
            if start < 0:
                if not loops:
                    continue
                start = ends[s0, 0]
            q, s = start, s0
            order[n] = q
            n += 1
            while s >= 0 and not used[s]:
                used[s] = 1
                q = ends[s, 1] if ends[s, 0] == q else ends[s, 0]
                order[n] = q
                n += 1
                s = link[q, 1] if link[q, 0] == s else link[q, 0]
            stops[m] = n
            m += 1
    return order[:n], stops[:m]


@njit(cache=True)
def thin(p, stops, near, slack):
    """Keeps the points a stroke cannot do without: x, y within `near` px and
    the widths within `slack` of a straight run between them."""
    keep = np.zeros(len(p), np.uint8)
    a = 0
    stack = np.empty((64, 2), np.int64)
    for b in stops:
        keep[a] = keep[b - 1] = 1
        k = 1
        stack[0, 0], stack[0, 1] = a, b - 1
        while k:
            k -= 1
            i, j = stack[k]
            if j - i < 2:
                continue
            worst, at = 0.0, i
            for m in range(i + 1, j):
                t = (m - i) / (j - i)
                e = 0.0
                for c in range(4):
                    d = abs(p[m, c] - (p[i, c] + (p[j, c] - p[i, c]) * t)) / (near if c < 2 else slack)
                    e = max(e, d)
                if e > worst:
                    worst, at = e, m
            if (worst > 1 or j - i > 60) and k < 62:
                if worst <= 1:
                    at = (i + j) // 2
                keep[at] = 1
                stack[k, 0], stack[k, 1] = i, at
                stack[k + 1, 0], stack[k + 1, 1] = at, j
                k += 2
        a = b
    return keep


def at(v, x, y):
    """`v` between its pixels."""
    h, w = v.shape
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = y.astype(np.int64), x.astype(np.int64)
    b, a = y - i, x - j
    return (v[i, j] * (1 - a) + v[i, j + 1] * a) * (1 - b) + (v[i + 1, j] * (1 - a) + v[i + 1, j + 1] * a) * b


def smooth(p, stops, rounds=2):
    """Takes the grid's jitter out of runs of points, ends held."""
    end = np.zeros(len(p), bool)
    end[np.concatenate([[0], stops[:-1]])] = end[stops - 1] = True
    for _ in range(rounds):
        q = p.copy()
        q[1:-1] = p[1:-1] * 0.5 + (p[:-2] + p[2:]) * 0.25
        q[end] = p[end]
        p = q
    return p


def trace(re, im, seg):
    h, w = re.shape
    ends = crossings(re, im, seg)
    order, stops = chain(ends, 2 * h * w)
    i, down = order // 2, order % 2
    y, x = i // w, i % w
    a, b = im[y, x], im[y + down, np.minimum(x + 1 - down, w - 1)]
    t = np.clip(a / (a - b + 1e-12), 0, 1)
    return smooth(np.stack([x + t * (1 - down), y + t * down], -1).astype(np.float32), stops), stops


def roll(a, b):
    """0 to 1, the same for the same pair."""
    n = (a.astype(np.uint32) * np.uint32(1597334677)) ^ (b.astype(np.uint32) * np.uint32(3812015801)) ^ np.uint32(2545472401)
    n = (n ^ (n >> np.uint32(16))) * np.uint32(2246822519)
    n ^= n >> np.uint32(13)
    return (n & np.uint32(0xffffff)).astype(np.float32) / 16777215


def sway(at, row, seed):
    """Smooth noise along each line, -1 to 1."""
    n = np.floor(at)
    k = at - n
    k = k * k * (3 - 2 * k)
    n = n.astype(np.int64)
    return (roll(n, row + seed) * (1 - k) + roll(n + 1, row + seed) * k) * 2 - 1


def burin(q, stops, tones, step, cell=5.0):
    """Lines as a burin leaves them (the renderer's `view_strokes` is the same
    law): strokes that begin as a point, swell and run out, none beside its
    neighbour's ends. The darker, the thinner and the shorter they are, and one
    after another they are left out. Gives the lines, a hand's sway in them, and
    their half widths in each of `tones`."""
    row = np.repeat(np.arange(len(stops)), np.diff(np.concatenate([[0], stops])))
    go = np.zeros_like(q)
    go[1:] = q[1:] - q[:-1]
    first = np.concatenate([[0], stops[:-1]])
    go[first] = 0
    gone = np.cumsum(np.hypot(go[:, 0], go[:, 1]).astype(np.float64))
    gone -= gone[first][row]
    at = gone / (step * cell) + 256 * roll(row, row * 0 + 11)
    n = np.floor(at)
    ahead = np.roll(go, -1, 0)
    ahead[stops - 1] = go[stops - 1]
    way = go + ahead
    way /= np.hypot(way[:, 0], way[:, 1])[:, None] + 1e-6
    q = q + np.stack([-way[:, 1], way[:, 0]], -1) * (sway(at, row, 3) * step * 0.2)[:, None]
    long = step * cell
    out = []
    for tone in tones:
        whole, reach, who = np.ones_like(tone), np.full_like(tone, -9.0), n - 1
        for i in range(-2, 3):
            joint = (n + i).astype(np.int64)
            to = joint + 0.55 * (roll(joint, row) - 0.5) - at
            near = (to <= 0) & (to > reach)
            reach, who = np.where(near, to, reach), np.where(near, joint, who)
            rank = np.choose(joint % 4, (0.47, 0.20, 0.31, 0.20))
            open_ = np.clip((rank + 0.10 * (roll(joint + 57, row + 101) - 0.5) - tone) * 16, 0, 1)
            gap = (0.11 - 0.08 * np.clip(tone * 2.4, 0, 1)) * long
            point = np.clip((np.abs(to) * long - gap) / np.clip(rank * 2.6 * long, 3, 26), 0, 1)
            whole *= 1 - open_ + open_ * np.sqrt(point * (2 - point))
        own = roll(who.astype(np.int64) + 23, row + 211)
        whole *= np.clip((tone - own * 0.17) / 0.028 + 0.5, 0, 1)
        press = (1 + 0.22 * sway(at * 0.5, row, 7)) * (0.85 + 0.27 * own)
        dark = step * (0.065 + 0.37 * tone) * press
        light = step * (0.25 + 0.42 * (tone - 0.5)) * (1 + 0.10 * sway(at, row, 9))
        k = np.clip((tone - 0.42) / 0.08, 0, 1)
        out.append((dark * (1 - k) + light * k) * whole)
    return q, out


def split(p, stops):
    """Runs without the parts that show in neither light, each a list of points."""
    seen = (p[:, 2] > 0.09) | (p[:, 3] > 0.09)
    seen |= np.roll(seen, 1) | np.roll(seen, -1)
    first = np.zeros(len(p), bool)
    first[np.concatenate([[0], stops[:-1]])] = True
    begin = seen & (first | ~np.roll(seen, 1))
    group = np.cumsum(begin)[seen]
    q = p[seen]
    cuts = np.flatnonzero(np.diff(group)) + 1
    s = np.concatenate([cuts, [len(q)]]) if len(q) else np.zeros(0, int)
    size = np.diff(np.concatenate([[0], s]))
    good = np.repeat(size >= 3, size)
    size = size[size >= 3]
    return q[good], np.cumsum(size)


def pack(file, size, top, tall, p, stops, outline):
    """The plate: b'BURN', version, width and height, where its top is on a sheet
    `tall` px high; then deflated: the outline's
    rings (points as i16) and the strokes: their lengths, then x, y as steps
    from the point before, then both half widths, each its own run of bytes."""
    keep = thin(p.astype(np.float64), stops.astype(np.int64), 0.16, 0.11).astype(bool)
    size_of = np.add.reduceat(keep, np.concatenate([[0], stops[:-1]])).astype(np.uint16)
    p = p[keep]
    xy = np.rint(p[:, :2] * UNIT).astype(np.int32)
    first = np.zeros(len(p), bool)
    first[np.concatenate([[0], np.cumsum(size_of)[:-1]])] = True
    step = np.diff(xy, axis=0, prepend=np.zeros((1, 2), np.int32))
    wide = np.clip(np.rint(p[:, 2:] * FINE), 0, 255).astype(np.uint8)
    small = lambda v: v.astype('<i2').view(np.uint8).reshape(-1, 2).T.tobytes()
    rings = [r.reshape(-1, 2) for r in outline]
    body = struct.pack('<III', len(size_of), len(p), len(rings))
    body += np.array([len(r) for r in rings], '<u4').tobytes() + b''.join((r * UNIT).astype('<i2').tobytes() for r in rings)
    body += size_of.astype('<u2').tobytes() + small(step[:, 0]) + small(step[:, 1]) + wide[:, 0].tobytes() + wide[:, 1].tobytes()
    data = b'BURN' + struct.pack('<HHHHH', 2, size[1], size[0], top, tall) + zlib.compress(body, 9)
    open(file, 'wb').write(data)
    return dict(strokes=len(size_of), points=len(p), rings=len(rings), kb=len(data) // 1024)


def unpack(file):
    d = open(file, 'rb').read()
    _, w, h, top, tall = struct.unpack('<HHHHH', d[4:14])
    b = zlib.decompress(d[14:])
    n, m, k = struct.unpack('<III', b[:12])
    o = 12
    sizes = np.frombuffer(b, '<u4', k, o); o += 4 * k
    rings = []
    for s in sizes:
        rings.append(np.frombuffer(b, '<i2', 2 * s, o).reshape(-1, 2) / UNIT); o += 4 * int(s)
    length = np.frombuffer(b, '<u2', n, o); o += 2 * n
    axis = []
    for _ in range(2):
        v = np.frombuffer(b, np.uint8, 2 * m, o).reshape(2, -1).T.copy().view('<i2').ravel(); o += 2 * m
        axis.append(np.cumsum(v.astype(np.int64)).astype(np.int16))
    wide = np.frombuffer(b, np.uint8, 2 * m, o).reshape(2, -1).T / FINE
    return (h, w, top, tall), np.column_stack([np.stack(axis, -1) / UNIT, wide]), np.cumsum(length), rings


@njit(cache=True)
def cutter(img, p, stops, mix, s):
    h, w = img.shape
    a = 0
    for b in stops:
        for i in range(a, b - 1):
            x0, y0, x1, y1 = p[i, 0] * s, p[i, 1] * s, p[i + 1, 0] * s, p[i + 1, 1] * s
            r0 = (p[i, 2] * (1 - mix) + p[i, 3] * mix) * s
            r1 = (p[i + 1, 2] * (1 - mix) + p[i + 1, 3] * mix) * s
            r = max(r0, r1) + 1
            dx, dy = x1 - x0, y1 - y0
            l = dx * dx + dy * dy + 1e-9
            for y in range(max(0, int(min(y0, y1) - r)), min(h, int(max(y0, y1) + r) + 2)):
                for x in range(max(0, int(min(x0, x1) - r)), min(w, int(max(x0, x1) + r) + 2)):
                    t = ((x - x0) * dx + (y - y0) * dy) / l
                    t = min(1.0, max(0.0, t))
                    d = math.hypot(x - x0 - t * dx, y - y0 - t * dy)
                    wide = r0 + (r1 - r0) * t
                    c = min(1.0, max(0.0, wide - d + 0.5)) * min(1.0, wide * 2.2)
                    if c > img[y, x]:
                        img[y, x] = c
        a = b


def proof(file, mix=0.4, scale=1.0):
    """Light and mask of a plate as the app would cut it at `scale`."""
    (h, w, top, tall), p, stops, rings = unpack(file)
    p[:, 1] += top
    rings = [r + (0, top) for r in rings]
    img = np.zeros((round(tall * scale), round(w * scale)), np.float64)
    cutter(img, p.astype(np.float64), stops.astype(np.int64), mix, scale)
    mask = np.zeros(img.shape, np.uint8)
    cv2.fillPoly(mask, [np.rint(r * scale * 16).astype(np.int32) for r in rings], 255, cv2.LINE_AA, 4)
    return img, np.maximum(mask / 255.0, img)
