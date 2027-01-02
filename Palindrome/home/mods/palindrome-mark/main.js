// Michael Susha aka Pirog, 2026
// The name over the sidebar, put together from plates, and its likeness under the
// seam. While an agent works the plates part and close again, and light runs along
// the seam from the middle both ways.
import { View, div, PathBuilder, Background } from "gpui-kit";
import { agents, theme, window } from "herdr";

// All in pixels of a screen at 125%, so that there every edge is sharp.
const D = 0.8;
const LETTER = 51, GAP = 9, STEM = 13, BAR = 8, TALL = 32, CUT = 6;
const WIDE = 5 * LETTER + 4 * GAP, SEAM = TALL + 5, UNDER = SEAM + 6, LOW = 0.62;
const FRAME = 40;

const box = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const E = LETTER, S = STEM;
// Plates of a letter, each with the way it goes when they part.
const LETTERS = {
  H: [[box(0, 0, S, TALL), -1], [box(S + 1, 12, E - S - 1, 20), 0], [box(E - S, 0, E, TALL), 1]],
  E: [[box(0, 0, S, TALL), -1], [box(S + 1, 0, E, BAR), 1], [box(S + 1, 12, E - 6, 20), 0.4], [box(S + 1, 24, E, TALL), 1]],
  D: [[box(0, 0, S, TALL), -1], [box(S + 1, 0, E - S - 1, BAR), 0], [box(S + 1, 24, E - S - 1, TALL), 0],
    [[[E - S, 0], [E - CUT, 0], [E, CUT], [E, TALL - CUT], [E - CUT, TALL], [E - S, TALL]], 1]],
  R: [[box(0, 0, S, TALL), -1], [box(S + 1, 0, E - S - 1, BAR), 0], [box(S + 1, 12, E - S - 1, 20), 0],
    [[[E - S, 0], [E - CUT, 0], [E, CUT], [E, 20 - CUT], [E - CUT, 20], [E - S, 20]], 1],
    [[[E - S - 11, 21], [E - S + 3, 21], [E, TALL], [E - 15, TALL]], 0.6]],
};
const PLATES = [..."HERDR"].flatMap((c, n) => LETTERS[c].map(([points, way]) => ({ way, n, points: points.map(([x, y]) => [x + n * (LETTER + GAP), y]) })));

const over = (path, ink) => globalThis.window.paint_path(path.build(), ink).absolute().left(0);

export default class Mark extends View {
  init(_props, cx) {
    this.width = 268;
    this.open = 0; // how far the plates may part now
    cx.timer.every(FRAME, (cx) => {
      if (!window()?.visible) return;
      const to = agents().some((a) => a.status === "working") ? 1 : 0;
      if (this.open === to && !to) return;
      this.open = Math.abs(to - this.open) < 0.01 ? to : this.open + (to - this.open) * 0.06;
      cx.notify();
    });
  }

  render() {
    const root = div().id("mark").size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); });
    // Folded to the rail there is no room for it.
    if (this.width < 250) return root;
    const ink = theme().accent, t = Date.now() / 1000;
    const name = PathBuilder.fill(), under = PathBuilder.fill();
    for (const { points, way, n } of PLATES) {
      const part = way * this.open * 2.2 * (0.5 - 0.5 * Math.cos(t * 0.9 - Math.abs(n - 2) * 0.9));
      name.add_polygon(points.map(([x, y]) => [(x + part) * D, y * D]), true);
      under.add_polygon(points.map(([x, y]) => [(x + part) * D, (TALL - y) * LOW * D]), true);
    }
    const middle = WIDE * D / 2, run = (t / 5) % 1, at = run * middle * 1.25;
    const light = (side) => {
      const head = Math.min(at, middle), tail = Math.max(0, Math.min(at - 34, middle));
      return div().absolute().top(SEAM * D).h(D).left(side < 0 ? middle - head : middle + tail).w(Math.max(0, head - tail)).bg(ink).opacity(this.open * 0.85);
    };
    return root.child(div().relative().ml(16).mt(5).w(WIDE * D + 2).h(50)
      .child(over(name, ink).top(0).w(WIDE * D + 2).h(TALL * D))
      .child(div().absolute().top(SEAM * D).left(0).w(WIDE * D).h(D).bg(ink).opacity(0.2))
      .child(light(-1)).child(light(1))
      .child(over(under, Background.linear_gradient(180, ink + "52", ink + "08")).top(UNDER * D).w(WIDE * D + 2).h(TALL * LOW * D)));
  }
}
