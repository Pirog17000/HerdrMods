# Mezzotint

One grid, five drawings, black and white with a single orange: cloth in strokes, blocks in a dither, cells that round off, plates and needles. They turn into one another module by module.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

## The raster

- It goes by steps: every second and a half the drawing moves, eases to a stop and stands.
- In plates and needles the orange centers walk, each step a random way. Among the needles there is always one, and one more for every agent that waits for you.
- In cells a whole shape turns orange for every agent that waits, and dissolves in the same dither the blocks are made of. With nobody waiting one lights up now and then.
- Around it all a scale with the processor's load on it, and readings of the machine and the herd.

Statuses are tiles of sixteen dots: they breathe at work, fill up when done, turn orange when an agent needs you.

## Two parts

`home/` is the theme, layout and interface for the stock app, on a plain dark ground. `patch/` is a source patch you build yourself; the raster needs it and is drawn on Windows only.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name mezzotint`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Mezzotint/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

## Tuning

Read again when the file changes, `raster` in `backgrounds/mezzotint.sky.json`: `order` (which scenes, in what order), `hold` and `change` (seconds each stays and takes to become the next), `ink` (how bright at the left, middle and right, 0 to 1), `plate` (how dark it is under the sidebar and tabs), `screen` (how dark a screen over the work area), `accent`, `stride` (how far the cloth goes in a step), `sway` (how far the cloth leans after the pointer), `print` (the scale and readings, 0 hides them). Beside it, `blur` in `glass` softens the raster, 10 is 2 px (`clear` is the same for the moments it clears), and `grain` is white noise over it all, in percent, drifting between the two. A `calm`, not used here, dims and blurs the raster under text: `blur` in px, `light` it keeps, `cap` on what is brightest, `reach` past the text.

`python tools/preview.py out.png scene=2` draws the shader without building the app, and `python tools/preview.py live.html` a page that moves (keys 1 to 5), with Chrome and the patched source (`HERDR_SOURCE` says where it is).

## Usage gauges

`home/mods/mezzotint-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
