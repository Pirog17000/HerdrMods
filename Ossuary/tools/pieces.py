# Michael Susha aka Pirog, 2026
# Everything the mods show: python pieces.py. Writes svg into ../home/mods.
import os, random, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from ink import *
from gear import *
import frame, icons, signs
from model import Model

here = os.path.dirname(os.path.abspath(__file__))
art = f'{here}/../home/mods/ossuary-side/art'
os.makedirs(f'{art}/frame', exist_ok=True)
rng = random.Random(11)

def save(name, *a, **k):
    with open(f'{art}/{name}.svg', 'w', encoding='utf8', newline='\n') as f:
        f.write(svg(*a, **k))


def words(text, file, size, spread=0.0):
    font = TTFont(file)
    glyphs, names, k = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    out, x = '', 0
    for ch in text:
        pen = SVGPathPen(glyphs)
        glyphs[names[ord(ch)]].draw(pen)
        out += f'<path transform="translate({x:.2f} 0) scale({k:.5f} {-k:.5f})" d="{pen.getCommands()}"/>'
        x += glyphs[names[ord(ch)]].width * k + spread
    return out, x - spread


def bone(wide, kind='pale', seed=8):
    """The carved skull `wide` px across, as big as it is seen large."""
    m = Model(wide * 1.5, wide * 1.5, seed)
    frame.skull(m, wide * 0.75, wide * 0.75, wide, 0.0, kind)
    m.grain(0.10)
    return m.draw(outline=1.2, shadow=False, bounce='#d8480c')


little = lambda x, y, w: put(x - w / 2, y - w / 2, signs.skull(), w / 20)

# ---- the crest over the sidebar ----
W, H = 252, 121
def crest():
    out = chain([(8, 12), (44, 34), (92, 30)], 7) + chain([(W - 8, 12), (W - 44, 34), (W - 92, 30)], 7)
    out += rivet(8, 12, 3.4) + rivet(W - 8, 12, 3.4)
    for s in (-1, 1):
        out += put(W / 2 + s * 15, 38, hammer(), 0.66, s * 48)
    for x, y, a, q in ((0, -31, -90, 17), (-20, -32, -112, 12), (20, -32, -68, 12), (-27, -4, 180, 13), (27, -4, 0, 13), (-21, 18, 152, 11), (21, 18, 28, 11)):
        out += spike(W / 2 + x, 44 + y, a, q, 7, 'bronze', '#7a1a10')
    arms = heater(58, 70)
    out += put(W / 2, 44, path(line(arms), '#3c0d09') + path(line([(-29, -26), (0, -34), (0, 35), (-14, 28), (-27, 4)]), '#5c140d') + forged(arms, [(0, 0), (1.6, 2.2), (4.6, 2.2), (6, 0)], 'bronze', rng))
    out += ''.join(rivet(W / 2 + x, 44 + y, 1.2) for x, y in ((-23.5, -26), (23.5, -26), (-23.5, 2), (23.5, 2), (0, 29)))
    out += put(W / 2 - 27, 38 - 27, bone(36))
    out += put(W / 2, 85, ribbon(168, 24, -5, rng, 20))
    text, wide = words('HERDR', FONT, 25, 5)
    return out + f'<g transform="translate({W / 2 - wide / 2:.2f} 104.5)" fill="#451009">{text}</g>'


