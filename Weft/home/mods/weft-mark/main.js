// Michael Susha aka Pirog, 2027
// The name over the sidebar as on an instrument's plate: a scale, H E R D R in
// braille, the word, a sign. All but the word is drawn by the app (`weft/signs.rs`).
import { View, div } from "gpui-kit";
import { theme } from "herdr";
import { sign } from "./glyphs.js";

const WIDE = 236;

export default class Mark extends View {
  init() {
    this.width = 268;
  }

  render() {
    const t = theme();
    return div().id("mark").size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width; cx.notify(); })
      // Folded to the rail there is no room for it.
      .when(this.width >= 220, (el) => el.child(div().relative().ml(16).mt(12).w(WIDE).h(64)
        .child(sign(WIDE, 64, { kind: "mark", color: t.accent, line: t.muted, ground: t.background }).absolute().left(0).top(0))
        .child(div().absolute().left(118).top(18).text_size(25).line_height("32px").font_bold().text_color(t.foreground).child("HERDR"))));
  }
}
