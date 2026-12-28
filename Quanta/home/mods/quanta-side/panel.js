// Michael Susha aka Pirog, 2026
// The heading of a list, on a hairline between two joints of the sheet.
import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { sign } from "./glyphs.js";

// `title` at the left, `side` (a button) at the far end.
export function heading(t, title, side) {
  const y = 31;
  return div().relative().h(37).flex_none()
    .child(h_flex().size_full().pl(6).pb(6).items_center().justify_between()
      .child(h_flex().gap(8).items_center().text_size(13).font_medium().text_color(t.accent).child(title))
      .child(side))
    .child(div().absolute().left(0).right(0).top(y).h(1).bg(t.line ?? t.border))
    .child(sign("joint", 0, y + 0.5, 7, t.accent))
    .child(div().absolute().right(0).top(0).w(0).h_full().child(sign("joint", 0, y + 0.5, 7, t.accent)));
}
