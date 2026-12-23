"""Plate order and Bambu labels for the two root projects. No CAD dependencies."""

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
    **{panel: panel + ' low cradle' for panel in PANELS},
    **OPTIONAL,
}
MINI = {
    'B14': 'B14 case',
    'B16': 'B16 case',
    'white': 'White - outline lid',
    'clips': 'White - clips + keys',
    'sides': 'Common - tall sides',
    'carrier': 'Common - carrier',
    'frame': 'Common - upper frame',
    **{f'tilt{a}': f'Tilt {a} deg - print twice' for a in ANGLES},
    'rail': 'P105 rail - print twice',
    'holder14': 'B14 holder + seal pins',
    'holder16': 'B16 holder + seal pins',
    **OPTIONAL,
}


def numbers(plan):
    return {key: i for i, key in enumerate(plan, 1)}


def viewer_plates():
    """Keys for the case, lid and cradle, plus each selectable solar pose."""
    h = numbers(H2S)
    return {key: h[key] for key in ('B14', 'B16', 'white', 'clips', *PANELS)} | {
        f'A{a}D{d+90}': h[upright(a, d)] for a in ANGLES for d in (-90, 0, 90)}
