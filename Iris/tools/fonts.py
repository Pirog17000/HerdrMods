# Michael Susha aka Pirog, 2026
# Pins the width of the two variable fonts, as the app only picks weights, and
# gives them names of their own.
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
src, out = sys.argv[1], sys.argv[2]  # folder of the fonts from Google Fonts, folder to write to
def make(file, wdth, family, to):
    f = TTFont(f"{src}/{file}")
    print(file, [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f["fvar"].axes])
    f = instancer.instantiateVariableFont(f, {"wdth": wdth})
    ps = family.replace(" ", "")
    for r in list(f["name"].names):
        if r.nameID in (1, 16): r.string = family
        elif r.nameID == 4: r.string = family
        elif r.nameID in (6, 25): r.string = ps
        elif r.nameID == 3: r.string = ps + "-2026"
    f["OS/2"].usWidthClass = 5
    f.save(f"{out}/{to}")
    cm = f.getBestCmap(); u = f["head"].unitsPerEm
    print(family, "adv", f["hmtx"][cm[ord("0")]][0] / u, "asc", f["hhea"].ascent / u, f["hhea"].descent / u, f["hhea"].lineGap / u,
      "missing", [c for c in "яЯёЁ─│┌█▌░●○✓✗→←↑↓⎿⏺…“”«»№₽·•❯✻⏵" if ord(c) not in cm])
make("Tektur.ttf", 86, "Iris Tektur", "IrisTektur.ttf")
make("MartianMono.ttf", 75, "Iris Martian Mono", "IrisMartianMono.ttf")
