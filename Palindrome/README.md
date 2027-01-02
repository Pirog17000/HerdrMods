# Palindrome

A wall of machinery that reads the same from both sides: dark plates over one another, hairlines, rods, lamps and small print, in black and white. It never stands still and never repeats a step; it is always slowly on its way from one plan to the next.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

## The wall

- Near three hundred parts, folded into four, each with a place in five plans. Every spot of the wall changes in its own time, so no plan is ever whole.
- Behind them a second wall of small chambers creeps in bands out of the seam and into it.
- Half of the segmented meters show the processor, the other half the memory. The rods run brighter while an agent works.
- Around it all a scale with the processor's load on it, and readings of the machine and the herd.

Statuses are small plans of their own: the same few bars move from one to the next. Amber is only for an agent that waits for you.

## Two parts

`home/` is the theme, layout and interface for the stock app, on a plain dark ground. `patch/` is a source patch you build yourself; the wall needs it and is drawn on Windows only.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name palindrome`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Palindrome/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

## Tuning

Read again when the file changes, `palindrome` in `backgrounds/palindrome.sky.json`: `pace` (seconds from one plan to the next), `light` (how bright all of it is), `ground` (the bare ground), `grain`, `deep` (how much there is of the wall behind), `pulse` (how bright the rods run while nobody works, and while somebody does), `plate` (how dark it is under the sidebar and tabs), `accent` (the mark on the scale), `print` (the scale and readings, 0 hides them). Beside it, `calm` is the shadow under text: `light` is how much of the wall is left there, `reach` how far past the text it goes (0.32 is two lines), `blur` and `cap` would also soften the wall there and hold back what is brightest.

The plans are drawn by hand in `tools/forms.txt`, a part a line; `python tools/forms.py` adds the small works, finds each part its place in every plan and writes `backgrounds/palindrome.wall.json`, which the app reads when it starts.

`python tools/preview.py out.png t=100` draws the shader without building the app, and `python tools/preview.py live.html` a page that moves (keys 1 to 5, space is faster), with Chrome and the patched source (`HERDR_SOURCE` says where it is).

## Usage gauges

`home/mods/palindrome-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
