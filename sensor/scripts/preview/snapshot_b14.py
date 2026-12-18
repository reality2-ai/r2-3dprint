"""Run with KiCad Python, ESP32 source directory and PCB from r2-pcbs 73a8538 (B14 ECO)."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from snapshot_board import snapshot

path=Path(sys.argv[2]).resolve()
sha=hashlib.sha256(path.read_bytes()).hexdigest()
assert sha=='8e08860bb427d4645e06fa117bc06d59b3a179def010183507497247eff2fa85'
data=dict(source='B14 ECO 73a8538, top-left XY mm',sha256=sha,**snapshot(path,include_edge=True))
Path(__file__).with_name('b14.json').write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
