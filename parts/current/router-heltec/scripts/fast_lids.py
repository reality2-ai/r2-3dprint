"""Compile native OpenSCAD lid primitives with Manifold's mesh subtraction.

The lid blank and both engraving cutters come directly from the same CAD modules.
This avoids repeating CGAL's slow boolean over the detailed tree contour.
"""
from pathlib import Path
import subprocess
import tempfile
from build import ROOT,SCAD,inspect

def export(outlined=False,output=None):
    output=output or ROOT/('stl/router-heltec-lid'+('-outline' if outlined else '')+'.stl')
    try:
        import trimesh as tm
        import manifold3d
    except ImportError:
        # Preserve the original OpenSCAD-only build workflow and tooling image.
        r=subprocess.run([SCAD,'-o',str(output),'-D','part="lid"','-D',
            'logo_outline='+str(outlined).lower(),str(ROOT/'src/router_heltec_case.scad')],capture_output=True,text=True)
        if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+r.stderr)
        return inspect(output)
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        blank=folder/'blank.stl';cut=folder/'cut.stl';source=ROOT/'src/router_heltec_case.scad'
        wrapper=folder/'cut.scad'
        wrapper.write_text(f'use <{source}>\nlid_engraving(outlined={str(outlined).lower()});\n')
        for args in [ ['-o',str(blank),'-D','part="lid"','-D','lid_logo=false','-D','logo_outline=false',str(source)],
                      ['-o',str(cut),str(wrapper)] ]:
            r=subprocess.run([SCAD,*args],capture_output=True,text=True)
            if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+r.stderr)
        a,b=tm.load(blank),tm.load(cut)
        assert a.is_volume and b.is_volume
        lid=tm.boolean.difference([a,b],engine='manifold')
        assert lid.is_volume and len(lid.split())==1
        lid.export(output)
        return inspect(output)

if __name__=='__main__':
    for outlined in (False,True):print(export(outlined),flush=True)
