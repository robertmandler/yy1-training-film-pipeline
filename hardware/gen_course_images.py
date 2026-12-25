"""Generate the bench stills that modules 2, 3 and 10 have no photograph for.

Each entry names a generic hand action at a bench. None of them contains a
user interface: machine screens always come from real footage. Where the
subject is a piece of Robert's own tooling, his photograph goes in as a
reference image so the generated frame shows HIS printed feeders rather than
a generic one.
"""
import os
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
from gen_image import generate

OUT = os.path.join(HW, 'media', 'gen')
PHOTO = os.path.join(HW, 'media', 'photos')
FEEDERS = os.path.join(PHOTO, 'YY1_prepower_03_left_feeders_nozzle_station.jpg')
DECK = os.path.join(PHOTO, 'YY1_prepower_02_pcb_holder_origin_right.jpg')

JOBS = [
 ('g_print_bed',
  "Freshly 3D printed dark grey matte PLA parts cooling on the textured PEI "
  "build plate of a desktop printer: three long narrow rectangular blocks, "
  "each with a row of evenly spaced square slots machined along its length. "
  "The plate still sits in the printer. Looking down at a shallow angle.",
  []),

 ('g_cut_strip',
  "A person's hands at an electronics bench cutting a short length of 8 mm "
  "wide paper SMD component tape with small flush cutters. The tape has "
  "regular square pockets holding tiny black rectangular chip components, "
  "sprocket holes along one edge and a translucent cover tape along the "
  "other. A steel rule lies beside it on a light grey ESD mat.",
  []),

 ('g_load_lane',
  "A person's fingers lowering a short cut length of 8 mm paper SMD component "
  "tape into one slot of a long dark grey 3D printed multi-lane feeder block "
  "like the one in the reference image. The visible layer lines of the "
  "printed block and its row of evenly spaced slots should match the "
  "reference. Close-up, looking down at a shallow angle.",
  [FEEDERS]),

 ('g_peel_tape',
  "Close-up of a person's fingers peeling the translucent cover tape back "
  "from a short length of 8 mm paper SMD component tape, exposing the tiny "
  "black chip components sitting in their pockets. The peeled film curls "
  "away to one side. Light grey ESD mat beneath.",
  []),

 ('g_sdcard',
  "A person's fingers inserting a small SD memory card into a card slot on "
  "the side of a cream coloured desktop industrial machine. Close-up on the "
  "slot and the card, the machine's moulded casing filling the background. "
  "No text or labels anywhere.",
  []),

 ('g_paste_squeegee',
  "A person's hands drawing a metal squeegee blade at a shallow angle across "
  "a thin stainless steel stencil laid over a small green printed circuit "
  "board, spreading grey solder paste. The board is held in a flat jig. "
  "Looking down at a low oblique angle, close-up.",
  []),

 ('g_hotplate',
  "A small green printed circuit board with tiny surface mount components "
  "sitting on the flat black anodised surface of a benchtop reflow hot "
  "plate. A thin thermocouple wire rests on the plate beside the board. "
  "Faint shimmer of heat. Close-up at a low angle.",
  []),

 ('g_tweezers_check',
  "A person's hand holding fine curved stainless tweezers, nudging one tiny "
  "surface mount component on a small green printed circuit board densely "
  "populated with chip parts. Extreme close-up, very shallow depth of field.",
  []),
]


def main():
    want = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    for name, prompt, refs in JOBS:
        if want and name not in want:
            continue
        dst = os.path.join(OUT, name + '.png')
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            print('  have', name)
            continue
        try:
            generate(prompt, dst, refs, aspect='16:9')
        except SystemExit as e:
            print('  FAILED', name, '--', e)


if __name__ == '__main__':
    main()
