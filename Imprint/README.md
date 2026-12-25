# Imprint

A quiet print for a terminal, in two layouts that share their mods.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

## Imprint

Graphite paper: a figure engraved in a line screen, register marks, scales, grain and dust. With the patched app six figures come round in turn (ring, rounded cube, knot, thick Moebius band, thick lozenge, flattened sphere), each turning a little while it stands and recut into the next line by line, over readings that mean nothing in particular. The stock app keeps the still ring.

![Imprint: a terminal over a graphite print of an engraved knot](docs/imprint.jpg)

## Imprint Deck

An old teal tube under dust: a scope with turning rings, terminals typing out of focus behind the text, a small block-headed badge.

![Imprint Deck: a terminal over a teal screen with a scope and faint background terminals](docs/deck.jpg)

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and most of what moves needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | Both themes and layouts, the still backdrops, the sidebar mark with a row of ticks that runs while an agent works, agent statuses as square cells (four filling in turn at work, drawing into one at rest; a row of dots that becomes cells and a line over the pane), a tab bar with Claude Code usage gauges. In Deck the scope is empty: the app draws it |
| `patch/`, own build | Drifting dust; in Imprint the turning figures, their captions and a soft scanline every 5 to 8 seconds; marks that hold to the edges of a window of any shape; in Deck the scope, the background terminals, wide picture tears, a slow wave of parted colors; new lines of output arriving out of random characters; a breathing, glowing cursor; printed colors in the terminal; dust sparks at typed characters (Imprint only); thumbnails of the pictures an agent sends |

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to a layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name imprint` (or `imprint-deck`).

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Imprint/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

All four mods carry the same patch: one build serves [Imprint](../Imprint/), [Shaft](../Shaft/), [Phosphor](../Phosphor/) and [Moria](../Moria/), each effect set following the theme. It changes the app's vendored Windows renderer, for Shaft's blur behind the text and Imprint's parting of colors (noted in `vendor/PATCHES.md`). It also carries the keyboard navigation and Claude Code key fixes listed for Moria.

The moving Deck costs processor time: about a third of one core on the author's machine with the window in front and full of text. `"gold_fx": false` in `settings.json` turns all of it off.

## Tuning

Everything below is read again when the file changes.

- `backgrounds/imprint-deck3.sky.json`: `consoles` (place, size, `alpha`, `blur`, speed and line templates), `scope`, `tear` (`every`, `odds`), `wave`, `drifts`, `windows`.
- `backgrounds/imprint.sky.json`, `engraving`: place and reach of the figure, `hold` seconds it stands, `morph` seconds the change takes, `turn` degrees a second, `dispersion` (how far red and blue part at its edges), `order`, the `caption`, and `anchor` (which edges it holds to).
- `backgrounds/imprint.sky.json`: `scanline` (`every` from and to in seconds, `takes`, `height` and `spread` in screen pixels) and `pieces`, the marks with the edges each holds to.
- `themes/imprint*.json`, under `colors`: `print_a` and `print_b` make a theme a print (their colors are the off-register ghosts); `print_white` softens white; `caret` gives the breathing cursor; `decode` makes new lines arrive out of noise; `ember_a`..`ember_c` give typing its sparks.

How fast lines decode is in the code: `SPEED` in `src/terminal/gold/decode.rs`.

## Usage gauges

`home/mods/imprint-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## Redraw the pictures

With Node and Chrome; the lettering comes from fonts Windows ships (Yu Gothic, MS Gothic, Bahnschrift, Consolas):

```sh
node tools/art.mjs
node tools/deck.mjs
```

They rewrite the pictures under `home/`; copy them over again. Set `CHROME` to your Chrome if it is not in the default Windows place.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
