"""Pack max-through-thickness maps and the numerical record into an offline viewer."""
from base64 import b64encode
import csv
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
def key(row):
    return row['part'],float(row['h']),row['load']


with (HERE/'baseline.csv').open() as stream:
    baseline = {key(row):row for row in csv.DictReader(stream)}
maps = []
rows = []
for file in sorted(Path(sys.argv[1]).glob('*.npz')):
    with np.load(file) as data:
        row = json.loads(str(data['row']))
        if row['part'] in ('Frame','DFFrame','A45D180H0','A45D180H1'):
            prior = baseline[key(row)]
            obj_prior = {k:float(prior[k]) for k in ['max_mm','max_MPa']}
        else:
            obj_prior = None
        rows.append(row)
        name = row['part']
        frame = name.endswith('Frame')
        u, v = data['xyz'][:,[0,1 if frame else 2]].T
        i = np.rint((u-u.min())/row['h']).astype(int)
        j = np.rint((v.max()-v)/row['h']).astype(int)
        obj = dict(row, w=int(i.max()+1), height=int(j.max()+1))
        for field in ['vm','d']:
            image = np.full((obj['height'],obj['w']),-1.)
            np.maximum.at(image,(j,i),data[field])
            scale = float(image.max())
            encoded = np.where(image<0,0,1+np.rint(254*image/scale)).astype('u1')
            obj[field] = b64encode(encoded).decode()
            obj[field+'Scale'] = scale
        obj['prior'] = obj_prior
        maps.append(obj)

with (HERE/'results.csv').open('w',newline='') as handle:
    writer = csv.DictWriter(handle,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

page = (HERE/'template.html').read_text()
(HERE/'solar-fem.html').write_text(page.replace('FEM_DATA',json.dumps(maps,separators=(',',':'))))
print(len(rows),'load cases')
