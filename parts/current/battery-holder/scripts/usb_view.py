"""Pack the base and frame meshes and a measured plug envelope into an offline viewer."""
from pathlib import Path
import base64, json, subprocess
import trimesh as tm

ROOT=Path(__file__).resolve().parents[1]
FILES=['usb-base','frame']
source=ROOT/'scripts/usb_view.js'
assets=[]
for part in FILES:
    mesh=tm.load_mesh(ROOT/f'stl/battery-2-protected-two-part-{part}.stl')
    assets.append(base64.b64encode(mesh.export(file_type='glb',include_normals=False)).decode())
code=subprocess.check_output(['esbuild',str(source),'--bundle','--minify'],text=True)
# Strip trailing spaces in the bundled Three.js shader sources.
code='\n'.join(line.rstrip(' \t') for line in code.split('\n'))
license=Path(subprocess.check_output(['node','-p','require.resolve("three")'],cwd=ROOT.parent/'sensor/scripts/preview',text=True).strip()).parents[1].joinpath('LICENSE').read_text()
html="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MarikoNode · Two-cell USB holder</title>
<style>
body{margin:0;background:radial-gradient(ellipse at 52% 45%,#fff,#e2ece9);color:#123e3d;font:15px system-ui,sans-serif}
canvas{display:block;touch-action:none}
header,footer{position:absolute;left:4%;pointer-events:none}
header{top:3%;max-width:36%;padding:14px 18px;background:#ffffffed;border-radius:14px}
small{font-size:11px;letter-spacing:.14em;color:#176661;font-weight:700}
h1{font-size:clamp(23px,3vw,37px);margin:8px 0 10px;line-height:1.05;letter-spacing:-.04em}
p{line-height:1.45;margin:0;max-width:245px}
footer{bottom:5%;right:4%;display:flex;gap:4px;flex-wrap:wrap;align-items:center}
button{pointer-events:auto;padding:12px 16px;border:0;color:#164e49;background:white;font:inherit;font-size:14px;border-radius:9px;cursor:pointer}
button[aria-pressed=true]{background:#125f59;color:white}
span{margin-left:auto;font-size:12px}
@media(max-width:680px){header{max-width:85%}p{font-size:13px;max-width:94%}footer{bottom:2%}button{padding:9px 10px}span{display:none}}
</style><canvas></canvas><header><small>MARIKONODE &nbsp; / &nbsp; B12 + B14</small>
<h1>USB lead holder</h1><p></p></header>
<footer><button>Fitted</button><button>Close-up</button><button>Empty</button><button>Top off</button><button>Joint</button>
<span>Drag to rotate · Scroll to zoom &nbsp; / &nbsp; Fit study</span></footer>
<script>const models="""+json.dumps(assets)+";\n/*"+license+"*/\n"+code.replace('</script','<\\/script')+'</script></html>'
(ROOT/'images/USB-holder.html').write_text(html)
