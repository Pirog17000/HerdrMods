# Michael Susha aka Pirog, 2026
# Signs of state, 20 px, and the strips they move by: frames side by side, 28 px
# from one to the next, 4 px of air about each, so that a frame always starts on
# a whole pixel of the screen.
import math, random
from ink import INK, line, mix, path, put, tone
from gear import anvil

CELL = 28
AIR = 4
STRIPS = {'work': 40, 'eyes': 32, 'glint': 26}          # frames in each
ease = lambda p: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, p)))


def strip(draw, frames):
    return ''.join(f'<svg x="{i * CELL}" width="{CELL}" height="{CELL}" viewBox="{-AIR} {-AIR} {CELL} {CELL}">{draw(i / frames)}</svg>' for i in range(frames))


# ---- a skull of a few flat tones, for where it is a dozen px wide; 20 px square ----

def skull(tones=('#5a4126', '#a5824f', '#d8bd88', '#f7e7bf')):
    a, b, c, d = tones
    whole = 'M10 1C5 1 1.8 4.2 1.8 8.6C1.8 11 2.8 12.4 4.2 13.2L4.6 15.4L6.4 15.9L6.6 19L13.4 19L13.6 15.9L15.4 15.4L15.8 13.2C17.2 12.4 18.2 11 18.2 8.6C18.2 4.2 15 1 10 1Z'
    out = path(whole, INK, INK, 2.0) + path(whole, b)
    out += path('M10 1C5 1 1.8 4.2 1.8 8.6C1.8 9.6 2 10.4 2.4 11C4 9 6 9.2 8.4 9.4C11 9.6 13 8.4 14.6 5.6C15 4.4 14.6 2.8 13.4 1.8C12.4 1.3 11.2 1 10 1Z', c)
    out += path('M4 6.4C4.4 4 6.6 2.4 9.4 2.3C7.4 3.4 6 4.6 5.4 7C5 7.8 3.9 7.6 4 6.4Z', d)
    out += path('M18.2 8.6C18.2 11 17.2 12.4 15.8 13.2L15.4 15.4L13.6 15.9L13.4 19L11.6 19L11.8 15.6L14 13.6C16 11.6 16.8 8 15.6 3.4C17.2 4.6 18.2 6.4 18.2 8.6Z', a)
    for s in (-1, 1):                                    # sockets, slanted under a brow
        out += put(10 + s * 3.9, 10.4, path('M-2.9 -1.5C-1.6 -2.3 1.6 -2 2.7 -0.6C2.8 1.4 1.4 2.8 -0.4 2.8C-2.2 2.8 -3.2 0.8 -2.9 -1.5Z', '#0b0504'), flip=s > 0)
    out += path(line([(10, 11.8), (11.3, 14.4), (10, 14), (8.7, 14.4)]), '#0b0504')
    out += ''.join(path(line([(x, 16.2), (x, 18.9)], False), stroke='#1c0f08', width=0.65) for x in (8.2, 10, 11.8))
    return out


def tongue(x, y, wide, tall, lean, color, a=1.0):
    """A tongue of fire standing on x, y."""
    w = wide / 2
    return path(f'M{x - w:.2f} {y:.2f}C{x - w * 1.1:.2f} {y - tall * 0.45:.2f} {x + lean * 0.3 - w * 0.2:.2f} {y - tall * 0.5:.2f} {x + lean:.2f} {y - tall:.2f}C{x + lean * 0.5 + w * 0.5:.2f} {y - tall * 0.55:.2f} {x + w * 1.1:.2f} {y - tall * 0.4:.2f} {x + w:.2f} {y:.2f}C{x + w:.2f} {y + w * 1.1:.2f} {x - w:.2f} {y + w * 1.1:.2f} {x - w:.2f} {y:.2f}Z', color, alpha=a)


