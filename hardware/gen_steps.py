"""Generate the action photograph for a step, on Robert's own machine.

Robert asked for this days ago and I kept answering "photograph it yourself".
That was the wrong answer: the generator is already here, and his real
photographs of serial 249 can be passed as references so the generated
machine is HIS machine - same cream body, same black feeder banks, same
bench - rather than a stock pick-and-place.

THE RULE THAT DOES NOT BEND
---------------------------
Generated imagery is for HANDS AND HARDWARE only. Never for anything with a
user interface on it. A generated touchscreen invents menus that do not
exist on serial 249, and an operator goes hunting for a button that was
never there. Screens always come from the manual or from a real photograph.
`assert_no_ui` enforces it on the prompt.

Every generated frame carries the ILLUSTRATION chip on the finished frame.
"""
import os
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)

import gen_image as G

PHOTO = os.path.join(HW, 'media', 'photos')
OUT = os.path.join(HW, 'media', 'gen', 'steps')

# References that teach the model what serial 249 looks like. Order matters:
# the first is weighted most in practice, so it is the widest view.
REFS = [
    os.path.join(PHOTO, 'NeoDen_YY1_deck_prepower.jpg'),
    os.path.join(PHOTO, 'YY1_prepower_04_gantry_clearance_lowangle.jpg'),
    os.path.join(PHOTO, 'NeoDen_YY1_deck_feeders.jpg'),
]

# Holds the look steady across the whole set, so forty generated steps read
# as one shoot rather than forty stock photos.
HOUSE = (
    "Photorealistic documentary photograph on an electronics workbench. "
    "The machine is a cream-white desktop pick and place with black feeder "
    "banks down both sides, exactly as in the reference images. "
    "Neutral workshop lighting, slight overhead softbox, shallow depth of "
    "field, 35mm look, no text overlays, no logos, no screens visible, "
    "no people's faces. Hands wear black nitrile gloves."
)

BANNED = ('screen', 'display', 'touchscreen', 'menu', 'interface', 'ui',
          'monitor', 'readout', 'dialog', 'button labelled')


def assert_no_ui(prompt):
    # Word boundaries, not substrings. 'ui' matched inside "circuit", so
    # every prompt containing "circuit board" was rejected as asking for a
    # user interface - six of eleven steps failed for that reason alone.
    import re
    low = prompt.lower()
    hit = [w for w in BANNED
           if re.search(r'\b' + re.escape(w) + r'\b', low)]
    if hit:
        raise ValueError(
            'prompt asks for a user interface (%s). Generated screens invent '
            'menus that do not exist on serial 249 - use a real frame or a '
            'manual figure instead.' % ', '.join(hit))


def make(tag, action, extra='', refs=None, force=False):
    """Generate one step action shot. Returns its path."""
    assert_no_ui(action + ' ' + extra)
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, 'st_%s.png' % tag)
    if os.path.exists(dst) and not force:
        return dst
    prompt = '%s %s %s' % (HOUSE, action, extra)
    use = [r for r in (refs or REFS) if os.path.exists(r)]
    G.generate(prompt, dst, refs=tuple(use))
    return dst


# The actions in the procedure that have no real photograph. Screens are
# deliberately absent from this list.
ACTIONS = [
    ('power',      "A gloved index finger pressing the small power rocker "
                   "switch on the right hand side panel of the machine, "
                   "close macro, the SD card slot visible just above it."),
    ('card_in',    "A gloved hand pushing a microSD card into the card slot "
                   "on the right side panel of the machine, close macro."),
    ('reel_load',  "Gloved hands seating a paper tape reel into a black "
                   "feeder lane on the machine's left feeder bank, the tape "
                   "threaded forward under the retaining sheet metal."),
    ('nozzle_fit', "Gloved fingers fitting a small black pick and place "
                   "nozzle onto the placement head shaft, macro, the second "
                   "nozzle visible on the head beside it."),
    ('board_set',  "Gloved hands lowering a small green circuit board onto "
                   "the machine bed against a metal positioning strip, "
                   "magnetic hold-down pins beside it."),
    ('stencil',    "Gloved hands holding a thin steel solder paste stencil "
                   "flat over a small green circuit board on a jig, one "
                   "edge clamped, squeegee resting beside it."),
    ('squeegee',   "A gloved hand drawing a squeegee across a steel stencil "
                   "at a shallow angle, grey solder paste gathered ahead of "
                   "the blade, small green board beneath."),
    ('peel',       "Gloved hands swinging a steel stencil up off a "
                   "pasted green circuit board, hinged from its clamped "
                   "far edge like a page turning, the paste "
                   "deposits sharp and square on the pads."),
    ('hotplate',   "A small green circuit board sitting on a black "
                   "laboratory hot plate, solder paste just turned shiny, "
                   "fine tweezers resting beside it."),
    ('handsolder', "Gloved hands hand soldering a tiny component to the "
                   "underside of a small green circuit board with a fine "
                   "tipped iron and tweezers, macro."),
    ('inspect',    "Gloved hands holding a small green assembled circuit "
                   "board under a bench magnifier, inspecting component "
                   "orientation, macro."),
]


def build(only=None, force=False):
    made = []
    for tag, action in ACTIONS:
        if only and tag not in only:
            continue
        try:
            p = make(tag, action, force=force)
            kb = os.path.getsize(p) / 1024.0
            print('  %-11s %7.0f KB' % (tag, kb))
            made.append((tag, p))
        except Exception as e:
            print('  %-11s FAILED  %s' % (tag, str(e)[:110]))
    return made


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    build(set(args) or None, force='--force' in sys.argv)
    print('\n->', OUT)
