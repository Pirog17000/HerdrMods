# Massif

Mountains drawn in neon lines: islands in a black ocean that pass by at an even pace, always one way.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Massif: a terminal over neon mountains drawn in lines, a net with pluses above them](../docs/massif.jpg)

## The land

- Profiles over ridges, spurs and ravines, colored by height: wine at the shore, magenta, violet, blue, green on the very tops. Contours run round the low shores.
- Every agent is an island. At work it rises, waiting for you it glows orange, at rest it sinks. A change among them sends a ripple over the water.
- A net with pluses and small numbers (processor, memory, time, events) hangs over the slopes. It fades before the land it runs into and is hidden behind what stands higher.
- The far end and the near one are out of focus, and bright lines give a faint glow drawn out sideways.

Over each pane runs one level line; while its agent works it parts into four, each playing on its own, and they come together when it stops.

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and what moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, the striped name (a swell runs through it while an agent works), spaces as hills on a map, agent statuses as a scrap of the land, the line over a pane, a tab bar with Claude Code usage gauges, on a plain dark ground |
| `patch/`, own build | The land, the net, the focus and the glow, fitted to a window of any shape; new lines of output arriving out of random characters; a breathing cursor; thumbnails of the pictures an agent sends |

The picture was taken in a test window with made-up agents.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name massif`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Massif/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

Every mod here carries the same patch: one build serves them all, each effect set following the theme. It also carries the keyboard navigation and Claude Code key fixes listed for [Moria](../Moria/).

The land is drawn on Windows only. It took 5 to 9 percent of an RTX 3090 on the author's machine at 1700 by 1175; take it as rough. `"gold_fx": false` in `settings.json` turns the drawing off.

## Tuning

Read again when the file changes, in `backgrounds/massif.sky.json`:

- `relief`: `pace` (px a second), `strength`, `net` (how strong the net is), `veil` (the shade at the left, middle and right, 0 to 1), `sway` (how far it leans after the pointer).
- `glass`: `lens` (percent of blur at the far end and at the near one), `blur` and `clear`, `grain`.
- `bloom`: `strength`, `reach` (px), `above` (how bright a line must be to glow, 0 to 1).

`python tools/preview.py out.png t=300` draws the shader without building the app, with Chrome and the patched source (`HERDR_SOURCE` says where it is).

## Usage gauges

`home/mods/massif-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