FONT = f'{here}/fonts/OssuaryFell.ttf'
save('crest', W, H, crest())
SOCKETS = ((W / 2 - 6.6, 44.2), (W / 2 + 6.6, 44.2))
save('crest-embers', W, H, ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="url(#ember)"/><ellipse cx="{x}" cy="{y}" rx="2.6" ry="2" fill="#ff7a1c"/>' for x, y in SOCKETS), signs.EMBER)
for i, p in enumerate((0.05, 0.42, 0.71)):
    save(f'crest-fire{i}', W, H, signs.fire(p, SOCKETS, 1.25), signs.EMBER)

# ---- plates: a space, a tab; `-end` is the right end of the same plate ----
def hot(name, x, y, w, h):
    """Iron at a red heat, hottest along the bottom."""
    d = fade(name, [(0, '#2a0a04', 1), (0.45, '#5a1606', 1), (0.8, '#a8330a', 1), (1, '#e8641a', 1)])
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{name})"/>'
    for _ in range(int(w / 9)):
        px, q = x + rng.random() * w, rng.uniform(5, 26)
        out += path(blob(px, y + h - rng.random() * 3, q * 0.5, rng, 0.35), rng.choice(('#f08a2a', '#c4440e', '#7a1f07')), alpha=0.4)
        out += path(blob(px + rng.uniform(-9, 9), y + rng.random() * h * 0.7, q * 0.45, rng, 0.5), rng.choice(('#1c0603', '#3a0d04', '#7a1f07')), alpha=0.35)
    # Sparks keep to the lower edge, out from under the name.
    for _ in range(int(w / 30)):
        out += f'<circle cx="{x + rng.random() * w:.1f}" cy="{y + h * rng.uniform(0.80, 0.90):.1f}" r="{rng.uniform(0.4, 0.9):.2f}" fill="#ffc45a"/>'
    return out, d


def cold(x, y, w, h):
    return path(line(box(x, y, w, h)), '#0f0c0a') + worn(x, y, w, h, rng, 1.3, '#4a3a2c')


RIM = [(0, 0), (1.3, 1.8), (3.6, 1.8), (5, 0)]
AIR = 4                         # px over a plate: all its boxes are whole on any screen
def plates(name, w, h, poly, seen, tall, end, metal, metal_hot, extra=lambda hot: ''):
    clip = f'<clipPath id="in"><path d="{line(inset(poly, 3))}"/></clipPath>'
    inside = f'<g clip-path="url(#in)">'
    fire, defs = hot('heat', 0, 0, w, seen)
    for kind, body, m, d in (('', cold(0, 0, w, h), metal, ''), ('-hot', fire, metal_hot, defs)):
        whole = inside + body + '</g>' + forged(poly, RIM, m, rng) + extra(bool(kind))
        save(name + kind, w - end, tall, whole, clip + d, top=-AIR)
        save(name + kind + '-end', end, tall, whole, clip + d, left=w - end, top=-AIR)


plates('plate', 520, 36, cut(1.5, 1.5, 517, 33, 7), 36, 44, 24, 'iron', 'bronze', lambda _: rivet(510, 18, 1.7, 'iron'))
tab = [(8, 1.5), (412, 1.5), (418.5, 9), (418.5, 60), (1.5, 60), (1.5, 9)]
plates('tab', 420, 60, tab, 35, 44, 20, 'iron', 'bronze')
row = cut(1, 1, 518, 28, 4)
plates('row', 520, 30, row, 30, 40, 20, 'iron', 'bronze')

# ---- a shield for each color a space can have ----
PLAIN = {}
def dull(c, k=0.55):
    """A color with much of it gone."""
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return mix(c, '#' + f'{round(0.3 * r + 0.55 * g + 0.15 * b):02x}' * 3, k)


def arms(name, field, light, metal, charge, size, turn=0, spikes=(), more='', pair=False):
    field, light = dull(field), dull(light)
    out = ''.join(spike(20 + x, 22 + y, a, q, 5, metal) for x, y, a, q, _ in spikes)
    s = heater(30, 35)
    out += put(20, 22, path(line(s), field) + path(line([(-14, -13), (-10, -17), (0, -16), (0, 17), (-8, 14), (-14, 3)]), light, alpha=0.75) + more)
    out += put(20, 22, forged(s, [(0, 0), (1.1, 1.6), (2.7, 1.6), (3.6, 0)], metal, rng, 0.8, 1.1, 0.4))
    PLAIN[name] = out
    out += ''.join(put(20, 21.5, charge, size, t) for t in ((turn, -turn) if pair else (turn,)))
    return out


