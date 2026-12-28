# Michael Susha aka Pirog, 2026
# What holds the frame about the sheet: rails, corners, middles, in relief.
# python frame.py <folder>; pieces.py runs it.
import math, sys
from concurrent.futures import ProcessPoolExecutor
import relief
from ink import svg
from model import FINE, Model, np

HALF = relief.skull(False, 120)
SIDE = 260                      # px of a fitting's picture
MID = SIDE / 2
BOSS = 23                       # radius of the round boss
THICK = 15                      # of an arm
GLOW = '#c8601c'                # what the forge below throws up


def turned(u, v, turn, inner, x=MID, y=MID):
    a = math.radians(turn)
    return x + math.cos(a) * u - math.sin(a) * v * inner, y + math.sin(a) * u + math.cos(a) * v * inner


def arm(m, turn, long, inner):
    """An iron arm along `turn`: straight outside, barbed on the side `inner`,
    running out in a point; a raised strip along it, rivets, a groove."""
    q = THICK
    at = lambda u, v: turned(u * long, v * q, turn, inner)
    low = [(0.0, 0.50), (0.15, 0.50), (0.170, 0.90), (0.20, 0.53), (0.33, 0.50), (0.40, 0.68), (0.435, 1.06), (0.48, 0.62), (0.56, 0.38), (0.70, 0.20), (0.755, 0.12), (0.780, 0.36), (0.81, -0.02), (0.90, -0.26), (1.0, -0.50)]
    whole = [at(0, -0.5)] + [at(u, v) for u, v in low[::-1]]
    body = m.plate(whole, 3.4, 3.0)
    # The strip that stiffens it, itself a blade.
    strip = [at(0, -0.36), at(0.70, -0.36), at(0.80, -0.27), at(0.56, -0.04), at(0, 0.02)]
    d = m.depth(m.mask(strip))
    m.z += (1.5 * np.clip(d / 1.1, 0, 1)) * (d > 0)
    m.z -= 0.8 * np.exp(-((d - 0.05) / 0.4) ** 2) * (m.mask(strip))
    a = math.radians(turn)
    m.dents(int(long * 0.55), where=body)
    m.scars(int(long * 0.22), turn=a, spread=0.25, where=body)
    m.scars(int(long * 0.10), (2, 6), turn=a + 1.0, spread=0.8, deep=0.4, where=body)
    for u in (0.255, 0.415):
        m.rivet(*at(u, 0.27), 1.75, 'bronze')
    return body


def struts(m, turn, long, wide, outer):
    """Slanted bars standing behind an arm, on the side `outer`."""
    n = int(long / 7.5)
    for i in range(n):
        u, h = 16 + i * 7.5, wide * (1 - 0.35 * i / n) + 6
        bar = [turned(p, q, turn, outer) for p, q in ((u, 3), (u + 4.6, 3), (u + 4.6 + h * 0.6, h), (u + 1.6 + h * 0.6, h + 0.6))]
        m.ridge(bar, 1.2, 2.2, base=-0.6)


def thorn(m, turn, long, wide, kind='iron'):
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    m.ridge([(MID + c * u - s * v, MID + s * u + c * v) for u, v in ((0, -wide / 2), (long * 0.62, -wide * 0.24), (long, 0), (long * 0.62, wide * 0.24), (0, wide / 2))], 1.5, 6, kind)


def skull(m, x, y, wide, base, kind='bone'):
    face = m.head(HALF, x, y, wide, kind, base, 0.95)
    # Seams over the brow and at the temple, and pits.
    k = wide / 29
    m.crack(x - 5 * k, y - 12.5 * k, 0.35, 12 * k, 0.45, face)
    m.crack(x + 7.5 * k, y - 8 * k, 1.9, 8 * k, 0.55, face)
    m.dents(int(16 * k), 0.4, 1.3, 0.35, face)
    m.scars(5, (2, 6), -0.6, 0.7, 0.28, face)


