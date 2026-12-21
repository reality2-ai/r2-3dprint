"""Isolated three-plate H2S projects. Reuse the checked ASA profiles and layout rules."""
from verify import ARCHIVE, HOME, load
from pathlib import Path
import csv, tempfile, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
import h2s, h2s_plates as hp

def row(stems,y):
    widths=[load(s).extents[0] for s in stems]
    x=(340-sum(widths)-19*(len(stems)-1))/2
    for stem,w in zip(stems,widths):
        yield (stem,x+w/2,y,0)
        x+=w+19

def layout(board):
    first,second,third = ('01-'+board+'-clips','02-Quick-mount','03-'+board+'-panel')
    hp.CASES[first]=(board,'lid-outline')
    hp.PLATES[first]=[(board,*hp.BASE,0),('lid',*hp.LID,0),
                      *row(['clasp']*8,36),
                      *row(['pin']*10,284)]
    hp.PLATES[second]=[(Path(s).name,x,y,a) for s,x,y,a in hp.PLATES['02-Mount-25']]
    hp.PLATES[third]=[(Path(s).name.removeprefix('p105-') if s.startswith('solar/') else s,x,y,a)
                      for s,x,y,a in hp.PLATES['03-'+board+'-frame-and-holder']
                      if not s.startswith('a2-pod/')]
    for key in (first,second,third):
        hp.PLATES[key]=[(str(HOME/'stl'/s) if '/' not in s else s,x,y,a)
                        for s,x,y,a in hp.PLATES[key]]
    name='Quick-'+board+'-H2S'
    hp.KITS[name]=[first,second,third]
    return name

if __name__=='__main__':
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    projects=[layout(board) for board in ['B14','B16']]
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        folder=Path(tmp)
        def run(name):
            return hp.build(folder,name,profiles,False)
        with ThreadPoolExecutor(2) as pool:
            rows=[row for group in pool.map(run,projects) for row in group]
        for name in projects:
            shutil.copyfile(folder/name/(name+'.3mf'),ARCHIVE/(name+'.3mf'))
        with (ARCHIVE/'estimates.csv').open('w',newline='') as out:
            writer=csv.writer(out,lineterminator='\n')
            writer.writerow(['Project','Plate','Grams','Minutes'])
            writer.writerows(rows)
