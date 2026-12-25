// Michael Susha aka Pirog, 2026
// All of Phosphor's pictures: node art.mjs [width height [name]]
// Wider windows get pictures of their own, named `phosphor-city@<percent>`:
// node art.mjs 2840 1533 phosphor-city@185, node art.mjs 3633 1533 phosphor-city@237
// The city behind the window with its layers, the HERDR mark for the sidebar and
// the striped plate. Needs Chrome: set CHROME if it is not in the
// default Windows place.
import fs from 'fs'
import { execFileSync } from 'child_process'
import { fileURLToPath, pathToFileURL } from 'url'

const here = fileURLToPath(new URL('.', import.meta.url))
const home = here + '../home/'
const tmp = here + 'render/'
const CHROME = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const FONT = pathToFileURL(home + 'mods/phosphor-logo/fonts/ChakraPetch-SemiBold.ttf').href
const [W, H] = [Number(process.argv[2] ?? 2217), Number(process.argv[3] ?? 1533)]
const NAME = process.argv[4] ?? 'phosphor-city'
// the mark, the plate and the readme's picture are made with the first city
const FIRST = !NAME.includes('@')
fs.mkdirSync(tmp, { recursive: true })

function shoot(file, w, h, body) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="display:block">${body}</svg>`
  fs.writeFileSync(tmp + 'page.html', `<style>@font-face{font-family:P;src:url(${FONT})}body{margin:0;overflow:hidden}</style>${svg}`)
  execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--allow-file-access-from-files', '--default-background-color=00000000', `--user-data-dir=${tmp}chrome`,
    `--window-size=${w},${h}`, `--screenshot=${home}${file}`, pathToFileURL(tmp + 'page.html').href], { stdio: 'ignore' })
  console.log(file, fs.statSync(home + file).size)
}

let seed = 1986
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const n = (v) => Math.round(v * 10) / 10

// ---- the mark ---------------------------------------------------------------
// Letters 100 tall on a flat, wide grid; the stripes run out of the first
// letter's foot and the last one's head.
const H_ = 'M0 0H34V36H112V0H146V100H112V64H34V100H0Z'
const E_ = 'M0 0H134V26H34V37H120V63H34V74H134V100H0Z'
const R_ = 'M0 0H104C160 0 162 62 122 68L154 100H110L82 70H34V100H0ZM34 26V46H102C121 46 121 26 102 26Z'
const D_ = 'M0 0H92C174 0 174 100 92 100H0ZM34 27V73H90C128 73 128 27 90 27Z'
const LETTERS = [[H_, 0], [E_, 164], [R_, 316], [D_, 488], [R_, 638]]
const STRIPES = [0, 1, 2].map((i) =>
  `<rect x="${-34 - i * 30}" y="${76 + i * 9}" width="${34 + i * 30}" height="6"/>` +
  `<rect x="${740}" y="${i * 9}" width="${108 - i * 26}" height="6"/>`).join('')
const word = (fill) => `<g fill="${fill}" fill-rule="evenodd">${LETTERS.map(([d, x]) => `<path d="${d}" transform="translate(${x})"/>`).join('')}${STRIPES}</g>`
// The star stands in the D's counter.
const FX = 488 + 76
const flare = (dx, color, o = 1) =>
  `<path d="M${FX + dx} -128Q${FX + dx + 3} 20 ${FX + dx + 5} 50Q${FX + dx + 3} 80 ${FX + dx} 228Q${FX + dx - 3} 80 ${FX + dx - 5} 50Q${FX + dx - 3} 20 ${FX + dx} -128Z" fill="${color}" opacity="${o}"/>`
const lines = (id, step, dark, o) =>
  `<pattern id="${id}" width="8" height="${step}" patternUnits="userSpaceOnUse"><rect width="8" height="${n(step * 0.42)}" fill="${dark}" opacity="${o}"/></pattern>`
const blur = (id, s) => `<filter id="${id}" x="-60%" y="-200%" width="220%" height="500%"><feGaussianBlur stdDeviation="${s}"/></filter>`

// The picture is 528x192 and shown at half that, so a scanline is 4 px here.
const MARK = `translate(${n(264 - 395 * 0.5)} 44) scale(.5)`
const mask = `<mask id="cut" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1200" height="500">${word('#fff')}</mask>`
const defs = `<defs>${blur('b0', 3)}${blur('b1', 7)}${blur('b2', 22)}${lines('sl', 8, '#5a7cff', 0.55)}${mask}</defs>`
const words = (x, y, size, more) => `<text x="${x}" y="${y}" font-family="P" font-size="${size}" letter-spacing="3.2" text-anchor="end" ${more}>ADVANCED AGENT SYSTEMS</text>`
// A soft shadow cut to the shape, so the mark reads over any part of the city with no plate behind it.
const shade = (shape, filter, width, o) => `<g filter="url(#${filter})" opacity="${o}" stroke="#000" stroke-width="${width}" stroke-linejoin="round" fill="#000">${shape}</g>`
const tag = (x, y, size) => shade(words(x, y + 2, size, ''), 'b0', 6, 1) + [[-1.5, '#ff2a4a'], [1.5, '#2a5cff'], [0, '#cfe0ff']].map(([dx, c]) =>
  words(x + dx, y, size, `fill="${c}"`)).join('')

