// Michael Susha aka Pirog, 2026
// The name over the sidebar, cut into level lines and lit like the land behind
// it. While an agent works a swell runs through the lines.
import { View, div } from "gpui-kit";
import { agents, window } from "herdr";

const ROWS = 10, STEP = 5, BAR = 3; // lines, px between them, px thick
const LETTER = 37, NEXT = 47; // a letter's width and the way to the next
const STEM = 11;

// What each letter keeps of a line at `y`, 0 to 1 down: spans from left to right.
const bowl = (y, from, to) => STEM + (LETTER - STEM) * Math.sqrt(Math.max(0, 1 - ((y - (from + to) / 2) / ((to - from) / 2)) ** 4));
const LETTERS = {
  H: (y) => (Math.abs(y - 0.5) < 0.12 ? [[0, LETTER]] : [[0, STEM], [LETTER - STEM, LETTER]]),
  E: (y) => (y < 0.18 || y > 0.82 ? [[0, LETTER - 2]] : Math.abs(y - 0.5) < 0.12 ? [[0, LETTER - 9]] : [[0, STEM]]),
  R: (y) => {
    if (y > 0.6) return [[0, STEM], [9 + (y - 0.6) * 38, 21 + (y - 0.6) * 40]];
    const end = bowl(y, -0.06, 0.64);
    return y < 0.18 || y > 0.42 ? [[0, end]] : [[0, STEM], [end - STEM, end]];
  },
  D: (y) => {
    const end = bowl(y, -0.06, 1.06);
    return y < 0.18 || y > 0.82 ? [[0, end]] : [[0, STEM], [end - STEM, end]];
  },
};

// Violet at the top through pink and orange to yellow, bluer to the right.
const WARM = [[122, 60, 255], [214, 52, 226], [255, 58, 150], [255, 116, 58], [250, 200, 52]];
const COLD = [[64, 150, 255], [84, 110, 255], [132, 84, 255], [196, 70, 240], [255, 84, 150]];
const at = (stops, k) => {
  const x = Math.min(k, 0.9999) * (stops.length - 1), i = Math.floor(x);
  return stops[i].map((c, j) => c + (stops[i + 1][j] - c) * (x - i));
};
const ink = (x, y) => {
  const a = at(WARM, y), b = at(COLD, y), k = x * x * (3 - 2 * x);
  return "#" + a.map((c, i) => Math.round(c + (b[i] - c) * k).toString(16).padStart(2, "0")).join("");
};
const WORD = [..."HERDR"];
const BARS = WORD.flatMap((letter, n) => Array.from({ length: ROWS }, (_, row) => {
  const y = row / (ROWS - 1);
  return LETTERS[letter](y).map(([a, b]) => ({ row, x: n * NEXT + a, w: b - a, ink: ink((n * NEXT + (a + b) / 2) / (WORD.length * NEXT), y) }));
}).flat());

export default class Mark extends View {
  init(_props, cx) {
    this.width = 268;
    this.swell = 0;
    cx.timer.every(50, (cx) => {
      if (!window()?.visible) return;
      const busy = agents().some((a) => a.status === "working") ? 1 : 0;
      if (!busy && this.swell === 0) return;
      this.swell = Math.abs(busy - this.swell) < 0.01 ? busy : this.swell + (busy - this.swell) * 0.05;
      cx.notify();
    });
  }

  render() {
    const t = Date.now() / 1000;
    const lift = (x, row) => this.swell * 2.6 * Math.exp(-((((x - row * 7) / 300 - (t / 6.5) % 1.7 + 0.35) / 0.16) ** 2));
    return div().id("mark").size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el.child(div().relative().ml(17).mt(18).w(NEXT * 5).h(ROWS * STEP)
        .children(BARS.map(({ row, x, w, ink }) => div().absolute().left(x).top(row * STEP - lift(x + w / 2, row)).w(w).h(BAR).rounded(1).bg(ink)))));
  }
}
