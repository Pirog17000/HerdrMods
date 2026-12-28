# Michael Susha aka Pirog, 2026
# Draws the yard without building the app: the shader itself, run as WebGL in
# Chrome. preview.py <out.png> [w=1700] [h=1175] [t=100] [veil=0.62,0.5,0.15]
# [flats=0,1,2,3 (rest, work, wait, done) ..] [crop=x,y,w,h] [zoom=1]
import base64, json, os, pathlib, re, subprocess, sys, tempfile
from PIL import Image

HERE = pathlib.Path(__file__).resolve()
SOURCE = pathlib.Path(os.environ.get("HERDR_SOURCE") or HERE.parents[3] / "herdr-app-wt")
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")
HOME, TMP = HERE.parents[1] / "home/backgrounds", pathlib.Path(tempfile.gettempdir()) / "panelka-preview"
yard = json.loads((HOME / "panelka.sky.json").read_text("utf8"))["yard"]
out = sys.argv[1]
o = dict(w="1700", h="1175", t="100", veil=",".join(map(str, yard["veil"])), flats="1,0,2,3,1")
o.update(a.split("=", 1) for a in sys.argv[2:])
w, h, t, veil = int(o["w"]), int(o["h"]), float(o["t"]), [float(v) for v in o["veil"].split(",")]

glsl = (SOURCE / "vendor/gpui-pre-windows/src/panel.hlsl").read_text("utf8")
glsl = re.sub(r"static const float3 (\w+)\[(\d+)\] = \{(.*?)\};", r"const vec3 \1[\2] = vec3[\2](\3);", glsl, flags=re.S)
for a, b in {r"//.*": "", r"static const": "const", r"\bfloat([234])\b": r"vec\1", r"\blerp\b": "mix", r"\bsaturate\(": "sat(", r"\bfrac\(": "fract("}.items():
    glsl = re.sub(a, b, glsl)
wide, tall = Image.open(HOME / yard["plates"][0]).size
one = max(h * 1.05 / tall, w * 1.03 / wide)
left, top = (w - wide * one) / 2, (h - tall * one) / 2
rows = [(w, h, one, t), (left, top, yard["horizon"], len(yard["smoke"])), (*veil, yard["snow"]), (t * 13 % 2944, t * 9 % 2112, t * 6 % 1280, t * 0.004), (t * 3, t * 2, t * 1.3, 0), (0.85, 0, 0, 0)]
rows += [(0, 0, 0, 0)] * 2 + [(*s, 0) for s in yard["smoke"]]
data = [float(v) for row in rows + [(0, 0, 0, 0)] * (96 - len(rows)) for v in row]
plates = ["data:image/png;base64," + base64.b64encode((HOME / p).read_bytes()).decode() for p in yard["plates"]]
draws = [[i, -1 - yard["lit"], 0, None] for i in range(4)]
look = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0.8, 0)}
draws[3:3] = [[2, *look[int(v)], yard["flats"][i]] for i, v in enumerate(o["flats"].split(",")) if v]
page = f"""<body style="margin:0;background:#000"><canvas id=c width={w} height={h}></canvas><pre id=e style="color:red;position:absolute;top:0"></pre><script>
const g=c.getContext('webgl2',{{preserveDrawingBuffer:true,alpha:false}});g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA)
const LIB=`#version 300 es
precision highp float;precision highp int;uniform vec4 lat[96];uniform sampler2D tex;uniform vec4 own;
#define sat(x) clamp(x,0.,1.)
{glsl}
out vec4 o;void main(){{vec2 at=vec2(gl_FragCoord.x,{h}.-gl_FragCoord.y);`
const make=body=>{{const p=g.createProgram();for(const [k,s] of [[g.VERTEX_SHADER,`#version 300 es
void main(){{vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(q*2.-1.,0,1);}}`],[g.FRAGMENT_SHADER,LIB+body+'}}']]){{const x=g.createShader(k);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))e.textContent+=g.getShaderInfoLog(x);g.attachShader(p,x)}}
g.linkProgram(p);return p}}
const use=p=>{{g.useProgram(p);g.uniform4fv(g.getUniformLocation(p,'lat'),{data})}}
const sky=make('o=pan_sky(at);'),snow=make('o=pan_snow(at);'),plate=make(`vec2 p=(at-vec2({left},{top}))/{one};vec2 c=floor(p);if(c.x<0.||c.y<0.||c.x>={wide}.||c.y>={tall}.)discard;
o=pan_plate(floor(texelFetch(tex,ivec2(c),0)*255.+.5),c,lat[0].w,own.x,own.y,pan_veil(lat[2].xyz,at.x/lat[0].x));`)
const load=s=>new Promise(r=>{{const i=new Image();i.onload=()=>createImageBitmap(i,{{premultiplyAlpha:'none',colorSpaceConversion:'none'}}).then(r);i.src=s}})
Promise.all({json.dumps(plates)}.map(load)).then(all=>{{
g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);const T=all.map(i=>{{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,i);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);return t}})
use(sky);g.drawArrays(g.TRIANGLES,0,3);use(plate);
for(const [i,a,b,r] of {json.dumps(draws)}){{g.bindTexture(g.TEXTURE_2D,T[i]);g.uniform4f(g.getUniformLocation(plate,'own'),a,b,0,0);if(r){{g.enable(g.SCISSOR_TEST);g.scissor({left}+r[0]*{one},{h}-({top}+(r[1]+r[3])*{one}),r[2]*{one},r[3]*{one})}}g.drawArrays(g.TRIANGLES,0,3);g.disable(g.SCISSOR_TEST)}}
use(snow);g.drawArrays(g.TRIANGLES,0,3)}})</script>"""
TMP.mkdir(parents=True, exist_ok=True)
(TMP / "p.html").write_text(page, "utf8")
subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--use-angle=d3d11", "--ignore-gpu-blocklist", f"--user-data-dir={TMP}/chrome", f"--window-size={w},{h}",
                "--virtual-time-budget=6000", f"--screenshot={pathlib.Path(out).resolve()}", (TMP / "p.html").as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if "crop" in o:
    x, y, cw, ch = map(int, o["crop"].split(","))
    z = float(o.get("zoom", 1))
    Image.open(out).crop((x, y, x + cw, y + ch)).resize((int(cw * z), int(ch * z)), 0).save(out)
