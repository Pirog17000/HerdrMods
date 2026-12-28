# Michael Susha aka Pirog, 2026
# Draws the lattice without building the app: the shader itself, run as WebGL in
# Chrome. preview.py <out.png> [w=1700] [h=1175] [ground=0] [field=0] [age=20]
# [change=1] [from=0] [veil=0,0,0] [web=file] [strength=0.62] [fuse=9] [crop=x,y,w,h] [zoom=1]
import os, pathlib, re, subprocess, sys, tempfile

SOURCE = pathlib.Path(os.environ.get("HERDR_SOURCE") or pathlib.Path(__file__).resolve().parents[3] / "herdr-app-wt")
SHADER = SOURCE / "vendor/gpui-pre-windows/src/lattice.hlsl"
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")
TMP = pathlib.Path(tempfile.gettempdir()) / "quanta-preview"

out = sys.argv[1]
o = dict(w="1700", h="1175", ground="0", field="0", age="20", change="1", veil="0,0,0", web="", strength="0.62", fuse="9", t="100", energy="0", ink="1", signs="1", cell="16")
o.update(a.split("=", 1) for a in sys.argv[2:])
o.setdefault("from", o["ground"])
w, h, num = int(o["w"]), int(o["h"]), lambda k: float(o[k])

glsl = SHADER.read_text(encoding="utf8")
for a, b in {r"//.*": "", r"\batan2\b": "atan", r"static const": "const", r"\bfloat([234])\b": r"vec\1", r"\blerp\b": "mix", r"\bsaturate\(": "sat("}.items():
    glsl = re.sub(a, b, glsl)
head = [(num("t"), num("t"), num("cell"), 14), (num("from"), num("ground"), num("change"), 0.5), (num("field"), num("field"), 1, num("energy")), (num("age"), num("age"), 0, 0),
        (*map(float, o["veil"].split(",")), num("ink")), (0.973, 0.812, 0.161, num("signs"))]
fill = lambda rows: [float(v) for row in rows + [(0, 0, 0, 0)] * (96 - len(rows)) for v in row]
# web=a file: strands, joints, then the rows of web.rs
web = [(0, 0, 0, 0)] * 2
if pathlib.Path(o["web"]).is_file():
    strands, joints, *rows = eval(pathlib.Path(o["web"]).read_text())
    web = [(joints, 0, 0, 0), (num("strength"), 1.0, num("fuse"), strands), *map(tuple, rows)]
page = f"""<body style="margin:0;background:#000"><canvas id=c width={w} height={h}></canvas><pre id=e style="color:red;position:absolute;top:0;left:0;margin:0"></pre><script>
const g=c.getContext('webgl2',{{preserveDrawingBuffer:true,alpha:false}})
g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA)
for(const [pass,rows] of [['lat_scene(at,vec2({w},{h}))',{fill(head)}],['lat_web(at,vec2({w},{h}))',{fill(head+web)}]]){{const p=g.createProgram()
const s=(k,t)=>{{const x=g.createShader(k);g.shaderSource(x,t);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))e.textContent=g.getShaderInfoLog(x);g.attachShader(p,x)}}
s(g.VERTEX_SHADER,`#version 300 es
void main(){{vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(q*2.-1.,0,1);}}`)
s(g.FRAGMENT_SHADER,`#version 300 es
precision highp float;precision highp int;out vec4 o;uniform vec4 lat[96];
#define sat(x) clamp(x,0.,1.)
{glsl}
void main(){{vec2 at=vec2(gl_FragCoord.x,{h}.-gl_FragCoord.y);o=${{pass}};}}`)
g.linkProgram(p);g.useProgram(p);g.uniform4fv(g.getUniformLocation(p,'lat'),rows)
g.drawArrays(g.TRIANGLES,0,3)}}</script>"""
TMP.mkdir(parents=True, exist_ok=True)
(TMP / "p.html").write_text(page, encoding="utf8")
subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--use-angle=d3d11", "--ignore-gpu-blocklist", f"--user-data-dir={TMP}/chrome", f"--window-size={w},{h}",
                "--virtual-time-budget=4000", f"--screenshot={pathlib.Path(out).resolve()}", (TMP / "p.html").as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if "crop" in o:
    from PIL import Image
    x, y, cw, ch = map(int, o["crop"].split(","))
    z = float(o.get("zoom", 1))
    Image.open(out).crop((x, y, x + cw, y + ch)).resize((int(cw * z), int(ch * z)), 3).save(out)
