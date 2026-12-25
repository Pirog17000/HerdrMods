// Michael Susha aka Pirog, 2026
// Shaft's pictures: node art.mjs. Only the paper is a picture: a black screen
// with a lattice of crosses, brackets and grain. What moves on it is drawn by
// the app (the sky file's `stage`).
import fs from 'fs'
import { home, render, done, DUST } from './shoot.mjs'

const [W, H] = [2217, 1533]
const NAME = 'shaft3'

const SHARED = `
let seed = 2909
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const range = (a, b) => a + (b - a) * rnd()
const page = document.querySelector('canvas'); page.width = PW; page.height = PH
const c = page.getContext('2d')
const box = (x, y, w, h, f) => { c.fillStyle = f; c.fillRect(x, y, w, h) }
const line = (x0, y0, x1, y1, f, w = 1) => { c.strokeStyle = f; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke() }
`
const base = `${SHARED}
${DUST}
box(0, 0, PW, PH, '#08080b')
const pool = c.createRadialGradient(PW * 0.88, PH * 0.7, 0, PW * 0.88, PH * 0.7, PH * 0.7); pool.addColorStop(0, 'rgba(60,100,190,.12)'); pool.addColorStop(1, 'rgba(0,0,0,0)'); box(0, 0, PW, PH, pool)
for (let x = 110; x < PW; x += 248) for (let y = 70; y < PH; y += 248) { line(x - 8, y, x + 8, y, 'rgba(200,215,240,.12)'); line(x, y - 8, x, y + 8, 'rgba(200,215,240,.12)') }
const ink = 'rgba(225,234,248,.34)'
for (const [x, y, dx, dy] of [[446, 88, 1, 1], [1870, 88, -1, 1], [446, PH - 88, 1, -1], [1870, PH - 88, -1, -1]]) { line(x, y, x + dx * 84, y, ink, 2); line(x, y, x, y + dy * 76, ink, 2); line(x + dx * 34, y + dy * 30, x + dx * 34, y + dy * 112, ink, 1.4) }
dust(500, 0.18)
const d = c.getImageData(0, 0, PW, PH), p = d.data
for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) { const i = (y * PW + x) * 4, grain = (rnd() - 0.5) * 9; for (let k = 0; k < 3; k++) p[i + k] += grain }
c.putImageData(d, 0, 0)
`
// What the wave and the tears show: colors apart.
const split = `${SHARED}
box(0, 0, PW, PH, 'rgba(90,140,255,.012)')
for (let i = 0; i < 6000; i++) box(range(0, PW), range(0, PH), range(3, 30), 2, 'rgba(' + (rnd() < 0.55 ? '255,90,40' : '40,210,230') + ',' + range(0.03, 0.18) + ')')
`
const out = (file, body) => render(`backgrounds/${NAME}${file}.png`, W, H, `<canvas style="display:block"></canvas><script>const PW=${W}, PH=${H}</script><script>${body}</script>`)
out('', base)
out('.split', split)

render('mods/shaft-mark/mark.png', 464, 60, `<canvas width="464" height="60" style="display:block"></canvas><script>
const g = document.querySelector('canvas').getContext('2d')
g.fillStyle = '#e4eeff'; g.font = '700 46px Bahnschrift'; g.letterSpacing = '9px'; g.fillText('HERDR', 6, 46)
g.letterSpacing = '2px'; g.font = '17px Bahnschrift'; g.fillStyle = '#ff5a44'; g.fillText('[SYSTEM]', 214, 24)
for (const [y, h, dx] of [[20, 3, 4], [33, 2, -3]]) { const part = g.getImageData(0, y, 200, h); g.clearRect(0, y, 200, h); g.putImageData(part, dx, y) }
g.fillStyle = '#ff3b2a'; g.fillRect(300, 10, 26, 8); g.fillRect(300, 21, 26, 8)
</script>`)

let seed = 311
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
// stray lamps and pixels
const windows = []
for (let i = 0; i < 30; i++) { const x = 430 + rnd() * 1440, y = 120 + rnd() * (H - 300); windows.push([+(x / W).toFixed(5), +(y / H).toFixed(5), +((rnd() < 0.3 ? 16 : 6) / W).toFixed(5), +(5 / H).toFixed(5), rnd() < 0.3 ? '#ff6a4a' : '#bcd6ff', +(6 + rnd() * 30).toFixed(1), +rnd().toFixed(3), true]) }
fs.writeFileSync(home + `backgrounds/${NAME}.sky.json`, JSON.stringify({
  size: [W, H],
  // the backdrop moves slowly: fifteen frames a second are plenty
  frame: 66,
  // blurred by 20%, clearing to 8% now and then; a drifting noise on top
  glass: { blur: 20, clear: 8, every: 20, takes: 7, grain: [4, 7] },
  // the live backdrop: scenes in turn, one breaking into the next
  stage: { hold: 90, glitch: 1.3, order: ['tower', 'city', 'circuit', 'feed', 'plan', 'mix', 'station'], alpha: 1 },
  tear: { every: 6, odds: 0.5, split: `${NAME}.split.png` },
  wave: { file: `${NAME}.split.png`, every: 23, takes: 4.2, h: 0.15 },
  windows,
  drifts: [{ file: `${NAME}.dust.png`, y: 0, h: 1, speed: 0.0012, alpha: 0.45 }],
}) + '\n')
fs.copyFileSync(home + '../../Imprint/home/backgrounds/imprint.dust0.png', home + `backgrounds/${NAME}.dust.png`)
done()
