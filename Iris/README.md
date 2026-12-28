# Iris

An operating system from a film that was never made: folder panels in teal and blue over dark windows, a great iris turning among them.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Iris: a terminal over dark panels with a great turning iris](../docs/iris.jpg)

## Screens

Each stays a minute and a half, then breaks into the next with a short glitch.

- **Iris**: a great iris of light and fibers, another behind it; the pupil opens with the processor load (pictured).
- **History**: one window dealt out in depth.
- **Logs**: trees of files, your agents among them.

Small windows come and go around them, with instruments about order running out, matter falling apart and strings that shiver. An agent that waits for you asks in a window of its own.

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and what moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, the mark, folder panels for spaces and agents, agent statuses as signs of files (loading, a prompt that waits, an open folder, a closed one), pane headers, a tab bar with Claude Code usage gauges, over a still dark screen |
| `patch/`, own build | The screens above, drawn live and fitted to a window of any shape; the blur that clears now and then; a soft band that parts the colors as it passes; new lines of output arriving out of random characters; a breathing cursor; thumbnails of the pictures an agent sends |

The picture was taken in a test window with made-up agents.

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name iris`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Iris/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

Every mod here carries the same patch: one build serves them all, each effect set following the theme. It also carries the keyboard navigation and Claude Code key fixes listed for [Moria](../Moria/).

The iris, the blur and the parting of colors are drawn on Windows only. `"gold_fx": false` in `settings.json` turns the drawing off.

## Tuning

Read again when the file changes, in `backgrounds/iris.sky.json`:

- `stage`: `order` (any of `iris`, `history`, `logs`), `hold` seconds a screen stays, `glitch` seconds the change takes, `alpha` (how strong it all is), `ink` and `accent`.
- `glass`: `blur` and `clear` in percent, `every` and `takes` in seconds, `grain` (the noise, from and to, in percent).
- `scanline`: `every` from and to in seconds, `takes`, `height` and `spread` in screen pixels.

## Usage gauges

`home/mods/iris-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The fonts are under the SIL Open Font License, its text beside them.
