# Phosphor

A 1980s tube over a city at night: rain on a megacity behind the window, neon in the terminal, a chrome-striped mark in the sidebar.

![The backdrop: storm clouds lit by lightning over a megacity with a stepped pyramid, neon signs and a projected koi](docs/preview.png)

*The backdrop alone, without the window on top of it.*

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

It comes in two parts. The first works on the stock app. The second is a source patch you build yourself.

| Part | What you get |
| --- | --- |
| `home/`, stock app | Theme, layout, the city backdrop, the HERDR mark, the striped plate, a restyled sidebar, pane headers and a tab bar with segmented Claude Code usage gauges. Things in the interface move only while an agent works or calls |
| `patch/`, own build | A slowly living city: rain, clouds and fog, lightning, searchlights, windows switching, a swimming koi, signs that flicker and turn, flying cars behind the near towers. Terminal colors in the mark's inks with a neon halo; a soft wave of scanlines every few seconds; a star and broken pixels at each typed character; thumbnails of the pictures an agent sends; a wider city for a wider window |

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch '{"name":"phosphor"}'`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Phosphor/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

All four mods carry the same patch: one build serves [Imprint](../Imprint/), [Shaft](../Shaft/), [Phosphor](../Phosphor/) and [Moria](../Moria/), each effect set following the theme. Thumbnails work in every theme: beside `[image] path` lines, and for pasted pictures. It also carries the keyboard navigation and Claude Code key fixes listed for Moria.

`"gold_fx": false` in `settings.json` turns off the drawing over terminals, the glow and the weather.

## A moving picture of your own

A background picture moves when `<name>.sky.json` lies beside it. The sidecar names the moving parts (layers, sprites, lit points, car lanes), all placed as parts of the picture; `tools/art.mjs` writes one. Without it the picture is still.

## Usage gauges

`home/mods/phosphor-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## Redraw the pictures

With Node and Chrome:

```sh
node tools/art.mjs
node tools/art.mjs 2840 1533 phosphor-city@185
node tools/art.mjs 3633 1533 phosphor-city@237
```

The first is the city every app shows; the patched one takes the `@185` or `@237` picture when the window is closer to that shape (1.85 or 2.37 to 1).

It rewrites the pictures under `home/`; copy them over again. The city is a little out of focus: `SOFT` in `tools/city.js` is the blur radius. The 20% darkening under the interface is the `background` of `sidebar` and `work` in `layouts/phosphor.json`. Set `CHROME` to your Chrome if it is not in the default Windows place.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The font is under the OFL.
