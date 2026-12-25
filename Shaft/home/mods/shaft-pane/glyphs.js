// Michael Susha aka Pirog, 2026
// Statuses as red segments, drawn frame by frame from the clock.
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
const mix = (a, b, p) => a + (b - a) * p;

const RED = "#ff3b2a";
const HOT = "#ffb4a0";
const bar = (x, y, w, h, color, o) => div().absolute().left(x).top(y).w(w).h(h).bg(color).opacity(o);

// One lamp: a glow, then two bright strips with slits, one over the other.
function lamp(x, y, w, color, lit) {
  const parts = [bar(x - 2, y - 2, w + 4, 8, color, 0.22 * lit), bar(x - 1, y - 1, w + 2, 6, color, 0.3 * lit)];
  for (const dy of [0, 2.5]) {
    parts.push(bar(x, y + dy, w, 1.8, color, 0.18 + 0.82 * lit));
    parts.push(bar(x + 1, y + dy + 0.4, w - 2, 1, HOT, 0.85 * lit));
  }
  for (const at of [0.34, 0.67]) parts.push(bar(x + w * at, y, 0.8, 4.3, "#3a0806", 0.55));
  return parts;
}

// Three lamps in a column. At work they light one after another and fade; at
// rest one stays, dim, or bright when the work is done.
export function quad(key, color, status) {
  const age = since(key, status);
  const busy = status === "working" || status === "blocked";
  const box = div().relative().flex_none().w(12).h(17);
  if (busy) {
    live = true;
    const t = Date.now();
    const ink = status === "blocked" ? color : RED;
    return box.children([0, 1, 2].flatMap((i) => {
      const phase = (((t / 270) - i) % 3 + 3) % 3;
      const lit = status === "blocked" ? (Math.floor(t / 320) % 2) : Math.max(0, 1 - phase * 0.55);
      return lamp(0, i * 6.3, 12, ink, lit);
    }));
  }
  const x = Math.min(1, age / 600);
  const p = x * x * (3 - 2 * x);
  if (p < 1) live = true;
  return box.children([0, 1, 2].flatMap((i) => {
    // the outer two slide into the middle one and go out
    const lit = status === "done" ? 0.4 + 0.6 * p : 0.12;
    return lamp(0, i * 6.3 + (1 - i) * 6.3 * p, 12, status === "done" ? color : RED, i === 1 ? lit : lit * (1 - p));
  }));
}

// Over the pane: a line of lamps, the light running along it and back.
export function row(color) {
  live = true;
  const count = 6;
  const t = (Date.now() / 150) % (count * 2 - 2);
  const at = t < count ? t : count * 2 - 2 - t;
  return div().relative().flex_none().w(count * 17).h(8).children(Array.from({ length: count }, (_, i) =>
    lamp(i * 17, 1.5, 13, RED, Math.max(0, 1 - Math.abs(at - i) * 0.6))).flat());
}
