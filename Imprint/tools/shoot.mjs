// Michael Susha aka Pirog, 2026
// Renders a page to a picture under home/ with headless Chrome. Set CHROME if
// it is not in the default Windows place.
import fs from 'fs'
import { execFileSync } from 'child_process'
import { fileURLToPath, pathToFileURL } from 'url'

const here = fileURLToPath(new URL('.', import.meta.url))
export const home = here + '../home/'
const tmp = here + 'render/'
const CHROME = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
fs.mkdirSync(tmp, { recursive: true })

export function render(file, w, h, body) {
  fs.writeFileSync(tmp + 'page.html', `<meta charset="utf-8"><body style="margin:0;overflow:hidden">${body}`)
  execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--default-background-color=00000000', `--user-data-dir=${tmp}chrome`, `--window-size=${w},${h}`, `--screenshot=${home}${file}`,
    pathToFileURL(tmp + 'page.html').href], { stdio: 'ignore' })
  console.log(file, fs.statSync(home + file).size)
}

export const done = () => fs.rmSync(tmp, { recursive: true, force: true })

// Page code both pictures share (needs c, rnd, range, PW, PH): dust and hairs,
// drawn again across the seam so that a sliding layer has none.
export const DUST = `function dust(count, strength) {
  for (let i = 0; i < count; i++) {
    const x = range(0, PW), y = range(0, PH), r = rnd() < 0.97 ? range(0.4, 1.3) : range(1.6, 3.2)
    const a = range(0.25, 1) * strength, light = rnd() < 0.78
    const hair = rnd() < 0.012, dx = range(-26, 26), dy = range(-18, 18), bend = range(-14, 14)
    for (const at of [x - PW, x, x + PW]) {
      const ink = light ? 'rgba(206,204,196,' + a + ')' : 'rgba(0,0,0,' + a + ')'
      if (hair) { c.strokeStyle = ink; c.lineWidth = 0.9; c.beginPath(); c.moveTo(at, y); c.quadraticCurveTo(at + dx / 2 + bend, y + dy / 2 - bend, at + dx, y + dy); c.stroke() }
      else { c.fillStyle = ink; c.beginPath(); c.arc(at, y, r, 0, 7); c.fill() }
    }
  }
}`
