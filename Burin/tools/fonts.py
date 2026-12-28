# Michael Susha aka Pirog, 2026
# The interface's book face under a name of its own: python fonts.py <folder of
# the fonts from Google Fonts>. And the name over the sidebar: black letters
# hatched in gold, cut by the engraver's own lines.
import sys, os, shutil
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

src = sys.argv[1]
mods = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../home/mods')
os.makedirs(f'{mods}/burin-side/fonts', exist_ok=True)
f = TTFont(f'{src}/Alegreya[wght].ttf')
for r in f['name'].names:
    if r.nameID in (1, 16, 4):
        r.string = 'Burin Alegreya'
    elif r.nameID in (6, 25):
        r.string = 'BurinAlegreya'
    elif r.nameID == 3:
        r.string = 'BurinAlegreya-2026'
f.save(f'{mods}/burin-side/fonts/BurinAlegreya.ttf')
shutil.copy(f'{src}/OFL-al.txt', f'{mods}/burin-side/fonts/OFL-Alegreya.txt')

K, W, H = 4, 464, 116                       # drawn large, shown at half of W x H
face = ImageFont.truetype(f'{src}/GrenzeGotisch[wght].ttf', 116 * K)
face.set_variation_by_axes([760])
im = Image.new('L', (W * K, H * K))
d = ImageDraw.Draw(im)
box = d.textbbox((0, 0), 'Herdr', font=face)
d.text(((W * K - box[2] - box[0]) / 2, (H * K - box[3] - box[1]) / 2), 'Herdr', font=face, fill=255)
m = np.asarray(im, np.float32) / 255
deep = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / K
y, x = np.mgrid[0:H * K, 0:W * K] / K
# Lines slant through the letters; a rim of solid gold holds them, and the light
# falls off to the lower right.
line = np.cos((x + y + 1.2 * np.sin(x / 19)) * 2 * np.pi / 4.6)
light = 0.86 - 0.42 * np.clip((x / W * 0.35 + y / H * 0.65), 0, 1)
cut = np.clip((line - np.cos(np.pi * light)) * 4 + 0.5, 0, 1)
a = m * np.maximum(cut, np.clip(1.9 - deep, 0, 1))
a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
os.makedirs(f'{mods}/burin-mark', exist_ok=True)
Image.fromarray(np.dstack([np.full((H, W), 226), np.full((H, W), 184), np.full((H, W), 62), a * 255]).astype(np.uint8), 'RGBA').save(f'{mods}/burin-mark/mark.png')
