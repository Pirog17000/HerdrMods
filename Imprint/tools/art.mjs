// Michael Susha aka Pirog, 2026
// Imprint's pictures: node art.mjs [width height]. A dusty technical print: a
// ring engraved in a horizontal line screen, register marks, scales, grain. The
// patched app takes bare paper, lays the marks on it piece by piece so that each
// holds to its edge of the window, and engraves figures of its own.
import fs from 'fs'
import { home, render, done, DUST } from './shoot.mjs'

const [W, H] = [Number(process.argv[2] ?? 2217), Number(process.argv[3] ?? 1533)]

// Runs in the page. LAYER, PW and PH are set before it.
const draw = `
const page = document.querySelector('canvas'); page.width = PW; page.height = PH
const c = page.getContext('2d')
let seed = 4111 + LAYER.length * 97
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const range = (a, b) => a + (b - a) * rnd()
const box = (x, y, w, h, f) => { c.fillStyle = f; c.fillRect(x, y, w, h) }
const line = (x0, y0, x1, y1, f, w = 1) => { c.strokeStyle = f; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke() }
const label = (text, x, y, size, f, align = 'left') => { c.fillStyle = f; c.font = size + 'px Consolas, monospace'; c.textAlign = align; c.fillText([...text].join(String.fromCharCode(8202)), x, y) }

${DUST}

// A torus seen at a tilt: how lit the surface under a point is, or -1 off it.
const CX = PW * 0.715, CY = PH * 0.43, R = PH * 0.3, TUBE = PH * 0.118
const rot = (x, y, z) => {
  const a = -0.98, b = 0.46
  const y1 = y * Math.cos(a) - z * Math.sin(a), z1 = y * Math.sin(a) + z * Math.cos(a)
  return [x * Math.cos(b) + y1 * Math.sin(b), -x * Math.sin(b) + y1 * Math.cos(b), z1]
}
const sdf = (x, y, z) => { const [u, v, w] = rot(x, y, z); return Math.hypot(Math.hypot(u, v) - R, w) - TUBE }
function lit(px, py) {
  const x = px - CX, y = py - CY
  let z = -R - TUBE * 2
  for (let i = 0; i < 90; i++) {
    const d = sdf(x, y, z)
    if (d < 0.6) {
      const e = 1.5
      const n = [sdf(x + e, y, z) - d, sdf(x, y + e, z) - d, sdf(x, y, z + e) - d]
      const l = Math.hypot(...n) || 1
      const dot = (n[0] * -0.55 + n[1] * -0.62 + n[2] * -0.56) / l
      return Math.max(0, dot) * 0.9 + 0.1
    }
    z += d
    if (z > R + TUBE * 2) break
  }
  return -1
}

function engraving(solid) {
  const pitch = 9, step = 3
  for (let y = pitch; y < PH; y += pitch) {
    for (let x = 0; x < PW; x += step) {
      const s = solid ? lit(x, y) : -1
      // Bare paper still takes the faintest rule.
      if (s < 0) { box(x, y, step, 1, 'rgba(120,120,122,.075)'); continue }
      const t = 0.7 + s * 6.4
      const g = Math.round(48 + s * 42)
      box(x, y - t / 2, step + 0.5, t, 'rgb(' + g + ',' + g + ',' + (g + 1) + ')')
    }
  }
}

function register(x, y, r) {
  const ink = 'rgba(176,174,168,.5)'
  c.strokeStyle = ink; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke()
  c.beginPath(); c.arc(x, y, r * 0.45, 0, 7); c.stroke()
  line(x - r * 1.7, y, x + r * 1.7, y, ink, 1.2); line(x, y - r * 1.7, x, y + r * 1.7, ink, 1.2)
}

function marks() {
  const thin = 'rgba(160,158,152,.3)', ink = 'rgba(176,174,168,.52)'
  const m = 46
  for (const [x, y, sx, sy] of [[m, m, 1, 1], [PW - m, m, -1, 1], [m, PH - m, 1, -1], [PW - m, PH - m, -1, -1]]) {
    line(x, y - sy * 30, x, y - sy * 8, ink); line(x - sx * 30, y, x - sx * 8, y, ink)
  }
  register(PW * 0.955, PH * 0.125, 17); register(PW * 0.335, PH * 0.88, 13)
  // a scale along the foot and one down the right side
  line(PW * 0.4, PH * 0.925, PW * 0.93, PH * 0.925, thin)
  for (let i = 0; i <= 106; i++) { const x = PW * 0.4 + i * PW * 0.005; line(x, PH * 0.925, x, PH * 0.925 + (i % 10 ? 7 : 16), thin); if (i % 20 === 0) label(String(i * 5).padStart(3, '0'), x, PH * 0.925 + 34, 14, thin, 'center') }
  line(PW * 0.968, PH * 0.2, PW * 0.968, PH * 0.8, thin)
  for (let i = 0; i <= 92; i++) { const y = PH * 0.2 + i * PH * 0.6 / 92; line(PW * 0.968 - (i % 8 ? 6 : 14), y, PW * 0.968, y, thin) }
  // the drawing's own dimensions
  c.setLineDash([9, 6])
  line(CX - R - TUBE - 40, CY, CX + R + TUBE + 40, CY, thin); line(CX, CY - R - TUBE, CX, CY + R + TUBE, thin)
  c.setLineDash([])
  // readings that belong to nothing on the sheet; the patched app types its own
  if (LAYER === 'base') { label('SEC. 47  PHASE DRIFT', PW * 0.4, PH * 0.9, 17, ink); label('\u0394 0.482  \u03bb 181', PW * 0.93, PH * 0.9, 17, ink, 'right') }
  label('HERDR \\u00b7 IMPRINT', PW * 0.93, PH * 0.125, 19, ink, 'right')
  // a grey wedge, as printers leave for proofing
  for (let i = 0; i < 9; i++) { const g = 34 + i * 17; box(PW * 0.4 + i * 30, PH * 0.125 - 14, 29, 14, 'rgb(' + g + ',' + g + ',' + g + ')') }
}

// Uneven ink, grain, and red and blue parting towards the edges.
// "rough" is how much of the grain is baked in; the patched app adds moving noise.
function press(rough = 15) {
  const src = c.getImageData(0, 0, PW, PH), out = c.createImageData(PW, PH)
  const s = src.data, o = out.data, mx = PW / 2, my = PH / 2
  const soft = new Float32Array(97 * 68).map(() => rnd() - 0.5)
  const mottle = (x, y) => { const u = x / PW * 95, v = y / PH * 66, i = u | 0, j = v | 0, a = u - i, b = v - j; const at = (p, q) => soft[q * 97 + p]; return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b }
  for (let y = 0; y < PH; y++) {
    for (let x = 0; x < PW; x++) {
      const dx = (x - mx) / mx, dy = (y - my) / my, r = dx * dx + dy * dy
      const sx = Math.round(dx * r * 2.6), sy = Math.round(dy * r * 2.6)
      const at = (ox, oy, k) => s[(Math.min(PH - 1, Math.max(0, y + oy)) * PW + Math.min(PW - 1, Math.max(0, x + ox))) * 4 + k]
      const grain = (rnd() - 0.5) * rough + mottle(x, y) * 6
      // darker where the sidebar and the input sit
      const dim = (1 - 0.34 * Math.max(0, 1 - x / (PW * 0.24))) * (1 - 0.3 * Math.max(0, (y / PH - 0.72) / 0.28)) * (1 - 0.16 * r * r / 2)
      const i = (y * PW + x) * 4
      o[i] = at(sx, sy, 0) * dim + grain; o[i + 1] = at(0, 0, 1) * dim + grain; o[i + 2] = at(-sx, -sy, 2) * dim + grain; o[i + 3] = 255
    }
  }
  c.putImageData(out, 0, 0)
}

if (LAYER === 'base') { box(0, 0, PW, PH, '#1c1c1e'); engraving(true); marks(); dust(1500, 0.34); press() }
if (LAYER === 'bare') { box(0, 0, PW, PH, '#1c1c1e'); dust(1500, 0.34); press(7) }
if (LAYER === 'dust0') dust(190, 0.5)
if (LAYER === 'dust1') dust(110, 0.34)
`

