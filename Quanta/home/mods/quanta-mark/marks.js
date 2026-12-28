// Michael Susha aka Pirog, 2026
import { svg } from "gpui-kit";

// A sign `size` px across with its middle at x, y.
export const sign = (name, x, y, size, color) =>
  svg(`mods/quanta-side/art/${name}.svg`).absolute().left(x - size / 2).top(y - size / 2).size(size).text_color(color);
