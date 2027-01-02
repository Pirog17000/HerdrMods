# Michael Susha aka Pirog, 2026
# Draws the raster without building the app: the shader itself, run as WebGL.
#   preview.py live.html                  a page that moves (keys 1-5, 0, H)
#   preview.py out.png [w=1700] [h=1175] [t=100] [scene=0..4] [from=0 change=0.5]
#              [ink=left,middle,right] [accent=r,g,b] [cell=8] [dice=1]
import os, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")
SOURCE = pathlib.Path(os.environ.get("HERDR_SOURCE") or HERE.parents[2] / "herdr-app-wt")
FONT = SOURCE / "assets/fonts/GeistMono-Variable.ttf"

out = pathlib.Path(sys.argv[1]).resolve()
o = dict(t="100", scene="0", dice="1") | dict(a.split("=", 1) for a in sys.argv[2:])
w, h = o.pop("w", "1700"), o.pop("h", "1175")

glsl = (SOURCE / "vendor/gpui-pre-windows/src/raster.hlsl").read_text(encoding="utf8")
for a, b in {r"//.*": "", r"static const": "const", r"\bfloat([234])\b": r"vec\1", r"\blerp\b": "mix", r"\bsaturate\(": "sat("}.items():
    glsl = re.sub(a, b, glsl)
page = (HERE / "page.html").read_text(encoding="utf8").replace("@SHADER@", glsl).replace("@FONT@", FONT.as_uri())
page = page.replace("@MARK@", (HERE.parent / "home/mods/mezzotint-mark/herdr-0.png").as_uri())
if out.suffix == ".html":
    out.write_text(page, encoding="utf8")
    sys.exit()
tmp = pathlib.Path(tempfile.mkdtemp(prefix="mezzotint-"))
try:
    (tmp / "p.html").write_text(page, encoding="utf8")
    url = (tmp / "p.html").as_uri() + "#" + "&".join(f"{k}={v}" for k, v in (o | dict(w=w, h=h)).items())
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--use-angle=d3d11", "--ignore-gpu-blocklist", f"--user-data-dir={tmp}/chrome",
                    f"--window-size={int(w) + 40},{int(h) + 140}", "--virtual-time-budget=3000", f"--screenshot={out}", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=50)
    from PIL import Image
    Image.open(out).crop((0, 0, int(w), int(h))).save(out)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
