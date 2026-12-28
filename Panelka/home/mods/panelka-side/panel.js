// Michael Susha aka Pirog, 2026
// The heading of a list, on a drift of snow that thins out to the right.
import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { order, pixels } from "./glyphs.js";

const LONG = 240; // pixels of it: as wide as the sidebar gets
const DRIFT = [];
for (let x = 0; x < LONG; x++) for (let y = 0; y < 3; y++) if (1.15 - x / 105 - (2 - y) * 0.33 > order(x, y)) DRIFT.push([x, y]);

// `title` at the left, `side` (a button) at the far end.
export function heading(t, title, side) {
  return div().relative().h(37).flex_none()
    .child(h_flex().size_full().pl(6).pb(7).items_center().justify_between()
      .child(div().text_size(15).font_medium().text_color(t.accent).child(title))
      .child(side))
    .child(div().absolute().left(0).right(0).top(29).h(6).overflow_hidden().child(pixels(DRIFT, 2, "#8fa0a2")));
}
