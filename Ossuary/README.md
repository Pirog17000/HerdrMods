# Ossuary

Forged iron and bone: a crest, a shield for every space, plates that glow red hot, and an old wall behind the text. All of it is vector drawing.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Ossuary: a terminal in a forged iron frame with skulls at its corners](../docs/ossuary.jpg)

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and what moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, the crest, a shield for each color of a space, iron plates (the open one red hot), agents in slots lit by their state, animated signs of state, the rails of the frame, a tab bar with Claude Code usage gauges |
| `patch/`, own build | The wall, under a lamp that burns up slowly as the machine and the agents get busy; the ironwork on the corners and sides of the frame; a faint moving grain; a breathing cursor; thumbnails of the pictures an agent sends |

The picture was taken in a test window with made-up agents.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name ossuary`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Ossuary/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

Every mod here carries the same patch: one build serves them all, each effect set following the theme. It also carries the keyboard navigation and Claude Code key fixes listed for [Moria](../Moria/).

The grain is drawn on Windows only. `"gold_fx": false` in `settings.json` turns the drawing off.

## Tuning

Read again when the file changes, in `backgrounds/ossuary.sky.json`:

- `wall`: `layers`, `veil` (the shade at the left, middle and right, 0 to 1), `sway` (how far it leans), `shade`.
- `fittings`: the ironwork and the part of the layout each piece sits on. A changed picture there shows after a restart.
- `glass`: `blur` and `clear` in percent, `every` and `takes` in seconds, `grain`.

## Redraw the ironwork

With Python, `numpy` and `fonttools`:

```sh
python tools/pieces.py
python tools/hall.py
```

The first draws the interface and the frame, the second the wall. Copy `home/` over again.

## Usage gauges

`home/mods/ossuary-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The fonts are under the SIL Open Font License, its text beside them.
