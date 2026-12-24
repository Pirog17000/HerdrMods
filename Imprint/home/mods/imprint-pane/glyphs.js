// Michael Susha aka Pirog, 2026
// Statuses in square cells, drawn frame by frame from the clock.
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

// One cell: an outline, and a fill that comes and goes inside it.
function cell(x, y, w, h, color, fill, edge = 1) {
  return div().absolute().left(x).top(y).w(w).h(h).border(edge).border_color(color)
    .child(div().size_full().bg(color).opacity(fill));
}

// Four cells, two by two. At work they light in turn and then go out in turn;
// at rest they draw together into one square, filled when the work is done.
export function quad(key, color, status) {
  const age = since(key, status);
  const busy = status === "working" || status === "blocked";
  const box = div().relative().flex_none().w(12).h(12);
  const places = [[0, 0], [1, 0], [1, 1], [0, 1]];
  if (busy) {
    live = true;
    const t = Date.now();
    return box.children(places.map(([x, y], i) => {
      let fill;
      if (status === "blocked") fill = 0.5 + 0.5 * Math.sin(t / 150);
      else {
        const step = (t / 230) % 8; // four lighting, then four going out
        fill = ease(step - i) * (1 - ease(step - 4 - i));
      }
      return cell(x * 7, y * 7, 5, 5, color, fill);
    }));
  }
  const p = ease(age / 650);
  const fill = status === "done" ? 1 : 0;
  if (p < 1) {
    live = true;
    // Closing the gap, each growing into its quarter.
    return box.children(places.map(([x, y]) => cell(x * mix(7, 6, p), y * mix(7, 6, p), mix(5, 6, p), mix(5, 6, p), color, fill * p)));
  }
  return box.child(cell(0, 0, 12, 12, color, fill));
}

// A row: dots grow into hollow cells, fill one by one, stick into a line, and
// the line breaks up into dots again.
const COUNT = 8;
const PITCH = 8;
const PARTS = [["dots", 420], ["grow", 520], ["fill", 1500], ["glue", 420], ["line", 480], ["break", 520]];
const ROUND = PARTS.reduce((sum, [, ms]) => sum + ms, 0);

export function row(color) {
  live = true;
  let t = Date.now() % ROUND;
  let part = 0;
  while (t >= PARTS[part][1]) t -= PARTS[part++][1];
  const [name, ms] = PARTS[part];
  const p = ease(t / ms);
  return div().relative().flex_none().w(COUNT * PITCH).h(8).children(Array.from({ length: COUNT }, (_, i) => {
    let w = 2, h = 2, fill = 1;
    if (name === "grow") { w = h = mix(2, 6, p); fill = 1 - p; }
    if (name === "fill") { w = h = 6; fill = ease((t / ms) * (COUNT + 1) - i); }
    if (name === "glue") { w = mix(6, PITCH, p); h = mix(6, 2, p); }
    if (name === "line") { w = PITCH; h = 2; }
    if (name === "break") { w = mix(PITCH, 2, p); h = 2; }
    const x = i * PITCH + (PITCH - w) / 2;
    return h <= 2 ? div().absolute().left(x).top(3).w(w).h(2).bg(color) : cell(x, (8 - h) / 2, w, h, color, fill);
  }));
}
