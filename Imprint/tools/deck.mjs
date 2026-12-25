// Michael Susha aka Pirog, 2026
// Imprint Deck's pictures: node deck.mjs [width height]. An old teal tube under
// dust: a scope in a reticle, running lines, tears, and the picture with its
// colors drawn apart for the wave to show.
import fs from 'fs'
import { home, render, done, DUST } from './shoot.mjs'

const [W, H] = [Number(process.argv[2] ?? 2217), Number(process.argv[3] ?? 1533)]
// Names carry a number: a running window keeps pictures it has read.
const NAME = 'imprint-deck3'
// The scope's frame, and the small badge under it.
const BOX = { x: Math.round(W * 0.63), y: Math.round(H * 0.13), s: Math.round(H * 0.4) }
const BADGE = { x: Math.round(W * 0.765), y: Math.round(H * 0.8), m: 27 }
const CELLS = { x: Math.round(W * 0.43), y: Math.round(H * 0.45), cols: 18, rows: 4, step: 15 }
const LAMPS = [['#c8582e', 11, 0.1], ['#b8c46a', 17, 0.55], ['#b8c46a', 23, 0.8], ['#c8582e', 29, 0.35], ['#8fc0b0', 13, 0.7]]
  .map(([color, period, phase], i) => ({ at: [BOX.x + BOX.s + 26, BOX.y + i * 30, 12, 12], color, period, phase }))

const SHARED = `
let seed = 977
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const range = (a, b) => a + (b - a) * rnd()
const SAGE = '168,196,176', TEAL = '96,160,154', ORANGE = '204,92,48'
const canvas = (w = PW, h = PH) => { const e = document.createElement('canvas'); e.width = w; e.height = h; return e }
const page = document.querySelector('canvas'); page.width = PW; page.height = PH
const c = page.getContext('2d')
// Small text as a bitmap face: drawn small, then blown up square.
function pixels(g, text, x, y, color, alpha, size = 2) {
  const probe = canvas(1, 1).getContext('2d'); probe.font = '13px "MS Gothic", Consolas'
  const w = Math.ceil(probe.measureText(text).width) + 2, small = canvas(w, 16)
  const s = small.getContext('2d', { willReadFrequently: true })
  s.font = probe.font; s.fillStyle = '#fff'; s.fillText(text, 0, 12)
  const d = s.getImageData(0, 0, w, 16).data
  g.fillStyle = 'rgba(' + color + ',' + alpha + ')'
  for (let j = 0; j < 16; j++) for (let i = 0; i < w; i++) if (d[(j * w + i) * 4 + 3] > 105) g.fillRect(x + i * size, y + (j - 12) * size, size - 0.3, size - 0.3)
  return w * size
}`

// The head of blocks, now only a small badge.
const HEAD = `function head(g, x, y, m, gap, ink, accent) {
  const col = (i) => x + i * (m + gap), row = (j) => y + j * (m + gap)
  const box = (bx, by, bw, bh, f = ink) => { g.fillStyle = f; g.fillRect(bx, by, bw, bh) }
  const shape = (...p) => { g.fillStyle = ink; g.beginPath(); p.forEach(([px, py], i) => i ? g.lineTo(px, py) : g.moveTo(px, py)); g.fill() }
  const horn = (cx, from, to) => { g.fillStyle = ink; g.beginPath(); g.arc(cx, row(0), m, from, to); g.arc(cx, row(0), m * 0.46, to, from, true); g.fill() }
  horn(col(1) - gap / 2, Math.PI / 2, Math.PI); horn(col(3) - gap / 2, 0, Math.PI / 2)
  box(col(1), row(1), m * 2 + gap, m * 0.66)
  for (const i of [0, 3]) for (let k = 0; k < 4; k++) box(col(i), row(1) + k * m * 0.18, m, m * 0.09)
  for (const i of [1, 2]) box(col(i), row(2) - m * 0.24, m, m * 1.24)
  box(col(2) + m * 0.24, row(2) + m * 0.12, m * 0.52, m * 0.18, accent)
  shape([col(1), row(3)], [col(1) + m, row(3)], [col(1) + m, row(3) + m], [col(1) + m * 0.44, row(3) + m])
  shape([col(2), row(3)], [col(2) + m, row(3)], [col(2) + m * 0.56, row(3) + m], [col(2), row(3) + m])
}`