if (FIRST) {
shoot('mods/phosphor-logo/mark.png', 528, 192,
  `${defs}<g transform="${MARK}">
   <g transform="translate(0 10)">${shade(word('#000'), 'b2', 34, 0.95)}${shade(word('#000'), 'b1', 14, 0.9)}</g>
   <g filter="url(#b2)" opacity=".75">${word('#1d35ff')}</g><g filter="url(#b1)">${word('#2b52ff')}</g>
   <g transform="translate(-4)">${word('#ff2450')}</g><g transform="translate(4)">${word('#1f4bff')}</g>
   ${word('#eaf2ff')}<g mask="url(#cut)"><rect x="-200" y="-10" width="1200" height="120" fill="url(#sl)"/></g>
   </g>${tag(466, 122, 17)}`)

shoot('mods/phosphor-logo/flare.png', 528, 192,
  `${defs}<g transform="${MARK}"><g filter="url(#b1)">${flare(0, '#3560ff')}</g>
   ${flare(-3, '#ff2450', 0.9)}${flare(3, '#2455ff', 0.9)}${flare(0, '#d9fbff')}
   <circle cx="${FX}" cy="50" r="9" fill="#2455ff" filter="url(#b1)"/><circle cx="${FX}" cy="50" r="5" fill="#fff"/></g>`)

// ---- the striped plate ------------------------------------------------------
const plate = `<text x="28" y="31" font-family="P" font-size="24" letter-spacing="6" fill="#ff3b30">SYS&#183;86</text>
  <text x="28" y="56" font-family="P" font-size="19" letter-spacing="5.4" fill="#ff3b30">EST. 2026</text>`
// Its stripes are the mod's, so their shadow is drawn where the mod puts them.
const slots = Array.from({ length: 7 }, (_, i) => `<rect x="236" y="${8 + i * 8}" width="264" height="${2 * (1 + Math.floor(i / 2))}"/>`).join('')
const dark = plate.replaceAll('fill="#ff3b30"', '') + slots
shoot('mods/phosphor-logo/plate.png', 528, 68, `${defs}${shade(dark, 'b1', 12, 0.95)}${shade(dark, 'b0', 6, 0.9)}<g filter="url(#b1)" opacity=".8">${plate}</g>${plate}`)
}

// ---- the city ---------------------------------------------------------------
// One page load per layer; city.js draws it.
const chrome = (w, h, extra) => execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
  '--allow-file-access-from-files', '--default-background-color=00000000', `--user-data-dir=${tmp}chrome`,
  `--window-size=${w},${h}`, ...extra, pathToFileURL(tmp + 'page.html').href], { stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 })
