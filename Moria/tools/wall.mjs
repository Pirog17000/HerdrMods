// Michael Susha aka Pirog, 2026
// One hall behind the whole window: node --experimental-strip-types wall.mjs <width> <height>
// The veil is baked in: darker under the sidebar on the left, softer behind the
// input at the bottom. Beside it, the layers the window breathes over it: runes
// twice, embers, sparks (`<name>.glow0..3.png`). Optional third argument: name.
import fs from 'fs'
import { fileURLToPath, pathToFileURL } from 'url'
import { execFileSync } from 'child_process'

// Needs Chrome: set CHROME if it is not in the default Windows place.
const here = fileURLToPath(new URL('.', import.meta.url))
const CHROME = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'

const [w, h] = process.argv.slice(2, 4).map(Number)
const name = process.argv[4] ?? 'moria-wall2'
const cols = Math.round((915 * w) / h / 9)
const W = cols * 9
const count = Math.round((W - 414) / 333) + 1
const mid = Array.from({ length: count }, (_, i) => Math.round(207 + (i * (W - 495)) / (count - 1)))

let src = fs.readFileSync(here + 'scene.ts', 'utf8')
const swap = (a, b) => { if (!src.includes(a)) throw new Error('missing ' + a); src = src.replace(a, b) }
swap('const COLS = 178', `const COLS = ${cols}`)
swap('const NEAR = [45, 1449]', `const NEAR = [45, ${W - 153}]`)
swap('const MID = [207, 540, 873, 1206]', `const MID = [${mid}]`)
swap('Math.floor(rnd() * 138)', `Math.floor(rnd() * ${cols - 40})`)
swap('company() +', '')
fs.writeFileSync(here + 'wall-scene.ts', src)

const { SCENE } = await import(pathToFileURL(here + 'wall-scene.ts'))
const still = SCENE.replace('</style>', '*{animation:none!important}</style>').replace('<svg ', `<svg width="${w}" height="${h}" `)
const dir = (process.env.USERPROFILE ?? process.env.HOME).replaceAll('\\', '/') + '/.config/herdr-app/backgrounds/'

// Below the line the input sits: blurred away. Left of the other: the sidebar.
const soft = `linear-gradient(to bottom, transparent ${h - 380}px, #000 ${h - 250}px)`
const sharp = `linear-gradient(to bottom, #000 ${h - 380}px, transparent ${h - 250}px)`

function shoot(file, body, script = '') {
  fs.writeFileSync(here + 'wall.html', `<body style="margin:0;overflow:hidden"><div style="position:relative;width:${w}px;height:${h}px">${body}</div><script>${script}</script></body>`)
  execFileSync(CHROME, [
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--default-background-color=00000000',
    `--user-data-dir=${here}chrome-wall`, `--window-size=${w},${h}`,
    `--screenshot=${dir}${file}`, pathToFileURL(here + 'wall.html').href], { stdio: 'ignore' })
  console.log(file, fs.statSync(dir + file).size)
}

const layer = (inner, style) => `<div style="position:absolute;inset:0;${style}">${inner}</div>`
shoot(`${name}.png`,
  layer(still, 'background:#020203;filter:blur(1px)') +
  layer(layer(still, 'background:#020203;filter:blur(7px)'), `-webkit-mask-image:${soft}`) +
  layer('', 'background:rgba(10,11,16,.45)') +
  layer('', `background:rgba(8,9,13,.35);-webkit-mask-image:${soft}`) +
  layer('', 'background:linear-gradient(90deg,rgba(6,7,10,.88) 0,rgba(6,7,10,.72) 280px,rgba(6,7,10,0) 520px)'))

// Only what glows in the mod, each layer showing its own patches of it.
const only = 'svg>rect,svg>ellipse{display:none}path,use,circle{visibility:hidden}'
const show = (sel, shadow) => `${sel},${sel} *{visibility:visible!important}${sel}{filter:brightness(1.6) drop-shadow(0 0 3px ${shadow}) drop-shadow(0 0 9px ${shadow})}`
let seed = 7
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const patches = () => Array.from({ length: 14 }, () =>
  `radial-gradient(circle ${Math.round(120 + rnd() * 200)}px at ${Math.round(rnd() * w)}px ${Math.round(rnd() * h)}px,#000 40%,transparent)`).join(',')
const side = 'linear-gradient(90deg,rgba(0,0,0,.12) 250px,#000 520px)'
const glows = [
  ['.ru', '#d4a83a', '', 'document.querySelectorAll(".ru").forEach((g,i)=>{if(i!==0&&i!==2)g.remove()})'],
  ['.ru', '#e8c35c', '', 'document.querySelectorAll(".ru").forEach((g,i)=>{if(i!==1)g.remove()})'],
  ['.em', '#ff6a1f', patches(), ''],
  ['.sp', '#ffd75a', '', ''],
]
glows.forEach(([sel, shadow, mask, script], i) => {
  const art = still.replace('</style>', only + show(sel, shadow) + '</style>')
  const masked = mask ? layer(art, `-webkit-mask-image:${mask}`) : layer(art, '')
  const faded = layer(layer(masked, '') , `-webkit-mask-image:${side}`)
  shoot(`${name}.glow${i}.png`,
    layer(faded, `-webkit-mask-image:${sharp}`) +
    layer(layer(faded, 'filter:blur(6px)'), `-webkit-mask-image:${soft};opacity:.55`), script)
})
