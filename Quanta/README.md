# Quanta

A Swiss poster on quantum physics in black, grey and yellow: slabs, discs and a lattice of small signs with wave fields running through it.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Quanta: a terminal over a black and yellow poster with fields of small signs](../docs/quanta.jpg)

## What goes on

- Seven fields come round in turn: two slits, orbitals, tunnelling, beams, a vortex, a vibrating plate and plain signs. They run faster while agents work.
- A change among your agents sends a ripple through the sheet.
- Words, formulas and great titles come and go on its modules; some tell what the herd is doing.
- A liquid yellow web wanders over it all, its joints sliding along the frame of the work area.

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and what moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, the name with a table of the herd, spaces as elements, agent statuses as signs of the lattice, pane headers, a tab bar with Claude Code usage gauges, over a still poster |
| `patch/`, own build | Everything above that moves behind the text, fitted to a window of any shape; new lines of output arriving out of random characters; a breathing cursor; thumbnails of the pictures an agent sends |

The picture was taken in a test window with made-up agents.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name quanta`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Quanta/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

Every mod here carries the same patch: one build serves them all, each effect set following the theme. It also carries the keyboard navigation and Claude Code key fixes listed for [Moria](../Moria/).

The lattice and the web are drawn on Windows only. `"gold_fx": false` in `settings.json` turns the drawing off.

## Tuning

Read again when the file changes, in `backgrounds/quanta.sky.json`, under `lattice`: `fields` and `grounds` (`order`, `hold` and `change` seconds), `cell` (px), `strength`, `signs`, `veil` (the shade at the left, middle and right, 0 to 1), `web`, `words`. Beside it, `calm` is the poster under text: `blur` in px, `light` it keeps, `cap` on what is brightest, `reach` (how far around text, 1 is about 150 px). `python tools/scene.py` writes the file anew, all its words included.

`python tools/preview.py out.png field=1 ground=0` draws the shader without building the app, with Chrome and the patched source (`HERDR_SOURCE` says where it is).

## Usage gauges

`home/mods/quanta-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The fonts are under the SIL Open Font License, its text beside them.