for (const [layer, file] of [['base', 'imprint.png'], ['bare', 'imprint.bare3.png'], ['dust0', 'imprint.dust0.png'], ['dust1', 'imprint.dust1.png']]) {
  render('backgrounds/' + file, W, H, `<canvas style="display:block"></canvas><script>const LAYER='${layer}', PW=${W}, PH=${H}</script><script>${draw}</script>`)
}

// The sidebar's mark: a small ring in the same screen beside the name, printed slightly off register.
const mark = (dx, color) => `<g transform="translate(${dx})" fill="${color}" stroke="${color}">
  <g mask="url(#rows)"><circle cx="66" cy="66" r="31" fill="none" stroke-width="22"/></g>
  <text x="126" y="66" font-family="Consolas, monospace" font-size="42" letter-spacing="11" stroke="none">HERDR</text>
  <rect x="128" y="80" width="232" height="2" stroke="none"/>
  <text x="128" y="103" font-family="Consolas, monospace" font-size="17" letter-spacing="5.6" stroke="none" opacity=".72">IMPRINT / 01</text></g>`
render('mods/imprint-mark/mark.png', 528, 132, `<svg width="528" height="132" style="display:block">
  <defs><pattern id="p" width="8" height="6" patternUnits="userSpaceOnUse"><rect width="8" height="3.6" fill="#fff"/></pattern>
  <mask id="rows" maskUnits="userSpaceOnUse" x="0" y="0" width="140" height="132"><rect width="140" height="132" fill="url(#p)"/></mask></defs>
  <g opacity=".34">${mark(-2.2, '#c2645c')}${mark(2.2, '#5c7fc2')}</g>${mark(0, '#c6c5c1')}</svg>`)

