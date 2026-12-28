# Michael Susha aka Pirog, 2026
# Arms and signs drawn flat, about 100 px tall around 0, 0, with an ink line
# thick enough to hold when they are shown small.
from ink import *


def two(left, right, metal, a=0.82, b=0.38, wide=3.0):
    whole = left + [p for p in right[::-1] if p not in left]
    return path(line(whole), INK, INK, wide * 2) + path(line(left), tone(metal, a)) + path(line(right), tone(metal, b))


def sword(metal='steel', guard='bronze', grip='#4a1a10'):
    blade = two([(0, -56), (0, 20), (-6, 20), (-5, -44)], [(0, -56), (0, 20), (6, 20), (5, -44)], metal)
    blade += path(line([(-3, -40), (-3, 16)], False), stroke=tone(metal, 1), width=1.1, alpha=0.9)
    hold = path(line([(-3.4, 24), (3.4, 24), (3, 44), (-3, 44)]), grip, INK, 5) + path(line([(-3.4, 24), (3.4, 24), (3, 44), (-3, 44)]), grip)
    hold += ''.join(path(line([(-3, 28 + i * 5), (3, 26 + i * 5)], False), stroke=mix(grip, '#d8a070', 0.4), width=1) for i in range(4))
    bar = smooth([(-22, 17), (-12, 20), (0, 18), (12, 20), (22, 17), (23, 23), (12, 27), (0, 26), (-12, 27), (-23, 23)], True)
    return blade + hold + path(bar, tone(guard, 0.5), INK, 5) + path(bar, tone(guard, 0.5)) + path(smooth([(-20, 19.5), (-10, 22), (0, 20.5), (10, 22), (18, 20)]), stroke=tone(guard, 0.9), width=1.4) + rivet(0, 49, 5.5, guard)


def hammer(metal='steel', band='bronze', haft='#5a3a22'):
    out = path(line([(-4, -44), (4, -44), (4.6, 52), (-4.6, 52)]), haft, INK, 6) + path(line([(-4, -44), (4, -44), (4.6, 52), (-4.6, 52)]), haft)
    out += path(line([(-1.6, -8), (-1.8, 50)], False), stroke=mix(haft, '#e0b080', 0.45), width=1.6)
    out += ''.join(path(line([(-4.5, y), (4.5, y - 3)], False), stroke=mix(haft, '#000000', 0.6), width=2) for y in range(20, 50, 6))
    head = [(-28, -46), (-22, -50), (22, -50), (28, -46), (28, -20), (22, -16), (-22, -16), (-28, -20)]
    out += path(line(head), INK, INK, 6) + path(line(head), tone(metal, 0.5)) + path(line([(-28, -46), (-22, -50), (22, -50), (28, -46), (22, -40), (-22, -40)]), tone(metal, 0.88))
    out += path(line([(-28, -20), (-22, -16), (22, -16), (28, -20), (22, -25), (-22, -25)]), tone(metal, 0.2)) + path(line([(28, -46), (28, -20), (22, -25), (22, -40)]), tone(metal, 0.3)) + path(line([(-28, -46), (-28, -20), (-22, -25), (-22, -40)]), tone(metal, 0.7))
    for x in (-13, 13):
        out += path(line(box(x - 3, -51, 6, 36)), tone(band, 0.5), INK, 1.4) + path(line([(x - 1.5, -49), (x - 1.5, -18)], False), stroke=tone(band, 0.9), width=1.4)
    return out


def key(metal='brass'):
    ring = lambda x, y, r, w: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="{w + 6}"/>', lambda x, y, r, w: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{tone(metal, 0.55)}" stroke-width="{w}"/>' + path(f'M{x - r} {y}A{r} {r} 0 0 1 {x} {y - r}', stroke=tone(metal, 0.95), width=w * 0.45)
    shank, bit = line(box(-3.6, -14, 7.2, 64)), line([(3, 28), (20, 28), (20, 36), (13, 36), (13, 40), (20, 40), (20, 49), (3, 49)])
    spots = [(-11, -30, 9, 6), (11, -30, 9, 6), (0, -46, 9, 6)]
    out = ''.join(ring[0](*s) for s in spots) + path(shank, INK, INK, 6) + path(bit, INK, INK, 6)
    out += ''.join(ring[1](*s) for s in spots) + path(shank, tone(metal, 0.5)) + path(bit, tone(metal, 0.42)) + path(line([(-1.6, -12), (-1.6, 48)], False), stroke=tone(metal, 0.95), width=1.8)
    return out + rivet(0, -18, 6, metal)