def corner(right, down, seed):
    """`right`, `down`: which way its arms run, 1 or -1."""
    m = Model(SIDE, SIDE, seed)
    across, along = (0 if right > 0 else 180), (90 if down > 0 else 270)
    side = right * down                       # the barbs look into the sheet
    if down < 0:                              # over the sheet stand the tabs
        struts(m, across, 80, 10, -side)
    struts(m, along, 80, 10, side)
    arm(m, across, 126, side)
    arm(m, along, 126, -side)
    thorn(m, math.degrees(math.atan2(down, right)), 47 if down > 0 else 41, 12)
    m.dish(MID, MID, BOSS - 4, 1.8, base=1.2)
    m.ring(MID, MID, BOSS, 7.5, 5.2, beads=18, base=1.4)
    m.ring(MID, MID, BOSS - 6.6, 2.0, 2.4, 'bronze', base=2.4)
    boss = np.hypot(m.x - MID, m.y - MID) < BOSS
    m.dents(46, 0.8, 2.6, 0.5, boss)
    m.scars(14, (2, 7), 0.5, 1.5, 0.35, boss)
    skull(m, MID, MID - 1.2, 28, 2.6)
    m.grain(0.11)
    return m.draw(bounce=GLOW)


def middle(turn, seed):
    """Two arms from a pointed boss; `turn` is where the boss points."""
    m = Model(SIDE, SIDE, seed)
    for s in (-1, 1):
        way = (turn + 90 * s) % 360
        struts(m, way, 50, 10, s)
        arm(m, way, 122, -s)
    a = math.radians(turn - 90)
    boss = [(-18, -15.5), (18, -15.5), (20.5, 4), (11, 13), (0, 27), (-11, 13), (-20.5, 4)]
    boss = [(MID + x * math.cos(a) - y * math.sin(a), MID + x * math.sin(a) + y * math.cos(a)) for x, y in boss]
    face = m.plate(boss, 5.6, 3.2)
    d = m.depth(face)
    m.z -= 4.6 * np.clip((d - 4.0) / 1.6, 0, 1) * face
    m.of[(d > 3.7) & (d < 4.9)] = m.kinds.index('bronze')
    m.dents(40, 0.8, 2.6, 0.5, face)
    m.scars(12, (2, 7), 0.5, 1.5, 0.35, face)
    skull(m, MID, MID - 0.5, 24, 1.6)
    m.grain(0.11)
    return m.draw(bounce=GLOW)


def rail(long, across, seed=9):
    """A moulding `long` px and 10 thick: its ends run on into a copy of it."""
    w, h = (long, 10) if across else (10, long)
    m = Model(w, h, seed)
    v = m.y if across else m.x
    u = m.x if across else m.y
    # In section: a round bead, a groove, a flat that falls away.
    z = np.interp(v, [0, 0.6, 1.8, 3.0, 5.6, 6.2, 6.9, 7.6, 9.2, 10], [0, 1.6, 2.7, 3.0, 2.7, 1.3, 1.3, 2.0, 1.7, 0])
    m.lay(z.astype(np.float32), np.ones(m.shape, bool), 'iron')
    inner = (u > 18) & (u < long - 18)
    m.dents(long // 6, 0.8, 3.0, 0.45, inner)
    m.scars(long // 14, (3, 16), 0 if across else math.pi / 2, 0.12, 0.4, inner)
    m.scars(long // 40, (2, 5), 1.0, 0.8, 0.4, inner)
    for x in range(48, long, 96):
        m.rivet(*((x, 4.2) if across else (4.2, x)), 1.7, 'bronze')
    m.grain(0.08, inner)
    return m.draw(outline=0.0, shadow=False, bounce=GLOW)


# A rail meets a copy of itself; two px of air beside it keep its box whole.
PIECES = {
    'corner-tl': (corner, 1, 1, 3), 'corner-tr': (corner, -1, 1, 4), 'corner-bl': (corner, 1, -1, 5), 'corner-br': (corner, -1, -1, 6),
    'middle-up': (middle, 270, 7), 'middle-left': (middle, 180, 8), 'rail-h': (rail, 960, True), 'rail-v': (rail, 960, False),
}


def make(name):
    draw, *how = PIECES[name]
    w, h = {'rail-h': (960, 12), 'rail-v': (12, 960)}.get(name, (SIDE, SIDE))
    with open(f'{sys.argv[1]}/{name}.svg', 'w', encoding='utf8', newline='\n') as f:
        f.write(svg(w, h, draw(*how)))


if __name__ == '__main__':
    with ProcessPoolExecutor(len(PIECES), initializer=sys.argv.__setitem__, initargs=(slice(None), sys.argv[:])) as pool:
        list(pool.map(make, PIECES))