// The sheet's marks, each a piece of its own that holds to its edge. `spare`
// is how much wider than the design the window must be for a piece to show.
const pieces = []
function piece(name, x, y, w, h, anchor, body, spare = 0) {
  const file = `imprint.${name}.png`
  render('backgrounds/' + file, w, h, `<canvas width="${w}" height="${h}" style="display:block"></canvas><script>
const PW = ${W}, PH = ${H}, c = document.querySelector('canvas').getContext('2d')
c.translate(${-x}, ${-y})
const thin = 'rgba(160,158,152,.3)', ink = 'rgba(176,174,168,.52)'
const box = (x, y, w, h, f) => { c.fillStyle = f; c.fillRect(x, y, w, h) }
const line = (x0, y0, x1, y1, f, w = 1) => { c.strokeStyle = f; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke() }
const label = (text, x, y, size, f, align = 'left') => { c.fillStyle = f; c.font = size + 'px Consolas, monospace'; c.textAlign = align; c.fillText([...text].join(String.fromCharCode(8202)), x, y) }
const register = (x, y, r) => { const ink = 'rgba(176,174,168,.5)'; c.strokeStyle = ink; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); c.beginPath(); c.arc(x, y, r * 0.45, 0, 7); c.stroke(); line(x - r * 1.7, y, x + r * 1.7, y, ink, 1.2); line(x, y - r * 1.7, x, y + r * 1.7, ink, 1.2) }
const corner = (x, y, sx, sy) => { line(x, y - sy * 30, x, y - sy * 8, ink); line(x - sx * 30, y, x - sx * 8, y, ink) }
const scale = (x, from, to, side) => { line(x, from, x, to, thin); for (let i = 0; i <= 92; i++) { const y = from + i * (to - from) / 92; line(x - side * (i % 8 ? 6 : 14), y, x, y, thin) } }
${body}
</script>`)
  pieces.push({ file, x, y, w, h, anchor, spare })
}
const m = 46
piece('nw', m - 34, m - 34, 40, 40, [0, 0], `corner(${m}, ${m}, 1, 1)`)
piece('ne', W - m - 6, m - 34, 40, 40, [1, 0], `corner(PW - ${m}, ${m}, -1, 1)`)
piece('sw', m - 34, H - m - 6, 40, 40, [0, 1], `corner(${m}, PH - ${m}, 1, -1)`)
piece('se', W - m - 6, H - m - 6, 40, 40, [1, 1], `corner(PW - ${m}, PH - ${m}, -1, -1)`)
piece('name', 1780, 150, 390, 90, [1, 0], `register(PW * 0.955, PH * 0.125, 17); label('HERDR \\u00b7 IMPRINT', PW * 0.93, PH * 0.125 + 6, 19, ink, 'right')`)
piece('wedge', Math.round(W * 0.4), Math.round(H * 0.125) - 16, 280, 18, [0.5, 0], `for (let i = 0; i < 9; i++) { const g = 34 + i * 17; box(PW * 0.4 + i * 30, PH * 0.125 - 14, 29, 14, 'rgb(' + g + ',' + g + ',' + g + ')') }`)
piece('target', Math.round(W * 0.335) - 26, Math.round(H * 0.88) - 26, 52, 52, [0.5, 1], `register(PW * 0.335, PH * 0.88, 13)`)
piece('scale', Math.round(W * 0.968) - 20, Math.round(H * 0.2) - 2, 24, Math.round(H * 0.6) + 4, [1, 0.5], `scale(PW * 0.968, PH * 0.2, PH * 0.8, 1)`)
// only on a wide screen: the left side gets a scale of its own, and a second target
piece('scale2', 500, Math.round(H * 0.2) - 2, 24, Math.round(H * 0.6) + 4, [0, 0.5], `scale(504, PH * 0.2, PH * 0.8, -1)`, 300)
piece('target2', 600, 190, 60, 60, [0, 0], `register(630, 220, 15)`, 300)