top = lambda t: ((0, -15, -90, 6, t), (-10, -17, -112, 5, t), (10, -17, -68, 5, t))
sides = lambda t: ((-14, -4, 180, 5, t), (14, -4, 0, 5, t))
HERALDRY = {
    'ansi1': arms('ansi1', '#4e0e0a', '#8a1c12', 'age', sword(), 0.27, 38, top('#a02414') + sides('#a02414'), pair=True),
    'ansi2': arms('ansi2', '#26340e', '#4c6418', 'age', flask('#6f8a2c', '#a8b86a'), 0.23, 0, (), ''.join(path(f'M{x} -15L{x} {y}', stroke='#6f8030', width=1.7) for x, y in ((-9, -8), (-5, -11), (8, -6)))),
    'ansi3': arms('ansi3', '#5e430c', '#a87c18', 'age', hammer(), 0.23, 18, top(None)),
    'ansi4': arms('ansi4', '#0e2248', '#1d4688', 'age', eye('#56789a', '#c8d4dc'), 0.24, 0, ((0, -15, -90, 6, '#4aa0f0'),)),
    'ansi5': arms('ansi5', '#380f38', '#742a70', 'age', moon('silver', '#a06a98'), 0.22, 0, sides('#c040a8') + ((-10, -17, -120, 6, None), (10, -17, -60, 6, None))),
    'ansi6': arms('ansi6', '#0c3436', '#1d6a68', 'age', key('bronze'), 0.23, 24, ((0, -15, -90, 6, None),) + sides(None)),
}
for name, body in HERALDRY.items():
    save(f'shield-{name}', 40, 42, body)
    save(f'shield-{name}-bare', 40, 42, PLAIN[name])

# ---- the slot an agent lies in, lit in the color of its state ----
LIGHTS = {'idle': '#6a6258', 'working': '#ff7a1c', 'blocked': '#ff2a14', 'done': '#8fd030'}
for name, glow in LIGHTS.items():
    s, a = box(1, 1, 26, 26), 0.3 if name == 'idle' else 0.95
    # A bead of the same light, for where there is no room for a sign.
    save(f'bead-{name}', 12, 12, f'<circle cx="6" cy="6" r="4.6" fill="{INK}"/><circle cx="6" cy="6" r="3.6" fill="{mix(glow, INK, 0.35)}"/><circle cx="5.6" cy="5.6" r="2.6" fill="{glow}"/><circle cx="4.8" cy="4.7" r="1.1" fill="{mix(glow, "#ffffff", 0.75)}"/>')
    save(f'slot-{name}', 28, 28, path(line(s), '#0b0908') + f'<rect x="1" y="1" width="26" height="26" fill="url(#g)"/>' + worn(2, 2, 24, 24, rng, 1.2) + forged(s, [(0, 0), (0.9, 1.4), (2.3, 1.4), (3.2, 0)], 'iron' if name == 'idle' else 'bronze', rng, 0.8, 1, 0.4), fade('g', [(0, glow, 0), (0.45, glow, a * 0.10), (1, glow, a * 0.62)]))

# ---- small things ----
save('stud', 28, 28, path(line(cut(2, 2, 24, 24, 7)), '#0e0b09') + forged(cut(2, 2, 24, 24, 7), [(0, 0), (0.9, 1.4), (2.4, 1.4), (3.2, 0)], 'iron', rng, 1, 1.1, 0.4))
save('stud-hot', 28, 28, path(line(cut(2, 2, 24, 24, 7)), '#4a1206') + forged(cut(2, 2, 24, 24, 7), [(0, 0), (0.9, 1.4), (2.4, 1.4), (3.2, 0)], 'bronze', rng, 1, 1.1, 0.4))

