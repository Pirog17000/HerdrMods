# Michael Susha aka Pirog, 2026
# The wall behind the text: old canvas gone the color of earth, creased and
# cracked. python hall.py writes its svg and the sidecar into ../home/backgrounds.
# Everything stays within a few shades of one tone, so that text reads on it.
import json, os, random
import numpy as np
import cv2
from ink import *
import relief

here = os.path.dirname(os.path.abspath(__file__))
out_dir = f'{here}/../home/backgrounds'
os.makedirs(f'{out_dir}/ossuary', exist_ok=True)
rng = random.Random(5)
nrng = np.random.default_rng(5)
W, H = 2400, 1680


def save(name, body, defs=''):
    with open(f'{out_dir}/ossuary/{name}.svg', 'w', encoding='utf8', newline='\n') as f:
        f.write(svg(W, H, body, defs))
    print(name, os.path.getsize(f'{out_dir}/ossuary/{name}.svg') // 1024, 'KB')


def cloud(cell, stretch=(1, 1), rough=0.6, octaves=5, k=2):
    """Noise that meets itself left to right, 0 to 1, `k` px to a cell of it."""
    w, h, total, gain, whole = W // k, H // k, 0, 1.0, 0.0
    for o in range(octaves):
        nx, ny = max(2, round(W / (cell * stretch[0]) * 2 ** o)), max(2, round(H / (cell * stretch[1]) * 2 ** o))
        small = nrng.random((ny + 6, nx)).astype(np.float32)
        small = small[:, np.arange(-4, nx + 4) % nx]
        big = cv2.resize(small, (round(w * (nx + 8) / nx), round(h * (ny + 6) / ny)), interpolation=cv2.INTER_CUBIC)
        left = round(w * 4 / nx)
        total = total + gain * big[:h, left:left + w]
        whole += gain
        gain *= rough
    total /= whole
    low, high = np.percentile(total, (0.5, 99.5))
    return np.clip((total - low) / (high - low), 0, 1)


def shades(c, low, high, count, alpha=1.0, k=2, least=14, tight=0.8, start=0.0):
    """Many near tones, each step too small to show as an edge."""
    out, more = '', 24
    # Traced past both sides, so that no edge is rounded off where it meets itself.
    c = np.concatenate([c[:, -more:], c, c[:, :more]], 1)
    for i in range(count):
        level = start + (1 - start) * (i + 1) / (count + 1)
        out += path(relief.curves(c > level, k, (-more * k, 0), least, tight), mix(low, high, (i + 1) / count), alpha=alpha, more=' fill-rule="evenodd"')
    return out


def around(draw, x, reach):
    """What crosses the edge comes back in on the other side."""
    return draw + ''.join(f'<g transform="translate({dx} 0)">{draw}</g>' for dx in (-W, W) if -reach < x + dx < W + reach)


def fold(x, y, turn, long, wide):
    """A crease pressed into the cloth: a lit lip, a dark one beside it."""
    pts, a = [(x, y)], turn
    for _ in range(int(long / 28)):
        a += rng.gauss(0, 0.10) + (turn - a) * 0.4
        x, y = x + math.cos(a) * 28, y + math.sin(a) * 28
        pts.append((x, y))
    n = len(pts)
    thin = lambda dx, dy: smooth([(p + dx, q + dy + wide * 0.5 * math.sin(math.pi * i / (n - 1))) for i, (p, q) in enumerate(pts)] + [(p + dx, q + dy - wide * 0.5 * math.sin(math.pi * i / (n - 1))) for i, (p, q) in list(enumerate(pts))[::-1]], True)
    return path(thin(1.5, 2.5), '#191510', alpha=0.45), path(thin(0, 0), '#756a59', alpha=0.32)


body = path(line(box(0, 0, W, H)), '#3b342b')
# Brown going olive in great soft drifts, hardly there.
body += shades(cloud(700, rough=0.45, octaves=4), '#3b342b', '#393a31', 8, 0.5)
body += shades(1 - cloud(560, (1, 1.2), 0.5, 4), '#352e26', '#2a241d', 8, 0.32, start=0.3)
# Mottling, small and rough: what gives the cloth its tooth.
body += shades(cloud(120, (1, 1.3), 0.95, 5), '#40392f', '#4b4337', 6, 0.38, least=8, start=0.25)
body += shades(1 - cloud(110, (1, 1.2), 0.95, 5), '#322c24', '#28221b', 6, 0.36, least=8, start=0.30)
body += shades(1 - cloud(30, (0.8, 1.2), 0.9, 3), '#241f18', '#1a1611', 2, 0.30, least=8, start=0.62)
# The weave: threads up and down, a few across.
for count, upright, long, colors in ((6500, True, (10, 70), ('#5a5144', '#5a5144', '#1f1a14', '#1f1a14')), (2600, False, (6, 34), ('#574e41', '#221d17'))):
    for _ in range(count):
        x, y, q = rng.random() * W, rng.random() * H, rng.uniform(*long)
        dx, dy = (rng.gauss(0, 1.2), q) if upright else (q, rng.gauss(0, 1.2))
        body += path(f'M{x:.0f} {y:.0f}l{dx:.1f} {dy:.1f}', stroke=rng.choice(colors), width=rng.uniform(0.6, 1.5), alpha=rng.uniform(0.10, 0.28))


def wrinkle(x, y, turn, long):
    """A fine crumple: a dark hair with a light one under it."""
    pts, a = [(x, y)], turn
    while long > 0:
        q = rng.uniform(5, 16)
        a += rng.gauss(0, 0.5) + (turn - a) * 0.35
        x, y, long = x + math.cos(a) * q, y + math.sin(a) * q, long - q
        pts.append((x, y))
    k = rng.uniform(0.25, 0.6)
    return path(line(pts, False), stroke='#17130e', width=rng.uniform(0.8, 1.7), alpha=k) + path(line([(p + 0.8, q + 1.5) for p, q in pts], False), stroke='#6d6250', width=0.9, alpha=k * 0.8)


# Crumples gather in patches, as where it was folded.
for _ in range(34):
    cx, cy, turn = rng.uniform(120, W - 120), rng.random() * H, rng.uniform(0, math.pi)
    for _ in range(rng.randint(5, 13)):
        body += wrinkle(cx + rng.gauss(0, 60), cy + rng.gauss(0, 60), turn + rng.gauss(0, 0.6), rng.uniform(24, 110))
# Specks and small stains.
for _ in range(620):
    x, y, r = rng.random() * W, rng.random() * H, rng.uniform(1, 3.2) if rng.random() < 0.9 else rng.uniform(5, 11)
    body += path(blob(x, y, r, rng, rng.uniform(0.6, 1.6)), '#15110c', alpha=rng.uniform(0.18, 0.5) if r < 4 else 0.14)

lit = ''
for x, y, a, q, wide in ((160, 420, -0.32, 640, 7), (980, 210, 0.22, 560, 6), (1500, 760, -0.20, 720, 8), (420, 1180, 0.16, 620, 6), (1960, 1270, -0.42, 520, 6),
                         (720, 60, 1.52, 900, 6), (1810, 180, 1.60, 1100, 7), (2230, 620, 1.50, 800, 5), (1240, 980, 1.62, 620, 5), (90, 900, 1.55, 640, 5)):
    dark, bright = fold(x, y, a, q, wide)
    body += around(dark + bright, x, 800)
    lit += around(bright, x, 800)
for x, y, a, q, wide in ((330, 330, 0.5, 420, 3.2), (1130, 540, 2.5, 360, 2.8), (1700, 420, 0.9, 460, 3.2), (2140, 980, 2.2, 380, 2.8), (820, 1290, -0.5, 420, 3), (1420, 1420, -1.0, 320, 2.6), (150, 1330, -0.7, 300, 2.6)):
    body += around(f'<g opacity="0.75">{crack(x, y, a, q, rng, wide)}</g>', x, 500)
save('wall', body)
# The same wall as a lamp finds it when it comes round: lips of the creases and
# the tops of the cloth, a little brighter.
save('wall-lit', shades(cloud(520, (1.3, 1), 0.6), '#5b5245', '#756a58', 6, 0.08, start=0.3) + lit)
# Shadows of something passing over it, nearer than the wall.
save('shadow', shades(cloud(760, (1.5, 1), 0.45, 4), '#0c0a07', '#0c0a07', 10, 0.075, least=60, start=0.35))

SIZE = [260, 260]
fitting = lambda name, hold, off: {'node': 'work-body', 'file': f'../mods/ossuary-side/art/frame/{name}.svg', 'size': SIZE, 'hold': hold, 'off': off}
cover = lambda name, depth, lit=None: {'file': f'ossuary/{name}.svg', **({'lit': f'ossuary/{lit}.svg'} if lit else {}), 'size': [W, H], 'depth': depth}
with open(f'{out_dir}/ossuary.sky.json', 'w', newline='\n') as f:
    json.dump({
        'size': [2217, 1533], 'bare': 'ossuary.svg', 'frame': 50,
        'glass': {'blur': 1, 'clear': 0, 'every': 34, 'takes': 10, 'grain': [2.5, 4]},
        'wall': {
            'sway': 60, 'layers': [cover('wall', 0.2, 'wall-lit'), cover('shadow', 1.0)],
            'veil': [0.46, 0.36, 0.30], 'shade': '#0f0c08',
        },
        'fittings': [
            fitting('corner-tl', (0, 0), (-5, -5)), fitting('corner-tr', (1, 0), (-23, -5)),
            fitting('corner-bl', (0, 1), (-5, 5)), fitting('corner-br', (1, 1), (-23, 5)),
            fitting('middle-up', (0.5, 1), (-9, 5)), fitting('middle-left', (1, 0.5), (-23, 0)),
        ],
    }, f, indent=1)
