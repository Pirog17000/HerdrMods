// Michael Susha aka Pirog, 2026
// Statuses as signs of the files they stand for, drawn frame by frame from the
// clock: a diamond loading, a prompt that waits for you, an open folder, a
// closed one.
import { div, svg } from "gpui-kit";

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

// A sign `size` px across with its middle at x, y.
const sign = (name, x, y, size, color, o) =>
  svg(`mods/iris-pane/${name}.svg`).absolute().left(x - size / 2).top(y - size / 2).size(size).text_color(color).opacity(o);

export function quad(key, color, status) {
  const age = since(key, status);
  const box = div().relative().flex_none().w(16).h(17);
  const t = Date.now();
  if (status === "working") {
    live = true;
    // The core fills the diamond, and an echo of it leaves.
    const k = (t % 1800) / 1800;
    return box.children([
      sign("diamond", 8, 8.5, 14, color, 0.95),
      sign("core", 8, 8.5, 3 + 6 * ease(k), color, 1 - 0.75 * ease(k)),
    ]);
  }
  if (status === "blocked") {
    live = true;
    return box.child(sign("ask", 8, 8.5, 15, color, 0.5 + 0.5 * breath(t, 2200)));
  }
  const p = ease(age / 700);
  if (p < 1) live = true;
  if (status === "done") return box.child(sign("open", 8, 8.5, 11 + 4 * p, color, 0.4 + 0.6 * p));
  return box.child(sign("folder", 8, 8.5, 14, color, 0.8));
}

// Over the pane: folders dealt one behind another, a light running through them.
export function row(color) {
  live = true;
  const count = 7;
  const t = Date.now();
  return div().relative().flex_none().w(count * 9 + 10).h(18).children(Array.from({ length: count }, (_, i) =>
    sign("folder", 9 + i * 9, 9, 15, color, 0.25 + 0.75 * breath(t, 2100, -i / count) ** 2)));
}