// A few cells of a data block that switch, slowly, and the dust sliding by.
let seed = 71
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const cells = []
for (let col = 0; col < 18; col++) for (let row = 0; row < 5; row++) {
  if (rnd() < 0.62) cells.push([+((W * 0.405 + col * 15) / W).toFixed(5), +((H * 0.8 + row * 15) / H).toFixed(5), +(10 / W).toFixed(5), +(10 / H).toFixed(5), '#8d8c88', +(14 + rnd() * 40).toFixed(1), +rnd().toFixed(3), true])
}
fs.writeFileSync(home + 'backgrounds/imprint.sky.json', JSON.stringify({
  size: [W, H],
  // the patched app: the sheet without the ring, and figures that turn on it
  bare: 'imprint.bare3.png',
  // a soft wide band going slowly down the window, 5 to 8 seconds after the
  // last has left; under it the colors part four times as far
  scanline: { every: [5, 8], takes: 13.5, height: 250, spread: 10 },
  // noise that moves, over the paper's own
  glass: { blur: 0, clear: 0, every: 20, takes: 7, grain: [3, 4] },
  anchored: true,
  pieces,
  frame: 40,
  engraving: {
    x: +(W * 0.715).toFixed(1), y: +(H * 0.43).toFixed(1), r: +(H * 0.418).toFixed(1), pitch: 9,
    hold: 45, morph: 3, turn: 1.2, dispersion: 3,
    anchor: [1, 0.5], rules: 0.075, cross: true,
    ruler: [+(W * 0.4).toFixed(1), +(W * 0.93).toFixed(1), +(H * 0.925).toFixed(1)],
    order: ['ring', 'cube', 'knot', 'mobius', 'rhombus', 'sphere'],
    caption: { left: [+(W * 0.4).toFixed(1), +(H * 0.9).toFixed(1)], right: [+(W * 0.93).toFixed(1), +(H * 0.9).toFixed(1)], size: 17, every: 16 },
  },
  drifts: [
    { file: 'imprint.dust0.png', y: 0, h: 1, speed: 0.0016, alpha: 0.8 },
    { file: 'imprint.dust1.png', y: 0, h: 1, speed: -0.0009, alpha: 0.7 },
  ],
  windows: cells,
}) + '\n')
done()
