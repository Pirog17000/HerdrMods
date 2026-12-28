// Michael Susha aka Pirog, 2026
// The crest over the sidebar. Embers lie in the skull's sockets while agents
// work; when one needs you they burst into fire.
import { View, div, image } from "gpui-kit";
import { agents } from "herdr";

const W = 252, H = 121;
const part = (name) => image(`mods/ossuary-side/art/${name}.svg`).w(W).h(H).absolute().left(0).top(0);
// Three tongues that come and go out of step, so that it never burns twice alike.
const FIRE = [610, 830, 1130];

export default class Mark extends View {
  init() { this.width = 284; }

  render() {
    const states = agents().map((a) => a.status);
    const calls = states.includes("blocked");
    return div().id("mark").size_full().flex().justify_center().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el.child(div().relative().w(W).h(H).flex_none()
        .child(part("crest"))
        .when(calls, (box) => box.child(part("crest-embers")).children(FIRE.map((period, i) =>
          part(`crest-fire${i}`).loop("opacity", { from: i ? 0 : 0.35, to: 1, period }))))
        .when(!calls && states.includes("working"), (box) => box.child(part("crest-embers").loop("opacity", { from: 0.35, to: 0.95, period: 3400 })))));
  }
}
