# Shaft

A black tube seen close. Behind your terminal the app keeps drawing: things built of scan lines, a city in dots, the herd's own lines, one screen breaking into the next with interference.

Built on Herdr **0.1.21**, used on Windows. Other systems are untested.

![Shaft: a terminal over a dotted city with a turning district](../docs/shaft.jpg)

## Screens

Each stays about a minute and a half, then breaks into the next.

- **Tower**: an arcology in elevation; lifts run, two and one for every agent at work, and windows burn with the processor load.
- **City**: a skyline in dots at three depths, a mountain, and a district turning in the air, its working towers named after agents (pictured).
- **Circuit**: a chip for each agent, buses to the core, pulses that multiply with the load.
- **Herd page**: a headline of dots that flies apart into the next word, the agents as a menu, a journal of who started, finished or got stuck, load and memory as graphs.
- **Floor plan**: a room for each agent, lit while it works; whoever works walks the corridor.
- **Station**: rings turning about a core, the agents' names on the modules of the outer one.
- **Mix**: the tower and the city behind a long journal.

The whole backdrop is blurred, clears a little every twenty seconds and goes soft again, under a faint noise that never holds still. Text and cursor stay sharp. The picture was taken as it cleared, in a test window with made-up agents.

## Two parts

The first works on the stock app. The second is a source patch you build yourself, and everything that moves behind the text needs it.

| Part | What you get |
| --- | --- |
| `home/`, stock app | The theme and layout, a still black screen with register crosses, the mark with the count of agents at work, agent statuses as red lamps (lighting in turn at work, one at rest), lamps running over a busy pane, a tab bar with Claude Code usage gauges |
| `patch/`, own build | The screens above, fitted to a window of any shape, and the interference between them; the glass (Windows only); wide picture tears and a slow wave of parted colors; new lines of output arriving out of random characters; a breathing, glowing cursor; printed colors in the terminal; thumbnails of the pictures an agent sends, several to a message, with a viewer that steps through them |

## Install the look

1. Copy what is inside `home/` into `~/.config/herdr-app/` (on Windows `%USERPROFILE%\.config\herdr-app\`).
2. Switch to the layout: press Ctrl+Shift+L until it shows, or run `herdr-app do layout.switch --name shaft`.

## Build the patched app

You need Rust 1.95.0, Zig 0.16.0 and the other requirements in Herdr's [build from source](https://github.com/herdrdev/herdr-app#build-from-source) notes.

```sh
git clone --recurse-submodules --branch v0.1.21 https://github.com/herdrdev/herdr-app
cd herdr-app
git apply path/to/Shaft/patch/herdr-0.1.21.patch
cargo build --release --locked -p herdr-app
```

All four mods carry the same patch: one build serves [Imprint](../Imprint/), [Shaft](../Shaft/), [Phosphor](../Phosphor/) and [Moria](../Moria/), each effect set following the theme.

It changes the app's vendored Windows renderer to get a real blur behind the text (noted in `vendor/PATCHES.md`). On other systems the backdrop is drawn without it, and the processor and memory readings stay at zero there.

The moving backdrop costs processor time: 23 to 38 percent of one core for the whole window on the author's machine, against about 29 without the screens in the same run; the machine was busy, so take it as rough. It draws fifteen frames a second. The blur and noise run on the graphics card. `"gold_fx": false` in `settings.json` turns all of it off.

## What is real

The right-hand scale is this machine's processor load, the ruler at the foot its memory, the line at the top the time and how many agents work. Lifts, chips, rooms, modules and towers follow your agents, and the journal is what they did. `SYSTEM RESET` turns red only above 85 percent load. Sector, node and coordinate numbers are decoration.

## Tuning

Read again when the file changes, in `backgrounds/shaft4.sky.json`:

- `stage`: `order` (any of `tower`, `city`, `circuit`, `feed`, `plan`, `mix`, `station`), `hold` seconds a screen stays (give or take a third), `glitch` seconds the change takes.
- `glass`: `blur` and `clear` in percent, `every` and `takes` in seconds, `grain` (the noise, from and to, in percent).
- `frame` (ms between frames), `tear`, `wave`, `drifts`, `windows`.

## Usage gauges

`home/mods/shaft-tabs/usage.js` asks Claude Code for `/usage` every 15 minutes, for two accounts started by `claude` and `claude2`. With one account, change the line to `const ACCOUNTS = ["claude"];`.

## Redraw the pictures

With Node and Chrome (the lettering of the mark is Bahnschrift, which Windows ships), and `Imprint/` beside this folder for its dust:

```sh
node tools/art.mjs
```

It rewrites the pictures under `home/`; copy them over again. Set `CHROME` to your Chrome if it is not in the default Windows place.

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
