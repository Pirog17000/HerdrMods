// Michael Susha aka Pirog, 2026
// What every part of the skin is put together from: plates of any width, a
// caption, the small forged icons, and the signs of state, drawn frame by frame.
import { div, image, svg } from "gpui-kit";

const ART = "mods/ossuary-side/art/";
export const art = (name, w, h) => image(`${ART}${name}.svg`).w(w).h(h).flex_none();
export const icon = (name, size) => svg(`${ART}icons/${name}.svg`).size(size).flex_none();

// How wide a plate is drawn, how much of that is its right end, and how tall the
// picture is, four px of air over it: fours are whole pixels at any scale, so the
// two parts never part.
const PLATES = { plate: [520, 24, 44], tab: [420, 20, 44], row: [520, 20, 40] };
const AIR = 4;

// Lies behind what comes after it, as wide as the element it is in: the left of
// the plate, cut where its right end begins.
export function plate(name, hot, left = 0, top = 0) {
  const [wide, end, tall] = PLATES[name];
  const file = hot ? `${name}-hot` : name;
  return [
    div().absolute().left(left).right(end).top(top - AIR).h(tall).overflow_hidden().child(art(file, wide - end, tall).absolute().left(0).top(0)),
    art(`${file}-end`, end, tall).absolute().right(0).top(top - AIR),
  ];
}

// The slot an agent lies in, lit from below in the color of its state.
export const slot = (status, inside) => div().relative().flex_none().w(28).h(28)
  .child(art(`slot-${["working", "blocked", "done"].includes(status) ? status : "idle"}`, 28, 28).absolute().left(0).top(0))
  .child(div().absolute().left(0).top(0).size(28).flex().items_center().justify_center().child(inside));

// The worn capitals have no Cyrillic.
export const caption = (text, size) => /^[\x20-\x7e\u00a0-\u017f\u2013-\u2026]*$/.test(text)
  ? div().font_family("Ossuary Fell").text_size(size)
  : div().font_family("Ossuary Philosopher").font_bold().text_size(size * 0.9);

export const FRAME = 37; // ms between frames while something moves
const S = 20; // a sign, px
const CELL = 28; // from one frame of a strip to the next, a sign with air about it
const STRIPS = { work: 40, eyes: 32, glint: 26 }; // frames in each

function strip(name, frame) {
  const count = STRIPS[name];
  return div().absolute().left(-AIR).top(-AIR).w(CELL).h(CELL).overflow_hidden()
    .child(art(`strip-${name}`, count * CELL, CELL).absolute().left(-CELL * (Math.floor(frame) % count)).top(0));
}

// Somewhere in the round, the same for the same key: no two hammers fall together.
function start(key) {
  let h = 7;
  for (const c of String(key)) h = Math.imul(h ^ c.charCodeAt(0), 0x01000193);
  return (Math.imul(h ^ (h >>> 15), 0x2c1b3c6d) >>> 8) % 9973;
}

// One view's signs and its clock. Each view keeps its own: sharing one, they
// took the frames from each other.
export class Signs {
  constructor(cx, window) {
    this.live = false; // something drawn last time was moving
    this.seen = new Map(); // key -> { status, at }
    cx.timer.every(FRAME, (cx) => {
      if (!this.live || !window()?.visible) return;
      this.live = false;
      cx.notify();
    });
  }

  since(key, status) {
    const known = this.seen.get(key);
    if (known?.status === status) return Date.now() - known.at;
    // First sight is not a change: nothing to animate.
    this.seen.set(key, { status, at: known ? Date.now() : 0 });
    return known ? 0 : 1e9;
  }

  // At work a hammer falls on hot iron; a call is a skull with fire in its
  // sockets; a finished one is a stone that takes light; at rest it is cold.
  sign(key, status) {
    const age = this.since(key, status);
    const t = Date.now() + start(key);
    const box = div().relative().flex_none().w(S).h(S);
    const still = (name) => art(name, S, S).absolute().left(0).top(0);
    if (status === "working") {
      this.live = true;
      return box.child(strip("work", t / 37));
    }
    if (status === "blocked") {
      this.live = true;
      return box.children([still("skull"), strip("eyes", t / 52)]);
    }
    if (status !== "done") return box.child(still("gem-cold").opacity(0.85));
    const frame = age / 42;
    if (frame >= STRIPS.glint) return box.child(still("gem"));
    this.live = true;
    return box.child(strip("glint", frame));
  }

  // Over the pane: a row of coals, the heat passing along it.
  coals() {
    this.live = true;
    const count = 10, step = 12;
    const t = Date.now() / 2600;
    return div().relative().flex_none().w(count * step).h(12).children(Array.from({ length: count }, (_, i) => {
      const k = 0.5 - 0.5 * Math.cos((t - i / count) * Math.PI * 2);
      const at = (name) => art(name, 10, 10).absolute().left(i * step).top(1);
      return div().absolute().left(0).top(0).children([at("coal"), at("coal-hot").opacity(k * k * (0.88 + 0.12 * Math.sin(t * 40 + i * 2.3)))]);
    }));
  }
}
