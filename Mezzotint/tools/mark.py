# Michael Susha aka Pirog, 2026
"""Draws the name over the sidebar: heavy letters that fall apart into a dither
at the foot. The edge of the dither is a wave, a frame for each place of it.

    python tools/mark.py        writes home/mods/mezzotint-mark/herdr-<n>.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

# In pixels of a screen at 125%, where it is shown one to one. All of it keeps to
# the grid of dots, so none is cut.
DOT = 3
W, H, FRAMES = 291, 51, 24
LETTER, GAP, STEM = 51, 9, 18
INK = (232, 230, 224)
FINE = 8  # samples for a pixel
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16

Y, X = (np.mgrid[0:H * FINE, 0:W * FINE] + 0.5) / FINE


def box(x0, y0, x1, y1, top=0, foot=0):
    """A box, its right corners rounded."""
    inside = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    for r, cy, off in ((top, y0 + top, Y < y0 + top), (foot, y1 - foot, Y > y1 - foot)):
        inside &= ~((X > x1 - r) & off & ((X - x1 + r) ** 2 + (Y - cy) ** 2 > r * r))
    return inside


def letter(name, x):
    end, stem = x + LETTER, box(x, 0, x + STEM, H)
    if name == "H":
        return stem | box(end - STEM, 0, end, H) | box(x, 18, end, 30)
    if name == "E":
        return stem | box(x, 0, end, 12) | box(x, 18, end - 6, 30) | box(x, 39, end, H)
    if name == "D":
        return box(x, 0, end, H, 25, 25) & ~box(x + STEM, 12, end - STEM, 39, 12, 12)
    bowl = box(x, 0, end, 30, 15, 15) & ~box(x + STEM, 12, end - STEM, 18, 3, 3)
    return stem | bowl | box(end - STEM, 27, end, H, 15) | box(x + STEM, 18, end - 6, 30)


def main():
    out = Path(__file__).parent.parent / "home/mods/mezzotint-mark"
    name = np.any([letter(c, n * (LETTER + GAP)) for n, c in enumerate("HERDR")], axis=0)
    name = name.reshape(H, FINE, W, FINE).mean((1, 3))
    y, x = np.mgrid[0:H, 0:W] // DOT
    for n in range(FRAMES):
        wave = np.sin(2 * np.pi * (x * DOT / W * 1.5 - n / FRAMES))
        full = np.clip(1.5 - 1.25 * (y + 0.5) * DOT / H + 0.17 * wave, 0.12, 1)
        shown = name * (full > BAYER[y % 4, x % 4])
        rgba = np.dstack([np.full_like(shown, c) for c in INK] + [shown * 255]).round().astype(np.uint8)
        Image.fromarray(rgba).save(out / f"herdr-{n}.png", optimize=True)


main()
