// Michael Susha aka Pirog, 2027
// Loaders made of dots, drawn by the app itself (`weft/signs.rs`). Every agent has one
// of ten at work, the same the backdrop shows it with; all its dots breathe while it
// waits for you, stay lit when it is done, and only the last row is left at rest.
import { div, svg } from "gpui-kit";

// What the app draws in a place of this size; one without `live` leaves it empty.
export function sign(w, h, what) {
  const el = svg("");
  return (el.live ? el.live(what) : div()).flex_none().w(w).h(h);
}

const dots = (w, h, pitch, r) => (key, color, status) => sign(w * pitch, h * pitch, { kind: "dots", key, color, status, w, h, pitch, r });
export const quad = dots(4, 4, 4, 1.45);
export const row = dots(24, 4, 5, 1.6);

// A plus on each corner of what is chosen, as on the joints of the backdrop's grid.
export const joints = (color) => [[0, 0], [1, 0], [0, 1], [1, 1]].flatMap(([right, low]) => {
  const at = (w, h) => div().absolute().w(w).h(h).bg(color).when(right, (el) => el.right(-(w - 1) / 2)).when(!right, (el) => el.left(-(w - 1) / 2))
    .when(low, (el) => el.bottom(-(h - 1) / 2)).when(!low, (el) => el.top(-(h - 1) / 2));
  return [at(7, 1), at(1, 7)];
});
