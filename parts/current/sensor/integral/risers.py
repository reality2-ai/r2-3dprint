"""One plate per matched pair. Select only the required tilt."""
import shutil, tempfile, subprocess
from verify import ARCHIVE, HOME, b
from pathlib import Path
import h2s, h2s_plates as hp

if __name__=='__main__':
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    name='Integral-risers-H2S'
    hp.KITS[name]=[]
    for degrees,stem in b.BEAMS.items():
        label=f'Pair-{degrees}-degrees'
        hp.PLATES[label]=[(str(HOME/'stl'/stem),x,160,45 if degrees==45 else 90) for x in (87,253)]
        hp.KITS[name].append(label)
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        folder=Path(tmp)
        hp.build(folder,name,profiles,False)
        shutil.copyfile(folder/name/(name+'.3mf'),ARCHIVE/(name+'.3mf'))
