"""Bambu printer beds and shared PETG process presets."""
import h2s

BEDS = {'h2s': (340,320), 'a1': (256,256), 'mini': (180,180)}
PROFILE = 'keyed-standard'

# Sixty 0.2 mm top layers make even the tallest clip solid without
# overriding the sparse pattern with an incompatible slicer setting.
REINFORCED_CLIP = dict(wall_loops='5', top_shell_layers='60',
                       brim_type='outer_only', brim_width='10', brim_object_gap='0.05')


def petg_settings(profiles, printer):
    mini = printer == 'mini'
    suffix = 'A1M' if mini else 'A1'
    model = 'A1 mini' if mini else 'A1'
    machine = h2s.preset(profiles/'machine',f'Bambu Lab {model} 0.4 nozzle')
    machine['curr_bed_type'] = h2s.PLATE
    filament = h2s.preset(profiles/'filament',f'Generic PETG @BBL {suffix}')
    process = h2s.preset(profiles/'process',f'0.20mm Standard @BBL {suffix}')
    process.update(name=f'Mariko PETG 0.20 @BBL {suffix}', inherits=process['name'],
                   curr_bed_type=h2s.PLATE, brim_type='no_brim', enable_support='0',
                   wall_loops='4', top_shell_layers='5', bottom_shell_layers='5',
                   sparse_infill_pattern='gyroid', sparse_infill_density='25%')
    if not mini:
        process.update(brim_type='outer_only', brim_width='5', brim_object_gap='0.15')
    process['from'] = 'user'
    return machine,filament,process
