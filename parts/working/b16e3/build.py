"""Read-only fit trial. Generate temporary CAD from the current cradle source."""
from pathlib import Path
import os, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'current'


def trial_source():
    text = (ROOT/'battery-holder/src/two_part_cradle.scad').read_text().split('// ---------- Previews')[0]
    # Local lane zero is the right cell, where the pitch changes.
    for old,new in [
        ('cells = 2;', 'cells = 3;'),
        ('wire_channel = slim;', 'wire_channel = false;'),
        ('base_w = 2*outside_r+(cells-1)*pitch;', 'base_w = 64;'),
        ('outside_r+i*pitch;', 'outside_r+i*pitch+(i>0 ? 2.5 : 0);'),
        ('clip_ends = [rib_w,foot_l-rib_w];', 'clip_ends = [39,51];'),
        ('lug_x = slim ? [26.8,33.2] : [27,33];','lug_x = [41.8,48.2];'),
        ('window = [26.8,33.2,','window = [41.8,48.2,'),
        ('thermistor_x = foot_l/2;', 'thermistor_x = 45;'),  # unused post assertion
    ]:
        assert text.count(old)==1,old
        text = text.replace(old,new)
    return text+(HERE/'probe.scad').read_text()


def render(tmp):
    source = tmp/'trial.scad'
    source.write_text(trial_source())
    (tmp/'usb_ph4.scad').write_bytes((ROOT/'battery-holder/src/usb_ph4.scad').read_bytes())
    for name in ('tray','cover'):
        subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings',
                        '-D',f'piece="{name}"','--export-format','binstl',
                        '-o',tmp/(name+'.stl'),source], check=True)