R = 232
rule = path(line([(0, 9), (R / 2 - 12, 7.6), (R / 2 - 12, 10.4)]), tone('bronze', 0.5), INK, 0.8) + path(line([(R, 9), (R / 2 + 12, 7.6), (R / 2 + 12, 10.4)]), tone('bronze', 0.42), INK, 0.8)
rule += ''.join(spike(R / 2 + s * 8, 9, 0 if s > 0 else 180, 24, 6, 'bronze') for s in (-1, 1)) + little(R / 2, 9, 15)
save('rule', R, 18, rule)

L = 154
trough = box(9, 0.9, L - 18, 15.2)
save('level', L, 17, path(line(trough), '#070605'))
save('level-ends', L, 17, forged(trough, [(0, 0), (0.6, 1), (1.4, 1), (2, 0)], 'bronze', rng, 0.7, 0.9, 0.3) + little(8, 8.5, 15) + little(L - 8, 8.5, 15))
for name, a, b, c in (('blue', '#0c1c3a', '#1c4474', '#4f86b8'), ('amber', '#2e1a0a', '#6e4418', '#a87a3a'), ('red', '#3e0805', '#8e170b', '#d0381c')):
    w = L - 22
    save(f'level-{name}', w, 13, f'<rect width="{w}" height="13" fill="url(#f)"/><rect width="{w}" height="4" fill="#ffffff" opacity="0.10"/><rect x="{w - 1}" width="1" height="13" fill="{mix(c, "#ffffff", 0.35)}"/>', fade('f', [(0, a, 1), (0.75, b, 1), (1, c, 1)], 0, 0, 1, 0))

# Where an even spend would be: a point of brass let down over the trough.
save('pace', 8, 8, path(line([(0.6, 0.4), (7.4, 0.4), (4, 5.6)]), tone('brass', 0.8), INK, 1.0))

# ---- rails and fittings: the frame about the sheet ----
# In processes of their own, a picture in each.
subprocess.run([sys.executable, f'{here}/frame.py', f'{art}/frame'], check=True)

# ---- signs of state and the strips they move by ----
save('skull', 20, 20, signs.skull())
save('gem', 20, 20, signs.stone(*signs.HOT))
save('gem-cold', 20, 20, signs.stone(*signs.COLD))
save('coal', 10, 10, signs.coal())
save('coal-hot', 10, 10, signs.glow(), signs.EMBER)
for name, draw, defs in (('work', signs.work, ''), ('eyes', signs.fire, signs.EMBER), ('glint', signs.glint, signs.GEM)):
    save(f'strip-{name}', signs.STRIPS[name] * signs.CELL, signs.CELL, signs.strip(draw, signs.STRIPS[name]), defs)
os.makedirs(f'{art}/icons', exist_ok=True)
icons.write(f'{art}/icons')
for old in ('anvil', 'hammer', 'spark', 'skull-eyes', 'crest-eyes'):
    if os.path.exists(f'{art}/{old}.svg'):
        os.remove(f'{art}/{old}.svg')
print(len(os.listdir(art)), 'pictures', sum(os.path.getsize(f'{art}/{f}') for f in os.listdir(art)) // 1024, 'KB')

# The card in the layout menu.
card = path(line(box(0, 0, 144, 92)), '#1a1611') + ''.join(put(4, 6 + i * 17, path(line(cut(0, 0, 38, 13, 3)), '#a8330a' if i == 1 else '#0f0c0a', tone('bronze', 0.5), 1.4)) for i in range(5))
card += put(94, 46, path(line(heater(44, 52)), '#5c140d') + forged(heater(44, 52), [(0, 0), (1.4, 2), (4, 2), (5.2, 0)], 'bronze', rng) + put(-13, -15, signs.skull(), 1.3))
os.makedirs(f'{art}/../../ossuary-tabs', exist_ok=True)
with open(f'{art}/../../ossuary-tabs/preview.svg', 'w', encoding='utf8', newline='\n') as f:
    f.write(svg(144, 92, card))
