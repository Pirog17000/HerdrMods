// Michael Susha aka Pirog, 2026
// The sidebar's share of the look: washes, the plate's stripes, and what moves
// while an agent works: a light along a row and bars by its name.
import { div, PathBuilder, Background } from "gpui-kit";
import { h_flex } from "gpui-base";

export const RED = "#ff2450";
export const BLUE = "#3a64ff";
export const ICE = "#e8f2ff";

// A wash from one color to the other, left to right, over the whole parent.
export function wash(from, to) {
  const rect = PathBuilder.fill().move_to("0%", "0%").line_to("100%", "0%").line_to("100%", "100%").line_to("0%", "100%").close().build();
  return globalThis.window.paint_path(rect, Background.linear_gradient(90, from, to)).absolute().top(0).left(0).size_full();
}

// The plate's red down a row's left edge.
export function edge() {
  return div().absolute().left(0).top(4).bottom(4).w(3).bg(RED);
}

// A light going there and back along the foot of a row `width` px long.
export function sweep(width, color, period, length = 64) {
  const tail = ["00", "1f", "55", "ff", "55", "1f", "00"];
  return h_flex().absolute().bottom(0).left(0).h(1).w(length)
    .children(tail.map((alpha) => div().flex_1().h(1).bg(color + alpha)))
    .loop("left", { from: 0, to: Math.max(width - length, 1), period });
}

// The flicker of an agent thinking.
export function bars(count, height) {
  return h_flex().h(height).flex_none().items_end().gap(1).children(Array.from({ length: count }, (_, i) => {
    const k = ((i + 3) * 7919) % 23;
    return div().w(2).h(2).bg(RED)
      .loop("height", { from: 2, to: height * (0.45 + (0.55 * k) / 22), period: 420 + k * 31 });
  }));
}

// The plate's red stripes, thinning away from the words they head.
export function stripes(height) {
  return h_flex().h(height).flex_none().items_center().gap(2)
    .children([4, 3, 2, 1].map((w) => div().w(w).h(height).bg(RED)));
}
