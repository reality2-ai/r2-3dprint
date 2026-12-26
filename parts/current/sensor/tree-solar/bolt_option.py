"""Check a metal substitute for the current printed cradle pins. No CAD edits."""
from pathlib import Path
import json,hashlib
import numpy as np
import trimesh as tm
import study as s
import joint
HERE=Path(__file__).resolve().parent

def cylinder(d,lo,hi,sections=96):
 m=tm.creation.cylinder(radius=d/2,height=hi-lo,sections=sections)
 m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,1,0]))
 return s.move(m,(lo+hi)/2,0,0)

def ring(lo,hi):return tm.boolean.difference([cylinder(12,lo,hi),cylinder(6.4,lo-1,hi+1)])

def hardware():
 # Use the washer's upper thickness tolerance and a slightly enlarged head height.
 return {'Bolt':tm.boolean.union([cylinder(6,-38.8,51.2),cylinder(10/np.cos(np.pi/6),-42.95,-38.8,6)]),
         'HeadWasher':ring(-38.8,-37),'NutWasher':ring(37,38.8),
         'Locknut':tm.boolean.difference([cylinder(10/np.cos(np.pi/6),38.8,44.8,6),cylinder(6,38,46)])}

def verify():
 records=[]
 for board in ('B14','B16'):
  p=s.parts(board)
  for angle,heading,pair in s.model(p):
   pose=s.panel_transform(angle,heading)
   surroundings={**{f'Holder{i}':h for i,h in enumerate(pair)},
       'CradleP105':s.place(s.cradle.cradle(False),angle,heading),
       'CradleDF':s.place(s.cradle.cradle(True),angle,heading),**s.fixtures(board,p)}
   if heading==0:surroundings.pop('front',None)
   for side in (-1,1):
    for name,m in hardware().items():
     placed=s.move(m,0,side*joint.PITCH,joint.Z_PIN).apply_transform(pose)
     for other,mesh in surroundings.items():s.b.clear(placed,mesh,f'{board}/{angle}/{heading}/{side} {name}/{other}')
   records.append(dict(board=board,angle=angle,heading=heading))
   print(board,angle,heading,'clear',flush=True)
 # 18 mm nominal threaded length leaves 72 mm plain shank on an M6 x 90.
 # Even allowing 2 mm for runout, all four finger/lug shear interfaces are plain shank.
 assert -38.8+70>25
 assert 51.2-44.8>2
 result=dict(status='CAD envelope check only; physical fit and load tests pending',
   bolt='M6 x 90, partial thread, nominal 18 mm thread',bolts=2,washers=4,locknuts=2,
   washer='ISO 7089 M6, 6.4 mm ID x 12 mm OD x 1.6 mm nominal; checked at 1.8 mm thick',
   locknut='DIN 985 M6, 10 mm across flats, 6 mm overall height',
   head_envelope_height_mm=4.15,fork_span_mm=74,minimum_existing_bore_height_mm=7.7,
   threaded_end_projection_beyond_nut_mm=6.4,
   plain_shank_at_all_four_shear_interfaces=True,
   limitation='Thread/runout reaches the outer portion of the far fork. M6 is looser than the printed pin. Do not close finger gaps by tightening. Supplier dimensions, wrench access, fit, retention and wind strength need bench checks.',
   checked_configurations=records,
   sources=['https://eshop.wuerth.de/Hexagon-bolt-with-shank-ISO-4014-steel-109-plain-SCR-HEX-ISO4014-109-WS10-M6X90/00526%20%2090.sku/en/US/EUR/',
            'https://www.westfieldfasteners.co.uk/ZnFlk-300HV-Washer-M6.html',
            'https://www.challenge-europe.co.uk/wp-content/uploads/2020/09/SELF-LOCKING-NUTS.pdf'],
   source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('bolt_option.py','joint.py','cradle.py','limbs.py')})
 (HERE/'bolt-option-validation.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
if __name__=='__main__':verify()
