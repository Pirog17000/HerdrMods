// Michael Susha aka Pirog, 2026
// Statuses as small plans, the same from both sides: a core and four bars around
// it, which are always the same parts and only move from one status to the next.
import { div, PathBuilder } from "gpui-kit";

export const FRAME = 50; // ms between frames while something moves
let live = false; // something drawn last time was moving
const seen = new Map(); // key -> { status, at, from }

// For the view's timer: whether to draw again. Asking clears it.
export function moving() {
  const was = live;
  live = false;
  return was;
}

const ease = (p) => { const x = Math.min(1, Math.max(0, p)); return x * x * (3 - 2 * x); };
const SIZE = 15, HALF = SIZE / 2, THICK = 1.6;

// Core; bars at the sides: how far out, half their length; those above and below.
function plan(status, t) {
  if (status === "blocked") return [3.2, 6.7, 7.5, 6.7, 2.6];
  if (status === "done") return [4.3, 6.7, 7.5, 6.7, 7.5];
  if (status !== "working") return [1.2, 5, 1.2, 5, 0];
  // At work the sides open while the others close.
  const a = Math.sin(t / 640), b = Math.sin(t / 640 + 1.1);
  return [1.9 + 0.7 * b, 5 + 1.7 * a, 4.2 + 2.6 * b, 5 - 1.7 * a, 4.2 - 2.6 * b];
}

function now(key, status) {
  const t = Date.now();
  const known = seen.get(key);
  // First sight is not a change: nothing to animate.
  if (!known) seen.set(key, { status, at: 0, from: null });
  else if (known.status !== status) seen.set(key, { status, at: t, from: plan(known.status, t) });
  const { at, from } = seen.get(key);
  const p = ease((t - at) / 700), to = plan(status, t);
  if (p < 1 || status === "working" || status === "blocked") live = true;
  return p < 1 && from ? to.map((v, i) => from[i] + (v - from[i]) * p) : to;
}

const boxes = (list, color) => globalThis.window.paint_path(list.reduce((path, [x0, y0, x1, y1]) =>
  path.add_polygon([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], true), PathBuilder.fill()).build(), color).absolute().top(0).left(0).size_full();

export function quad(key, color, status) {
  const [core, x, tall, y, wide] = now(key, status);
  const list = [[HALF - core, HALF - core, HALF + core, HALF + core]];
  for (const s of [-1, 1]) {
    const side = HALF + s * x, foot = HALF + s * y;
    if (tall > 0.1) list.push([side - THICK / 2, HALF - tall, side + THICK / 2, HALF + tall]);
    if (wide > 0.1) list.push([HALF - wide, foot - THICK / 2, HALF + wide, foot + THICK / 2]);
  }
  // Who waits glows.
  const glow = status === "blocked" ? 0.8 + 0.2 * Math.sin(Date.now() / 380) : 1;
  return div().relative().flex_none().size(SIZE).opacity(glow).child(boxes(list, color));
}

// Over the pane: bars that open out from the middle, both ways at once.
const BARS = 9;
export function row(color) {
  live = true;
  const t = Date.now() / 420, middle = BARS * 4;
  return div().relative().flex_none().w(BARS * 8).h(8).children(Array.from({ length: BARS }, (_, i) => {
    const l = 0.5 + 0.5 * Math.sin(t - i * 0.62), h = 1 + 3 * l * (1 - i / BARS / 2);
    return boxes([-1, 1].map((s) => { const x = middle + s * (i * 4 + 2); return [x - 0.8, 4 - h, x + 0.8, 4 + h]; }), color).opacity(0.22 + 0.7 * l * (1 - i / BARS));
  }));
}

// Corners around what is chosen.
export function corners(color) {
  const arm = 5;
  return div().absolute().top(0).left(0).size_full().children([[1, 1], [1, 0], [0, 1], [0, 0]].map(([top, left]) => {
    const at = div().absolute().size(arm);
    return (top ? at.top(0).border_t(1) : at.bottom(0).border_b(1)).when(Boolean(left), (el) => el.left(0).border_l(1)).when(!left, (el) => el.right(0).border_r(1)).border_color(color);
  }));
}
