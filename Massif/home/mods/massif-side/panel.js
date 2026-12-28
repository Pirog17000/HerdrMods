// Michael Susha aka Pirog, 2026
// The heading of a list, on a hairline of the net that a cross begins.
import { Background, PathBuilder, div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { stroke } from "./glyphs.js";

const RECT = PathBuilder.fill().move_to("0%", "0%").line_to("100%", "0%").line_to("100%", "100%").line_to("0%", "100%").close().build();

// `title` at the left, `side` (a button) at the far end.
export function heading(t, title, side) {
  return div().relative().h(37).flex_none()
    .child(h_flex().size_full().pl(6).pb(6).items_center().justify_between()
      .child(h_flex().gap(8).items_center().text_size(13).font_medium().text_color(t.accent).child(title))
      .child(side))
    .child(div().absolute().left(0).right(0).top(31).h(1)
      .child(globalThis.window.paint_path(RECT, Background.linear_gradient(90, "#ff8a3d", "#7a45c433")).absolute().top(0).left(0).size_full()))
    .child(div().absolute().left(0).top(26).w(12).h(11)
      .child(stroke([[1, 7.2], [11, 3.8]], 1.3, t.ansi3)).child(stroke([[3.4, 1.4], [8.6, 9.6]], 1.3, t.ansi3)));
}
