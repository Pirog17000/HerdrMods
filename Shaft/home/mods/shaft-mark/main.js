// Michael Susha aka Pirog, 2026
// The printed mark over the sidebar, and under it a row of register ticks that
// fill in turn while an agent works; under [SYSTEM], how many agents work, of
// how many. Picture from tools/art.mjs.
import { View, div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, props, theme } from "herdr";

const TICKS = 29;
const count = (n) => String(n).padStart(2, "0");

export default class Mark extends View {
  init() {
    this.width = 268;
    // A second layout brings its own mark, and its height.
    this.picture = "mods/shaft-mark/" + (props()?.picture ?? "mark.png");
    this.tall = props()?.tall ?? 58;
  }

  render() {
    const t = theme();
    const busy = agents().some((a) => a.status === "working");
    return div().id("mark").size_full().flex().flex_col().items_center().justify_center().gap(6).overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el
        .child(div().relative().w(232).h(this.tall).flex_none()
          .child(image(this.picture).w(232).h(this.tall))
          // under [SYSTEM]: how many agents work, of how many
          .child(div().absolute().left(106).top(this.tall / 2 - 1).text_size(9).text_color(t.muted)
            .child("RUN " + count(agents().filter((a) => a.status === "working").length) + "/" + count(agents().length))))
        .child(h_flex().h(5).gap(5).flex_none().children(Array.from({ length: TICKS }, (_, i) => {
          const tick = div().w(3).h(5).bg("#ff4a34");
          // Neighbours breathe at their own pace, so the row crawls.
          return busy ? tick.loop("opacity", { from: 0.12, to: 0.9, period: 1900 + ((i * 7) % TICKS) * 90 }) : tick.opacity(0.18);
        }))));
  }
}
