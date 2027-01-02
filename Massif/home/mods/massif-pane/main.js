// Michael Susha aka Pirog, 2026
// Changed copy of herdr-app 0.1.21 `sheet-pane`.
import { FRAME, moving, quad, thread } from "./glyphs.js";
import { View, div, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { window, panes, props, run, settings, theme, home, hc, notify, terminalRows } from "herdr";

function icon(p, size, color) {
  if (!p?.icon) return null;
  return svg(p.icon).size(size).flex_none().text_color(color);
}

function folder(cwd) {
  if (!cwd) return "";
  const h = home();
  return cwd === h ? "~" : cwd.startsWith(h + "/") ? "~" + cwd.slice(h.length) : cwd;
}

function programInk(theme, background) {
  const rgb = [1, 3, 5].map(i => parseInt(background.slice(i, i + 2), 16));
  const linear = channel => {
    const srgb = channel / 255;
    return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4;
  };
  const light = 0.2126 * linear(rgb[0]) + 0.7152 * linear(rgb[1]) + 0.0722 * linear(rgb[2]);
  const black = (light + 0.05) / 0.05;
  const white = 1.05 / (light + 0.05);
  const ink = black >= white ? 0 : 255;
  const mix = weight => "#" + rgb.map(channel =>
    Math.round(channel + (ink - channel) * weight).toString(16).padStart(2, "0")
  ).join("");
  const foreground = mix(1);
  return {
    ...theme, foreground, muted: foreground, dim: mix(0.78), hover: mix(0.12),
    accent: foreground, working: foreground, blocked: foreground, done: foreground,
  };
}

// Claude Code at its prompt: a working one would queue the command, a waiting one take it for an answer.
const COMMANDS = ["/clear", "/compact", "/exit"];
const commandable = p => p.program?.key === "claude" && p.status !== "working" && p.status !== "blocked";

// Ctrl+S puts a draft aside and Claude Code brings it back after the command;
// with one already aside it would bring that back too early.
function stashed(terminal) {
  const total = terminalRows(terminal, 0, 1)?.total ?? 0;
  const rows = terminalRows(terminal, Math.max(0, total - 40), 40)?.rows ?? [];
  return rows.some((r) => r.cells.map((c) => c.text || " ").join("").includes("draft stashed"));
}

export default class Pane extends View {
  init(_props, cx) {
    this.hovered = false;
    this.wide = 0;
    this.strands = {};
    cx.timer.every(FRAME, (cx) => { if (window()?.visible && this.alive) cx.notify(); });
  }

  button(t, id, icon, command, args) {
    return div()
      .id(id)
      .p(3)
      .rounded(6)
      .text_color(t.dim)
      .hover((s) => s.bg(t.hover).text_color(t.foreground))
      .on_click((_e, cx) => {
        cx.stop_propagation();
        run(command, args);
      })
      .child(svg(`mods/pane/${icon}.svg`).size(14));
  }

  // Types a command into Claude Code, as the person would; it asks for a second click.
  command(cx, p, name) {
    run("pane.focus", { pane: p.pane });
    const sure = this.sure?.name === name;
    this.sure?.timer.cancel();
    this.sure = sure ? null : { name, timer: cx.timer.after(3000, (cx) => { this.sure = null; cx.notify(); }) };
    cx.notify();
    if (!sure) return;
    // Keys, not `hc send`: that waits for as long as something is typed there.
    const draft = stashed(p.terminal) ? [] : ["ctrl+s"];
    hc(["keys", p.terminal, ...draft, ...name, "enter"]).then(
      (r) => { if (r.code !== 0) notify({ title: `${name} not sent`, body: r.stderr.trim(), level: "error" }); },
      (e) => notify({ title: `${name} not sent`, body: String(e), level: "error" }),
    );
  }

  commandButton(t, p, name) {
    const sure = this.sure?.name === name;
    return div()
      .id(`ph-${name}-${p.pane}`)
      .relative()
      .flex_none()
      .h(20)
      .flex()
      .items_center()
      .px(6)
      .rounded(1)
      .text_color(t.muted)
      .cursor_pointer()
      .hover((s) => s.bg(t.hover).text_color(t.foreground))
      .when(sure, (b) => b.bg(t.blocked + "33").text_color(t.blocked).hover((s) => s.bg(t.blocked + "55").text_color(t.blocked)))
      .on_click((_e, cx) => { cx.stop_propagation(); this.command(cx, p, name); })
      // The hidden name keeps the width while it asks.
      .child(div().when(sure, (d) => d.opacity(0)).child(name))
      .when(sure, (b) => b.child(div().absolute().inset_0().flex().items_center().justify_center().child("Sure?")));
  }

  render() {
    const pane = props()?.pane;
    const all = panes();
    const p = all.find(p => p.pane === pane);
    if (!p) return div();
    const base = theme();
    const background = p.program_background;
    const t = background ? programInk(base, background) : base;
    // A program that sets no title leaves the terminal's address ("t16"): that isn't a name.
    const title = p.title && p.title !== p.terminal && !/^t\d+$/.test(p.title) ? p.title : null;
    const name = p.name || ((p.program?.agent || p.program?.shell) && p.program.name) || title || p.program?.name || "terminal";
    const pic = icon(p.program, 14, p.focused ? t.accent : t.dim);
    const st = p.status;
    const head = h_flex()
      .id(`pane-head-${pane}`)
      .relative()
      .size_full()
      .px(14)
      .gap(8)
      .items_center()
      .when(!background, el => el.bg(t.chrome + "99").rounded_t(7))
      .text_size(14)
      .on_hover((hovered, cx) => { this.hovered = hovered; cx.notify(); })
      .on_click(() => run("pane.focus", { pane }))
      // In a split tab the app lays its grip over the middle: these stay left of it.
      .child(h_flex().min_w(0).gap(8).items_center().when(p.movable && commandable(p), el => el.max_w("50%").pr(18))
      .when(Boolean(pic), (el) => el.child(div().flex_none().opacity(p.focused || background ? 1 : 0.6).child(pic)))
      .child(div().flex_none().truncate().max_w(260).font_medium().text_color(p.focused ? t.accent : t.muted).child(name))
      .when(p.zoomed, el => el.child(h_flex().id(`ph-zoomed-${pane}`).flex_none().h(20).px(7).gap(5).items_center().rounded(6)
        .bg(t.accent + "24").text_size(11).font_medium().text_color(t.accent).cursor_pointer()
        .hover(s => s.bg(t.accent + "38")).tooltip("Show all panes")
        .on_click((_e, cx) => { cx.stop_propagation(); run("pane.zoom", { pane }); })
        .child(svg("mods/pane/unzoom.svg").size(12))
        .child(`Zoomed · ${all.filter(o => o.tab === p.tab).length} panes`)))
      .child(div().flex_initial().flex_shrink(100000).min_w(0).truncate().text_color(t.dim).child(p.branch ? `${folder(p.cwd)} · ${p.branch}` : folder(p.cwd)))
      .when(commandable(p), el => el
        // Those that find no room wrap out of sight, the last first; the empty ones hold the first row and take a rounding.
        .child(h_flex().flex_initial().min_w(0).h(20).flex_wrap().overflow_hidden()
          .child(div().w(0).h(20)).children(COMMANDS.map(c => this.commandButton(t, p, c)))
          .child(div().w(2).h(20)))))
      .child(div().id(`pane-thread-${pane}`).relative().flex_1().min_w(0).h(26).ml(6).mr(4).overflow_hidden()
        .opacity(p.focused || background ? 1 : 0.7)
        .on_size_change(({ width }, cx) => { const wide = width / settings().zoom; if (wide !== this.wide) { this.wide = wide; cx.notify(); } })
        .children(thread(this.strands, st === "working", this.wide, background ? t.dim : t.line)))
      .when(st === "blocked", el => el.child(quad("pane-" + pane, t.blocked, "blocked")).child(div().flex_none().text_size(13).text_color(t.blocked).child("Waits for you")))
      .when(st === "done", el => el.child(quad("pane-" + pane, t.done, "done")))
      .when(this.hovered, el => el
        .child(this.button(t, `ph-r-${pane}`, "split-right", "pane.split", { direction: "right", pane }))
        .child(this.button(t, `ph-d-${pane}`, "split-down", "pane.split", { direction: "down", pane }))
        .child(this.button(t, `ph-z-${pane}`, p.zoomed ? "unzoom" : "zoom", "pane.zoom", { pane }))
        .child(this.button(t, `ph-x-${pane}`, "close", "pane.close", { pane })));
    // Asked here and not by the timer: panes share the flag, and each must keep its own.
    this.alive = moving();
    return head;
  }
}