def flask(liquid='#7fae1e', shine='#d6f06a'):
    body = 'M-8 -34L-8 -14C-26 -6 -32 8 -30 22C-28 40 -16 48 0 48C16 48 28 40 30 22C32 8 26 -6 8 -14L8 -34Z'
    out = path(body, '#1a2218', INK, 7) + path(body, '#232c1e')
    out += path('M-29 14C-14 8 4 20 30 12C32 34 18 46 0 46C-18 46 -30 34 -29 14Z', liquid) + path('M-29 14C-14 8 4 20 30 12L29 18C6 26 -12 14 -29 20Z', shine)
    out += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{shine}"/>' for x, y, r in ((-8, 32, 4), (8, 28, 2.6), (4, 38, 3), (-14, 24, 2)))
    out += path('M-20 0C-26 8 -27 18 -24 28', stroke='#f2f6dc', width=3.4, alpha=0.8)
    return out + path(line([(-10, -48), (10, -48), (9, -32), (-9, -32)]), '#7a5330', INK, 4) + path(line([(-12, -34), (12, -34), (12, -29), (-12, -29)]), tone('bronze', 0.6), INK, 2)


def eye(iris='#3f8fe0', glint='#cfeaff'):
    rays = ''
    for i in range(12):
        a, r = i * 30, 52 if i % 3 == 0 else 38
        rays += put(0, 0, path(line([(18, -5), (r, 0), (18, 5)]), INK, INK, 6), turn=a)
    for i in range(12):
        a, r = i * 30, 52 if i % 3 == 0 else 38
        rays += put(0, 0, path(line([(18, -5), (r, 0), (18, 0)]), tone('brass', 0.85)) + path(line([(18, 5), (r, 0), (18, 0)]), tone('brass', 0.4)), turn=a)
    lid = 'M-34 0C-20 -22 20 -22 34 0C20 22 -20 22 -34 0Z'
    return rays + path(lid, tone('brass', 0.6), INK, 7) + path(lid, tone('brass', 0.6)) + path('M-27 0C-16 -15 16 -15 27 0C16 15 -16 15 -27 0Z', '#dfe6ea', INK, 2) + f'<circle r="12" fill="{iris}"/><ellipse rx="3.6" ry="11" fill="#04060c"/><circle cx="-4" cy="-5" r="3" fill="{glint}"/>'


def moon(metal='silver', stone='#e054c8'):
    d = 'M10 -50C-34 -48 -48 -10 -34 18C-20 46 18 52 40 26C18 34 -6 24 -12 2C-18 -20 -8 -42 10 -50Z'
    out = path(d, tone(metal, 0.5), INK, 7) + path(d, tone(metal, 0.5)) + path('M10 -50C-34 -48 -48 -10 -34 18C-32 -10 -20 -36 10 -50Z', tone(metal, 0.95))
    star = [(q * math.cos(a), q * math.sin(a)) for a, q in ((i * math.pi / 4 - math.pi / 2, 24 if i % 2 == 0 else 8) for i in range(8))]
    return out + put(20, -8, path(line(star), tone(metal, 0.85), INK, 6) + path(line(star), tone(metal, 0.85)) + f'<circle r="6" fill="{stone}"/><circle cx="-2" cy="-2" r="2" fill="#ffe0fa"/>')


def anvil(a, b, c):
    """Three tones: its face, its body, its shade."""
    d = 'M-46 -20L-20 -24L40 -24L40 -8C22 -4 14 4 14 14L26 26L26 36L-26 36L-26 26L-12 14C-12 2 -26 -4 -46 -20Z'
    return path(d, b, INK, 9) + path(d, b) + path('M-46 -20L-20 -24L40 -24L40 -16L-22 -15Z', a) + path('M-26 28L26 28L26 36L-26 36ZM2 -8L40 -8C22 -4 14 4 14 14L26 26L10 26L2 14Z', c)
