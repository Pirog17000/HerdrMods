// Michael Susha aka Pirog, 2026
// Statuses as a scrap of the land, drawn frame by frame from the clock: a ridge
// that a swell runs under while an agent works, a cross of the net that breathes
// while it waits for you, a summit when it is done, level ground at rest.
import { PathBuilder, div } from "gpui-kit";

export const FRAME = 50; // ms between frames while something moves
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

// A line through `points`, over the whole of the element it is put in.
export const stroke = (points, width, color) => {
  const path = PathBuilder.stroke(width);
  points.forEach(([x, y], i) => (i ? path.line_to(x, y) : path.move_to(x, y)));
  return globalThis.window.paint_path(path.build(), color).absolute().top(0).left(0).size_full();
};

// A profile from `x0` to `x1` at height `y`, a hill `tall` px high at `at`.
const profile = (x0, x1, y, at, tall, wide) => {
  const points = [];
  for (let x = x0; x <= x1 + 0.01; x += (x1 - x0) / 14) points.push([x, y - tall * Math.exp(-(((x - at) / wide) ** 2))]);
  return points;
};

const FAR = ["#ff5fc4", "#a56bff"]; // the profiles behind the nearest one

export function quad(key, color, status) {
  const age = since(key, status);
  const t = Date.now() / 1000;
  const box = div().relative().flex_none().w(18).h(17);
  if (status === "working") {
    live = true;
    // Three profiles, the swell a little later under each.
    return box.children([0, 1, 2].map((i) => {
      const at = ((t / 1.9 + 1 - i * 0.09) % 1) * 30 - 6;
      return stroke(profile(1, 17, 7 + i * 4, at, 5.5, 3.6), 1.3, FAR[i] ?? color);
    }));
  }
  if (status === "blocked") {
    live = true;
    const r = 5.4 + 1.5 * Math.sin(t * 2.6);
    return box.child(stroke([[9 - r, 8.5 + r * 0.30], [9 + r, 8.5 - r * 0.30]], 1.7, color)).child(stroke([[9 - r * 0.62, 8.5 - r * 0.72], [9 + r * 0.62, 8.5 + r * 0.72]], 1.7, color));
  }
  const p = ease(age / 1100);
  if (p < 1) live = true;
  if (status === "done") return box.children([0, 1, 2].map((i) => stroke(profile(1, 17, 7.5 + i * 3.6, 9, 6 * p, 3.8), 1.3, color)));
  return box.children([0, 1, 2].map((i) => stroke([[2, 5 + i * 3.6], [16, 5 + i * 3.6]], 1.1, color)));
}
