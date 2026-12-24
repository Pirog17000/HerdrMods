// Michael Susha aka Pirog, 2026
// A red light going there and back along the bar's foot: shown while an agent
// works, gone when all are still.
import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents } from "herdr";

const HEAD = 190; // the light's length, px
// A tail either side of a hot middle.
const TAIL = ["0a", "17", "2e", "57", "9e", "ff", "9e", "57", "2e", "17", "0a"];

export const working = () => agents().some((a) => a.status === "working");

export function sweep(width) {
  return div().absolute().left(0).right(0).bottom(0).h(2).overflow_hidden()
    .child(h_flex().absolute().top(0).left(0).h(2).w(HEAD)
      .children(TAIL.map((alpha, i) => div().flex_1().h(2).bg((i === 5 ? "#ff8fa8" : "#ff2450") + alpha)))
      .loop("left", { from: 0, to: Math.max(width - HEAD, 1), period: 6400 }));
}
