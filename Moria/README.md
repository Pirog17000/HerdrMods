# Moria

A dwarven hall for Herdr: near-black blue stone, parchment text, gold accents.

![The backdrop: an ASCII cavern with a bridge, gold runes on the pillars and embers below](docs/preview.png)

*The backdrop alone, without the window on top of it.*

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

It comes in two parts. The first works on the stock app. The second is a source patch you build yourself.

| Part | What you get |
| --- | --- |
| `home/`, stock app | Theme, layout, cavern backdrop, the company's camp in the sidebar, see-through pane headers, tab bar with Claude Code usage gauges |
| `patch/`, own build | Glowing layers over the backdrop, gold glint and typing sparks, the wizard and four travellers walking on the text of a terminal; a wider hall for a wider window |

The patch also carries changes that are not about the looks:

- Ctrl+PgUp/PgDn move around the window by keyboard.
- Pasted pictures get thumbnails in Claude Code chats.
- Key fixes for Claude Code on Windows (Ctrl+letter, Ctrl+Delete, Alt+P, Shift+Tab).

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the Moria layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch '{"name":"moria"}'`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Moria/patch/moria-herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

All four mods carry the same patch: one build serves [Imprint](../Imprint/), [Shaft](../Shaft/), [Phosphor](../Phosphor/) and [Moria](../Moria/), each effect set following the theme.

Run `target/release/herdr-app`. A source build does not update itself.

The travellers appear only in the `moria` theme. The glint and sparks appear in every theme; `"gold_fx": false` in `settings.json` turns off the drawing over terminals.

## Usage gauges

`home/mods/moria-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes. It is set up for two accounts, started by `claude` and `claude2`. With one account, change the line to:

```js
const ACCOUNTS = ["claude"];
```

## Redraw the backdrop

The hall is 2217×1533. The patched app takes `moria-wall2@185.png` or `moria-wall2@237.png` instead when the window is closer to that shape (1.85 or 2.37 to 1). For a size of your own, with Node 22.6+ and Chrome:

```sh
node --experimental-strip-types tools/wall.mjs <width> <height> <new-name>
```

It writes into `~/.config/herdr-app/backgrounds/`. Then point `background.image` in `layouts/moria.json` at the new name. Set `CHROME` to your Chrome if it is not in the default Windows place.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
