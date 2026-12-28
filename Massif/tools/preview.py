# Michael Susha aka Pirog, 2026
# Draws the land without building the app: the shader itself, run as WebGL in
# Chrome. preview.py <out.png> [w=1700] [h=1175] [t=100] [veil=0,0,0] [ink=1]
# [tops=along,across,height,wide,hot;..] [ripple=along,across,age,strength] [crop=x,y,w,h] [zoom=1]
import math, os, pathlib, re, subprocess, sys, tempfile
from PIL import Image

SOURCE = pathlib.Path(os.environ.get("HERDR_SOURCE") or pathlib.Path(__file__).resolve().parents[3] / "herdr-app-wt")
SHADER = SOURCE / "vendor/gpui-pre-windows/src/relief.hlsl"
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")
TMP = pathlib.Path(tempfile.gettempdir()) / "massif-preview"

out = sys.argv[1]
o = dict(w="1700", h="1175", t="100", veil="0,0,0", ink="1", ripple="0,0,9,0", tops="0.75,3.0,0.6,0.2,0;0.2,2.3,0.35,0.18,0", rows="330", steps="422", net="1", yaw="0.20", tilt="0.4124", roll="-0.1038")
o.update(a.split("=", 1) for a in sys.argv[2:])
w, h, t, nums = int(o["w"]), int(o["h"]), float(o["t"]), lambda k: [float(v) for v in o[k].split(",")]
tops = [[float(v) for v in top.split(",")] for top in o["tops"].split(";") if top]

glsl = SHADER.read_text(encoding="utf8")
for a, b in {r"//.*": "", r"static const": "const", r"\bfloat([234])\b": r"vec\1", r"\blerp\b": "mix", r"\bsaturate\(": "sat(", r"\bddx\b": "dFdx", r"\bddy\b": "dFdy"}.items():
    glsl = re.sub(a, b, glsl)
yaw, gone = float(o["yaw"]), t * 0.01
c, si = math.cos(yaw), math.sin(yaw)
rows = [(w, h, 1, 0), (gone * 0.896 * 0.85 % 256, gone * -0.444 * 1.25 % 256, gone % 0.010, 0), (yaw, float(o["tilt"]), 0, float(o["roll"])),
        ((gone * (2.6672 * c - 2.7657 * si) + 0.299) % 256, (gone * (-2.0989 * c - 2.0245 * si) + 0.610) % 256, float(o["rows"]), float(o["steps"])), (*nums("veil"), float(o["ink"])), nums("ripple"), (24, 61, 412, 1248), (len(tops), float(o["net"]), 0, 0)]
rows += [top[:4] for top in tops] + [(0, 0, 0, 0)] * (8 - len(tops)) + [(top[4], 0, 0, 0) for top in tops]
data = [float(v) for row in rows + [(0, 0, 0, 0)] * (96 - len(rows)) for v in row]
page = f"""<body style="margin:0;background:#000"><canvas id=c width={w} height={h}></canvas><pre id=e style="color:red;position:absolute;top:0;left:0;margin:0"></pre><script>
const g=c.getContext('webgl2',{{preserveDrawingBuffer:true,alpha:false}})
g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);g.clearColor(.055,.032,.063,1);g.clear(g.COLOR_BUFFER_BIT)
const LIB=`#version 300 es
precision highp float;precision highp int;uniform vec4 lat[96];
#define sat(x) clamp(x,0.,1.)
`, SRC=`{glsl}`, cut=SRC.indexOf('vec4 rel_paint')
const make=(v,f)=>{{const p=g.createProgram();for(const [k,t] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){{const x=g.createShader(k);g.shaderSource(x,t);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))e.textContent+=g.getShaderInfoLog(x);g.attachShader(p,x)}}
g.linkProgram(p);g.useProgram(p);g.uniform4fv(g.getUniformLocation(p,'lat'),{data});return p}}
make(LIB+SRC.slice(0,cut)+`out vec4 a,b;void main(){{Relief r=rel_corner(float(gl_VertexID),float(gl_InstanceID)-0.0);gl_Position=r.place;a=r.cut;b=r.ink;}}`,
LIB+SRC+`in vec4 a,b;out vec4 o;void main(){{Relief r;r.cut=a;r.ink=b;o=rel_paint(r,vec2(gl_FragCoord.x,{h}.-gl_FragCoord.y));}}`)
// Far to near.
const N={int(float(o["rows"]))},V={int(4 * float(o["steps"]) + 6)}
g.drawArraysInstanced(g.TRIANGLE_STRIP,0,V,N)
make(LIB+`void main(){{vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(q*2.-1.,0,1);}}`,LIB+SRC+`out vec4 o;void main(){{o=rel_net(vec2(gl_FragCoord.x,{h}.-gl_FragCoord.y));}}`)
g.drawArrays(g.TRIANGLES,0,3)</script>"""
TMP.mkdir(parents=True, exist_ok=True)
(TMP / "p.html").write_text(page, encoding="utf8")
subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--use-angle=d3d11", "--ignore-gpu-blocklist", f"--user-data-dir={TMP}/chrome", f"--window-size={w},{h}",
                "--virtual-time-budget=6000", f"--screenshot={pathlib.Path(out).resolve()}", (TMP / "p.html").as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if "crop" in o:
    x, y, cw, ch = map(int, o["crop"].split(","))
    z = float(o.get("zoom", 1))
    Image.open(out).crop((x, y, x + cw, y + ch)).resize((int(cw * z), int(ch * z)), 3).save(out)