const write = (w, h, body) => fs.writeFileSync(tmp + 'page.html', `<meta charset="utf-8"><body style="margin:0;overflow:hidden;width:${w}px;height:${h}px">${body}`)
const scene = (layer, w, h) => write(w, h, `<canvas style="display:block"></canvas><script>const LAYER='${layer}', W=${W}, H=${H}, PW=${w}, PH=${h}</script><script src="${pathToFileURL(here + 'city.js').href}"></script>`)
function shot(file, w, h) {
  chrome(w, h, [`--screenshot=${file}`])
  console.log(file.slice(here.length), fs.statSync(file).size)
}
const art = home + 'backgrounds/' + NAME
const name = (part) => `${NAME}.${part}.png`
const render = (layer, file, w = W, h = H) => { scene(layer, w, h); shot(file, w, h) }
for (const old of fs.readdirSync(home + 'backgrounds')) if (old.startsWith(NAME + '.')) fs.rmSync(home + 'backgrounds/' + old)
render('base', art + '.png')
render('bare', art + '.still.png')
for (const layer of ['glow0', 'flash0', 'flash1', 'front']) render(layer, art + `.${layer}.png`)

scene('data', W, H)
const found = JSON.parse(String(chrome(W, H, ['--dump-dom'])).match(/<pre id="data">([\s\S]*?)<\/pre>/)[1])
found.signs.forEach((s, i) => {
  render(`sign:${i}`, art + `.sign${i}.png`, s.pw, s.ph)
  if (s.back) render(`back:${i}`, art + `.back${i}.png`, s.pw, s.ph)
})
for (const way of ['right', 'left']) render(`koi:${way}`, art + `.koi-${way}.png`, found.koi.pw, found.koi.ph)
render('wisps', art + '.wisps.png', W, Math.round(H * 0.42))
render('fog', art + '.fog.png', W, Math.round(H * 0.3))

// What moves over the picture: the patched app reads this beside it. Places and
// sizes are parts of the picture, speeds are widths a second, the rest seconds.
fs.writeFileSync(art + '.sky.json', JSON.stringify({
  size: [W, H],
  bare: name('still'),
  front: name('front'),
  flashes: [name('flash0'), name('flash1')],
  drifts: [
    { file: name('wisps'), y: 0, h: 0.42, speed: 0.0035, alpha: 0.85 },
    { file: name('fog'), y: 0.5, h: 0.3, speed: -0.0055, alpha: 0.9 },
  ],
  rain: 520,
  floor: 0.7,
  // x, y at the roof, lean, spread, swing, seconds there and back
  beams: [[0.19, 0.66, 0.1, 0.032, 0.09, 34], [0.71, 0.67, -0.14, 0.038, 0.11, 47], [0.5, 0.69, 0.04, 0.02, 0.13, 29]],
  lift: [...found.lift, 38],
  windows: found.windows,
  beacons: found.beacons,
  swimmer: {
    right: name('koi-right'), left: name('koi-left'), frames: found.koi.frames, fps: 8,
    x: 0.41, y: 0.455, w: found.koi.w, h: found.koi.h, reach: 0.085, rise: 0.022, period: 96, from: [0.402, 0.69],
  },
  signs: found.signs.map((s, i) => ({
    file: name(`sign${i}`), back: s.back ? name(`back${i}`) : null, x: s.x, y: s.y, w: s.w, h: s.h,
    spin: s.turns && s.back ? [14, 0, 19, 23, 0, 12, 0][i] || 0 : 0,
  })),
  lanes: [
    { y: 0.335, slope: 0.02, dir: 1, speed: 0.014, cars: 4, scale: 0.55, color: '#9fd8ff' },
    { y: 0.42, slope: -0.02, dir: -1, speed: 0.022, cars: 3, scale: 0.75, color: '#ffd9a0' },
    { y: 0.51, slope: 0.015, dir: 1, speed: 0.034, cars: 2, scale: 1.05, color: '#ffc078' },
    { y: 0.6, slope: -0.035, dir: -1, speed: 0.052, cars: 1, scale: 1.6, color: '#cfefff' },
  ],
}) + '\n')

// The picture for the README: the layers as they stand at a flash.
if (FIRST) {
const stack = (file, opacity) => `<img src="${pathToFileURL(art + file).href}" style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;opacity:${opacity}">`
fs.mkdirSync(here + '../docs', { recursive: true })
write(W, H, stack('.png', 1) + stack('.glow0.png', 0.7) + stack('.flash0.png', 0.6) + stack('.front.png', 1))
shot(here + '../docs/preview.png', W, H)
}
fs.rmSync(tmp, { recursive: true, force: true })