const picture = `
${SHARED}
${DUST}
${HEAD}
const BOX = ${JSON.stringify(BOX)}, BADGE = ${JSON.stringify(BADGE)}
const ink = canvas(), k = ink.getContext('2d')
function raster(paint, color, alpha, pitch = 4, dot = 3) {
  const mask = canvas(), g = mask.getContext('2d', { willReadFrequently: true })
  g.fillStyle = '#fff'; g.strokeStyle = '#fff'; paint(g)
  const d = g.getImageData(0, 0, PW, PH).data
  for (let y = 0; y < PH - pitch; y += pitch) for (let x = 0; x < PW - pitch; x += pitch) {
    const a = d[((y + (pitch >> 1)) * PW + x + (pitch >> 1)) * 4 + 3] / 255
    if (a > 0.3) { k.fillStyle = 'rgba(' + color + ',' + (a * alpha * (0.75 + rnd() * 0.25)) + ')'; k.fillRect(x, y, dot - 0.5, dot) }
  }
}

// The reticle: corner brackets, graticule, a scope circle and its trace.
if (GROUP === 'all' || GROUP === 'scope') {
const { x: bx, y: by, s } = BOX, cx = bx + s / 2, cy = by + s / 2
const line = (x0, y0, x1, y1, a, w = 1.5) => { k.strokeStyle = 'rgba(' + SAGE + ',' + a + ')'; k.lineWidth = w; k.beginPath(); k.moveTo(x0, y0); k.lineTo(x1, y1); k.stroke() }
for (const [x, y, dx, dy] of [[bx, by, 1, 1], [bx + s, by, -1, 1], [bx, by + s, 1, -1], [bx + s, by + s, -1, -1]]) { line(x, y, x + dx * 56, y, .5, 3); line(x, y, x, y + dy * 56, .5, 3) }
for (let i = 1; i < 10; i++) { line(bx + i * s / 10, by + 14, bx + i * s / 10, by + s - 14, .06, 1); line(bx + 14, by + i * s / 10, bx + s - 14, by + i * s / 10, .06, 1) }
pixels(k, '\\u30ab\\u30fc\\u30d6 / CH 03', bx + 16, by + 34, SAGE, .45)
pixels(k, 'TRACE 3:2', bx + s - 160, by + s - 18, SAGE, .45)
pixels(k, '\\u7fa4 07', bx + s - 74, by + 34, ORANGE, .6)
;[SAGE, '110,150,140', '74,104,100', ORANGE].forEach((col, i) => { k.fillStyle = 'rgba(' + col + ',.4)'; k.fillRect(bx + i * 46, by - 46, 40, 10) })
for (const [x, y, w, h] of ${JSON.stringify(LAMPS.map((l) => l.at))}) { k.fillStyle = 'rgba(' + SAGE + ',.14)'; k.fillRect(x - 2, y - 2, w + 4, h + 4) }
line(bx - 40, by, bx - 40, by + s, .2)
for (let i = 0; i <= 40; i++) line(bx - 40 - (i % 5 ? 7 : 16), by + i * s / 40, bx - 40, by + i * s / 40, .2)

}
// The badge: the small head and the name.
if (GROUP === 'all' || GROUP === 'badge') {
const { x: ax, y: ay, m } = BADGE
raster((g) => head(g, ax, ay, m, 3, '#fff', 'transparent'), SAGE, 0.5)
raster((g) => g.fillRect(ax + 2 * (m + 3) + m * 0.24, ay + 2 * (m + 3) + m * 0.12, m * 0.52, m * 0.18), ORANGE, 0.85, 3, 2.5)
raster((g) => { g.font = '700 46px "Yu Gothic"'; g.fillText('\\u30cf\\u30fc\\u30c0\\u30fc', ax + 4 * m + 34, ay + 52) }, SAGE, 0.55, 3, 2.5)
raster((g) => { g.letterSpacing = '17px'; g.font = '700 27px Bahnschrift'; g.fillText('HERDR', ax + 4 * m + 37, ay + 94); g.fillRect(ax + 4 * m + 37, ay + 103, 186, 3) }, SAGE, 0.5, 3, 2.5)

}
// What only a wide screen has room for: a small dial and a bank of levels.
if (GROUP === 'dial') {
  k.strokeStyle = 'rgba(' + SAGE + ',.3)'; k.lineWidth = 1.5
  for (const r of [70, 48, 12]) { k.beginPath(); k.arc(560, 260, r, 0, 7); k.stroke() }
  for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2, out = i % 9 ? 80 : 92; k.beginPath(); k.moveTo(560 + Math.cos(a) * 70, 260 + Math.sin(a) * 70); k.lineTo(560 + Math.cos(a) * out, 260 + Math.sin(a) * out); k.stroke() }
  pixels(k, 'AUX 02', 520, 385, SAGE, .4)
}
if (GROUP === 'levels') {
  for (let i = 0; i < 26; i++) { const tall = 3 + Math.floor(rnd() * 11); for (let j = 0; j < tall; j++) { k.fillStyle = 'rgba(' + (j > 10 ? ORANGE : SAGE) + ',' + (0.16 + j * 0.018) + ')'; k.fillRect(1040 + i * 16, 1150 - j * 12, 10, 8) } }
  k.fillStyle = 'rgba(' + SAGE + ',.3)'; k.fillRect(1040, 1164, 416, 2)
  pixels(k, 'LEVELS  L/R', 1040, 1190, SAGE, .4)
}

// One group of the drawing alone, cut to its box, softened as on the sheet.
if (LAYER === 'piece') {
  page.width = OW; page.height = OH
  c.filter = 'blur(9px)'; c.globalAlpha = 0.4; c.drawImage(ink, -OX, -OY); c.globalAlpha = 0.9
  c.filter = 'blur(1.6px)'; c.drawImage(ink, -OX, -OY); c.filter = 'none'; c.globalAlpha = 1
}

if (LAYER === 'base' || LAYER === 'bare') {
  const cx = BOX.x + BOX.s / 2, cy = BOX.y + BOX.s / 2
  c.fillStyle = '#192223'; c.fillRect(0, 0, PW, PH)
  const pool = (x, y, r, color) => { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, color); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, PW, PH) }
  pool(cx, cy, PH * 0.6, 'rgba(70,116,108,.13)')
  pool(PW * 0.95, -PH * 0.05, PH * 0.6, 'rgba(150,190,182,.08)')
  pool(PW * 0.3, PH * 1.1, PH * 0.7, 'rgba(46,86,92,.10)')
  c.filter = 'blur(9px)'; c.globalAlpha = 0.4; c.drawImage(ink, 0, 0); c.globalAlpha = 0.9
  // a little out of focus
  c.filter = 'blur(1.6px)'; c.drawImage(ink, 0, 0); c.filter = 'none'; c.globalAlpha = 1
  dust(1800, 0.3)
  // uneven tone, grain, and red and teal parting towards the edges
  const soft = new Float32Array(25 * 18).map(() => rnd() - 0.5), ease = (t) => t * t * (3 - 2 * t)
  const mottle = (x, y) => { const u = x / PW * 23, v = y / PH * 16, i = u | 0, j = v | 0, a = ease(u - i), b = ease(v - j); const at = (p, q) => soft[q * 25 + p]; return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b }
  const src = c.getImageData(0, 0, PW, PH), out = c.createImageData(PW, PH), px = src.data, o = out.data
  for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) {
    const dx = (x - PW / 2) / (PW / 2), dy = (y - PH / 2) / (PH / 2), r = dx * dx + dy * dy
    const shift = Math.round(dx * r * 2.8)
    const at = (ox, ch) => px[(y * PW + Math.min(PW - 1, Math.max(0, x + ox))) * 4 + ch]
    const grain = (rnd() - 0.5) * 17 + mottle(x, y) * 8
    const dim = (1 - 0.22 * Math.max(0, 1 - x / (PW * 0.24))) * (1 - 0.18 * r * r / 2)
    const i = (y * PW + x) * 4
    o[i] = at(shift, 0) * dim + grain; o[i + 1] = at(0, 1) * dim + grain; o[i + 2] = at(-shift, 2) * dim + grain; o[i + 3] = 255
  }
  c.putImageData(out, 0, 0)
}

if (LAYER === 'split') {
  // What the wave shows as it passes: the lines drawn apart, the tube a touch brighter.
  c.fillStyle = 'rgba(150,200,190,.045)'; c.fillRect(0, 0, PW, PH)
  for (let i = 0; i < 9000; i++) { c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '232,86,48' : '60,200,210') + ',' + range(0.08, 0.3) + ')'; c.fillRect(range(0, PW), range(0, PH), range(2, 7), 1.5) }
}
`
const page = (w, h, constants, body) => `<canvas style="display:block"></canvas><script>${constants}</script><script>${body}</script>`
for (const [layer, group] of [['base', 'all'], ['bare', 'none'], ['split', 'none']]) {
  render(`backgrounds/${NAME}${layer === 'base' ? '' : '.' + layer}.png`, W, H, page(W, H, `const LAYER='${layer}', GROUP='${group}', PW=${W}, PH=${H}`, picture))
}
// The drawing's groups, each to hold to its edge of the window; `spare` is how
// much wider than the design the window must be for one to show.
const pieces = []
function piece(group, x, y, w, h, anchor, spare = 0) {
  const file = `${NAME}.${group}.png`
  render('backgrounds/' + file, w, h, page(w, h, `const LAYER='piece', GROUP='${group}', OX=${x}, OY=${y}, OW=${w}, OH=${h}, PW=${W}, PH=${H}`, picture))
  pieces.push({ file, x, y, w, h, anchor, spare })
}
piece('scope', BOX.x - 70, BOX.y - 70, BOX.s + 140, BOX.s + 100, [1, 0])
piece('badge', BADGE.x - 30, BADGE.y - 40, 420, 190, [1, 1])
piece('dial', 450, 150, 220, 260, [0, 0], 400)
piece('levels', 1020, 990, 460, 230, [0.5, 0.5], 700)

