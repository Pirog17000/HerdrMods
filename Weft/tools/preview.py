# Michael Susha aka Pirog, 2027
# Draws the survey without building the app: the shader itself, run as WebGL, with
# the numbers of weft.sky.json. No agents' cells, plate or bloom: the app has those.
#   preview.py out.png [w=1414] [h=1100] [t=100] [figure=0..5] [hills=x,y,busy,wait;..]
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")
SOURCE = pathlib.Path(os.environ.get("HERDR_SOURCE") or HERE.parents[2] / "herdr-app-wt")

out = pathlib.Path(sys.argv[1]).resolve()
o = dict(w="1414", h="1100", t="100", figure="0", hills="0.35,0.7,1,0;0.7,0.3,0,1") | dict(a.split("=", 1) for a in sys.argv[2:])
w, h = int(o["w"]), int(o["h"])
look = json.loads((HERE.parent / "home/backgrounds/weft.sky.json").read_text(encoding="utf8"))["weft"]
hills = [[float(v) for v in hill.split(",")] for hill in o["hills"].split(";") if hill]
rgb = lambda c: [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]

glsl = (SOURCE / "vendor/gpui-pre-windows/src/weft.hlsl").read_text(encoding="utf8")
for a, b in {r"//.*": "", r"static const": "const", r"\bfloat([234])\b": r"vec\1", r"\blerp\b": "mix", r"\bsaturate\(": "sat("}.items():
    glsl = re.sub(a, b, glsl)
# The cells as `plan` in weft.rs lays them out.
wide, tall = w - 48, h - 78
across, down = max(round(wide / 226), 3), max(round(tall / 168), 3)
cw, ch = round(wide / across), round(tall / down)
first, told = across - -(-across * 3 // 5), min(-(-across * 3 // 5), 2)
rect = lambda a, b, c, d: [24 + cw * a, 54 + ch * b, 24 + cw * c, 54 + ch * d]
rows = [[float(o["t"]), 1, look["row"], len(hills)], rect(first, 0, across, down - 1), [24, 54, cw, ch], [across, down, look["grid"], look["points"]],
        [*look["ink"], 0], [*rgb(look["thread"]), float(o["figure"])], [*rgb(look["dash"]), w], [*rgb(look["wait"]), 0],
        rect(across - told, down - 1, across, down), [*rgb(look["ground"]), 0], *hills]
data = [v for row in rows + [[0] * 4] * (96 - len(rows)) for v in row]
page = f"""<body style="margin:0"><canvas id=c width={w} height={h}></canvas><pre id=e style="color:red;position:absolute;top:0;margin:0"></pre><script>
const g=c.getContext('webgl2',{{preserveDrawingBuffer:true,alpha:false}}),p=g.createProgram(),LIB=`#version 300 es
precision highp float;precision highp int;uniform vec4 lat[96];
#define sat(x) clamp(x,0.,1.)
`
for(const [k,s] of [[g.VERTEX_SHADER,`void main(){{vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(q*2.-1.,0,1);}}`],[g.FRAGMENT_SHADER,`{glsl}
out vec4 o;void main(){{o=wft_at(vec2(gl_FragCoord.x,{h}.-gl_FragCoord.y));}}`]]){{const x=g.createShader(k);g.shaderSource(x,LIB+s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))e.textContent+=g.getShaderInfoLog(x);g.attachShader(p,x)}}
g.linkProgram(p);g.useProgram(p);g.uniform4fv(g.getUniformLocation(p,'lat'),{data});g.drawArrays(g.TRIANGLES,0,3)</script>"""
tmp = pathlib.Path(tempfile.mkdtemp(prefix="weft-"))
try:
    (tmp / "p.html").write_text(page, encoding="utf8")
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--use-angle=d3d11", "--ignore-gpu-blocklist", f"--user-data-dir={tmp}/chrome", f"--window-size={w + 40},{h + 140}",
                    "--virtual-time-budget=3000", f"--screenshot={out}", (tmp / "p.html").as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=50)
    Image.open(out).crop((0, 0, w, h)).save(out)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
