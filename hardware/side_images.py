"""A picture for every scene that is otherwise only words.

Robert's instruction, 2026-12-04: "I need images everywhere you have words.
I need both." A checklist or a table alone reads fine on paper and badly at
a bench, where the operator is matching the film against the thing in front
of them.

This maps a step id to the picture that belongs beside it. It lives apart
from `make_machine.py` and `make_benchpack.py` deliberately: those two hold
the WORDS, which are reviewed for accuracy, and mixing a presentation
decision into them makes both harder to check. Nothing here changes what the
film says.

Choosing rules, in order:
  1. Robert's own photographs of serial 249
  2. The factory manual's figures
  3. Real operating frames
  4. Generated illustrations - generic bench actions only, never a user
     interface, and always chipped ILLUSTRATION on the frame

A step that already carries its own `img` is untouched.
"""
import os

HW = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HW, 'media', 'manual', 'fig')
PHOTO = os.path.join(HW, 'media', 'photos')
FRAME = os.path.join(HW, 'media', 'frames')
GEN = os.path.join(HW, 'media', 'gen')

MANUAL = 'NeoDen YY1 User Manual V1.0'
OWN = 'Delia Distributing, serial 249'


def _f(n):
    return os.path.join(FIG, n)


def _p(n):
    return os.path.join(PHOTO, n)


def _r(n):
    return os.path.join(FRAME, n)


def _g(n):
    return os.path.join(GEN, n)


# step id -> (path, on-frame credit, is_generated)
SIDE = {
    # ---- machine ----
    'm01_05': (_p('YY1_prepower_01_center_deck_clear.jpg'), OWN, False),
    'm02_01': (_f('p07_x51.jpeg'), MANUAL + ', fig. 2', False),
    'm02_03': (_g('g_sdcard.png'), 'illustration', True),
    'm03_02': (_r('or_06_manual_full.jpg'), 'NeoDen\'s machine, from their video', False),
    'm04_02': (_f('p18_x90.jpeg'), MANUAL + ', fig. 3.5.1', False),
    'm05_01': (_f('p20_x97.jpeg'), MANUAL + ', fig. 3.5.2', False),
    'm06_01': (_r('nz_01_station.jpg'), 'NeoDen\'s machine, from their video', False),
    'm08_01': (_p('YY1_prepower_04_gantry_clearance_lowangle.jpg'), OWN, False),
    'm08_02': (_f('p36_x213.jpeg'), MANUAL + ', fig. 5.2', False),

    # ---- the board ----
    's01_01': (_p('YY1_prepower_03_left_feeders_nozzle_station.jpg'), OWN, False),
    's01_03': (_r('ph_02_manual_test.jpg'), 'NeoDen\'s machine, from their video', False),
    's01_04': (_f('p27_x138.jpeg'), MANUAL + ', fig. 4.4', False),
    's01_05': (_g('g_load_lane.png'), 'illustration', True),
    # NOTE: benchpack step ids are POSITIONAL (make_benchpack assigns
    # f'{sid}_{i:02d}'), so cutting a step re-keys every step after it
    # in that sheet. The nozzle-count scene was cut 2026-12-04, which
    # moved the table from s02_02 to s02_01.
    's02_01': (_r('nz_02_change.jpg'), 'NeoDen\'s machine, from their video', False),
    's03_01': (_f('p22_x105.jpeg'), MANUAL + ', fig. 3.5.3', False),
    's04_01': (_g('g_print_bed.png'), 'illustration', True),
    's04_03': (_p('YY1_prepower_02_pcb_holder_origin_right.jpg'), OWN, False),
    's04_05': (_r('pv_01_step_button.jpg'), 'NeoDen\'s machine, from their video', False),
    's05_01': (_g('g_hotplate.png'), 'illustration', True),
    's05_03': (_g('g_hotplate.png'), 'illustration', True),
    's06_01': (_g('g_hotplate.png'), 'illustration', True),
    's06_02': (_g('g_tweezers_check.png'), 'illustration', True),
    's07_01': (_g('g_tweezers_check.png'), 'illustration', True),
    's07_02': (_g('g_tweezers_check.png'), 'illustration', True),

    # ---- generated for the assembly and flight steps, which were never
    #      photographed. Hand actions only; nothing with a screen on it.
    's08_01': (_g('g_assembly.png'), 'illustration', True),
    's08_02': (_g('g_motor_wires.png'), 'illustration', True),
    's08_03': (_g('g_usb_flash.png'), 'illustration', True),
    's09_01': (_g('g_props_off.png'), 'illustration', True),
    's09_02': (_g('g_props_off.png'), 'illustration', True),
    's09_03': (_g('g_tether.png'), 'illustration', True),
}


def apply(step):
    """Attach a side picture to a words-only step, in place."""
    if step.get('img'):
        return False
    hit = SIDE.get(step['id'])
    if not hit:
        return False
    path, credit, generated = hit
    if not os.path.exists(path):
        return False
    step['img'] = path
    step.setdefault('source', credit)
    if generated:
        step['illustration'] = True
    return True


def missing():
    """Which mapped pictures do not exist on disk yet."""
    return sorted({p for p, _, _ in SIDE.values() if not os.path.exists(p)})
