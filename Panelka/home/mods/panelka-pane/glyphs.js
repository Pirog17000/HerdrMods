// Michael Susha aka Pirog, 2026
// Statuses as a window in a panel house, pixel by pixel: lit and someone moving
// about in it while an agent works, red while it waits for you, a quiet light when
// it is done, dark at rest. Snow lies on its sill.
import { PathBuilder, div } from "gpui-kit";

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

export const ease = (p) => { const x = Math.min(1, Math.max(0, p)); return x * x * (3 - 2 * x); };

const built = new WeakMap(); // spots -> their shape: what stands still is built once

// Squares `size` px wide at `spots`, [column, row, columns wide], as one shape
// over the whole of the element it is put in. A list of spots keeps its size.
export function pixels(spots, size, color) {
  if (!spots.length) return div();
  if (!built.has(spots)) built.set(spots, shape(spots, size));
  return globalThis.window.paint_path(built.get(spots), color).absolute().top(0).left(0).size_full();
}

function shape(spots, size) {
  const path = PathBuilder.fill();
  for (const [x, y, w = 1] of spots) {
    path.move_to(x * size, y * size);
    path.line_to((x + w) * size, y * size);
    path.line_to((x + w) * size, (y + 1) * size);
    path.line_to(x * size, (y + 1) * size);
    path.close();
  }
  return path.build();
}

// Bayer's order of 4 by 4, 0 to 1.
const ORDER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export const order = (x, y) => (ORDER[(y & 3) * 4 + (x & 3)] + 0.5) / 16;

const FRAME_OF = [[0, 0, 9], [0, 6, 9], ...[1, 2, 3, 4, 5].flatMap((y) => [[0, y], [4, y], [8, y]])];
const COLUMNS = [1, 2, 3, 5, 6, 7];
const PANES = COLUMNS.map((x) => [1, 2, 3, 4, 5].map((y) => [x, y]));
const GLASS = COLUMNS.flatMap((x) => [1, 2, 3, 4, 5].map((y) => [x, y]));
const SILL = [[0, 7, 9]];

export function quad(key, color, status) {
  const age = since(key, status);
  const t = Date.now() / 1000;
  const box = div().relative().flex_none().w(18).h(17);
  // How bright each column of the glass is, 0 to 1.
  const pane = (light) => box
    .children(COLUMNS.map((x, i) => pixels(PANES[i], 2, color + Math.round(50 + 205 * light(x)).toString(16))))
    .child(pixels(FRAME_OF, 2, "#55666a")).child(pixels(SILL, 2, "#c5cfd0"));
  if (status === "working") {
    live = true;
    // Someone walks to and fro behind the glass.
    const at = 4.5 + 5.5 * Math.sin(t * 1.1);
    return pane((x) => 1 - Math.exp(-(((x + 0.5 - at) / 1.2) ** 2)));
  }
  if (status === "blocked") {
    live = true;
    return pane(() => 0.62 + 0.38 * Math.sin(t * 2.4));
  }
  if (status === "done") {
    const p = ease(age / 1100);
    if (p < 1) live = true;
    return pane(() => p * 0.9);
  }
  return box.child(pixels(GLASS, 2, "#141b1d")).child(pixels(FRAME_OF, 2, "#55666a99")).child(pixels(SILL, 2, "#a5b0b2b3"));
}

const STEP = 7, SPAN = 11; // px between bulbs over 2, bulbs from hook to hook
const BULBS = ["#f4cb6e", "#e6a93a", "#c9713a", "#8a5f5e"];

// Over the pane: a string of lights across `wide` px. While the agent works the
// light runs along it; at rest it hangs dark. `state` is the caller's to keep.
export function garland(state, working, wide, wire) {
  const now = Date.now(), dt = Math.min((now - (state.at ?? now)) / 1000, 0.2);
  state.at = now;
  const to = working ? 1 : 0;
  state.light ??= to;
  state.light = Math.abs(to - state.light) < 0.01 ? to : state.light + (to - state.light) * (1 - Math.exp(-dt * 3));
  if (state.light > 0 || working) live = true;
  const count = Math.floor(wide / 2 / STEP);
  if (count < 3) return [];
  const sag = (x) => { const k = (x / STEP / SPAN) % 1; return Math.round(3 + 4 * 4 * k * (1 - k)); };
  const dark = [], lit = BULBS.map(() => []);
  if (state.count !== count) {
    state.count = count;
    state.line = [];
    let from = 0;
    for (let x = 1; x <= count * STEP; x++) {
      if (x === count * STEP || sag(x) !== sag(from)) { state.line.push([from, sag(from), x - from]); from = x; }
    }
  }
  for (let i = 0; i < count; i++) {
    const x = i * STEP + 3, y = sag(x) + 1;
    const wave = 0.5 + 0.5 * Math.sin(now / 1000 * 1.7 - i * 0.55);
    const light = state.light * (0.25 + 0.75 * wave);
    if (light < 0.2) dark.push([x, y], [x, y + 1]);
    else lit[Math.min(3, Math.floor((1 - light) * 4.6))].push([x, y], [x, y + 1]);
  }
  return [pixels(state.line, 2, wire + "80"), pixels(dark, 2, wire + "b3"), ...lit.map((spots, i) => pixels(spots, 2, BULBS[i]))];
}
