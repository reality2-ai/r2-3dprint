"""Refresh the viewer snapshot with KiCad Python. Pass the ESP32 source directory and the B16E2 board path. Apply the Y31 assembly BOM."""
from pathlib import Path
import csv
import hashlib
import json
import sys

import pcbnew as k

esp = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(esp))
from sexp import parse, findall, fp_ref
from partheight import height

path = Path(sys.argv[2]).resolve()
sha = hashlib.sha256(path.read_bytes()).hexdigest()
report = json.loads(path.with_name('mechanical.json').read_text())
assert sha == report['board_sha256'] and not report['problems']
# The Y31 assembly substitutes the fixed terminal on the unchanged
# e7ffabb7 lands. The generated KiCad header and jack.json predate Y31.
upload=path.parents[1]/'quotes/20261217/fixed-j18/brightking/upload'
bom=upload/'B16E2-Fixed-J18-TVS-BOM.csv'
cpl=upload/'B16E2-CPL.csv'
def j18_row(file):
    with file.open(newline='') as stream:
        row, = [row for row in csv.reader(stream) if 'J18' in row]
    return row

assert j18_row(bom)==['1727010','J18','TerminalBlock_Phoenix_MKDS-1-2-3.81_1x02_P3.81mm_Horizontal','C89123']
assert j18_row(cpl)==['J18','46.44500mm','-4.79000mm','Top','180']
heights = {fp_ref(f): height(f,path.parent) for f in findall(parse(path.read_text()),'footprint')}
pcb = k.LoadBoard(str(path))
items, pads, tracks = {}, [], []

def mm(v):
    return round(k.ToMM(v),4)

for f in pcb.GetFootprints():
    ref=f.GetReference()
    back=f.IsFlipped()
    pos=f.GetPosition()
    fab=[g.GetBoundingBox() for g in f.GraphicalItems()
         if g.GetLayer()==(k.B_Fab if back else k.F_Fab) and isinstance(g,k.PCB_SHAPE)]
    if fab:
        rect=fab[0]
        for other in fab[1:]:
            rect.Merge(other)
        xy=rect.GetCenter()
        box=[mm(xy.x),mm(xy.y),mm(rect.GetWidth()),mm(rect.GetHeight())]
    else:
        box=[mm(pos.x),mm(pos.y),0,0]
    if not f.IsDNP():
        items[ref]=[mm(pos.x),mm(pos.y),int(f.GetOrientationDegrees()),int(back),*box,round(heights[ref] or 0,3)]
    for p in f.Pads():
        a=p.GetPosition()
        w,h=map(mm,p.GetSize())
        if round(p.GetOrientationDegrees())%180:
            w,h=h,w
        pads.append([mm(a.x),mm(a.y),w,h,int(back),mm(p.GetDrillSize().x)])
# Front-mounted Phoenix 1727010. Preserve pin 1, replace the Fab envelope.
assert items['J18'][:4] == [48.35,4.79,180,0], 'Expected the B16E2 Phoenix J18'
items['J18'][4:]=[46.445,4.84,7.61,7.3,8.5]
for t in pcb.GetTracks():
    if not isinstance(t,k.PCB_VIA) and t.GetLayer()==k.F_Cu:
        tracks.append([*map(mm,t.GetStart()),*map(mm,t.GetEnd()),mm(t.GetWidth())])

assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
data=dict(j18_mpn='1727010',assembly='Y31',bom_sha256=hashlib.sha256(bom.read_bytes()).hexdigest(),source='B16E2 MarikoNode.kicad_pcb, top-left XY mm',sha256=sha,items=items,pads=pads,tracks=tracks)
Path(__file__).with_name('b16e2.json').write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
