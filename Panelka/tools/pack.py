# Michael Susha aka Pirog, 2026
# Makes the plates of what yard.py rendered, and tells the sidecar where things
# are on them: pack.py <folder with the raw passes>.
# A plate holds no colors (see panel.hlsl): red is the light of the sky on a
# pixel and green that of the lamps, both as square roots; blue the number of the
# window it is a part of (then green is how bright its room is there); alpha 0
# where there is nothing, else how much haze is before it, from 1.
import json, pathlib, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

RAW, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parents[1] / "home/backgrounds/panelka"
NAME = "yard1"  # the app keeps pictures by their path: a changed one needs a new name
FLATS = 12


def rolled(n, salt):
    """0 to 1 from a window's number."""
    x = np.sin(n * 12.9898 + salt * 78.233) * 43758.5453
    return x - np.floor(x)


def room(n, u, v):
    """How bright a lit room is at a place in its window, seen through what hangs there."""
    kind, k = rolled(n, 1), rolled(n, 2)
    from_middle = np.abs(u - 0.5) * 2
    lamp = 0.62 + 0.38 * np.exp(-((u - 0.3 - 0.4 * k) ** 2 * 5 + (v - 0.85) ** 2 * 3))
    drapes = np.where(from_middle > 0.45 + 0.35 * k, 0.50 + 0.12 * np.sin(u * 60), lamp)
    tulle = lamp * (0.80 + 0.13 * np.sin(u * (26 + 18 * k)))
    blind = np.where(v > 0.35 + 0.4 * k, 0.55, lamp)
    plants = np.where(v < 0.16 + 0.16 * np.abs(np.sin(u * (9 + 8 * k))), 0.28, lamp)
    light = np.select([kind < 0.38, kind < 0.62, kind < 0.78, kind < 0.95], [drapes, tulle, blind, plants], lamp)
    # Now and then someone stands there.
    body = (np.abs(u - 0.62) < 0.15) & (v < 0.52) | ((u - 0.62) ** 2 * 1.3 + (v - 0.62) ** 2 < 0.012)
    return np.where((kind >= 0.95) & body, 0.15, light)


OUT.mkdir(parents=True, exist_ok=True)
flats = []
for name, gain, warm_gain in (("far", 0.52, 1.1), ("middle", 0.60, 1.2), ("near", 0.62, 1.5), ("branches", 0.30, 1.0)):
    cold, warm, a, b = (np.load(RAW / f"{name}_{kind}.npy") for kind in ("cold", "warm", "a", "b"))
    tall, wide = a.shape[:2]
    there = cold[..., 3] > (0.42 if name == "branches" else 0.5)
    window = np.round(a[..., 0] * 255).astype(int)
    window[~there | (a[..., 2] < 0.5)] = 0
    thing = np.where(there, np.round(a[..., 1] * 255), -1)
    full = np.maximum(cold[..., 3], 0.3)
    sky, lamps = cold[..., 0] / full * gain, np.maximum(warm[..., 0] / full * warm_gain - 0.012, 0)
    # The pen: a dark edge where one large thing ends before another, on the
    # darker side, so that snow keeps its rim.
    if name in ("near", "middle"):
        sizes = np.bincount((thing + 1).astype(int).ravel(), minlength=300)
        large = sizes[(thing + 1).astype(int)] > 260
        for axis in (0, 1):
            for step in (1, -1):
                other = np.roll(thing, step, axis)
                edge = (other != thing) & large & np.roll(large, step, axis) & (sky <= np.roll(sky, step, axis)) & (window == 0)
                sky = np.where(edge, sky * 0.62, sky)
    # The air glows about a lamp.
    for spot in ndimage.find_objects(ndimage.label(window == 1, np.ones((3, 3)))[0]):
        y, x = (spot[0].start + spot[0].stop - 1) / 2, (spot[1].start + spot[1].stop - 1) / 2
        size = max(spot[1].stop - spot[1].start, 1)
        yy, xx = np.mgrid[:tall, :wide]
        d = np.hypot(xx - x, yy - y)
        lamps = lamps + 0.22 * np.exp(-d / (1.3 * size + 1.0)) + 0.05 * np.exp(-d / (4.0 * size + 2.0))
    n = window.astype(float)
    glow = np.where(window >= 16, room(n, b[..., 0], b[..., 1]) ** 2, np.where(window > 0, 1.0, np.clip(lamps, 0, 1)))
    # Glass has a little of the sky in it, in some panes.
    sky = np.where(window >= 16, 0.018 + 0.05 * (rolled(n, 5) > 0.6) * (b[..., 1] > 0.5), sky)
    away = b[..., 2] * 2000
    haze = np.clip(1 - np.exp(-np.maximum(away - 70, 0) / 420), 0, 0.90) if name != "branches" else np.zeros_like(away)
    out = np.dstack([np.sqrt(np.clip(sky, 0, 1)) * 255, np.sqrt(np.clip(glow, 0, 1)) * 255, window, 1 + haze * 254])
    out[~there] = 0
    Image.fromarray(np.round(out).astype("u1"), "RGBA").save(OUT / f"{NAME}-{name}.png", optimize=True)
    if name == "near":
        # Flats for the agents: whole windows of the house at the right, apart.
        found = []
        for number in range(16, 251):
            pieces, count = ndimage.label(window == number, np.ones((3, 3)))
            for k, spot in enumerate(ndimage.find_objects(pieces)):
                y0, y1, x0, x1 = spot[0].start, spot[0].stop, spot[1].start, spot[1].stop
                if 592 <= x0 and x1 <= 776 and x1 - x0 >= 8:
                    solid = (pieces[spot] == k + 1).mean()
                    found.append((solid * (x1 - x0) * (y1 - y0), x0, y0, x1 - x0, y1 - y0))
        found.sort(reverse=True)
        for _, x, y, w, h in found:
            if len(flats) < FLATS and all(abs(x - f[0]) > 9 and abs(x - f[0]) + abs(y - f[1]) > 27 for f in flats):
                flats.append([x, y, w, h])
smoke = np.load(RAW / "smoke.npy")
side = OUT.with_name("panelka.sky.json")
sky = json.loads(side.read_text("utf8"))
sky["yard"].update(plates=[f"panelka/{NAME}-{n}.png" for n in ("far", "middle", "near", "branches")], flats=flats,
                   smoke=[[round(float(v), 1) for v in row] for row in smoke[:-1]], horizon=round(float(smoke[-1][1]), 1))
text = json.dumps(sky, indent=1)
text = re.sub(r"\[\s+([^\[\]]*?)\s+\]", lambda m: "[" + re.sub(r"\s*\n\s*", " ", m[1]) + "]", text)
side.write_text(text + "\n", "utf8", newline="\n")
