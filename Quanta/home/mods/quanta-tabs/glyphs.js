// Michael Susha aka Pirog, 2026
// Statuses as the signs of the sheet, drawn frame by frame from the clock: the
// three marks turning into one another while an agent works, an hourglass that
// tips over while it waits for you, a whole box when it is done, four ticks at
// rest.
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

// A sign `size` px across with its middle at x, y.
export const sign = (name, x, y, size, color, o = 1) =>
  svg(`mods/quanta-side/art/${name}.svg`).absolute().left(x - size / 2).top(y - size / 2).size(size).text_color(color).opacity(o);

const MARKS = ["box", "tie", "spark"];

// The mark shown at `t`: each shrinks away at the end of its turn and the next
// one grows.
export function turning(names, t, turn, size, color) {
  const n = Math.floor(t / turn), k = t / turn - n;
  const grown = 0.4 + 0.6 * ease(k / 0.16) * (1 - ease((k - 0.84) / 0.16));
  return sign(names[n % names.length], 8, 8.5, size * grown, color, grown);
}

export function quad(key, color, status) {
  const age = since(key, status);
  const box = div().relative().flex_none().w(16).h(17);
  const t = Date.now();
  if (status === "working") {
    live = true;
    return box.child(turning(MARKS, t, 1100, 13, color));
  }
  if (status === "blocked") {
    live = true;
    return box.child(turning(["glass", "tie"], t, 2100, 13, color));
  }
  const p = ease(age / 700);
  if (p < 1) live = true;
  if (status === "done") return box.child(sign("box", 8, 8.5, 5 + 8 * p, color));
  return box.child(sign("spark", 8, 8.5, 10, color, 0.8));
}

// Over the pane: a row of cells with a wave going through them.
export function row(color) {
  live = true;
  const count = 14, step = 8;
  const t = Date.now() / 1000;
  return div().relative().flex_none().w(count * step).h(18).children(Array.from({ length: count }, (_, i) => {
    const k = 0.5 + 0.5 * Math.cos(i * 0.62 - t * 2.4);
    const size = 1.5 + 5 * k * k;
    return div().absolute().left(i * step + (step - size) / 2).top(9 - size / 2).size(size).bg(color).opacity(0.35 + 0.65 * k);
  }));
}
