// Michael Susha aka Pirog, 2026
// The name over the sidebar, falling apart into a dither at the foot. While an
// agent works the edge of the dither goes by as a wave, on the beat of the
// backdrop. Pictures from tools/mark.py.
import { View, div, image } from "gpui-kit";
import { agents, window } from "herdr";

const FRAMES = 24;
// One pixel of the picture for one of a screen at 125%.
const WIDE = 291 / 1.25, TALL = 51 / 1.25;
const BEAT = 1500, TURN = 560, STEP = 4;
const ease = (k) => k * k * (3 - 2 * k);

export default class Mark extends View {
  init(_props, cx) {
    this.width = 268;
    this.frame = 0;
    // Where the step began, and when; it is always seen through.
    this.from = 0;
    this.since = null;
    cx.timer.every(40, (cx) => {
      const now = Date.now();
      if (this.since === null) {
        if (now % BEAT >= 80 || !window()?.visible || !agents().some((a) => a.status === "working")) return;
        this.since = now;
      }
      const k = Math.min((now - this.since) / TURN, 1);
      const frame = (this.from + Math.round(STEP * ease(k))) % FRAMES;
      if (k === 1) { this.from = frame; this.since = null; }
      if (frame !== this.frame) { this.frame = frame; cx.notify(); }
    });
  }

  render() {
    return div().id("mark").size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it. All frames stay drawn, or
      // each would blink as it loads.
      .when(this.width >= 250, (el) => el.child(div().relative().ml(16).mt(6).w(WIDE).h(TALL)
        .children(Array.from({ length: FRAMES }, (_, n) =>
          image(`mods/mezzotint-mark/herdr-${n}.png`).absolute().left(0).top(0).w(WIDE).h(TALL).opacity(n === this.frame ? 1 : 0)))));
  }
}
