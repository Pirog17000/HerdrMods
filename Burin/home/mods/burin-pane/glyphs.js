// Michael Susha aka Pirog, 2026
// Statuses as a ball cut in five strokes, drawn frame by frame from the clock.
import { div } from "gpui-kit";

export const FRAME = 60; // ms between frames while something moves
let live = false; // something drawn last time was moving
const seen = new Map(); // key -> { status, at }

// For the view's timer: whether to draw again. Asking clears it.
export function moving() {
  const was = live;
  live = false;
  return was;
}

function since(key, status) {
  const known = seen.get(key);
  if (known?.status === status) return Date.now() - known.at;
  // First sight is not a change: nothing to animate.
  seen.set(key, { status, at: known ? Date.now() : 0 });
  return known ? 0 : 1e9;
}

const ease = (p) => { const x = Math.min(1, Math.max(0, p)); return x * x * (3 - 2 * x); };
const breath = (t, period, phase = 0) => 0.5 - 0.5 * Math.cos((t / period + phase) * Math.PI * 2);

const LONG = [7, 11, 13, 11, 7]; // the ball's strokes, px
const STEP = 3;

// A stroke is as thick as the light on it, 0 to 1.
const ball = (color, light, opacity = 1) =>
  div().relative().flex_none().w(14).h(17).children(LONG.map((long, i) => {
    const thick = 0.7 + 2.1 * light(i);
    return div().absolute().left(7 - long / 2).top(8.5 + (i - 2) * STEP - thick / 2).w(long).h(thick).rounded(thick / 2).bg(color).opacity(opacity);
  }));

// At work the light goes round the ball; a call swells and thins whole; a
// finished one fills once and stays; at rest it is a thread of lines.
export function quad(key, color, status) {
  const age = since(key, status);
  const t = Date.now();
  if (status === "working") {
    live = true;
    return ball(color, (i) => breath(t, 2100, -i * 0.17));
  }
  if (status === "blocked") {
    live = true;
    const k = breath(t, 1500);
    return ball(color, () => 0.15 + 0.85 * k, 0.55 + 0.45 * k);
  }
  const p = ease(age / 900);
  if (p < 1) live = true;
  if (status === "done") return ball(color, () => 0.1 + 0.75 * p);
  return ball(color, () => 0.05, 0.7);
}

// Over the pane: a row of upright strokes, the light passing along it.
export function row(color) {
  live = true;
  const count = 22;
  const t = Date.now();
  return div().relative().flex_none().w(count * 4).h(16).children(Array.from({ length: count }, (_, i) => {
    const thick = 0.6 + 2.4 * breath(t, 2600, -i / count) ** 2;
    return div().absolute().left(i * 4 + 2 - thick / 2).top(3).w(thick).h(11).rounded(thick / 2).bg(color).opacity(0.85);
  }));
}
