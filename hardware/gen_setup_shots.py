"""Action shots for the SETUP MAP steps - carriers, magnetic tape, strip lanes.

Added 2026-12-08, when the physical layout went into the film. The 48-step
procedure taught the procedure; it did not teach WHERE each piece goes, so
SETUP_MAP.md became steps and these are the pictures for them.

Nothing here has a real photograph: Robert has the blue printed carriers and
the A+B magnetic tape in hand but has not shot them, and standing requirement
6 is that the imagery gets generated rather than handed back to him as
homework.

Same rule as gen_steps.py, which this uses: HANDS AND HARDWARE ONLY. No
screens. gen_steps.assert_no_ui enforces it on every prompt below.

    py gen_setup_shots.py                 all of them, skipping any that exist
    py gen_setup_shots.py magnet_fit      just one
    py gen_setup_shots.py --force         regenerate
"""
import os
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)

import gen_steps as GS

# The blue carrier is 3D printed PLA, bright blue, with a recessed pocket and
# finger notches - said explicitly in every prompt, because a generic "board
# holder" comes back as a machined aluminium jig and he owns neither.
CARRIER = ("a bright blue 3D printed PLA circuit board carrier, a flat "
           "rectangular plate with a shallow recessed pocket sized for a "
           "small green circuit board and finger notches cut into the "
           "pocket edges, ")

ACTIONS = [
    ('carrier_pair',
     "Two of " + CARRIER + "lying side by side on the workbench, one "
     "holding a small green circuit board in its pocket and one empty, "
     "three quarter view, macro."),

    ('magnet_fit',
     "Gloved fingers pressing one single narrow strip of flexible magnetic "
     "tape onto the flat underside of " + CARRIER + "the adhesive backing "
     "paper peeled half away and curling, the carrier upside down on the "
     "bench, extreme macro."),

    ('shove_test',
     "A gloved thumb pushing hard sideways against the edge of " + CARRIER +
     "which is held down on the bare steel bed of the machine, testing "
     "whether it slides under hand pressure, low angle macro."),

    ('carrier_stack',
     "Extreme macro side-on view at bed level of " + CARRIER + "sitting on "
     "the steel machine bed with one thin dark magnetic strip visible "
     "sandwiched underneath it, and a small green circuit board resting in "
     "the pocket above, the layers clearly separated."),

    ('lift_out',
     "Gloved hands lifting a small green populated circuit board up out of "
     "the pocket of " + CARRIER + "gripping it only by its edges with fine "
     "tweezers at the finger notches, components facing up, macro."),

    ('strip_load',
     "Gloved fingertips hooking the sprocket hole at the end of a short cut "
     "strip of component tape onto the fine front needle of a black strip "
     "feeder in the machine's right hand feeder tray, extreme macro."),

    ('strip_film',
     "Gloved fingers carefully peeling the clear cover film back off a short "
     "cut strip of component tape seated in a black strip feeder, extreme "
     "macro, tiny components visible in their pockets underneath."),

    ('strip_tray',
     "Looking down onto the strip feeder tray at the FRONT CENTRE of the "
     "machine's deck, between the left and right tape feeder banks, holding "
     "nine short cut strips of component tape side by side in adjacent black "
     "lanes, every strip pulled flat and tensioned, wide overhead view."),

    ('strip_sot23',
     "Extreme macro of a short length of embossed clear plastic component "
     "tape holding four tiny three legged black transistors in its pockets, "
     "seated in a black strip feeder lane and pulled tight."),

    ('strip_qfn',
     "Extreme macro of one small square black chip with no visible legs "
     "sitting in a single pocket of a short strip of embossed plastic tape "
     "in a black strip feeder lane, fine gloved tweezers resting beside it."),

    ('strip_led',
     "Extreme macro of three short strips of paper component tape in "
     "adjacent black strip feeder lanes, each holding tiny rectangular "
     "surface mount light emitting diodes in its pockets, white in one and "
     "red in another."),
]


def build(only=None, force=False):
    made, failed = [], []
    for tag, action in ACTIONS:
        if only and tag not in only:
            continue
        try:
            p = GS.make(tag, action, force=force)
            kb = os.path.getsize(p) / 1024.0
            print('  %-14s %7.0f KB' % (tag, kb))
            made.append((tag, p))
        except Exception as e:
            print('  %-14s FAILED  %s' % (tag, str(e)[:140]))
            failed.append(tag)
    return made, failed


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    made, failed = build(set(args) or None, force='--force' in sys.argv)
    print('')
    print('%d made, %d failed -> %s' % (len(made), len(failed), GS.OUT))
    if failed:
        print('failed:', ' '.join(failed))
        sys.exit(1)
