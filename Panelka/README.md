# Panelka

A yard among five-storey panel houses on a cold winter night: few inks, Bayer's dither, lit windows, a heating plant smoking on the horizon.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Panelka: a terminal over a dithered winter yard between panel houses, some windows lit](../docs/panelka.jpg)

## The yard

- Thirty inks and an 8 by 8 dither. The plates hold light, not colors, and the shader dithers them as it draws, so a window that lights up or smoke that thins changes pixel by pixel.
- Every agent is a flat in the near house: at work its light is on, waiting for you it glows red, at rest it is dark. The other windows live their own lives.
- The plant smokes the more the busier the processor is.
- Snow falls, lamps on the stacks blink, someone smokes under a street lamp. The view leans a little after the pointer.

A string of lights hangs over each pane and runs while its agent works. Spaces are small houses, statuses are windows.

## Two parts

`home/` is the theme, layout and interface for the stock app, on a plain dark ground. `patch/` is a source patch you build yourself; the yard needs it and is drawn on Windows only.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`) and start the app again: it reads the font at the start.
2. Press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name panelka`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Panelka/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

## Tuning

Read again when the file changes, `yard` in `backgrounds/panelka.sky.json`: `veil` (the shade at the left, middle and right, 0 to 1), `lit` (how many windows are lit), `snow` (how much of it), `sway` (how far the view leans). Beside it, `calm` is the yard under text: `blur` in px, `light` it keeps, `cap` on what is brightest.

To change the yard itself: `blender -b -P tools/yard.py -- <folder>`, then `python tools/pack.py <folder>` (give `NAME` in it a new value, pictures are cached by path). `python tools/preview.py out.png t=300` draws the shader without building the app, with Chrome and the patched source (`HERDR_SOURCE` says where it is). `tools/font.py` makes the font of Handjet.

## Usage gauges

`home/mods/panelka-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
