"""Generate comic-book panel art for the YY1 -> ESP-FLY comic bench course.

WHY THIS EXISTS SEPARATELY FROM gen_image.py
gen_image.py makes photoreal documentary stills for the industrial film and
hard-codes that intent in its STYLE prefix. This film is the other one.
Robert, 2026-12-11, on the photoreal/no-drawings rule: "for the industrial
video we have that rule and now for this future video we will not be
limited or apply that rule." So: drawn, on purpose.

WHAT IS *NOT* LIFTED
gen_image.py carried TWO rules, and only one of them was about looks.

  1. "photoreal, not drawings"  -> lifted for this film, explicitly.
  2. "never anything with a user interface" -> NOT lifted, and not Robert's
     to have lifted by accident, because its reason has nothing to do with
     style: "A generated touchscreen would invent menus that do not exist
     on serial 249, and the operator would go looking for a button that is
     not there." Drawing that same invented screen in comic ink does not
     make the invented button any less missing.

So every prompt here is HANDS AND HARDWARE. Screen steps in the comic film
use Robert's real screen photographs, exactly as film one did. assert_ui()
below refuses a prompt that looks like it is asking for an interface, so
this cannot be eroded by a careless prompt six months from now.

NO TEXT IN GENERATED ART
Image models cannot letter reliably, and a misspelt value on a bench
instruction is worse than no value at all. Every prompt forbids text. The
readable labels - "200 Ohm", "COLUMNS = 1" - are drawn by Remotion on top
of the panel, which is also how the Hart reference does it: labels are
inked onto the art with a leader line, not baked into it.

KEY HANDLING
Unchanged from gen_image.py: read only through the project's sanctioned
accessor, never printed.

    py gen_comic_art.py            # all panels that are missing
    py gen_comic_art.py --force    # redraw everything
    py gen_comic_art.py lane53.pin # one panel by id
"""
import io
import re
import os
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
import gen_image

OUT = os.path.join(os.path.dirname(HW), 'comic', 'public', 'img', 'toon')

# The grammar of the reference Robert sent: Christopher Hart, "How to Draw
# Comic Book Heroes and Villains". Heavy varied-weight ink, flat saturated
# fills, Ben-Day dots for shading, dramatic angle. Explicitly NOT the soft
# airbrushed "digital comic" look, which reads as a stock illustration.
COMIC_STYLE = (
    "1990s American comic book interior panel art. Heavy black ink "
    "outlines of varying line weight, confident brush inking, flat "
    "saturated colour fills, Ben-Day halftone dot shading, visible "
    "cross-hatching in the shadows, dramatic angle, strong rim light. "
    "Clean uncluttered background. "
    "ABSOLUTELY NO TEXT of any kind: no words, no letters, no numbers, "
    "no labels, no speech bubbles, no captions, no logos, no watermarks, "
    "no signatures. "
)

# Anything that smells like an interface. See the header: this is a safety
# rail, not a style preference.
_UI_WORDS = ('screen', 'display', 'monitor', 'touchscreen', 'menu', 'dialog',
             'button', 'interface', 'ui', 'software', 'readout', 'panel of '
             'buttons', 'keypad', 'console', 'lcd', 'icon', 'cursor')


def assert_no_ui(pid, prompt):
    """Refuse to draw an interface, however the prompt is dressed up.

    Matched on WORD BOUNDARIES, not as substrings. A plain `'ui' in prompt`
    fires on "circuit" and "build", which is the kind of guard that gets
    deleted in annoyance six months later and takes the real protection
    with it. A guard you cannot trust is worse than no guard.
    """
    low = prompt.lower()
    hit = [w for w in _UI_WORDS
           if re.search(r'\b' + re.escape(w) + r'\b', low)]
    if hit:
        raise SystemExit(
            'gen_comic_art: %s asks for a user interface (%s).\n'
            'Generated screens invent controls that do not exist on serial '
            '249. Use one of Robert\'s real screen photographs instead - '
            'see comic/public/img/ph_04_parameters.jpg and friends.'
            % (pid, ', '.join(hit)))


# --- the panels --------------------------------------------------------
# id -> (prompt, aspect). ids are STABLE and descriptive. They are never
# positional: see make_comic.py for why that matters so much here.
PANELS = {
  'lane53.find':
    "Close view of a long row of narrow parallel component feeder slots on "
    "the deck of a desktop pick-and-place machine. A bare human index "
    "finger reaches in from the right and points firmly at one single slot "
    "near the middle of the row. The pointed-at slot is lit brighter than "
    "its neighbours. Low three-quarter angle along the row so the slots "
    "recede into the distance.",

  'lane53.label':
    "A human hand holds a short flat strip of electronic component carrier "
    "tape up close to the viewer, pinched between thumb and forefinger. "
    "Tiny black rectangular surface-mount resistors sit in the pockets of "
    "the strip. A small blank pale sticker is stuck to the end of the "
    "strip, completely empty with nothing written on it. The hand is "
    "raised to eye level as if the person is checking it carefully. "
    "Dramatic close-up.",

  'lane53.pin':
    "Extreme close-up of the front end of a single narrow component feeder "
    "lane on a pick-and-place machine. One small upright metal locating pin "
    "stands up from the lane, catching a bright highlight. Shallow dramatic "
    "angle, the rest of the lane falling away out of focus behind it.",

  'lane53.locate':
    "A human hand lowers a flat strip of electronic component carrier tape "
    "onto a narrow feeder lane, carefully aligning one of the round "
    "sprocket holes along the edge of the strip over a small upright metal "
    "pin. Close three-quarter view, the moment just before the hole drops "
    "over the pin.",

  'lane53.film':
    "Two human fingers peel a clear transparent cover film back from a "
    "strip of electronic component carrier tape, pulling it low and flat "
    "along the strip rather than upward. Tiny black surface-mount "
    "components are revealed sitting in the open pockets beneath. "
    "Close-up, the peeled film catching the light.",
}


def main(argv):
    force = '--force' in argv
    want = [a for a in argv[1:] if not a.startswith('--')]
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    todo = [k for k in sorted(PANELS) if not want or k in want]
    unknown = [w for w in want if w not in PANELS]
    if unknown:
        raise SystemExit('no such panel: %s' % ', '.join(unknown))

    gen_image.STYLE = COMIC_STYLE
    made, skipped = [], []
    for pid in todo:
        prompt = PANELS[pid]
        assert_no_ui(pid, prompt)
        dst = os.path.join(OUT, pid.replace('.', '_') + '.png')
        if os.path.exists(dst) and not force:
            skipped.append(pid)
            continue
        print('drawing %-16s -> %s' % (pid, os.path.basename(dst)))
        gen_image.generate(prompt, dst, aspect='16:9')
        made.append(pid)
    print('\ndrew %d, already had %d' % (len(made), len(skipped)))
    if skipped:
        print('  had: %s' % ', '.join(skipped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
