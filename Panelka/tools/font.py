# Michael Susha aka Pirog, 2026
# Makes the interface's font of Handjet (OFL): square pixels, bolder, a fifth larger, so
# that it stands as tall as what the stock panels are laid out for.
#   font.py <Handjet[ELGR,ELSH,wght].ttf>
import pathlib, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

NAME = "Panelka Pixel"
font = TTFont(sys.argv[1])
font = instantiateVariableFont(font, {"ELGR": 1, "ELSH": 2, "wght": (620, 620, 900)})
font["head"].unitsPerEm = round(font["head"].unitsPerEm / 1.20)
for record in font["name"].names:
    if record.nameID in (1, 3, 4, 6, 16):
        record.string = NAME.replace(" ", "") if record.nameID in (3, 6) else NAME
# Windows finds no family in the file while this table is there.
del font["STAT"]
font.save(pathlib.Path(__file__).resolve().parents[1] / "home/mods/panelka-side/fonts/PanelkaPixel.ttf")
