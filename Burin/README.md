# Burin

Engravings after the burin of Gustave Doré, white lines on black paper, under a hatched gold name.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Burin: a terminal over an engraved pit of seven circles](../docs/burin.jpg)

## Views

Each stands a minute and a half and is then recut into the next, row by row.

- **The swell**: a sea of long waves, always on the move.
- **The wood**: a massif behind fifteen depths of firs that slide past one another.
- **The pit**: seven circles going down (pictured).

Everything is made of strokes that swell with the light and thin out in the shade; the light wanders.

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and what moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, the engraved name, agent statuses, pane headers, a tab bar with Claude Code usage gauges, on plain black paper |
| `patch/`, own build | The three views, cut live and fitted to a window of any shape; a faint moving grain; a breathing cursor; thumbnails of the pictures an agent sends |

The picture was taken in a test window with made-up agents.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name burin`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Burin/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

Every mod here carries the same patch: one build serves them all, each effect set following the theme. It also carries the keyboard navigation and Claude Code key fixes listed for [Moria](../Moria/).

The views are drawn on Windows only. `"gold_fx": false` in `settings.json` turns the drawing off.

## Tuning

Read again when the file changes, in `backgrounds/burin.sky.json`:

- `burin`: `hold` and `morph` seconds, `views` (which, in what order, and how bright the ink of each is), `veil` (the shade at the left, middle and right, 0 to 1), `sway` (how far it leans after the pointer), `ink`, `paper`.
- `glass`: `blur` and `clear` in percent, `every` and `takes` in seconds, `grain`.

## Redraw the wood

With Python, `numpy`, `opencv-python` and `numba`:

```sh
python tools/draw.py
python tools/plates.py
```

The first draws the plates, the second cuts them into strokes and writes them under `home/`. What they pass between them lies in `tools/work/`, or where `BURIN_WORK` says.

## Usage gauges

`home/mods/burin-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The font is under the SIL Open Font License, its text beside it.
