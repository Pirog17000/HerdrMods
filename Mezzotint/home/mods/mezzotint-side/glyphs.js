// Michael Susha aka Pirog, 2026
// Statuses as a tile of the raster behind them: sixteen cells in an ordered
// dither, drawn frame by frame from the clock.
import { div } from "gpui-kit";

export const FRAME = 60; // ms between frames while something moves
let live = false; // something drawn last time was moving
const seen = new Map(); // key -> { status, at, from }

// For the view's timer: whether to draw again. Asking clears it.
export function moving() {
  const was = live;
  live = false;
  return was;
}

const ORDER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const clamp = (v) => Math.min(1, Math.max(0, v));
const ease = (p) => { const x = clamp(p); return x * x * (3 - 2 * x); };
// How much of cell `i` is there when the tile is `level` full.
const grown = (level, i) => clamp((level - ORDER[i] / 16) * 9);

// How full a tile is: at work it breathes.
function full(status, t) {
  if (status === "working") return 0.5 + 0.4 * Math.sin(t / 620);
  return status === "blocked" || status === "done" ? 1.1 : 0.12;
}

function level(key, status) {
  const t = Date.now();
  const known = seen.get(key);
  // First sight is not a change: nothing to animate.
  if (!known) seen.set(key, { status, at: 0, from: 0 });
  else if (known.status !== status) seen.set(key, { status, at: t, from: full(known.status, t) });
  const { at, from } = seen.get(key);
  const p = ease((t - at) / 700);
  if (p < 1 || status === "working" || status === "blocked") live = true;
  return from + (full(status, t) - from) * p;
}

const dot = (x, y, color, o) => div().absolute().left(x).top(y).w(3).h(3).bg(color).opacity(o);

export function quad(key, color, status) {
  const l = level(key, status);
  // Who waits glows.
  const glow = status === "blocked" ? 0.78 + 0.22 * Math.sin(Date.now() / 380) : 1;
  return div().relative().flex_none().w(15).h(15)
    .children(ORDER.map((_, i) => dot((i % 4) * 4, (i >> 2) * 4, color, 0.13 + 0.87 * grown(l, i) * glow)));
}

// Over the pane: a strip of the same, a swell running through it.
const COLUMNS = 16;
export function row(color) {
  live = true;
  const t = Date.now() / 420;
  return div().relative().flex_none().w(COLUMNS * 4).h(8).children(Array.from({ length: COLUMNS * 2 }, (_, i) => {
    const x = i % COLUMNS, y = i < COLUMNS ? 0 : 1;
    const l = 0.42 + 0.46 * Math.sin(x * 0.42 - t);
    return dot(x * 4, y * 4, color, 0.10 + 0.80 * grown(l, (x % 4) + y * 4));
  }));
}
