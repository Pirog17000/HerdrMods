# Michael Susha aka Pirog, 2026
# Which plates there are and how each is cut: python plates.py [name...], after
# draw.py has drawn them.
import os, sys, time
import engrave

HOME = os.environ.get('BURIN_PLATES', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../home/backgrounds/burin'))
SOFT = dict()
ROCK = dict(gamma=0.95, punch=0.35, black=0.02)
PLATES = {
    'wood-air': SOFT, 'wood-ridge': ROCK, 'wood-massif': ROCK,
    **{f'wood-{i:02}': SOFT for i in range(1, 16)},
}
if __name__ == '__main__':
    os.makedirs(HOME, exist_ok=True)
    for name in sys.argv[1:] or PLATES:
        t = time.time()
        print(name, engrave.engrave(name, os.path.join(HOME, name + '.burin'), **PLATES[name]), round(time.time() - t, 1), 's', flush=True)
