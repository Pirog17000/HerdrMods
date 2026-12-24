// Michael Susha aka Pirog, 2026
// The company's camp in the sidebar. It keeps the clock of the terminal
// company (gold/company.rs): every ROUND seconds they are away from there, walk
// in here from the left, sit by the fire and walk back to the right.
import { View, div, image } from "gpui-kit";
import { theme } from "herdr";

const DIR = "mods/moria-camp/";
const ROUND = 240;
const AWAY = 60;
const ARRIVE = 5; // s into the round, after they have left the terminal
const LEAVE = 51;
const PACE = 45; // px/s
const FAR = 340; // past the sidebar's edge
// name, seat's left edge and width, px; the far seat is taken first
const SEATS = [["scarfed", 184, 18], ["plain", 158, 18], ["laden", 88, 18], ["bearer", 62, 18], ["wizard", 26, 27]];

const clock = () => (Date.now() / 1000) % ROUND;

// Where the k-th one is, or null while elsewhere.
const at = (k, seat, t) => {
  const came = ARRIVE + k * 0.7;
  const went = LEAVE + k * 0.5;
  if (t < came || t >= AWAY) return null;
  const x = t > went ? seat + (t - went) * PACE : Math.min(seat, -30 + (t - came) * PACE);
  return x < FAR ? x : null;
};

export default class MoriaCamp extends View {
  init(_props, cx) {
    this.busy = false;
    this.frame = 0;
    // Redraws only while they are here, and once after.
    cx.timer.every(100, (cx) => {
      const busy = clock() < AWAY;
      if (!busy && !this.busy) return;
      this.busy = busy;
      this.frame += 1;
      cx.notify();
    });
  }

  render() {
    const t = clock();
    const lit = t >= ARRIVE + 3 && t < LEAVE + 3;
    const fire = lit ? (Math.floor(this.frame / 4) % 2 ? "fire1" : "fire2") : "cold";
    const walkers = SEATS.map(([name, seat, width], k) => {
      const x = at(k, seat, t);
      if (x === null) return null;
      // On the way they stand and step; in their seat they sit.
      const pose = x === seat ? "" : Math.floor(this.frame / 2 + k) % 2 ? "-walk" : "-stand";
      const tall = name === "wizard" ? (pose ? 42 : 30) : pose ? 24 : 18;
      const wide = pose && name === "wizard" ? 27 : pose && name !== "laden" ? 15 : width;
      return div().absolute().left(Math.round(x)).bottom(14).w(wide)
        .child(image(`${DIR}${name}${pose}.svg`).w(wide).h(tall));
    }).filter(Boolean);
    return div()
      .relative()
      .size_full()
      .overflow_hidden()
      .child(div().absolute().left(16).right(16).bottom(13).h(1).bg(theme().input))
      .child(div().absolute().left(118).bottom(14).child(image(`${DIR}${fire}.svg`).w(21).h(18)))
      .children(walkers);
  }
}
