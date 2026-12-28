// Michael Susha aka Pirog, 2026
// The mark over the sidebar: folders dealt in depth beside the name, lit in turn
// while an agent works, and how many work, of how many.
import { View, div, svg } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { agents, theme } from "herdr";

const count = (n) => String(n).padStart(2, "0");

export default class Mark extends View {
  init() { this.width = 268; }

  render() {
    const t = theme();
    const all = agents();
    const busy = all.filter((a) => a.status === "working").length;
    const folder = (i, color) => {
      const el = svg("mods/iris-pane/folder.svg").absolute().left(i * 9).top(i * 2).size(42).text_color(color);
      return busy ? el.loop("opacity", { from: 0.3, to: 1, period: 1700 + i * 340 }) : el.opacity(0.45 + 0.27 * i);
    };
    return h_flex().id("mark").size_full().items_center().px(14).gap(12).overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el
        .child(div().relative().flex_none().w(62).h(48).children([folder(0, t.solid), folder(1, t.ansi4), folder(2, t.accent)]))
        .child(v_flex().flex_1().min_w(0)
          .child(div().text_size(27).line_height("29px").text_color(t.accent).child("HERDR"))
          .child(div().text_size(12).line_height("14px").text_color(t.muted).child(`LOADING ${count(busy)} OF ${count(all.length)}`))));
  }
}
