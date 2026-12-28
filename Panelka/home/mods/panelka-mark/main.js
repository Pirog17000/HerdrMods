// Michael Susha aka Pirog, 2026
// The name over the sidebar in large pixels, lit from above by a street lamp and
// dithered, snow lying on every letter. While an agent works the light goes
// slowly along it.
import { PathBuilder, View, div } from "gpui-kit";
import { agents, window } from "herdr";

const SIZE = 4, WIDE = 11, ROWS = 9;
const LETTERS = {
  H: ["###    ###", "###    ###", "###    ###", "##########", "##########", "###    ###", "###    ###", "###    ###"],
  E: ["##########", "##########", "###       ", "########  ", "########  ", "###       ", "##########", "##########"],
  R: ["######### ", "##########", "###    ###", "###    ###", "######### ", "########  ", "###  #### ", "###   ####"],
  D: ["########  ", "######### ", "###   ####", "###    ###", "###    ###", "###   ####", "######### ", "########  "],
};
const SPOTS = [..."HERDR"].flatMap((letter, n) => LETTERS[letter].flatMap((row, y) => [...row].flatMap((c, x) => (c === "#" ? [[n * WIDE + x, y + 1]] : []))));
const TAKEN = new Set(SPOTS.map(([x, y]) => `${x} ${y}`));
// Snow on whatever has nothing above it, here and there a drift of it.
const SNOW = SPOTS.filter(([x, y]) => !TAKEN.has(`${x} ${y - 1}`)).flatMap(([x, y]) => (y === 1 && (x * 7 + 3) % 11 < 7 ? [[x, y], [x, y - 1]] : [[x, y]]));
const INKS = ["#f5e29e", "#ebb947", "#de841c", "#b0560e", "#6f3d12", "#43290f"];
const ORDER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

// `runs`, [column, row, columns wide], as one shape.
const shape = (runs) => {
  const path = PathBuilder.fill();
  for (const [x, y, w = 1] of runs) {
    path.move_to(x * SIZE, y * SIZE);
    path.line_to((x + w) * SIZE, y * SIZE);
    path.line_to((x + w) * SIZE, (y + 1) * SIZE);
    path.line_to(x * SIZE, (y + 1) * SIZE);
    path.close();
  }
  return path.build();
};
const SNOWY = shape(SNOW);
const over = (path, color) => globalThis.window.paint_path(path, color).absolute().top(0).left(0).size_full();

export default class Mark extends View {
  init(_props, cx) {
    this.width = 268;
    this.busy = 0;
    cx.timer.every(120, (cx) => {
      if (!window()?.visible) return;
      const busy = agents().some((a) => a.status === "working") ? 1 : 0;
      if (!busy && this.busy === 0) return;
      this.busy = Math.abs(busy - this.busy) < 0.01 ? busy : this.busy + (busy - this.busy) * 0.09;
      cx.notify();
    });
  }

  render() {
    const t = Date.now() / 1000;
    const lamp = 27 + this.busy * 25 * Math.sin(t * 0.45);
    const lit = INKS.map(() => []);
    for (const [x, y] of SPOTS) {
      const far = Math.hypot((x - lamp) / 34, (y - 1) / 9.5);
      const k = Math.min(0.999, Math.max(0, far * 0.70)) * (INKS.length - 1);
      const low = Math.floor(k);
      const runs = lit[k - low > (ORDER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 ? low + 1 : low], last = runs.at(-1);
      if (last && last[1] === y && last[0] + last[2] === x) last[2]++;
      else runs.push([x, y, 1]);
    }
    return div().id("mark").size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 240, (el) => el.child(div().relative().ml(24).mt(18).w(WIDE * 5 * SIZE).h(ROWS * SIZE)
        .children(lit.map((runs, i) => (runs.length ? over(shape(runs), INKS[i]) : div())))
        .child(over(SNOWY, "#cdd6d6"))));
  }
}