def fire(p, places=((6.1, 11.2), (13.9, 11.2)), size=1.0):
    """Fire in two sockets, `p` of the way through a round that closes on itself."""
    out = ''
    for i, (x, y) in enumerate(places):
        w = lambda n, start: math.sin(math.tau * (n * p + start + i * 0.37))
        tall = (6.6 + 1.5 * w(2, 0.1) + 1.0 * w(5, 0.6) + 0.5 * w(9, 0.3)) * size
        lean = (0.9 * w(3, 0.4) + 0.6 * w(7, 0.0)) * size + (0.8 if i else -0.8) * size
        out += f'<circle cx="{x}" cy="{y}" r="{5.2 * size:.2f}" fill="url(#ember)"/>'
        out += tongue(x, y + 0.7 * size, 4.6 * size, tall, lean, '#d8360a', 0.92) + tongue(x, y + 0.9 * size, 3.3 * size, tall * 0.70, lean * 0.7, '#ff8a1c') + tongue(x, y + 1.0 * size, 1.8 * size, tall * 0.42, lean * 0.4, '#ffe9a0')
    return out


EMBER = '<radialGradient id="ember"><stop offset="0" stop-color="#ff5a14" stop-opacity=".75"/><stop offset=".5" stop-color="#ff3a08" stop-opacity=".28"/><stop offset="1" stop-color="#ff3a08" stop-opacity="0"/></radialGradient>'


# ---- a hammer that swings about its handle's end and strikes hot iron ----

HAND = (18.6, 12.4)
REST = math.atan2(-3.0, -10.2)                            # lying on the work
RISE = 0.90                                               # how far it is swung up


def swing(p):
    """How far the hammer is up, 0 to 1: drawn back, held, let fall, thrown up a
    little by the iron."""
    if p < 0.46:
        return ease(p / 0.46)
    if p < 0.52:
        return 1 + 0.05 * math.sin((p - 0.46) / 0.06 * math.pi)
    if p < 0.62:
        return 1 - ((p - 0.52) / 0.10) ** 2.4
    if p < 0.80:
        return 0.13 * math.sin((p - 0.62) / 0.18 * math.pi)
    return 0


FLY = random.Random(4)
SPARKS = [(FLY.uniform(-2.9, -0.25), FLY.uniform(38, 70), FLY.uniform(0.16, 0.30)) for _ in range(11)]
WORK = (8.0, 11.6)                                        # where it strikes


def work(p):
    hit = (p - 0.62) % 1.0                                # since the blow
    hot = max(0.0, 1 - hit / 0.42)
    out = put(8.2, 15.6, anvil(mix('#8c5a34', '#ffc460', 0.25 + 0.75 * hot), mix('#5d3a24', '#c4551a', 0.2 + 0.6 * hot), '#2e1a10'), 0.185)
    # The billet on it, white after the blow and red before the next.
    out += path(line([(4.8, 10.6), (11.4, 10.6), (11.4, 12.2), (4.8, 12.2)]), mix('#c8400c', '#fff0b8', hot ** 1.6), INK, 0.8)
    if hit < 0.10:
        k = 1 - hit / 0.10
        out += f'<circle cx="{WORK[0]}" cy="{WORK[1] - 0.8}" r="{3.2 + 4.5 * (1 - k):.2f}" fill="#ffb040" opacity="{0.55 * k:.2f}"/>'
    a = REST + RISE * swing(p)
    c, s = math.cos(a), math.sin(a)
    at = lambda u, v: (HAND[0] + c * u - s * v, HAND[1] + s * u + c * v)
    # u runs down the handle to the head; v > 0 is the side that strikes up.
    haft = line([at(-1.4, -0.95), at(11.4, -0.75), at(11.4, 0.75), at(-1.4, 0.95)])
    head = [at(8.0, -4.1), at(13.2, -4.1), at(13.8, -3.2), at(13.8, 3.4), at(13.2, 4.3), at(8.0, 4.3), at(7.4, 3.4), at(7.4, -3.2)]
    out += path(haft, INK, INK, 2.0) + path(line(head), INK, INK, 2.0)
    out += path(haft, '#7a4f2c') + path(line([at(-1.2, 0.35), at(8, 0.3)], False), stroke='#b98552', width=0.5)
    out += path(line(head), '#77736f') + path(line([at(10.9, -4.1), at(13.2, -4.1), at(13.8, -3.2), at(13.8, 3.4), at(13.2, 4.3), at(10.9, 4.3)]), '#aaa59e' if c < -0.75 else '#8f8a84')
    out += path(line([at(12.6, -3.2), at(12.6, 3.3)], False), stroke='#eeeae0', width=0.8, alpha=0.9)
    out += path(line([at(9.2, -4.2), at(9.2, 4.3)], False), stroke='#b9803e', width=1.0)
    if hit < 0.34:
        for way, fast, life in SPARKS:
            t = hit * 1.48                                 # seconds
            if t > life * 1.4:
                continue
            fade = 1 - t / (life * 1.4)
            x, y = WORK[0] + math.cos(way) * fast * t, WORK[1] - 1 + math.sin(way) * fast * t + 110 * t * t
            q = 0.026
            x2, y2 = x - math.cos(way) * fast * q, y - (math.sin(way) * fast + 220 * t) * q
            out += path(line([(x, y), (x2, y2)], False), stroke=mix('#ff5a10', '#fff2b0', fade), width=0.5 + 0.6 * fade)
    return out


