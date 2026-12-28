// Michael Susha aka Pirog, 2026
// The name over the sidebar, a table of the herd under it and the three marks
// beside, which turn while an agent works.
import { View, div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { agents, theme } from "herdr";
import { sign } from "./marks.js";

const MARKS = ["box", "tie", "spark"];

export default class Mark extends View {
  init() { this.width = 268; }

  render() {
    const t = theme();
    const states = agents().map((a) => a.status);
    const count = (status) => states.filter((s) => s === status).length;
    const busy = count("working");
    const line = (name, value, ink) => h_flex().justify_between().text_size(12).line_height("16px").font_medium().text_color(ink)
      .child(name).child(String(value));
    const mark = (name, i) => {
      const el = sign(name, 10, 12 + i * 30, 20, t.accent);
      return busy ? el.loop("opacity", { from: 0.25, to: 1, period: 1500 + i * 420 }) : el;
    };
    return h_flex().id("mark").size_full().items_center().pl(16).pr(18).gap(18).overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el
        .child(v_flex().flex_1().min_w(0)
          .child(div().text_size(52).line_height("52px").font_bold().text_color(t.accent).ml(-3).child("Herdr"))
          .child(div().h(5))
          .child(line("Working:", `${busy} of ${states.length}`, t.accent))
          .child(line("Waiting:", count("blocked"), count("blocked") ? t.blocked : t.muted)))
        .child(div().relative().flex_none().w(20).h(84).children(MARKS.map(mark))));
  }
}