// Running lines: each strip is as wide as the picture and meets itself.
const STRIP = 30
const strips = `
${SHARED}
const pick = (list) => list[Math.floor(rnd() * list.length)]
c.filter = 'none'
if (LAYER === 0) { seed = 21
  for (let x = 0; x < PW - 60;) { const w = pick([3, 3, 6, 9, 18]), h = pick([22, 22, 14, 8]); if (rnd() < 0.62) { c.fillStyle = 'rgba(' + (rnd() < 0.05 ? ORANGE : SAGE) + ',' + range(0.35, 0.8) + ')'; c.fillRect(x, 26 - h, w, h) } x += w + pick([3, 3, 6, 30]) } }
if (LAYER === 1) { const step = PW / 160
  for (let i = 0; i < 160; i++) { c.fillStyle = 'rgba(' + SAGE + ',.7)'; c.fillRect(i * step, 0, 2, i % 10 ? 7 : 16); if (i % 10 === 0) pixels(c, String(i * 5).padStart(3, '0'), i * step + 8, 26, SAGE, 0.6, 1.5) } }
// a little out of focus, like the rest
const copy = canvas(); copy.getContext('2d').drawImage(page, 0, 0); c.clearRect(0, 0, PW, PH); c.filter = 'blur(0.9px)'; c.drawImage(copy, 0, 0)
`
for (let i = 0; i < 2; i++) render(`backgrounds/${NAME}.run${i}.png`, W, STRIP, page(W, STRIP, `const LAYER=${i}, PW=${W}, PH=${STRIP}`, strips))

