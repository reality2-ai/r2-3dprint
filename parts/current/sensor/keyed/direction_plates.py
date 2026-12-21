"""Support-free H2S projects for new riser pairs and existing clipped mounts."""
import shutil
import subprocess
import tempfile
from pathlib import Path

from check import ARCHIVE, UPGRADES, HERE, b
import h2s
import h2s_plates as hp


def build(folder):
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'

    def project(out, name, plates):
        hp.PLATES.update(plates)
        hp.KITS[name] = list(plates)
        hp.build(folder, name, profiles, False, profile_override='keyed-standard')
        shutil.copyfile(folder/name/(name+'.3mf'), out/(name+'.3mf'))

    stl = HERE/'stl'
    project(UPGRADES, 'Keyed-upgrade-H2S', {
        'Carrier': [(str(stl/'deck'),170,160,0)],
        'Frame and keepers': [(str(stl/'upper-frame'),170,160,0),
                              (str(stl/'keeper'),50,160,0), (str(stl/'keeper'),290,160,0)]
    })
    project(ARCHIVE, 'Keyed-risers-H2S', {
        f'{angle} degrees': [(str(HERE.parent/'integral/stl'/b.BEAMS[angle]),x,160,45 if angle==45 else 90)
                             for x in (86,254)] for angle in (15,25,45)
    })


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
