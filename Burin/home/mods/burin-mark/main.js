// Michael Susha aka Pirog, 2026
// The name over the sidebar in hatched black letters (tools/fonts.py), and
// under it a ruled line that swells where agents are at work.
import { View, div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, theme } from "herdr";

const CUTS = 46;

export default class Mark extends View {
  init() { this.width = 268; }

  render() {
    const t = theme();
    const busy = agents().some((a) => a.status === "working");
    return div().id("mark").size_full().flex().flex_col().items_center().justify_center().gap(5).overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el
        .child(image("mods/burin-mark/mark.png").w(232).h(58).flex_none())
        .child(h_flex().h(9).gap(2).items_center().flex_none().children(Array.from({ length: CUTS }, (_, i) => {
          const k = 1 - Math.abs(i / (CUTS - 1) * 2 - 1);
          const cut = div().w(2.5).h(1 + 5 * k * k).bg(t.solid);
          // Neighbours breathe at their own pace, so the swelling travels.
          return busy ? cut.loop("opacity", { from: 0.3, to: 1, period: 2300 + i * 60 }) : cut.opacity(0.45);
        }))));
  }
}
