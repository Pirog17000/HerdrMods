# Michael Susha aka Pirog, 2026
# The two faces under names of their own: python fonts.py <folder of the fonts
# from Google Fonts>. The worn capitals have no Cyrillic: such names are set in
# the other one.
import os, shutil, sys
from fontTools.ttLib import TTFont

src, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
out = f'{here}/../home/mods/ossuary-side/fonts'
os.makedirs(out, exist_ok=True)
os.makedirs(f'{here}/fonts', exist_ok=True)
for file, family, style, bold, to in (
    ('philosopher-Philosopher-Regular.ttf', 'Ossuary Philosopher', 'Regular', False, 'OssuaryPhilosopher-Regular.ttf'),
    ('philosopher-Philosopher-Bold.ttf', 'Ossuary Philosopher', 'Bold', True, 'OssuaryPhilosopher-Bold.ttf'),
    ('imfelldoublepicasc-IMFeDPsc28P.ttf', 'Ossuary Fell', 'Regular', False, 'OssuaryFell.ttf'),
):
    f = TTFont(f'{src}/{file}')
    ps = family.replace(' ', '') + '-' + style
    for r in list(f['name'].names):
        if r.nameID in (1, 16):
            r.string = family
        elif r.nameID in (2, 17):
            r.string = style
        elif r.nameID == 4:
            r.string = f'{family} {style}'
        elif r.nameID in (6, 25):
            r.string = ps
        elif r.nameID == 3:
            r.string = ps + '-2026'
    f.save(f'{out}/{to}')
shutil.copy(f'{src}/philosopher-OFL.txt', f'{out}/OFL-Philosopher.txt')
shutil.copy(f'{src}/imfelldoublepicasc-OFL.txt', f'{out}/OFL-IMFell.txt')
shutil.copy(f'{out}/OssuaryFell.ttf', f'{here}/fonts/OssuaryFell.ttf')
