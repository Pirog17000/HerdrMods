// Michael Susha aka Pirog, 2026
// A folder panel: a tab with a cut corner standing on a box lit from its edges.
import { div, svg, PathBuilder, Background } from "gpui-kit";
import { h_flex } from "gpui-base";

const TAB = 24;
const SLANT = 20;
const GLOW = 26; // how far the light reaches in

export const tabInk = (t) => t.tab ?? "#47a08c";

// `title` in the tab, `side` (a button) at the far end of the row.
export function tab(t, title, side) {
  const paper = tabInk(t);
  return h_flex().h(TAB + 5).flex_none().items_end().justify_between()
    .child(h_flex().h(TAB).flex_none()
      .child(h_flex().h(TAB).pl(11).pr(2).gap(9).items_center().bg(paper).text_size(13.5).font_medium().text_color(t.accent_foreground)
        .child(div().size(6).flex_none().bg(t.accent_foreground)).child(title))
      .child(svg("mods/iris-side/slant.svg").w(SLANT).h(TAB).flex_none().text_color(paper)))
    .child(h_flex().h(TAB + 5).items_center().child(side));
}

const rect = () => PathBuilder.fill().move_to("0%", "0%").line_to("100%", "0%").line_to("100%", "100%").line_to("0%", "100%").close().build();

export function box(t, body) {
  const ink = tabInk(t);
  const light = (angle) => globalThis.window.paint_path(rect(), Background.linear_gradient(angle, ink + "3d", ink + "00")).size_full();
  const strip = () => div().absolute();
  return div().relative().flex_1().min_w(0).min_h(0).overflow_hidden().border(1).border_color(ink)
    .child(strip().left(0).right(0).top(0).h(GLOW).child(light(180)))
    .child(strip().left(0).right(0).bottom(0).h(GLOW).child(light(0)))
    .child(strip().top(0).bottom(0).left(0).w(GLOW).child(light(90)))
    .child(strip().top(0).bottom(0).right(0).w(GLOW).child(light(270)))
    .child(body);
}
