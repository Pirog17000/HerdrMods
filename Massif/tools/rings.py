# Michael Susha aka Pirog, 2026
# Draws the marks of spaces, hills on a map: rings.py
import math, pathlib

ART = pathlib.Path(__file__).parent.parent / "home/mods/massif-side/art"
# How far each hill leans off its circle: strength and phase of 2, 3 and 5 waves.
HILLS = [((0.05, 0.4), (0.06, 2.1), (0.020, 1.0)), ((0.09, 1.7), (0.04, 0.2), (0.025, 3.0)), ((0.03, 2.6), (0.09, 4.0), (0.020, 0.3)), ((0.07, 3.3), (0.05, 5.2), (0.030, 2.2))]


def ring(hill, r, fade):
    points = []
    for i in range(72):
        a = i / 72 * math.tau
        k = r * (1 + fade * sum(s * math.cos(n * a + p) for n, (s, p) in zip((2, 3, 5), hill)))
        points.append(f"{20 + k * math.cos(a):.2f} {20 + k * math.sin(a):.2f}")
    return "M" + "L".join(points) + "z"


ART.mkdir(parents=True, exist_ok=True)
for n, hill in enumerate(HILLS):
    lines = "".join(f'<path d="{ring(hill, r, f)}"/>' for r, f in ((17.4, 1.0), (14.2, 1.5)))
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">'
    (ART / f"rings-{n}.svg").write_text(f'{head}<g fill="none" stroke="currentColor" stroke-width="1.7">{lines}</g></svg>\n', newline="\n")
    (ART / f"rings-{n}-full.svg").write_text(f'{head}<path fill="currentColor" d="{ring(hill, 17.4, 1.0)}"/></svg>\n', newline="\n")
