// Michael Susha aka Pirog, 2026
// The rails the sheet hangs between: props().along is "x" or "y". What sits on
// their joints is named in the backdrop's sidecar (`fittings`).
import { View, div, image } from "gpui-kit";
import { props } from "herdr";

const LONG = 960;
const THICK = 12; // ten of iron and two of air: whole pixels at any scale

export default class Rail extends View {
  render() {
    const across = props()?.along === "x";
    return div().relative().size_full().overflow_hidden().children([0, 1, 2, 3].map((i) => across
      ? image("mods/ossuary-side/art/frame/rail-h.svg").w(LONG).h(THICK).absolute().left(i * LONG).top(0)
      : image("mods/ossuary-side/art/frame/rail-v.svg").w(THICK).h(LONG).absolute().left(0).top(i * LONG)));
  }
}
