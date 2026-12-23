"""Plate order and Bambu labels for the three root projects. No CAD dependencies."""

ANGLES = (15, 25, 45)
PANELS = ('P105', 'FIT0600')


def upright(angle, direction):
    # Swapping the short and tall sides reverses the tilt.
    return ('side' if direction else 'rear') + str(angle)


UPRIGHTS = {upright(a, d): f'{"Side" if d else "Rear-exit"} {a} deg'
            for a in ANGLES for d in (0, 90)}
OPTIONAL = {'pod': 'B16 A3 slide-in - bench fit', 'tree': 'Optional - front tree'}

# Order here sets the one-based numbers in Studio. Use the keys everywhere
# else so rearranging a project doesn't change which meshes or checks it gets.
H2S = {
    'B14': 'B14 case + 2 cells',
    'B16': 'B16 case + 3 cells',
    'white': 'White - outline lid',
    'clips': 'White - reinforced clips + pins',
    **UPRIGHTS,
    **{panel: panel + ' drop-in cradle' for panel in PANELS},
    **OPTIONAL,
}
# The full-size A1 shares the P105 plate numbers used in the viewer.
A1 = {role: label for role, label in H2S.items() if role != 'FIT0600'}
# Each upright needs its own mini plate. The long side-45 upright has
# a 182.3 mm minimum square footprint, even before adding its brim.
MINI_UPRIGHTS = {
    role + '-' + end: f'{label} - {end}'
    for role, label in UPRIGHTS.items()
    for end in (('short', 'tall') if role.startswith('side') else ('antenna', 'USB'))
    if (role, end) != ('side45', 'tall')
}
MINI = {
    'B14': 'B14 case',
    'B16': 'B16 case',
    'white': H2S['white'],
    'clips': H2S['clips'],
    'holder14': 'B14 holder + seal pins',
    'holder16': 'B16 holder + seal pins',
    **MINI_UPRIGHTS,
    **OPTIONAL,
}


PROJECTS = {'h2s': H2S, 'a1': A1, 'mini': MINI}


def numbers(plan):
    return {key: i for i, key in enumerate(plan, 1)}


def viewer_plates():
    """Keys for the case, lid and cradle, plus each selectable solar pose."""
    h = numbers(H2S)
    return {key: h[key] for key in ('B14', 'B16', 'white', 'clips', *PANELS)} | {
        f'A{a}D{d+90}': h[upright(a, d)] for a in ANGLES for d in (-90, 0, 90)}
