"""Refresh enclosure views and the optional clip study, using the local CAD image."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
root=Path(__file__).resolve().parents[4]
folder=root/'parts/current/router-heltec'
scenes=[(folder/'test'/f'{n}.scad',folder/'images'/f'{n}.png',[]) for n in ('assembly','closed','flashing','logo-inlay','ports','rear','screen-section','service','antenna-bores','antenna-ramps','lid-guides')]
scenes += [(folder/'src'/f'{n}_lid.scad', folder/'images'/f'lid-{n}.png',['--viewall','--autocenter','--camera=0,0,0,35,0,25,500']) for n in ('outline',)]
scenes += [(folder/'src/router_heltec_case.scad',folder/'images/clipped-outline.png',['--viewall','--autocenter','--camera=0,0,0,55,0,25,500','-D','part="closed"','-D','logo_outline=true'])]
study=root/'parts/working/router-clipped-lid'
scenes += [(study/'closure.scad',study/'images'/f'{n}.png',['--viewall','--autocenter','--camera=0,0,0,55,0,25,500','-D',f'part="{n}"']) for n in ('closed','open')]
def render(item):
    source,out,extra=item
    cmd=['docker','run','--rm','--init','--user',f'{os.getuid()}:{os.getgid()}','--mount',f'type=bind,src={root},dst=/work','--entrypoint','xvfb-run','r2-3dprint-tools:local','-a','openscad','-o','/work/'+str(out.relative_to(root)),'--imgsize=1200,1000',*extra,'/work/'+str(source.relative_to(root))]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(str(source)+'\n'+r.stderr)
    print(out.name,flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(render,scenes))
