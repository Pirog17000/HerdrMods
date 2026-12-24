// Michael Susha aka Pirog, 2026
// Claude Code plan usage of both accounts, two gauges in the tab bar. The
// numbers are Claude Code's own `/usage` (no tokens spent); one query takes
// about a minute, so it runs seldom, one account at a time, and is remembered.
// The pale segments reach where an even spend of the week would be by now.
import { h_flex, v_flex } from "gpui-base";
import { div } from "gpui-kit";
import { exec, checking, home, theme } from "herdr";

const ACCOUNTS = ["claude", "claude2"]; // the program that starts each
const EVERY = 15 * 60 * 1000;
const STORE = "claude-usage";
const WEEK = 7 * 24 * 3600 * 1000;
const CELLS = 12;
const PACE = "#4a5290";
const PACE_MARK = "#eef4ff";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// "Dec 29, 5pm" or "Dec 26, 12:30am", in this machine's time, as /usage writes it.
function resetAt(text, now) {
  const m = /^([A-Z][a-z]{2}) (\d+),? (?:at )?(\d+)(?::(\d\d))?(am|pm)/.exec(text ?? "");
  if (!m) return null;
  const hour = (Number(m[3]) % 12) + (m[5] === "pm" ? 12 : 0);
  const at = new Date(new Date(now).getFullYear(), MONTHS.indexOf(m[1]), Number(m[2]), hour, Number(m[4] ?? 0));
  // No year is written: take the one that puts the reset near now.
  if (at - now < -WEEK * 26) at.setFullYear(at.getFullYear() + 1);
  if (at - now > WEEK * 26) at.setFullYear(at.getFullYear() - 1);
  return at.getTime();
}

const weekOf = (data) => data?.lines?.find((l) => l.name.includes("all models")) ?? data?.lines?.[0];

// Percent of the week gone, or null if the reset time is unknown.
function paceOf(data, now) {
  const reset = resetAt(weekOf(data)?.resets, now);
  return reset === null ? null : Math.round(Math.min(Math.max(1 - (reset - now) / WEEK, 0), 1) * 100);
}

const load = () => {
  try { return JSON.parse(localStorage.getItem(STORE) ?? "{}"); } catch { return {}; }
};

async function read(program) {
  const r = await exec(program, ["-p", "/usage", "--output-format", "json", "--no-session-persistence"], { cwd: home(), timeout: 240000 });
  const text = JSON.parse(r.stdout).result;
  // "Current week (all models): 25% used · day 1 of 7 · resets Dec 29, 5pm (Europe/Belgrade)"
  const lines = [...text.matchAll(/^Current (.+?): (\d+)% used(?:.*?resets ([^(\n]+))?/gm)]
    .map(([, name, used, resets]) => ({ name, used: Number(used), resets: resets?.trim() }));
  if (!lines.length) throw new Error("no limits in /usage");
  return lines;
}

// Asks again for the accounts whose numbers are old (all of them if `force`).
function refresh(view, cx, force) {
  if (checking() || view.asking) return;
  const saved = load();
  const now = Date.now();
  const rolled = (data) => {
    const reset = resetAt(weekOf(data)?.resets, now);
    return reset !== null && data.at < reset && reset <= now;
  };
  const stale = ACCOUNTS.filter((a) => force || !(now - (saved[a]?.at ?? 0) < EVERY) || rolled(saved[a]));
  if (!stale.length) return;
  view.asking = true;
  cx.notify();
  cx.spawn(async (cx) => {
    for (const account of stale) {
      const all = load();
      try {
        all[account] = { at: Date.now(), lines: await read(account) };
      } catch (error) {
        all[account] = { ...all[account], at: Date.now(), error: String(error?.message ?? error) };
      }
      localStorage.setItem(STORE, JSON.stringify(all));
      cx.notify();
    }
    view.asking = false;
    cx.notify();
  });
}

export function watchUsage(view, cx) {
  refresh(view, cx);
  // Also redraws, so the grey strip creeps on.
  cx.timer.every(60000, (cx) => { refresh(view, cx); cx.notify(); });
}

const hint = (saved, asking) => ACCOUNTS.map((account) => {
  const data = saved[account];
  if (!data) return `${account}: ${asking ? "asking…" : "no data"}`;
  const limits = (data.lines ?? []).map((l) => `${l.name}: ${l.used}%${l.resets ? `, resets ${l.resets}` : ""}`);
  const when = new Date(data.at).toTimeString().slice(0, 5);
  const pace = paceOf(data, Date.now());
  const used = weekOf(data)?.used;
  if (pace !== null && used !== undefined) {
    limits.unshift(`even spend by now: ${pace}% · ${used <= pace ? `${pace - used}% in reserve` : `${used - pace}% ahead`}`);
  }
  return [`${account} (${data.error ? "failed " : ""}${when})`, ...limits].join("\n  ");
}).join("\n") + (asking ? "\nasking…" : "\nclick to ask now");

export function usageGauges(view, height) {
  const t = theme();
  const saved = load();
  const gauge = (account) => {
    // The bar is the week across all models; the 5-hour window joins it when /usage gives one.
    const data = saved[account];
    const week = weekOf(data);
    const session = data?.lines?.find((l) => l.name.startsWith("session"));
    const used = week?.used;
    const pace = paceOf(data, Date.now());
    const worst = Math.max(used ?? 0, session?.used ?? 0);
    const color = worst >= 90 ? t.ansi1 : worst >= 70 ? t.ansi3 : t.ansi2;
    // Twelve segments; the white one is where an even spend of the week would be.
    const lit = used === undefined ? 0 : Math.ceil((Math.min(used, 100) / 100) * CELLS);
    const even = pace === null ? -1 : Math.min(Math.floor((pace / 100) * CELLS), CELLS - 1);
    // A lit segment has a halo; the last one blinks while /usage is being asked.
    const bar = h_flex().gap(2).children(Array.from({ length: CELLS }, (_, i) => {
      const segment = div().relative().w(4).h(7).flex_none()
        .bg(i < lit ? color : i === even ? PACE_MARK : i < even ? PACE : t.border);
      if (i >= lit) return segment;
      const halo = segment.child(div().absolute().left(-1).top(-3).w(6).h(13).bg(color + "38"));
      return i === lit - 1 && view.asking ? halo.loop("opacity", { from: 0.3, to: 1, period: 1500 }) : halo;
    }));
    return h_flex().gap(6).items_center().h(13).text_size(10.5)
      .child(div().w(52).flex_none().text_color(t.muted).child(account.toUpperCase()))
      .child(bar)
      .child(div().w(session ? 66 : 30).text_color(week ? t.foreground : t.muted)
        .child(week ? `${used}%${session ? ` · 5h ${session.used}%` : ""}` : "…"));
  };
  return v_flex().id("claude-usage").h(height).justify_center().gap(2).mr(14).flex_none().cursor_pointer()
    .accessibility_label("Claude usage").tooltip(hint(saved, view.asking))
    .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
    .on_click((_e, cx) => refresh(view, cx, true))
    .children(ACCOUNTS.map(gauge));
}