# ---- a cut stone, lit and cold ----

def stone(a, b, c, d, glow=None):
    g = [(10, 1.6), (15.8, 4.6), (17.2, 9.4), (10, 18.6), (2.8, 9.4), (4.2, 4.6)]
    t = [(10, 5.2), (13, 6.8), (13.4, 9.6), (10, 12.4), (6.6, 9.6), (7, 6.8)]
    out = (f'<circle cx="10" cy="10" r="13" fill="url(#gem)" opacity="{glow}"/>' if glow else '') + path(line(g), INK, INK, 2.2)
    for i, shade in enumerate((b, d, d, c, c, a)):
        j = (i + 1) % 6
        out += path(line([g[i], g[j], t[j], t[i]]), shade, shade, 0.25)
    out += path(line(t), mix(b, c, 0.35)) + path(line([t[0], t[5], t[4], t[3]]), mix(a, b, 0.5))
    return out + path(line([(5.2, 6.6), (7.4, 4.0)], False), stroke='#ffffff', width=0.9, alpha=0.75) + path(line([(8.0, 8.8), (8.4, 7.4)], False), stroke='#ffffff', width=0.7, alpha=0.6)


HOT = ('#e6ffa4', '#a6e04a', '#5a9c20', '#2f6212')
COLD = ('#91897a', '#6a6256', '#433d35', '#2b2722')
GEM = '<radialGradient id="gem"><stop offset="0" stop-color="#a8f03c" stop-opacity=".8"/><stop offset="1" stop-color="#7fd02a" stop-opacity="0"/></radialGradient>'


def glint(p):
    """The stone takes light: it warms from cold, a star opens on it and goes."""
    k = ease(p / 0.30)
    flash = math.sin(min(1, max(0, (p - 0.12) / 0.62)) * math.pi)
    out = stone(*(mix(mix(c, h, k), '#ffffff', 0.45 * flash ** 3) for c, h in zip(COLD, HOT)), glow=round(0.75 * flash, 2) or None)
    r, turn = 9.5 * flash, 0.5 * p
    if r > 0.4:
        star = [(6.6 + q * math.cos(a + turn), 5.6 + q * math.sin(a + turn)) for a, q in ((i * math.pi / 4, r if i % 2 == 0 else r * 0.13) for i in range(8))]
        out += path(line(star), '#fbffe6', alpha=0.95)
    return out


# ---- a coal, dark and glowing ----

COAL = [(1.2, 3.4), (3.2, 1.2), (6.4, 1.0), (8.8, 3.0), (8.6, 6.2), (6.2, 8.6), (3.0, 8.4), (1.0, 6.2)]
coal = lambda: path(line(COAL), '#241a14', INK, 1.2) + path(line([(3.2, 1.2), (6.4, 1.0), (5.2, 4.0), (1.2, 3.4)]), '#43342a') + path(line([(5.2, 4.0), (8.8, 3.0), (8.6, 6.2)]), '#17100c')
glow = lambda: f'<circle cx="5" cy="5" r="8" fill="url(#ember)"/>' + path(line(COAL), '#d8400c') + path(line([(3.2, 1.2), (6.4, 1.0), (5.2, 4.0), (1.2, 3.4)]), '#ff9a34') + path(line([(1.2, 3.4), (5.2, 4.0), (6.2, 8.6), (3.0, 8.4), (1.0, 6.2)]), '#f0661a') + path(line([(2.6, 4.6), (4.8, 4.8), (5.0, 7.0)], False), stroke='#ffe08a', width=0.8)
