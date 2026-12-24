// Michael Susha aka Pirog, 2026
// The city behind the Phosphor window: a night of rain over a megacity, drawn on
// a canvas. art.mjs loads it once per layer; the same seed gives every layer the
// same city. `base` is the whole picture; `bare` leaves out what the patched app
// moves (signs, koi, searchlights), and the sprites and `data` feed that motion.
// The page sets LAYER, the scene's W and H and the canvas's PW and PH.
const page = document.querySelector('canvas')
page.width = PW
page.height = PH
const out = page.getContext('2d')
const BARE = LAYER === 'bare' || LAYER === 'data'
const SOFT = 3 // blur radius of the finished layers, px of the picture

let seed = 2019
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647
const range = (a, b) => a + (b - a) * rnd()
const pick = (list) => list[Math.floor(rnd() * list.length)]
const clamp = (v, a = 0, b = 1) => Math.min(Math.max(v, a), b)
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t) }
const rgb = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`
const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t))

const sheet = () => Object.assign(document.createElement('canvas'), { width: W, height: H })
const pen = (canvas) => canvas.getContext('2d')
function grad(ctx, x0, y0, x1, y1, stops) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1)
  for (const [at, color] of stops) g.addColorStop(at, color)
  return g
}
function box(ctx, x, y, w, h, fill) { ctx.fillStyle = fill; ctx.fillRect(x, y, w, h) }
function path(ctx, points, fill) {
  ctx.beginPath()
  points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
  ctx.closePath()
  ctx.fillStyle = fill
  ctx.fill()
}
function glowDot(ctx, x, y, r, color, a) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r)
  g.addColorStop(0, rgb(color, a))
  g.addColorStop(1, rgb(color, 0))
  ctx.fillStyle = g
  ctx.fillRect(x - r, y - r, r * 2, r * 2)
}

// ---- noise ------------------------------------------------------------------
const hash = (x, y) => {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) | 0
  h = Math.imul(h ^ (h >>> 13), 1274126177)
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296
}
function noise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y)
  let fx = x - ix, fy = y - iy
  fx = fx * fx * (3 - 2 * fx)
  fy = fy * fy * (3 - 2 * fy)
  const top = hash(ix, iy) * (1 - fx) + hash(ix + 1, iy) * fx
  const low = hash(ix, iy + 1) * (1 - fx) + hash(ix + 1, iy + 1) * fx
  return top * (1 - fy) + low * fy
}
function fbm(x, y, octaves) {
  let sum = 0, amp = 0.5, f = 1
  for (let i = 0; i < octaves; i++) { sum += amp * noise(x * f, y * f); f *= 2.03; amp *= 0.5 }
  return sum / (1 - 0.5 ** octaves)
}

// ---- clouds -----------------------------------------------------------------
// Computed at a third of the size: they are soft anyway.
const Q = 3, CW = Math.ceil(W / Q), CH = Math.ceil((H * 0.7) / Q)
let cloudGrid
function clouds() {
  if (cloudGrid) return cloudGrid
  cloudGrid = new Float32Array(CW * CH)
  for (let j = 0; j < CH; j++) {
    for (let i = 0; i < CW; i++) {
      const x = (i * Q) / 300, y = (j * Q) / 172
      const wx = fbm(x, y, 4), wy = fbm(x + 5.2, y + 1.3, 4)
      const d = fbm(x + 1.35 * wx, y + 1.5 * wy, 6)
      // Thins out towards the horizon, heaviest overhead.
      cloudGrid[j * CW + i] = smooth(0.4, 0.68, d + 0.07 * (1 - j / CH) - 0.03)
    }
  }
  return cloudGrid
}
const density = (i, j) => clouds()[clamp(j, 0, CH - 1) * CW + clamp(i, 0, CW - 1)]

function stopColor(stops, t) {
  let k = 1
  while (k < stops.length - 1 && t > stops[k][0]) k++
  const [a, ca] = stops[k - 1], [b, cb] = stops[k]
  return mix(ca, cb, clamp((t - a) / (b - a)))
}
const SKY = [[0, [2, 4, 10]], [0.22, [7, 15, 28]], [0.42, [14, 30, 42]], [0.55, [30, 50, 58]], [0.64, [66, 50, 48]], [0.7, [28, 24, 32]]]

function fromGrid(paint) {
  const small = Object.assign(document.createElement('canvas'), { width: CW, height: CH })
  const data = new ImageData(CW, CH)
  for (let j = 0; j < CH; j++) for (let i = 0; i < CW; i++) data.data.set(paint(i, j), (j * CW + i) * 4)
  small.getContext('2d').putImageData(data, 0, 0)
  return small
}

function sky(ctx) {
  box(ctx, 0, 0, W, H, grad(ctx, 0, 0, 0, H, [[0, '#02040a'], [0.7, '#1c1820'], [1, '#04060c']]))
  const image = fromGrid((i, j) => {
    const t = (j * Q) / H
    const d = density(i, j)
    let c = stopColor(SKY, t)
    const body = mix([5, 9, 18], [24, 36, 52], fbm(i / 34, j / 20, 4))
    c = mix(c, body, d * 0.93)
    // The city lights the clouds' bellies, the sky their backs.
    const belly = clamp((d - density(i, j + 7)) * 1.7) * smooth(0.02, 0.55, t)
    const back = clamp((d - density(i, j - 7)) * 1.2)
    c = mix(c, [128, 70, 58], belly * 0.8)
    c = mix(c, [46, 82, 122], back * 0.55)
    // A storm that never quite goes dark.
    const storm = Math.exp(-(((i * Q - W * 0.4) / (W * 0.16)) ** 2 + ((j * Q - H * 0.16) / (H * 0.11)) ** 2))
    c = mix(c, [70, 108, 160], storm * 0.34 * (1 - d * 0.55))
    return [...c, 255]
  })
  ctx.drawImage(image, 0, 0, CW * Q, CH * Q)
}

// Lightning inside the clouds: thin parts glow through, thick ones stay dark.
function flash(ctx, sx, sy, rx, ry, bolt) {
  const image = fromGrid((i, j) => {
    const x = i * Q, y = j * Q
    const d = density(i, j)
    const reach = Math.exp(-(((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2))
    const edge = clamp(Math.abs(d - density(i + 4, j + 5)) * 2.2)
    const light = reach * (0.22 + 0.62 * (1 - d) ** 1.5 + edge * 0.3 + 0.2 * fbm(i / 16, j / 11, 4))
    const c = mix([96, 140, 230], [236, 244, 255], clamp(light * 1.2 - 0.25))
    return [...c, Math.round(clamp(light * 0.82) * 255)]
  })
  ctx.filter = 'blur(7px)'
  ctx.drawImage(image, 0, 0, CW * Q, CH * Q)
  ctx.filter = 'none'
  if (!bolt) return
  seed = bolt
  let x = sx, y = sy - ry * 0.45
  const points = [[x, y]]
  while (y < sy + ry * 1.25) { x += range(-38, 38); y += range(14, 34); points.push([x, y]) }
  const veil = sheet(), v = pen(veil)
  v.lineCap = 'round'
  for (const [width, color, blur] of [[12, '#4d7dff88', 11], [4, '#9cc4ffaa', 3], [1.3, '#e8f2ff', 0]]) {
    v.filter = blur ? `blur(${blur}px)` : 'none'
    v.strokeStyle = color
    v.lineWidth = width
    v.beginPath()
    points.forEach(([px, py], i) => (i ? v.lineTo(px, py) : v.moveTo(px, py)))
    v.stroke()
    v.beginPath()
    v.moveTo(...points[4])
    let bx = points[4][0], by = points[4][1]
    for (let i = 0; i < 6; i++) { bx += 20 + i * 3; by += 16; v.lineTo(bx + (i % 2 ? 14 : -6), by) }
    v.stroke()
  }
  // Partly behind the cloud it strikes from.
  v.globalCompositeOperation = 'destination-out'
  v.drawImage(fromGrid((i, j) => [0, 0, 0, Math.round(density(i, j) ** 2 * 210)]), 0, 0, CW * Q, CH * Q)
  ctx.drawImage(veil, 0, 0)
}

// ---- the city ---------------------------------------------------------------
const WARM = [255, 188, 112], COLD = [128, 222, 255], WHITE = [226, 236, 255], ROSE = [255, 92, 170]
const PX = W * 0.6 // the arcology's middle

function building(x, w, base, top, style, look) {
  const windows = [], strips = []
  const cw = look.ws, ch = look.ws * 1.35, sx = cw * 2.3, sy = ch * 2.1
  const warmth = rnd()
  for (let y = top + sy * 1.5; y < base; y += sy) {
    const band = rnd() < 0.045
    for (let wx = x + sx * 0.7; wx < x + w - sx * 0.6; wx += sx) {
      if (band ? rnd() < 0.82 : rnd() < look.lit) {
        const color = rnd() < 0.12 ? WHITE : rnd() < warmth ? WARM : COLD
        windows.push([wx, y, cw, ch, color, range(0.3, 0.95) * look.alpha])
      }
    }
  }
  if (rnd() < look.neon) strips.push([x + w * range(0.15, 0.85), top + 10, range(1.5, 3.5), (base - top) * range(0.3, 0.8), pick([ROSE, COLD, WARM])])
  return { x, w, base, top, style, windows, strips, tall: rnd() < 0.45 ? range(14, 60) : 0, beacon: rnd() < 0.35 }
}

function row(look) {
  const list = []
  let x = -40
  while (x < W + 40) {
    const w = range(...look.wide)
    let h = H * range(...look.high) * (rnd() < 0.09 ? 1.45 : 1)
    // Leaves the arcology standing clear.
    h *= 1 - look.clear * Math.exp(-(((x + w / 2 - PX) / (W * 0.13)) ** 2))
    list.push(building(x, w, H * look.base, H * look.base - h, Math.floor(rnd() * 4), look))
    x += w + range(-w * 0.18, look.gap)
  }
  return list
}

function silhouette(ctx, b, fill) {
  const { x, w, base, top, style } = b
  const h = base - top
  if (style === 1) { // set back twice
    box(ctx, x, top + h * 0.34, w, h * 0.66, fill)
    box(ctx, x + w * 0.13, top + h * 0.12, w * 0.74, h * 0.23, fill)
    box(ctx, x + w * 0.29, top, w * 0.42, h * 0.13, fill)
  } else if (style === 2) { // cut roof
    path(ctx, [[x, base], [x, top + w * 0.28], [x + w * 0.62, top], [x + w, top], [x + w, base]], fill)
  } else if (style === 3) { // a waist
    box(ctx, x, top + h * 0.5, w, h * 0.5, fill)
    box(ctx, x + w * 0.2, top + h * 0.2, w * 0.6, h * 0.31, fill)
    box(ctx, x + w * 0.05, top, w * 0.9, h * 0.21, fill)
  } else box(ctx, x, top, w, h, fill)
  if (b.tall) box(ctx, x + w * 0.46, top - b.tall, 2, b.tall + 2, fill)
}

function drawRow(ctx, list, color, foot) {
  for (const b of list) {
    silhouette(ctx, b, grad(ctx, 0, b.top, 0, b.base, [[0, rgb(color)], [1, rgb(mix(color, foot, 0.75))]]))
    // A cool rim on the side the storm is on.
    box(ctx, b.x + (b.x < W * 0.4 ? b.w - 1.5 : 0), b.top + (b.base - b.top) * 0.35, 1.5, (b.base - b.top) * 0.65, rgb([92, 148, 190], 0.2))
    for (const [x, y, w, h, c, a] of b.windows) box(ctx, x, y, w, h, rgb(c, a))
    for (const [x, y, w, h, c] of b.strips) box(ctx, x, y, w, h, rgb(c, 0.55))
    if (b.beacon) {
      const bx = b.x + b.w * 0.46 + 1, by = b.top - b.tall - 1
      glowDot(ctx, bx, by, 9, [255, 60, 60], 0.8)
      box(ctx, bx - 1, by - 1, 2.5, 2.5, '#ffb0a0')
    }
  }
}

function haze(ctx, from, to, color, strength) {
  box(ctx, 0, H * from, W, H * (to - from), grad(ctx, 0, H * from, 0, H * to, [[0, rgb(color, 0)], [1, rgb(color, strength)]]))
}

// The arcology: a stepped pyramid as tall as weather.
function arcologyShape() {
  const top = H * 0.285, base = H * 0.72, half = W * 0.175, crown = W * 0.02
  const points = []
  const STEPS = 7
  for (let i = 0; i <= STEPS; i++) {
    const k = i / STEPS
    const x = crown + (half - crown) * k
    const y = top + (base - top) * k
    points.push([x, y])
    if (i < STEPS) points.push([x + (half - crown) * 0.035, y])
  }
  return { top, base, half, crown, points: [...points.slice().reverse().map(([x, y]) => [PX - x, y]), ...points.map(([x, y]) => [PX + x, y])] }
}

function arcology(ctx) {
  const a = arcologyShape()
  path(ctx, a.points, grad(ctx, 0, a.top, 0, a.base, [[0, '#122434'], [0.7, '#1d3442'], [1, '#34363e']]))
  ctx.save()
  ctx.clip()
  // Lit floors, denser low down.
  for (let y = a.top + 8; y < a.base; y += 7) {
    const k = (y - a.top) / (a.base - a.top)
    const reach = a.crown + (a.half - a.crown) * (k + 0.04)
    for (let x = PX - reach; x < PX + reach; x += 5) {
      if (hash(Math.round(x), Math.round(y)) < 0.1 + k * 0.12) box(ctx, x, y, 2, 2, rgb(hash(Math.round(y), Math.round(x)) < 0.8 ? WARM : COLD, 0.62))
    }
    if (Math.round((y - a.top - 8) / 7) % 9 === 0) box(ctx, PX - reach, y + 4, reach * 2, 1.5, 'rgba(255,190,120,.3)')
  }
  // Ribs that catch the light, and the lift shaft up the middle.
  ctx.strokeStyle = 'rgba(110,170,200,.22)'
  ctx.lineWidth = 2
  for (const k of [-1, -0.62, -0.28, 0.28, 0.62, 1]) {
    ctx.beginPath()
    ctx.moveTo(PX + a.crown * k, a.top)
    ctx.lineTo(PX + a.half * k, a.base)
    ctx.stroke()
  }
  box(ctx, PX - 2, a.top, 4, a.base - a.top, grad(ctx, 0, a.top, 0, a.base, [[0, 'rgba(190,236,255,.9)'], [1, 'rgba(190,236,255,.15)']]))
  ctx.restore()
}

function crown(ctx) {
  const a = arcologyShape()
  glowDot(ctx, PX, a.top, 110, [255, 170, 96], 0.45)
  box(ctx, PX - a.crown, a.top - 7, a.crown * 2, 6, '#ffd29a')
  box(ctx, PX - a.crown * 0.5, a.top - 16, a.crown, 8, '#ffb870')
  box(ctx, PX - 1, a.top - 74, 2, 60, '#7fa8c0')
  glowDot(ctx, PX, a.top - 74, 10, [255, 70, 60], 0.9)
}

function spire(ctx, x, top, base, wide, fill) {
  path(ctx, [[x - wide, base], [x - wide * 0.34, top], [x + wide * 0.34, top], [x + wide, base]], fill)
  for (const [k, spread] of [[0.1, 1.5], [0.32, 1.15], [0.58, 0.95]]) {
    const y = top + (base - top) * k
    ctx.beginPath()
    ctx.ellipse(x, y, wide * spread, wide * 0.14, 0, 0, 7)
    ctx.fillStyle = fill
    ctx.fill()
    for (let i = -6; i <= 6; i++) box(ctx, x + (i * wide * spread) / 7, y - 1, 3, 2, 'rgba(255,196,130,.75)')
  }
  box(ctx, x - 1, top - 70, 2, 70, fill)
  glowDot(ctx, x, top - 70, 8, [255, 60, 60], 0.9)
}
const spires = (ctx) => {
  spire(ctx, W * 0.29, H * 0.335, H * 0.72, 46, '#132534')
  spire(ctx, W * 0.855, H * 0.225, H * 0.74, 62, '#0e1c2a')
}

// ---- signs ------------------------------------------------------------------
const SIGNS = [
  // middle x, top, glyph size, text, color
  [0.795, 0.375, 92, '電脳', ROSE], [0.215, 0.565, 34, '記憶', COLD], [0.455, 0.615, 27, '酒場', WARM],
  [0.71, 0.6, 30, '義体', COLD], [0.352, 0.53, 24, 'ホテル', ROSE], [0.872, 0.545, 40, '雨', COLD], [0.565, 0.64, 22, '夢', [178, 120, 255]],
]
// What a board says on its other side; null does not turn.
const BACKS = ['', null, '営業', '電子', null, '夜', null]
const signSize = (size, text) => ({ w: size * 1.32, h: size * 1.12 * [...text].length + size * 0.3, pad: Math.round(size * 0.6) })

function board(ctx, x, y, size, text, color) {
  const { w, h } = signSize(size, text)
  box(ctx, x - w / 2, y, w, h, grad(ctx, 0, y, 0, y + h, [[0, rgb(mix(color, [4, 8, 16], 0.8), 0.94)], [1, rgb(mix(color, [4, 8, 16], 0.9), 0.94)]]))
  ctx.strokeStyle = rgb(color, 0.52)
  ctx.lineWidth = 2
  ctx.strokeRect(x - w / 2 + 3, y + 3, w - 6, h - 6)
  ctx.fillStyle = rgb(mix(color, WHITE, 0.3), 0.68)
  ctx.font = `bold ${size}px "Yu Gothic", "Meiryo", "MS Gothic", sans-serif`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'top'
  ;[...text].forEach((glyph, i) => ctx.fillText(glyph, x, y + size * 0.2 + i * size * 1.12))
  for (let line = y; line < y + h; line += 5) box(ctx, x - w / 2, line, w, 1.6, 'rgba(2,6,14,.34)')
}
function poles(ctx) {
  for (const [fx, fy, size, text] of SIGNS) {
    const { h } = signSize(size, text)
    box(ctx, W * fx - 2, H * fy + h, 4, H * 0.74 - H * fy - h, '#050a12')
  }
}
function signs(ctx) {
  for (const [fx, fy, size, text, color] of SIGNS) board(ctx, W * fx, H * fy, size, text, color)
}

// A projected koi, swimming above the streets.
// Head to the right at the origin, `L` long; `phase` is where the swimming
// wave stands, the tail moving most.
function fish(f, L, phase) {
  const wave = (x) => 0.056 * (0.5 - x) ** 2 * Math.sin(phase + x * 4.2)
  const bend = (c) => c.map((v, i) => (i % 2 ? v + wave(c[i - 1]) : v) * L)
  f.fillStyle = grad(f, -L / 2, 0, L / 2, 0, [[0, 'rgba(255,92,170,.36)'], [0.55, 'rgba(150,140,255,.22)'], [1, 'rgba(110,230,255,.4)']])
  f.strokeStyle = 'rgba(190,240,255,.6)'
  f.lineWidth = 1.6
  const shape = (start, curves) => {
    f.beginPath()
    f.moveTo(...bend(start))
    for (const c of curves) f.bezierCurveTo(...bend(c))
    f.closePath()
    f.fill()
    f.stroke()
  }
  // body, then tail, back fin and belly fin
  shape([0.5, 0], [[0.45, -0.1, 0.24, -0.15, 0.02, -0.11], [-0.16, -0.075, -0.24, -0.02, -0.33, -0.015], [-0.3, 0.02, -0.18, 0.05, -0.02, 0.09], [0.2, 0.14, 0.43, 0.09, 0.5, 0]])
  shape([-0.32, -0.015], [[-0.42, -0.09, -0.5, -0.17, -0.63, -0.15], [-0.54, -0.07, -0.5, -0.02, -0.46, 0], [-0.52, 0.05, -0.55, 0.12, -0.58, 0.19], [-0.45, 0.13, -0.39, 0.05, -0.32, 0.005]])
  shape([0.2, -0.125], [[0.12, -0.22, -0.02, -0.23, -0.12, -0.2], [-0.06, -0.16, -0.05, -0.13, -0.04, -0.1], [0.04, -0.13, 0.12, -0.14, 0.2, -0.125]])
  shape([0.24, 0.1], [[0.2, 0.2, 0.1, 0.25, 0.02, 0.24], [0.08, 0.18, 0.1, 0.14, 0.12, 0.11], [0.16, 0.11, 0.2, 0.11, 0.24, 0.1]])
  f.fillStyle = '#eafcff'
  f.beginPath()
  f.arc(0.4 * L, (-0.028 + wave(0.4)) * L, 0.013 * L, 0, 7)
  f.fill()
  f.globalAlpha = 0.6
  for (let i = 0; i < 6; i++) {
    for (let j = -2; j <= 2; j++) {
      const x = 0.2 - i * 0.075
      f.beginPath()
      f.arc(x * L, (j * 0.032 + (i % 2) * 0.016 + wave(x)) * L, 0.026 * L, -1.2, 1.2)
      f.stroke()
    }
  }
  f.globalAlpha = 1
}
// Broken into the projector's lines.
function cut(f, width, height) {
  f.setTransform(1, 0, 0, 1, 0, 0)
  f.globalCompositeOperation = 'destination-out'
  for (let y = 0; y < height; y += 5) box(f, 0, y, width, 1.8, 'rgba(0,0,0,.7)')
}
// A projected koi above the streets, for the picture that does not move.
function koi(ctx) {
  const layer = sheet(), f = pen(layer)
  f.translate(W * 0.4, H * 0.465)
  f.rotate(-0.13)
  fish(f, W * 0.13, 0)
  cut(f, W, H * 0.62)
  // Thrown up from a roof below.
  path(ctx, [[W * 0.402, H * 0.69], [W * 0.352, H * 0.49], [W * 0.452, H * 0.475]],
    grad(ctx, 0, H * 0.69, 0, H * 0.47, [[0, 'rgba(120,200,255,.13)'], [1, 'rgba(120,200,255,0)']]))
  ctx.drawImage(layer, 0, 0)
}
// The swimming koi as a strip of frames.
const KOI = { frames: 12, long: Math.round(W * 0.13) }
KOI.w = Math.round(KOI.long * 1.32)
KOI.h = Math.round(KOI.long * 0.62)
function school(way) {
  const layer = document.createElement('canvas')
  layer.width = PW
  layer.height = PH
  const f = layer.getContext('2d')
  for (let k = 0; k < KOI.frames; k++) {
    f.setTransform(way, 0, 0, 1, KOI.w * (k + 0.5 + 0.035 * way), KOI.h * 0.48)
    fish(f, KOI.long, (-2 * Math.PI * k) / KOI.frames)
  }
  cut(f, PW, PH)
  out.filter = 'blur(12px)'
  out.drawImage(layer, 0, 0)
  out.filter = 'none'
  out.drawImage(layer, 0, 0)
}

function beams(ctx, strength) {
  for (const [fx, fy, lean, spread] of [[0.19, 0.66, 0.11, 0.035], [0.71, 0.67, -0.16, 0.042], [0.5, 0.69, 0.05, 0.022]]) {
    const x = W * fx, y = H * fy, tx = x + W * lean
    ctx.save()
    ctx.filter = 'blur(9px)'
    path(ctx, [[x - 4, y], [tx - W * spread, H * 0.06], [tx + W * spread, H * 0.06], [x + 4, y]],
      grad(ctx, x, y, tx, H * 0.06, [[0, rgb([170, 214, 255], strength)], [1, rgb([170, 214, 255], 0)]]))
    ctx.restore()
  }
}

// ---- the near towers and their cables ---------------------------------------
function front(ctx) {
  seed = 4096
  const look = { ws: 6, lit: 0.07, alpha: 0.75, neon: 0 }
  const towers = [
    building(-30, W * 0.085, H * 1.02, H * 0.3, 0, look), building(W * 0.055, W * 0.062, H * 1.02, H * 0.47, 1, look),
    building(W * 0.925, W * 0.09, H * 1.02, H * 0.34, 3, look), building(W * 0.892, W * 0.045, H * 1.02, H * 0.6, 2, look),
  ]
  for (const b of towers) {
    silhouette(ctx, b, '#03060c')
    for (const [x, y, w, h, c, a] of b.windows) box(ctx, x, y, w, h, rgb(c, a))
    const left = b.x > W / 2
    box(ctx, left ? b.x : b.x + b.w - 2.5, b.top + (b.base - b.top) * 0.34, 2.5, b.base, left ? 'rgba(255,92,170,.42)' : 'rgba(110,226,255,.42)')
    for (let y = b.top + 90; y < b.base; y += 150) box(ctx, b.x - 9, y, b.w + 18, 5, '#02040a')
    for (let i = 0; i < 4; i++) box(ctx, b.x + b.w * (0.15 + i * 0.22), b.top - range(20, 110), 2, 130, '#03060c')
  }
  ctx.lineCap = 'round'
  const cable = (x0, y0, x1, y1, sag, width) => {
    ctx.strokeStyle = '#02050a'
    ctx.lineWidth = width
    ctx.beginPath()
    ctx.moveTo(W * x0, H * y0)
    ctx.quadraticCurveTo((W * (x0 + x1)) / 2, H * (Math.max(y0, y1) + sag), W * x1, H * y1)
    ctx.stroke()
  }
  cable(0.11, 0.49, 0.4, 0.71, 0.04, 3)
  cable(0.11, 0.52, 0.33, 0.75, 0.05, 2)
  cable(0.0, 0.33, 0.46, 0.78, 0.08, 1.6)
  cable(0.93, 0.4, 0.66, 0.74, 0.05, 3)
  cable(0.93, 0.43, 0.58, 0.77, 0.06, 1.8)
  cable(1.0, 0.3, 0.74, 0.7, 0.09, 1.4)
}

// ---- putting it together ----------------------------------------------------
// Dark and out of focus where the input sits.
function floor(canvas, dim) {
  const ctx = pen(canvas)
  const soft = sheet(), s = pen(soft)
  s.filter = 'blur(13px)'
  s.drawImage(canvas, 0, 0)
  s.filter = 'none'
  s.globalCompositeOperation = 'destination-in'
  box(s, 0, 0, W, H, grad(s, 0, H * 0.66, 0, H * 0.79, [[0, 'rgba(0,0,0,0)'], [1, '#000']]))
  ctx.save()
  // The sharp picture gives way, so that nothing crisp shows through the soft one.
  ctx.globalCompositeOperation = 'destination-out'
  box(ctx, 0, 0, W, H, grad(ctx, 0, H * 0.66, 0, H * 0.79, [[0, 'rgba(0,0,0,0)'], [1, '#000']]))
  ctx.globalCompositeOperation = 'lighter'
  ctx.drawImage(soft, 0, 0)
  ctx.globalCompositeOperation = 'source-atop'
  box(ctx, 0, 0, W, H, grad(ctx, 0, H * 0.66, 0, H, [[0, 'rgba(3,6,12,0)'], [0.45, `rgba(3,6,12,${dim * 0.72})`], [1, `rgba(3,5,10,${dim})`]]))
  // The sidebar's side.
  box(ctx, 0, 0, W, H, grad(ctx, 0, 0, W * 0.24, 0, [[0, 'rgba(2,4,9,.66)'], [1, 'rgba(2,4,9,0)']]))
  ctx.restore()
}

function city() {
  seed = 2019
  const far = row({ base: 0.7, high: [0.035, 0.15], wide: [20, 58], gap: 8, ws: 1.5, lit: 0.12, alpha: 0.65, neon: 0.06, clear: 0.25 })
  const mid = row({ base: 0.755, high: [0.06, 0.21], wide: [38, 100], gap: 14, ws: 2.2, lit: 0.13, alpha: 0.75, neon: 0.14, clear: 0.55 })
  const near = row({ base: 0.86, high: [0.1, 0.27], wide: [70, 180], gap: 24, ws: 3.2, lit: 0.11, alpha: 0.7, neon: 0.2, clear: 0.5 })
  return { far, mid, near }
}

// Where the city stands: lightning stays behind it.
function cityShapes(ctx, { far, mid, near }) {
  for (const b of [...far, ...mid, ...near]) silhouette(ctx, b, '#000')
  path(ctx, arcologyShape().points, '#000')
  spires(ctx)
}

function base() {
  const { far, mid, near } = city()
  const ctx = out
  sky(ctx)
  if (!BARE) beams(ctx, 0.12)
  drawRow(ctx, far, [20, 40, 54], [70, 66, 72])
  haze(ctx, 0.54, 0.72, [78, 92, 104], 0.36)
  spires(ctx)
  arcology(ctx)
  crown(ctx)
  haze(ctx, 0.56, 0.75, [86, 84, 96], 0.46)
  drawRow(ctx, mid, [11, 25, 37], [48, 52, 66])
  haze(ctx, 0.6, 0.78, [70, 62, 88], 0.4)
  // Light coming up from streets nobody sees.
  glowDot(ctx, W * 0.33, H * 0.78, W * 0.2, [255, 110, 70], 0.3)
  glowDot(ctx, W * 0.74, H * 0.8, W * 0.22, [220, 60, 150], 0.28)
  glowDot(ctx, W * 0.54, H * 0.79, W * 0.13, [70, 190, 220], 0.24)
  if (!BARE) koi(ctx)
  drawRow(ctx, near, [5, 13, 22], [24, 26, 40])
  poles(ctx)
  if (!BARE) signs(ctx)
  haze(ctx, 0.66, 0.88, [34, 40, 62], 0.5)
  box(ctx, 0, 0, W, H, 'rgba(3,7,14,.14)')
  floor(page, 0.9)
  // Lamps out of focus, far below the window.
  seed = 77
  ctx.filter = 'blur(4px)'
  for (let i = 0; i < 90; i++) {
    const x = range(W * 0.1, W), y = range(H * 0.77, H * 0.93), r = range(4, 15)
    ctx.fillStyle = rgb(pick([WARM, WARM, COLD, ROSE]), range(0.04, 0.17) * (1 - smooth(H * 0.8, H * 0.96, y) * 0.75))
    ctx.beginPath()
    ctx.arc(x, y, r, 0, 7)
    ctx.fill()
  }
  ctx.filter = 'none'
  // Rain far off; the near rain moves, and is the patch's.
  ctx.lineWidth = 1
  for (let i = 0; i < 1400; i++) {
    const x = range(0, W), y = range(0, H * 0.82), l = range(9, 30)
    ctx.strokeStyle = `rgba(160,198,232,${range(0.025, 0.085)})`
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.lineTo(x - l * 0.11, y + l)
    ctx.stroke()
  }
}

// A layer of only what lights up, shown and hidden by the window.
function light(draw) {
  const art = sheet()
  draw(pen(art))
  for (const [blur, alpha] of [[24, 0.85], [6, 0.6]]) {
    out.filter = `blur(${blur}px)`
    out.globalAlpha = alpha
    out.drawImage(art, 0, 0)
  }
  out.filter = 'none'
  out.globalAlpha = 1
  // Faint where the input and the sidebar are.
  out.globalCompositeOperation = 'destination-out'
  box(out, 0, 0, W, H, grad(out, 0, H * 0.62, 0, H * 0.84, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.92)']]))
  box(out, 0, 0, W, H, grad(out, 0, 0, W * 0.24, 0, [[0, 'rgba(0,0,0,.8)'], [1, 'rgba(0,0,0,0)']]))
  // Nothing shines through a nearer tower.
  const near = sheet()
  front(pen(near))
  out.drawImage(near, 0, 0)
  out.globalCompositeOperation = 'source-over'
}

function storm(sx, sy, rx, ry, bolt) {
  const shapes = sheet()
  cityShapes(pen(shapes), city())
  flash(out, W * sx, H * sy, W * rx, H * ry, bolt)
  out.globalCompositeOperation = 'destination-out'
  out.drawImage(shapes, 0, 0)
  box(out, 0, 0, W, H, grad(out, 0, 0, W * 0.24, 0, [[0, 'rgba(0,0,0,.7)'], [1, 'rgba(0,0,0,0)']]))
  out.globalCompositeOperation = 'source-over'
}

// ---- what drifts ------------------------------------------------------------
// Noise that comes round again after `round` cells, so a layer can scroll.
function around(x, y, round, octaves) {
  let sum = 0, amp = 0.5, f = 1
  for (let i = 0; i < octaves; i++) {
    const px = x * f, py = y * f, p = round * f
    const ix = Math.floor(px), iy = Math.floor(py)
    let fx = px - ix, fy = py - iy
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    const at = (a, b) => hash(((a % p) + p) % p, b + i * 57)
    sum += amp * ((at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy) + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy)
    f *= 2
    amp *= 0.5
  }
  return sum / (1 - 0.5 ** octaves)
}
function drifting(cells, tall, color, strength, from, to) {
  const w = Math.ceil(PW / 3), h = Math.ceil(PH / 3)
  const small = Object.assign(document.createElement('canvas'), { width: w, height: h })
  const data = new ImageData(w, h)
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++) {
      const x = (i / w) * cells, y = j / tall
      const d = around(x + 1.6 * around(x, y + 3.1, cells, 3), y, cells, 5)
      const body = Math.sin(Math.PI * clamp(j / h)) ** 1.4
      data.data.set([...color, Math.round(smooth(from, to, d) * body * strength * 255)], (j * w + i) * 4)
    }
  }
  small.getContext('2d').putImageData(data, 0, 0)
  out.drawImage(small, 0, 0, PW, PH)
}

// ---- where the lights are ---------------------------------------------------
// Points of the finished picture that the app can switch: windows to put out,
// dark walls to light and the beacons.
function data() {
  base()
  const pixels = out.getImageData(0, 0, W, H).data
  const at = (x, y) => { const i = (clamp(Math.round(y), 0, H - 1) * W + clamp(Math.round(x), 0, W - 1)) * 4; return [pixels[i], pixels[i + 1], pixels[i + 2]] }
  const lum = (c) => 0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2]
  const hex = (c) => '#' + c.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')
  const nearer = sheet()
  front(pen(nearer))
  const covered = pen(nearer).getImageData(0, 0, W, H).data
  const hidden = (x, y) => covered[(Math.round(y) * W + Math.round(x)) * 4 + 3] > 60
  const { far, mid, near } = city()
  const rows = [...far, ...mid, ...near]
  const lit = [], dark = []
  for (const b of rows) {
    for (const [x, y, w, h, c] of b.windows) {
      if (x < W * 0.24 || x > W - 4 || y > H * 0.665 || hidden(x, y)) continue
      const glass = at(x + w / 2, y + h / 2), wall = at(x - w * 0.7, y + h / 2)
      if (lum(glass) - lum(wall) > 20) lit.push([x, y, Math.ceil(w), Math.ceil(h), hex(wall)])
    }
  }
  seed = 303
  const shapes = sheet(), s = pen(shapes)
  for (const b of [...mid, ...near]) silhouette(s, b, '#000')
  const solid = s.getImageData(0, 0, W, H).data
  for (let tries = 0; dark.length < 110 && tries < 6000; tries++) {
    const b = pick([...mid, ...near])
    const x = range(Math.max(b.x + 6, W * 0.25), b.x + b.w - 8), y = range(b.top + 18, Math.min(b.base, H * 0.66))
    if (!(x > W * 0.25 && x < W - 8 && y < H * 0.66)) continue
    if (solid[(Math.round(y) * W + Math.round(x)) * 4 + 3] < 200 || hidden(x, y) || lum(at(x, y)) > 34) continue
    dark.push([x, y, 4, 5, hex(pick([WARM, WARM, COLD]))])
  }
  const some = (list, n) => list.map((v) => [rnd(), v]).sort((a, b) => a[0] - b[0]).slice(0, n).map(([, v]) => v)
  const parts = ([x, y, w, h, color], lamp) => [+(x / W).toFixed(5), +(y / H).toFixed(5), +(w / W).toFixed(5), +(h / H).toFixed(5), color, +range(16, 70).toFixed(1), +rnd().toFixed(3), lamp]
  // A lit window is blurred wider than it was drawn: its shutter must be too.
  const wider = ([x, y, w, h, color]) => [x - SOFT / 2, y - SOFT / 2, w + SOFT, h + SOFT, color]
  const windows = [...some(lit, 240).map((v) => parts(wider(v), false)), ...dark.map((v) => parts(v, true))]
  const beacons = rows.filter((b) => b.beacon)
    .map((b) => [b.x + b.w * 0.46 + 1, b.top - b.tall - 1])
    .concat([[PX, arcologyShape().top - 74], [W * 0.29, H * 0.335 - 70], [W * 0.855, H * 0.225 - 70]])
    .filter(([x, y]) => x > 0 && x < W && y > 0 && y < H * 0.66 && !hidden(x, y))
    .map(([x, y]) => [+(x / W).toFixed(5), +(y / H).toFixed(5), +range(1.8, 3.4).toFixed(2), +rnd().toFixed(3)])
  const boards = SIGNS.map(([fx, fy, size, text], i) => {
    const { w, h, pad } = signSize(size, text)
    return { x: fx, y: (H * fy - pad) / H, w: Math.round(w + 2 * pad) / W, h: Math.round(h + 2 * pad) / H, pw: Math.round(w + 2 * pad), ph: Math.round(h + 2 * pad), turns: BACKS[i] !== null, back: Boolean(BACKS[i]) }
  })
  const shaft = arcologyShape()
  const json = JSON.stringify({ windows, beacons, signs: boards, koi: { frames: KOI.frames, pw: KOI.w * KOI.frames, ph: KOI.h, w: KOI.w / W, h: KOI.h / H }, lift: [PX / W, shaft.top / H, H * 0.6 / H] })
  document.body.innerHTML = `<pre id="data">${json}</pre>`
}

// One board and its glow, for the app to flicker and turn.
function sign(i, back) {
  const [, , size, text, color] = SIGNS[i]
  const { pad } = signSize(size, text)
  const art = document.createElement('canvas')
  art.width = PW
  art.height = PH
  board(art.getContext('2d'), PW / 2, pad, size, back ? BACKS[i] || text : text, color)
  for (const [blur, alpha] of [[size * 0.28, 0.75], [size * 0.09, 0.5]]) {
    out.filter = `blur(${blur}px)`
    out.globalAlpha = alpha
    out.drawImage(art, 0, 0)
  }
  out.filter = 'none'
  out.globalAlpha = 1
  out.drawImage(art, 0, 0)
}

// A little out of focus, so that the interface stands in front of the city.
function soften(opaque) {
  const copy = document.createElement('canvas')
  copy.width = PW
  copy.height = PH
  copy.getContext('2d').drawImage(page, 0, 0)
  // An opaque picture keeps what is under the blur, or its edges would fade.
  if (!opaque) out.clearRect(0, 0, PW, PH)
  out.filter = `blur(${SOFT}px)`
  out.drawImage(copy, 0, 0)
  out.filter = 'none'
}

const [kind, which] = LAYER.split(':')
if (kind === 'base' || kind === 'bare') base()
if (kind === 'data') data()
if (kind === 'glow0') light((ctx) => crown(ctx))
if (kind === 'flash0') storm(0.4, 0.15, 0.2, 0.15, 31)
if (kind === 'flash1') storm(0.78, 0.24, 0.16, 0.17, 0)
if (kind === 'front') {
  front(out)
  floor(page, 0.9)
}
if (kind === 'sign') sign(Number(which), false)
if (kind === 'back') sign(Number(which), true)
if (kind === 'koi') school(which === 'left' ? -1 : 1)
if (kind === 'wisps') drifting(7, PH / 9, [92, 116, 158], 0.5, 0.48, 0.78)
if (kind === 'fog') drifting(9, PH / 6, [108, 104, 148], 0.42, 0.4, 0.74)
if (kind !== 'data') soften(kind === 'base' || kind === 'bare')