// The sidebar's mark: the name alone, one low line.
render('mods/imprint-mark/deck-name.png', 464, 60, `<canvas width="464" height="60" style="display:block"></canvas><script>
const g = document.querySelector('canvas').getContext('2d')
g.fillStyle = '#c4d8cb'; g.font = '700 38px "Yu Gothic"'; g.fillText('\\u30cf\\u30fc\\u30c0\\u30fc', 4, 43)
g.fillStyle = '#a9c6b4'; g.font = '700 31px Bahnschrift'; g.letterSpacing = '11px'; g.fillText('HERDR', 184, 42)
g.fillStyle = '#d4643a'; g.fillRect(352, 34, 26, 8)
g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,.6)'
for (let y = 0; y < 60; y += 5) g.fillRect(0, y, 464, 1.6)
</script>`)

const rel = (x, y, w, h) => [+(x / W).toFixed(5), +(y / H).toFixed(5), +(w / W).toFixed(5), +(h / H).toFixed(5)]
let seed = 71
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
// a block of data cells that switch
const cells = []
for (let col = 0; col < CELLS.cols; col++) for (let row = 0; row < CELLS.rows; row++) {
  if (rnd() < 0.7) cells.push([...rel(CELLS.x + col * CELLS.step, CELLS.y + row * CELLS.step, 10, 10), rnd() < 0.08 ? '#c8582e' : '#6f9d92', +(9 + rnd() * 30).toFixed(1), +rnd().toFixed(3), true])
}
const run = (i, at, speed, alpha) => ({ file: `${NAME}.run${i}.png`, y: +at.toFixed(4), h: +(STRIP / H).toFixed(5), speed, alpha })
fs.writeFileSync(home + `backgrounds/${NAME}.sky.json`, JSON.stringify({
  size: [W, H],
  bare: `${NAME}.bare.png`,
  anchored: true,
  pieces,
  // Live, drawn by the app: tears, the wave, the scope and the terminals.
  tear: { every: 3.2, odds: 0.75, split: `${NAME}.split.png` },
  wave: { file: `${NAME}.split.png`, every: 17, takes: 3.8, h: 0.17 },
  scope: { anchor: [1, 0], x: +((BOX.x + BOX.s / 2) / W).toFixed(4), y: +((BOX.y + BOX.s / 2) / H).toFixed(4), r: +(BOX.s * 0.42 / W).toFixed(4), color: '#7fbcb0' },
  consoles: [
    // readouts under the scope
    { anchor: [1, 0], x: 0.63, y: 0.545, size: 21, color: '#a9c6b4', alpha: 0.26, blur: 0.12, live: 0.45, lines: ['NOISE -{55-68} dB   SYNC {97-99}.{0-9}%   CH {1-8}   {k}'] },
    // a session scrolling by
    { anchor: [1, 0], x: 0.63, y: 0.588, size: 22, color: '#a9c6b4', alpha: 0.2, blur: 0.12, every: 1.6, rows: 9, block: 14, lines: [
      '> attach pane {1-12}', 'agent {1-9} :: stream open', 'read {h4}:{h4} ............. {ok}', 'diff src/{k} +{4-180} -{1-60}',
      'herd sync {h2}{h2} .......... {ok}', 'tool call #{100-999} ........ {ok}', '> trace node {h2}.{h2}.{h2}', 'flush buffer {16-512} frames',
      'warn: noise floor -{40-52} dB', '{k} / {k} :: 接続', '>'] },
    // another at the left, slower and fainter
    { anchor: [0, 0.5], x: 0.215, y: 0.615, size: 19, color: '#6fa8a0', alpha: 0.16, blur: 0.12, every: 2.7, rows: 10, block: 13, lines: [
      '0x{h4}  {h2} {h2} {h2} {h2} {h2} {h2}', '{k} {k} {k}', 'sec {10-99} / {10-99} ...... {ok}', '// {k} :: {h4}', 'rx {h2}  tx {h2}  err {0-3}', '> scan {1-64}'] },
    // memory, rewritten in place
    { anchor: [0.5, 0], x: 0.43, y: 0.13, size: 17, color: '#6fa8a0', alpha: 0.12, blur: 0.12, live: 0.9, lines: Array(12).fill('{h4}  {h2} {h2} {h2} {h2}  {h2} {h2} {h2} {h2}') },
  ],
  drifts: [
    { file: 'imprint.dust0.png', y: 0, h: 1, speed: 0.0016, alpha: 0.75 },
    { file: 'imprint.dust1.png', y: 0, h: 1, speed: -0.0011, alpha: 0.65 },
    run(0, 0.9, 0.014, 0.3),
    run(1, 0.94, -0.005, 0.36),
  ],
  windows: [...LAMPS.map((l) => [...rel(...l.at), l.color, l.period, l.phase, true]), ...cells],
}) + '\n')
done()
