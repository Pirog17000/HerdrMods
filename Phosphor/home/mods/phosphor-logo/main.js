// Michael Susha aka Pirog, 2026
// The top and bottom plates of the sidebar: the HERDR mark, whose star flickers
// when an agent finishes or needs you, and the red striped plate, whose stripes
// run while one works. Pictures from tools/art.mjs.
import { View, div, image } from "gpui-kit";
import { agents, props, window } from "herdr";

const DIR = "mods/phosphor-logo/";
const FLICKER = [1, 0.25, 1, 0.55, 0.15, 1, 0.8, 1]; // one per tick
const TICK = 70;
const CALL = 2400; // ms the star flickers for after news
const REST = 0.7;

export default class Plate extends View {
  init(_props, cx) {
    this.width = 268;
    this.mark = props()?.part !== "plate";
    this.shown = REST;
    this.news = null; // the agents waiting to be looked at, when last drawn
    this.until = 0;
    // Redraws only while the star changes; a hidden window draws nothing.
    if (this.mark) cx.timer.every(TICK, (cx) => {
      if (!window()?.visible || this.glow() === this.shown) return;
      cx.notify();
    });
  }

  // The star's brightness now.
  glow() {
    const left = this.until - Date.now();
    return left > 0 ? FLICKER[Math.floor(left / TICK) % FLICKER.length] : REST;
  }

  // An agent that has just finished or started waiting sets the star off.
  listen() {
    const waiting = agents().filter((a) => a.status === "done" || a.status === "blocked").map((a) => a.address);
    if (this.news && waiting.some((address) => !this.news.includes(address))) this.until = Date.now() + CALL;
    this.news = waiting;
  }

  render() {
    const mark = this.mark;
    const [w, h] = mark ? [264, 96] : [264, 34];
    const picture = (name) => image(DIR + name).absolute().left(0).top(0).w(w).h(h);
    if (mark) this.listen();
    const busy = !mark && agents().some((a) => a.status === "working");
    this.shown = this.glow();
    // The plate's stripes, each thicker than the last; lit in turn while an agent works.
    const stripe = (i) => {
      const bar = div().absolute().left(118).top(4 + i * 4).w(132).h(1 + Math.floor(i / 2)).bg("#ff2450");
      return busy ? bar.loop("opacity", { from: 0.25, to: 1, period: 1900 - i * 150 }) : bar;
    };
    // No fill: the city shows through, and the pictures carry their own shadow.
    return div().id("plate").size_full().flex().items_center().justify_center().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for either.
      .when(this.width >= w - 40, (el) => el.child(div().relative().flex_none().w(w).h(h)
        .child(picture(mark ? "mark.png" : "plate.png"))
        .when(mark, (el) => el.child(picture("flare.png").opacity(this.shown)))
        .when(!mark, (el) => el.children([0, 1, 2, 3, 4, 5, 6].map(stripe)))));
  }
}
