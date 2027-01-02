# Weft

A survey of some ground, flat as on a plotter: thin profiles in lime and green on black, in a grid of dashes and pluses.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

- Profiles lie one under another, the nearer hiding the farther, colored by height, with points where they were measured. The ground is never quite still, and goes slowly from one figure to the next: ridges, a helix, rings, a chain of circles, a pulse.
- A working agent raises the ground at its place. One that waits for you turns it orange there, with a mark and its name.
- The cells beside the survey are the agents', each with one of ten loaders made of dots. The same agent has the same loader in the sidebar, on its tab and over its pane.
- The plate under it: a scale with the processor's load and its last half minute as a graph, the time in binary (a column a digit, from the top 8, 4, 2, 1), a dial with the memory in use.

## Two parts

`home/` is the theme, layout and interface for the stock app, on a plain dark ground. `patch/` is a source patch you build yourself; the survey, the cells, the glow and all dot loaders need it, and it is drawn on Windows only.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name weft`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Weft/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

## Tuning

Read again when the file changes, in `home/backgrounds/weft.sky.json`:

- `weft`: `row` (px between profiles), `ink` (the lines at the left, middle and right), `grid`, `points`, `print`, `hold` and `change` (seconds a figure stays and takes to become the next), `sway`, `plate`, and the colors.
- `bloom`: `strength`, `reach` (px), `above` (how bright a thing must be to glow); `tube` gives a soft round glow and a streak in the color of what shines.
- `calm`: how the survey is dimmed under text: `light` is how much of it stays, `soft` (px) how wide and how soft the edge is.

How often it is drawn is in Settings, Look, Frame rate (`fps` in `settings.json`), for every mod on the patched build. More frames take more of the processor.

`python tools/preview.py out.png figure=1` draws the survey without building the app, with Chrome and the patched source (`HERDR_SOURCE` says where it is).

## Usage gauges

`home/mods/weft-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
