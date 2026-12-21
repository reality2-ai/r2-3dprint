"""Export both keyed assemblies and their cutaways for the two web viewers."""
import json
from pathlib import Path
import sys

from check import HERE, parts
from service_check import parked_lead
# Use the same fitted electronics, cables and panel as the integral prototype.
sys.path.insert(0, str(HERE.parent/'integral'))
from preview import model


def export(path):
    payload = {}
    for board in ('B14', 'B16'):
        payload[board], details = model(board, parts, HERE/f'Keyed-{board}.glb', service_lead=parked_lead)
        payload.update(details)
    path.write_text(json.dumps(payload, separators=(',', ':')))


if __name__ == '__main__':
    export(Path(sys.argv[1]))
