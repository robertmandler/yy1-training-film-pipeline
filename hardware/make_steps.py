"""The do-along procedure: one numbered run, bare machine to first flight.

Robert, 2026-12-04: "I need it step by step... so I can watch the video and
do all of the work as your training video." Approved from the 6-step
prototype: "oh my god this is so great."

SHAPE OF A STEP
    n / TOTAL   continuous across the whole film, so he can say "I am on 23"
    action      ONE imperative. Not two.
    detail      where / how, optional
    expect      how he knows it worked. On every step. This is what makes it
                a procedure instead of a list of orders.
    warn        only where getting it wrong costs a board or a finger
    hold        seconds of silence afterwards, to actually do the thing

HOLDS ARE NOT DECORATIVE. 2-3 s suits pressing a button. Squeegeeing paste,
hand soldering twenty parts and curing glue do not fit in 3 s, so those
steps say so on screen and hold far longer. A step that cannot be done
inside its hold tells the operator to pause.

SOURCES, in order: Robert's photos of serial 249, the factory manual
(cited on frame), real operating frames, then generated action shots from
gen_steps.py / gen_setup_shots.py. Screens are NEVER generated.

2026-12-08 - THE SETUP MAP IS NOW IN THE FILM
---------------------------------------------
The 48-step version taught the procedure but not the physical layout: which
lane, which nozzle, which carrier. Robert has the printed carriers and the
magnetic tape in hand, so that is the part he is actually doing next.
SETUP_MAP.md (verified against BENCH_PACK sheet 1 and the factory manual)
is now steps, not a separate sheet he has to look away at.

Added: the deck orientation (2), the whole carrier and magnetic-tape block
(16-20), lane-by-lane loading of all twelve feeders with part, quantity and
nozzle spoken for each (21-34), explicit nozzle placement - CN100 on the
head, CN220 in the station with a slot deliberately empty (41-44), and
lifting the board out of the PLA carrier before any heat (56).

The CN140 is NOT fitted. It is the SOT-23 nozzle and the only SOT-23 parts
on this board are Q1-Q4, which live on side two and are soldered by hand in
part 9. Loading it into the station implied a nozzle change that the top
job never performs.

ORDER CHANGED ON PURPOSE. The carrier block sits BEFORE the height work, not
with the paste. SETUP_MAP 8 says measure pick and place heights after the
magnetic tape is fitted, never before; putting the carrier first makes that
rule true by construction instead of relying on a warning the operator reads
twenty steps too late.

THE NUMBERING TRAP
------------------
S() numbers steps from their POSITION in the list, but the spoken number is
hand-written into the narration ("Step twenty three."). Insert a step and
every later narration silently disagrees with its own caption. audit() now
reads the spoken number back out of the narration and fails on a mismatch,
so this can never ship wrong again.
"""
import os
import re

HW = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HW, 'media', 'manual', 'fig')
PHOTO = os.path.join(HW, 'media', 'photos')
FRAME = os.path.join(HW, 'media', 'frames')
GEN = os.path.join(HW, 'media', 'gen')
GSTEP = os.path.join(GEN, 'steps')

MANUAL = 'NeoDen YY1 User Manual V1.0'
OWN = 'Delia Distributing, serial 249'
PACK = 'ESP-FLY bench pack'
MAP = 'ESP-FLY setup map'


def _f(n):
    return os.path.join(FIG, n)


def _p(n):
    return os.path.join(PHOTO, n)


def _r(n):
    return os.path.join(FRAME, n)


def _g(n):
    return os.path.join(GEN, n)


def _s(n):
    return os.path.join(GSTEP, 'st_%s.png' % n)


TOTAL = 69

# Shorthand so a step reads as data, not as a wall of dict syntax.
_N = [0]


def S(kicker, action, narration, detail=None, expect=None, warn=None,
      img=None, source=None, cite=None, hold=2.5, illustration=False):
    _N[0] += 1
    d = {'id': 'p%02d' % _N[0], 'kind': 'step', 'n': _N[0], 'total': TOTAL,
         'kicker': kicker, 'title': action, 'action': action,
         'narration': narration, 'hold': hold,
         'cite': cite or 'Procedure'}
    if detail:
        d['detail'] = detail
    if expect:
        d['expect'] = expect
    if warn:
        d['warn'] = warn
    if img:
        d['img'] = img
    # DO NOT LABEL IT TWICE, 2026-12-10.
    #
    # 37 of the 40 badged scenes passed source='illustration' as well as
    # illustration=True, and Chrome.jsx draws both: a yellow ILLUSTRATION chip
    # AND, right beside it, the grey source line reading the same word. So the
    # frame announced "illustration" twice.
    #
    # That is probably part of why Robert said the film looks like drawings.
    # Several of those pictures are photoreal - gloved hands, a real bench,
    # the board with USB plugged in - and the thing drawing the eye to them
    # was a doubled label, not the artwork.
    #
    # The BADGE stays. It is an honest provenance mark and dropping it is
    # Robert's call, not a tidy-up. What goes is the duplicate: a source line
    # that only restates the badge carries no information.
    if source and not (illustration
                       and source.strip().lower() == 'illustration'):
        d['source'] = source
    if illustration:
        d['illustration'] = True
    return d


# =====================================================================
# PART 1  The machine, cold start            steps 1-9
# =====================================================================
PART1 = [
    # Robert, 2026-12-10: "you must visually show me what is going to be
    # done to build the esp-fly board." The film opened by telling a
    # first-time viewer to clear a deck without ever showing them the thing
    # they were building, or saying how much of it the machine does. This
    # scene is drawn from the board's own gerber outline and the designer's
    # CPL - every part is in its real place, at its real size.
    dict(kind='shot', id='p00_board',
         kicker='What you are building',
         title='Your board: 18 by machine, 21 by hand.',
         contain=True,
         narration=(
             "Before anything else, here is the thing you are building. The "
             "E S P fly is a board seventeen point seven five millimetres by "
             "twenty one. It is smaller than a postage stamp and it carries "
             "thirty nine parts. Eighteen of them go on the top side, on the "
             "left here, and those are the ones the machine places for you. "
             "Twenty one go on the bottom, on the right, and every single "
             "one of those you solder by hand, because the bottom side "
             "cannot go through reflow without the top side falling off. "
             "The colours are the whole difficulty of this board. Grey is a "
             "resistor or a capacitor: symmetric, and you could not fit one "
             "wrong if you tried. Orange goes in backwards and still looks "
             "perfect, and those are the ones that cost you an evening. The "
             "big orange square on the top side is U one, the inertial unit, "
             "and it is the reason you are using a machine at all. The "
             "dashed box on the bottom is J one, the battery connector: "
             "through hole, so no machine on earth can place it, and it is "
             "the last thing you will solder. Now the part that matters "
             "today. Your machine has nothing loaded, nothing fed and "
             "nothing calibrated, and your bench has nothing placed. That is "
             "exactly where this film starts."),
         img=os.path.join(HW, 'renders', 'fig_board_map.png'),
         source='Drawn from the board gerber and the designer CPL',
         cite='gerbers/imu-plus-motor-driver-2-edge_cuts.gbr',
         hold=4.0),

    # Not a numbered step. The film used to open on "clear the deck", which
    # assumes a bench that is already stocked: printed carriers, a written
    # SD card, sorted parts. SETUP_PLAN stage 0 lists all of it and the film
    # never did, so a first-time viewer could get nine steps in before
    # discovering they could not continue. Non-step scenes carry no number,
    # so this adds nothing to renumber.
    dict(kind='check', id='p01_before',
         kicker='Before you start',
         title='Six things that must already exist',
         items=[
             'Board carrier, jig plate and jig clamp, printed in PLA',
             'Strip feeder trays printed: 4 embossed, 8 flat',
             'Bench pack printed on paper. You write on it.',
             'Parts in twelve labelled bags, one per feeder',
             '!YY1_TOP.csv and YY1_BOTTOM.csv on the SD card',
             '!The SD card is the only way in. No USB, no wifi.',
         ],
         note='All of this is stage 0 of SETUP_PLAN.md, done at a table, '
              'not at the machine.',
         narration=(
             "Before step one, a short list, because everything after this "
             "assumes a bench that is already stocked. You need three "
             "printed P L A parts: the board carrier, and the two halves of "
             "the stencil jig. You need the strip feeder trays printed, "
             "four embossed and eight flat. You need the bench pack on "
             "paper, because you write measured numbers onto it as you go "
             "and they are different for every machine. You need the parts "
             "sorted into twelve labelled bags, one per feeder number, done "
             "at a table rather than leaning over the machine. And you need "
             "both C S V files written to the S D card. That last one "
             "matters more than it sounds. The S D card is the only way "
             "into this machine. There is no U S B, no ethernet and no "
             "wifi. If the file is not on the card, it does not exist."),
         img=_p('NeoDen_YY1_deck_prepower.jpg'), source=OWN,
         cite='SETUP_PLAN.md stage 0', hold=4.0),

    S('Before power', 'Clear the deck and close the cover.',
      "Step one. Clear the deck and close the cover. Nothing under the "
      "gantry at all. Not a reel, not a tool, not your hand. If you have had "
      "fingers on the X or Y rails, wipe them dry. You are looking for an "
      "empty bed with the cover down.",
      detail='Nothing under the gantry. Wipe the X and Y rails dry.',
      expect='An empty bed, cover down.',
      warn='The gantry does not stop for obstructions.',
      img=_p('YY1_prepower_01_center_deck_clear.jpg'), source=OWN,
      cite='Manual, Cautions 1-5', hold=3.0),

    # WRONG, marked 24 Dec 2026 - narration left as recorded, as with steps 23-25.
    # This step says the strip feeder tray is on the RIGHT HAND SIDE. It is not:
    # lanes 53-62 sit at the FRONT CENTRE of the deck, just in front of the ORIGIN
    # plate (the blue channelled tray). Manual page 24 item 2, and Robert's own
    # photo media/photos/NeoDen_YY1_deck_prepower.jpg. The grey part at the front
    # right is the STICK FEEDER, manual item 8, which is what this confused it with.
    # Corrected in SETUP_MAP.md and MACHINE_GEOMETRY.md. Do not rebuild from this
    # file without rewriting this step.
    S('The deck', 'Learn the deck, left to right.',
      "Step two. Before you power anything, learn where things live, because "
      "every instruction from here on names a place. Left hand feeder bank, "
      "tape lanes one and two. Front left, the cream nozzle station, three "
      "slots numbered one, two and three. Centre, the arrow origin plate, "
      "and your board carrier sits against it. Right hand side, the strip "
      "feeder tray, lanes fifty three to sixty two. And the trash tray, "
      "whose arrow points up when it is in correctly.",
      detail='Tape lanes 1-2 left. Nozzle station front left, slots 1 2 3. '
             'Carrier centre on the arrow ORIGIN plate. Strip tray right, '
             '53-62.',
      expect='You able to point at all five without looking them up.',
      warn='The trash tray arrow points UP when installed.',
      img=_p('NeoDen_YY1_deck_prepower.jpg'), source=OWN,
      cite=MAP + ', section 1', hold=6.0),

    S('Power', 'Press the power button and let it finish homing.',
      "Step three. Press the power button on the right hand side, then leave "
      "it alone. The head travels to its home corner and stops. That is the "
      "machine finding out where it is. Do not touch anything until it "
      "settles.",
      detail='Right hand side, below the SD card slot.',
      expect='The head travels to its home corner and stops, then the Home '
             'screen.',
      warn='Interrupting the home move loses the origin.',
      img=_s('power'), source='illustration', cite='Operating sequence',
      hold=4.0, illustration=True),

    S('Home screen', 'Check your files are listed on the left.',
      "Step four. Look at the left hand side of the Home screen. That list "
      "is read straight off the SD card. You should see your file names "
      "there. If the list is empty the card is not seated. Reseat it. It is "
      "almost always the card.",
      detail='That list is read straight off the SD card.',
      expect='Your file names down the left side.',
      warn='An empty list means the card is not seated.',
      img=_f('p09_x58.jpeg'), source=MANUAL + ', fig. YY1-01',
      cite='Manual 3.1', hold=2.5),

    S('Manual Test', 'Press MANUAL TEST.',
      "Step five. Press Manual Test, on the right of the Home screen. You "
      "will come back here more than any other screen on this machine. You "
      "should be looking at two head panels, a column of green buttons down "
      "the left, and a Logical Coordinate readout top right.",
      detail='You will use this screen more than any other.',
      expect='Two head panels, green buttons left, Logical Coordinate '
             'readout top right.',
      img=_f('p14_x77.jpeg'), source=MANUAL + ', fig. 3.3',
      cite='Manual 3.3', hold=2.5),

    S('Manual Test', 'Press VACUUM PUMP, then AIR VALVE 1.',
      "Step six. Press Vacuum Pump, and then Air Valve one. In that order, "
      "because testing a valve with the pump off tells you nothing at all. "
      "You should hear the pump run and hear the valve click.",
      detail='Pump first. A valve tested with the pump off tells you '
             'nothing.',
      expect='The pump audibly runs. The valve clicks.',
      img=_r('or_06_manual_full.jpg'),
      source='Mia Chen, "NeoDen YY1 Reset PCB origin" - their machine, not yours; your numbers will differ',
      cite='Manual 3.3, item 1', hold=3.0),

    S('Manual Test', 'Press UP-LOOKING, then DOWN-LOOKING.',
      "Step seven. Press Up-looking, then Down-looking. Each takes a "
      "photograph and puts it on the screen. You should get a picture from "
      "both. If either comes back black, stop here and fix it, because this "
      "machine places by camera and a blind camera places nothing "
      "correctly.",
      expect='A picture appears for each.',
      warn='A blind camera places nothing correctly. Stop and fix it.',
      img=_f('p14_x77.jpeg'), source=MANUAL + ', fig. 3.3',
      cite='Manual 3.3, item 6', hold=3.0),

    S('Manual Test', 'Press PEELER L, PEELER R, and NEEDLE.',
      "Step eight. Press Peeler left, Peeler right, and Needle. The peelers "
      "should turn. The needle should drop and spring back cleanly. A "
      "needle that sticks will mis-feed tape all day and you will blame the "
      "feeder.",
      expect='Both peelers turn. The needle drops and springs back cleanly.',
      warn='A sticking needle mis-feeds tape and looks like a feeder fault.',
      img=_r('or_06_manual_full.jpg'),
      source='Mia Chen, "NeoDen YY1 Reset PCB origin" - their machine, not yours; your numbers will differ',
      cite='Manual 3.3, items 2-3', hold=3.0),

    S('Manual Test', 'Jog head 1 with the arrows and watch the coordinate.',
      "Step nine. Use the arrow pad on the right to jog head one around, "
      "and watch the Logical Coordinate readout change as it moves. That "
      "readout is how you will teach the board origin later, so get used to "
      "reading it now. The round button in the middle changes jog speed.",
      detail='The round centre button changes jog speed.',
      expect='The Logical Coordinate numbers change as the head moves.',
      img=_r('or_03_logical_coord.jpg'),
      source='Mia Chen, "NeoDen YY1 Reset PCB origin" - their machine, not yours; your numbers will differ',
      cite='Manual 3.3, item 8', hold=4.0),
]

# =====================================================================
# PART 2  Calibration, in the only order that works   steps 10-15
# =====================================================================
PART2 = [
    S('Calibration', 'Open PARAMETERS and enter 2022.',
      "Step ten. Back to Home, then Parameters. The password is the "
      "machine's year version, so two zero two two. It is not security. It "
      "is there to stop you opening this page by accident, and the manual "
      "says so.",
      detail="The password is the machine's year version.",
      expect='The parameters page, with speed, threshold and origin values.',
      warn='A wrong value here does not error. It quietly makes every board '
           'worse.',
      img=_f('p18_x90.jpeg'), source=MANUAL + ', fig. 3.5.1',
      cite='Manual 3.5', hold=3.0),

    S('Calibration', 'Write down every value on this page before you touch it.',
      "Step eleven. Before you change a single number, write down what is "
      "there. Origin sixty nine point five three, eighty one point six "
      "five. Nozzle height datum twenty. Nozzle station thirty five point "
      "eight five, seven point one seven. Password two zero two two. Write "
      "them somewhere that is not this machine.",
      detail='Serial 249 as found: origin 69.53 / 81.65, datum 20.00, '
             'station 35.85 / 7.17.',
      expect='A written note you can restore from.',
      warn='The only thing worse than a wrong parameter is a wrong '
           'parameter you cannot undo.',
      img=_r('ph_04_parameters.jpg'),
      source='Mia Chen, "NeoDen YY1 Pick height Setting" - their machine. This screen reads 70.73 / 77.20; serial 249 reads 69.53 / 81.65',
      cite='Measured on serial 249', hold=6.0),

    S('Calibration', 'Run head and needle calibration.',
      "Step twelve. From the Parameters page, run head and needle "
      "calibration. There is a bag of black paper in the accessory box for "
      "this, and its only job is to take a visible mark. Follow the "
      "on-screen steps all the way to the end.",
      detail='Black paper from the accessory box. Any paper that leaves a '
             'mark will do.',
      expect='The machine prints marks and accepts them, step by step, to '
             'completion.',
      warn='Stopping halfway leaves the machine part calibrated, which is '
           'worse than not starting.',
      img=_f('p19_x94.jpeg'), source=MANUAL + ', fig. 3.5.2',
      cite='Manual 3.5.2', hold=8.0),

    S('Calibration', 'Run up-looking camera calibration.',
      "Step thirteen. Now the up-looking camera. This is the camera that "
      "checks a part after it is picked and before it is placed, so its "
      "centre has to be true. Same pattern as the last one. Guided on "
      "screen, step by step, to the end.",
      expect='The guided sequence completes and the camera centre is set.',
      img=_f('p21_x101.jpeg'), source=MANUAL + ', fig. 3.5.3',
      cite='Manual 3.5.3', hold=8.0),

    S('Calibration', 'Set the nozzle station position.',
      "Step fourteen. Set the nozzle station position. The station is the "
      "cream block front left, with three slots. It holds the nozzles the "
      "head is not carrying, so the machine can change nozzle part way "
      "through a run without stopping for you.",
      detail='Front left. Three slots, numbered 1, 2 and 3 on the block.',
      expect='The head finds each station slot squarely.',
      warn='Set a nozzle into an occupied slot and you drive a nozzle into '
           'a nozzle. Both break.',
      img=_r('nz_01_station.jpg'),
      source='NeoDen, "YY1 Nozzle change Setting" - their machine, not yours; your numbers will differ',
      cite='Manual 4.5.2', hold=5.0),

    S('Calibration', 'Understand the order before you go further.',
      "Step fifteen. The order matters and it is not a preference. Head and "
      "needle first. Then the up-looking camera. Then the nozzle station. "
      "Then the board carrier, with its magnetic tape already fitted. Then "
      "pick height per feeder. Then place height. Each one assumes the one "
      "above it is already true, so doing them out of order means "
      "calibrating against something still wrong. The carrier is in that "
      "list on purpose, and it is next.",
      detail='Head and needle, camera, station, carrier and tape, pick '
             'height, place height.',
      expect='Three done. The carrier next, then the heights.',
      warn='The tape changes the height of everything sitting on it. Fit it '
           'before you measure, not after.',
      img=_f('p20_x97.jpeg'), source=MANUAL + ', fig. 3.5.2',
      cite='Manual 3.5.2, 3.5.3', hold=3.0),
]

# =====================================================================
# PART 3  The board carrier                  steps 16-20
#
# NEW 2026-12-08. Sits here, before the heights, because SETUP_MAP 8 says
# measure after the tape is fitted and never before. Putting it here makes
# that true by following the film in order.
# =====================================================================
PART3 = [
    # CORRECTED 10 Dec 2026. This step used to open "You printed two blue
    # carriers and they are not interchangeable" and told the viewer to put
    # the second one out of reach. There is no second one.
    # board_carrier.scad emits ONE plate: `part` takes only "carrier" or
    # "clamp" (a stencil clamp bar), there is one STL, and lines 96-99
    # engrave BOTH strings on the SAME plate, on opposite edges. The two
    # labels are two instructions about one object, and they were read as
    # the names of two objects. Following the old step literally made the
    # viewer hunt for a part that does not exist, and then put away the only
    # fixture they own. The picture was an illustration OF TWO CARRIERS,
    # which is why nobody caught it by watching; it is now a render of the
    # actual part with both labels legible on one plate.
    S('The carrier', 'One carrier. Two labels. Read both.',
      "Step sixteen. One carrier, and it carries two labels. Read them "
      "both, because they have been mistaken for the names of two different "
      "parts. One edge says paste and place. The other edge says not for "
      "reflow. Those are not two carriers. They are two instructions about "
      "the same piece of plastic. This is the thing you paste and place on, "
      "and this is the thing that must never be heated. You printed one, "
      "and one is all you need, so if you are hunting the bench for a "
      "second, stop. It is P L A. It never goes near the hot plate, the "
      "oven or a heat gun, at any point, for any reason.",
      detail='ONE carrier, two labels. Both are instructions, not names.',
      expect='One carrier in front of you, both labels found.',
      warn='It is PLA. Heat it and it melts, with your board in it.',
      img=os.path.join(HW, 'renders', 'board_carrier_labels.png'),
      source='CAD render of hardware/board_carrier.scad',
      cite=MAP + ', section 4  |  board_carrier.scad',
      hold=5.0, illustration=True),

    S('The carrier', 'Stick ONE magnetic strip to the underside.',
      "Step seventeen. One strip. Not two. Adhesive face onto the blue "
      "plastic, magnet face outward so it meets the steel deck. Your tape is "
      "an A and B matched pair, red and blue, and a single strip on bare "
      "steel grips less well than ordinary magnetic tape would, because its "
      "poles are tuned to grip its partner strip. More of the flux closes "
      "inside the strip instead of reaching your deck. Press it down along "
      "its whole length.",
      detail='Adhesive to the blue plastic. Magnet face to the steel deck. '
             'One strip, single layer, about 1.5 mm.',
      expect='One strip bonded flat along the underside, no bubbles.',
      img=_s('magnet_fit'), source='illustration',
      cite=MAP + ', section 8', hold=12.0, illustration=True),

    S('The carrier', 'Shove it sideways with your thumb, hard.',
      "Step eighteen. Test it before you trust it. Put the carrier down on "
      "the deck and shove it sideways with your thumb, hard. Magnetic "
      "friction resists lift well and resists shear badly. If it moves under "
      "your hand it will certainly move under gantry acceleration, and every "
      "part placed after that creep lands wrong. If the hold is weak, go to "
      "two parallel strips, or put the B strip on the deck and accept the "
      "extra millimetre and a half.",
      detail='If it moves under hand pressure it will move under gantry '
             'acceleration.',
      expect='The carrier stays put under a hard sideways push.',
      warn='Every part placed after a creep lands wrong.',
      img=_s('shove_test'), source='illustration',
      cite=MAP + ', section 8', hold=8.0, illustration=True),

    S('The carrier', 'Push it hard against the ORIGIN plate.',
      "Step nineteen. The carrier goes centre deck, registered against the "
      "arrow origin plate. Understand the division of labour here, because "
      "it is the thing people get wrong. The origin plate positions the "
      "carrier. The magnet only holds it down. The magnet is not locating "
      "anything at all. So push the carrier firmly against that plate every "
      "single run, not just this one.",
      detail='Centre deck, against the arrow ORIGIN plate. The plate '
             'positions it; the magnet only holds it down.',
      expect='The carrier flat on the deck and hard against the ORIGIN '
             'plate.',
      warn='The magnet does not locate anything. The plate does.',
      img=_p('YY1_prepower_02_pcb_holder_origin_right.jpg'), source=OWN,
      cite=MAP + ', sections 1 and 8', hold=6.0),

    S('The carrier', 'Do not measure a single height until the tape is on.',
      "Step twenty. Here is the rule that protects everything after it. The "
      "board sits two and a half millimetres above the bed in the carrier, "
      "and the magnetic strip adds about another one and a half underneath. "
      "A constant offset is harmless, but only if it is there when you "
      "measure. Pick height is read off the tape in the feeder lane, so the "
      "carrier does not move it. Place height is read off the board in the "
      "carrier, so the carrier moves it by the full thickness. Measure "
      "either one before the tape is fitted and you are working to a board "
      "that has since moved up.",
      detail='2.5 mm in the carrier, plus about 1.5 mm of tape. Pick height '
             'comes off the lane; place height comes off the board.',
      expect='Tape fitted and shove-tested, before any height is measured.',
      warn='Measure pick and place heights AFTER the tape. Never before.',
      img=_s('carrier_stack'), source='illustration',
      cite=MAP + ', sections 4 and 8', hold=6.0, illustration=True),
]

# =====================================================================
# PART 4  Loading the lanes                   steps 21-34
#
# Lane by lane, every one spoken with its part, quantity and nozzle, so the
# bench sheet is not needed. Verified against BENCH_PACK sheet 1.
# =====================================================================
PART4 = [
    S('Feeders', 'Know which lane numbers you are allowed to use.',
      "Step twenty one. Feeder numbers are fixed by type and you cannot move "
      "them. One to fifty two are tape reel feeders. Fifty three to eighty "
      "are flexible, which is where strip feeders live. Eighty one to "
      "ninety nine are bulk. This board uses two blocks. Two tape reels at "
      "one and two, and ten strip feeders at fifty three through sixty two. "
      "Ten of your twelve are strips, so that is where most of your setup "
      "time goes.",
      detail='1-52 tape, 53-80 flexible, 81-99 bulk. ESP-FLY uses 1, 2 and '
             '53-62.',
      expect='Two tape lanes at 1 and 2, ten strip lanes at 53 to 62.',
      img=_p('NeoDen_YY1_deck_feeders.jpg'), source=OWN,
      cite='Manual 3.4.1-3.4.3', hold=3.0),

    S('Lane 1', 'Load lane 1: 10 k 0805, nine of them.',
      "Step twenty two. Lane one, left hand bank, and it is a tape reel. Ten "
      "kilohm oh eight oh five resistors, nine of them, picked with the C N "
      "one hundred nozzle. Press the release to unlock the lane, seat the "
      "reel, and thread the tape forward under the sheet metal so it lies "
      "flat with no slack at all.",
      detail='Lane 1  -  10 kohm 0805  -  qty 9  -  CN100',
      expect='The reel seated in lane 1, tape flat, no slack.',
      img=_s('reel_load'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=12.0,
      illustration=True),

    # SUPERSEDED 22 Dec 2026, marked 24 Dec 2026. Checked against the job files:
    # the diodes D1-D4 are on REEL FEEDER 3, not strip lane 54. No live job file
    # uses lane 54 (only the superseded YY1_BOTTOM.csv does). Live feeders are
    # reels 1, 2, 3 and nine strip lanes: 53, 55, 56, 57, 58, 59, 60, 61, 62.
    # Current teaching is video/motion3d chapter 7. This file rebuilds the frozen
    # film only: do NOT rebuild from it without rewriting steps 23, 24 and 25.
    # This step says lane 2 is "the last reel you will touch" and that reels are
    # done. Wrong since 22 Dec: feeder 3 is a reel and comes after it.
    S('Lane 2', 'Load lane 2: 0.1 uF 0805, six of them.',
      "Step twenty three. Lane two, the other reel, and the last reel you "
      "will touch. Nought point one microfarad oh eight oh five capacitors, "
      "six of them, C N one hundred again. Same drill. Release, seat, thread "
      "it flat. That is both tape reels done, and everything from here is "
      "strips.",
      detail='Lane 2  -  0.1 uF 0805  -  qty 6  -  CN100',
      expect='Both reels seated. Lanes 1 and 2 finished.',
      img=_g('g_load_lane.png'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=12.0,
      illustration=True),

    # SUPERSEDED 22 Dec 2026, marked 24 Dec 2026. Checked against the job files:
    # the diodes D1-D4 are on REEL FEEDER 3, not strip lane 54. No live job file
    # uses lane 54 (only the superseded YY1_BOTTOM.csv does). Live feeders are
    # reels 1, 2, 3 and nine strip lanes: 53, 55, 56, 57, 58, 59, 60, 61, 62.
    # Current teaching is video/motion3d chapter 7. This file rebuilds the frozen
    # film only: do NOT rebuild from it without rewriting steps 23, 24 and 25.
    # This step says "all ten of them" of the strip lanes. Nine are live; the ten
    # counts lane 54.
    S('Lane 53', 'Load lane 53: 200 ohm 0805, two of them.',
      "Step twenty four. Now the strips, and this one teaches the method for "
      "all ten of them. Lane fifty three. Two hundred ohm oh eight oh five, "
      "two of them, C N one hundred. First, locate the strip so it cannot "
      "slide, and look at the lane to see how. If there is a pin at the "
      "front, that is the needle: drop one of the sprocket holes over it. "
      "If there is no pin, the lane is one you printed, so slide the strip "
      "in through the mouth until it stops against the ridge at the far "
      "end. Both do the same job, which is to put the parts back in the "
      "same place after you change a strip. "
      "Then tear the cover film back carefully. "
      "Then the Matrix row, and look at it before you type. The left box "
      "is Rows and the right box is Columns, which is the opposite way "
      "round to how it is usually said. Rows is the part count, which "
      "here is two. Columns is always one. Then set the pitch. Every "
      "strip from here is that same sequence.",
      detail='Lane 53  -  200 ohm 0805  -  qty 2  -  CN100.  Pin at the front: hole over the pin. No pin: slide to the far ridge. Film back, '
             'Matrix: left box Rows = qty, right box Columns = 1. Then pitch.',
      expect='The strip located so it cannot slide, film back, Rows 2 '
             'and Columns 1 entered.',
      warn='Plastic embossed tape slides more than paper. Tension it '
           'tighter.',
      # Was st_strip_load.png: a generated photograph of black-gloved hands
      # feeding a strip into a black feeder on a machine that is not a YY1,
      # with no cover film in it at all - on the step whose narration says
      # "Tear the cover film back carefully" and which announces that it is
      # teaching the method for all ten strips.
      # Replaced with CAD of the tray actually on the bench, showing where
      # the film sits (offset to the far edge, sprocket row left clear) and
      # what peeled back looks like.
      # The narration used to say only "hook the sprocket hole onto the
      # front needle". Manual p27 puts that needle on the NeoDen strip
      # tray; strip_feeder.scad has none, locating a strip instead with a
      # far-end stop ridge and an open mouth, so strips slide in rather
      # than hook on. Since this step announces that it teaches the method
      # for all ten strips, it now tells the operator to LOOK for a pin
      # rather than naming a tray - which is checkable in a second and
      # cannot be got wrong whichever tray is in their hand.
      img=_g('g_strip_load_cad.png'),
      source='strip_feeder.scad + bench_scene.scad  |  Manual p27',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=20.0,
      illustration=True),

    # SUPERSEDED 22 Dec 2026, marked 24 Dec 2026. Checked against the job files:
    # the diodes D1-D4 are on REEL FEEDER 3, not strip lane 54. No live job file
    # uses lane 54 (only the superseded YY1_BOTTOM.csv does). Live feeders are
    # reels 1, 2, 3 and nine strip lanes: 53, 55, 56, 57, 58, 59, 60, 61, 62.
    # Current teaching is video/motion3d chapter 7. This file rebuilds the frozen
    # film only: do NOT rebuild from it without rewriting steps 23, 24 and 25.
    # This whole step is superseded: the lane it loads is not used by any live job.
    # Its "hand solder side two in part nine" line is a SEPARATE open question,
    # pending Robert's SAC305 paste decision (00_CURRENT.md lines 10 and 47).
    S('Lane 54', 'Load lane 54: 1N4148WS diodes, four of them.',
      "Step twenty five. Lane fifty four. One N four one four eight W S "
      "diodes in a S O D three two three package, four of them, C N one "
      "hundred. Columns one, rows four. These are polarised, so they have a "
      "right way round, but the authority on which way they end up is the "
      "rotation column in your C P L file, not your eye on the strip. One "
      "thing to know as you load it: these four are bottom side parts. The "
      "machine will not pick them today. You hand solder side two in part "
      "nine, and the lane is simply where they live until then.",
      detail='Lane 54  -  1N4148WS SOD-323  -  qty 4  -  CN100  -  side two',
      expect='Lane 54 loaded, columns 1, rows 4.',
      img=_s('strip_film'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=16.0,
      illustration=True),

    S('Lane 55', 'Load lane 55: 0.01 uF 0805, two of them.',
      "Step twenty six. Lane fifty five. Nought point oh one microfarad oh "
      "eight oh five capacitors, two of them, C N one hundred. Columns one, "
      "rows two. Same sequence as the last one.",
      detail='Lane 55  -  0.01 uF 0805  -  qty 2  -  CN100',
      expect='Lane 55 loaded, columns 1, rows 2.',
      img=_g('g_cut_strip.png'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Lane 56', 'Load lane 56: 100 ohm 0805, two of them.',
      "Step twenty seven. Lane fifty six. One hundred ohm oh eight oh five, "
      "two of them, C N one hundred. Columns one, rows two. That is your "
      "second resistor value in this tray, and a two hundred ohm and a one "
      "hundred ohm look exactly the same sitting in the pocket. Read the "
      "label on the strip, not the part.",
      detail='Lane 56  -  100 ohm 0805  -  qty 2  -  CN100',
      expect='Lane 56 loaded, columns 1, rows 2.',
      warn='200 ohm and 100 ohm are indistinguishable in the pocket. Read '
           'the label.',
      img=_g('g_load_lane.png'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Lane 57', 'Load lane 57: SI2300 MOSFETs, four of them. CN140.',
      "Step twenty eight. Lane fifty seven, and this is one of the two odd "
      "ones on the whole board. S I two three zero zero MOSFETs in S O T "
      "twenty three, four of them. These do not use the C N one hundred. "
      "They are the only four parts that need the C N one forty. Columns "
      "one, rows four. This one is likely embossed plastic tape rather than "
      "paper, so tension it tighter than the four you have just done. These "
      "are bottom side parts too, so like the diodes they wait for the hand "
      "soldering in part nine. Write the C N one forty against the lane "
      "anyway. The day you do run a bottom side file, that note is the "
      "difference between four placed MOSFETs and four dropped ones.",
      detail='Lane 57  -  SI2300 SOT-23  -  qty 4  -  CN140  -  side two',
      expect='Lane 57 loaded, and CN140 written against it.',
      warn='NOT CN100. These are the only CN140 parts on the board.',
      img=_s('strip_sot23'), source='illustration',
      cite=MAP + ', sections 2 and 3  |  Pack sheet 1', hold=16.0,
      illustration=True),

    S('Lane 58', 'Load lane 58 in the 12 mm lane. Not an 8 mm one.',
      "Step twenty nine. Lane fifty eight, the second odd one, and the most "
      "valuable single part on this board. The M P U six zero five zero "
      "inertial unit, Q F N twenty four. One of them. One. Read this part "
      "twice, because it is the only lane that does not go where the others "
      "go. The Q F N body is four millimetres square, so it comes on twelve "
      "millimetre tape at an eight millimetre pitch. It will not seat in an "
      "eight millimetre lane. Not the NeoDen three lane tray, not the ones "
      "you printed. Use the twelve millimetre lane of the NeoDen twelve plus "
      "sixteen tray. Columns one, rows one, pitch eight. It takes the C N "
      "two twenty, the big nozzle, and it is the only part that does. "
      "Handle this strip once and handle it carefully, because there is no "
      "spare sitting in the lane behind it.",
      detail='Lane 58  -  12 mm lane, pitch 8  -  qty 1  -  CN220',
      expect='The strip in the 12 mm lane, 1 x 1 taught, CN220 against 58.',
      warn='12 mm tape does not fit an 8 mm lane. Use the 12+16 tray.',
      img=_s('strip_qfn'), source='illustration',
      cite=MAP + ', sections 2 and 3  |  Pack sheet 1', hold=16.0,
      illustration=True),

    S('Lane 59', 'Load lane 59: one green LED.',
      "Step thirty. Lane fifty nine. One green L E D, oh eight oh five, C N "
      "one hundred, and again just the one of it. Columns one, rows one. "
      "L E Ds are polarised the same way the diodes were, and the same rule "
      "applies. The rotation column decides, not your eye.",
      detail='Lane 59  -  Green LED 0805  -  qty 1  -  CN100',
      expect='Lane 59 loaded, columns 1, rows 1.',
      img=_s('strip_led'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Lane 60', 'Load lane 60: 150 ohm 0805, two of them.',
      "Step thirty one. Lane sixty. One hundred and fifty ohm oh eight oh "
      "five, two of them, C N one hundred. Columns one, rows two. Third "
      "resistor value in the tray now, so check that label one more time.",
      detail='Lane 60  -  150 ohm 0805  -  qty 2  -  CN100',
      expect='Lane 60 loaded, columns 1, rows 2.',
      img=_g('g_peel_tape.png'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Lane 61', 'Load lane 61: red LEDs, three of them.',
      "Step thirty two. Lane sixty one. Red L E Ds, oh eight oh five, three "
      "of them, C N one hundred. Columns one, rows three.",
      detail='Lane 61  -  Red LED 0805  -  qty 3  -  CN100',
      expect='Lane 61 loaded, columns 1, rows 3.',
      img=_s('strip_film'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Lane 62', 'Load lane 62: white LEDs, two of them.',
      "Step thirty three. Lane sixty two, the last lane. White L E Ds, oh "
      "eight oh five, two of them, C N one hundred. Columns one, rows two. "
      "The third and last of the bottom side lanes, so that is three of your "
      "twelve waiting for part nine: fifty four, fifty seven and sixty two. "
      "And that is twelve lanes loaded.",
      detail='Lane 62  -  White LED 0805  -  qty 2  -  CN100  -  side two',
      expect='Twelve lanes loaded. 54, 57 and 62 wait for side two.',
      img=_s('strip_led'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=14.0,
      illustration=True),

    S('Feeders', 'Check the whole tray against the map before you measure.',
      "Step thirty four. Stop and check the whole thing before you measure "
      "anything. Twelve lanes. Two reels at one and two. Ten strips at fifty "
      "three through sixty two. Thirty three of the thirty eight parts come "
      "off a C N one hundred lane. Four MOSFETs come off lane fifty seven on "
      "the C N one forty. One inertial unit comes off lane fifty eight on "
      "the C N two twenty. Now the part that saves you half an hour in a "
      "moment. Only nine of those twelve feed today's run. The top file "
      "picks eighteen parts, from lanes one, two, fifty three, fifty five, "
      "fifty six, fifty eight, fifty nine, sixty and sixty one. The other "
      "three are the bottom side lanes, waiting for part nine. Hold on to "
      "that nine, because the next part measures only those. "
      "A part loaded into the wrong lane does not throw "
      "an error. It places the wrong component, perfectly, every time.",
      detail='12 lanes loaded.  Only 9 feed the top run: '
             '1, 2, 53, 55, 56, 58, 59, 60, 61.',
      expect='Every lane matching the map, label by label.',
      warn='A part in the wrong lane never errors. It places the wrong part '
           'perfectly.',
      img=_s('strip_tray'), source='illustration',
      cite=MAP + ', section 2  |  Pack sheet 1', hold=15.0,
      illustration=True),
]

# =====================================================================
# PART 5  Pick height, the one number that matters   steps 35-40
# =====================================================================
PART5 = [
    S('Feeders', 'Set the needle position first.',
      "Step thirty five. Open Feeder Settings and set the needle position "
      "first. Not the pick position. First. Tapes differ in material and "
      "thickness so the holes sit differently, and until the needle has "
      "actually advanced the tape you do not know where the part ends up.",
      detail='Feeder Settings. Needle position before anything else.',
      expect='The needle sits in a sprocket hole cleanly.',
      warn='Set the pick position first and you are aiming at where the '
           'part used to be.',
      img=_f('p15_x80.jpeg'), source=MANUAL + ', fig. 3.4.1',
      cite='Manual 3.4.1, item 1', hold=6.0),

    S('Feeders', 'Press PICK TEST.',
      "Step thirty six. Press Pick test. This only simulates. The nozzle "
      "will not lift the part. What you are checking is that the tape "
      "advances and a part arrives where you expect it.",
      detail='Pick test only simulates. The nozzle does not lift the part.',
      expect='The tape advances and a part sits in the window.',
      img=_f('p15_x80.jpeg'), source=MANUAL + ', fig. 3.4.1',
      cite='Manual 3.4.1, item 5', hold=4.0),

    S('Feeders', 'Now set the pick position.',
      "Step thirty seven. Now, and only now, set the pick position. For very "
      "small parts like oh four oh two, set it as close as you can to where "
      "the part first comes out. That raises the success rate of the "
      "outfeed.",
      detail='For 0402 and smaller, as close to where the part emerges as '
             'you can get.',
      expect='The nozzle lands over the centre of a part.',
      img=_f('p15_x80.jpeg'), source=MANUAL + ', fig. 3.4.1',
      cite='Manual 3.4.1, items 1 and 3', hold=6.0),

    S('Pick height', 'Jog the nozzle down until it just touches the part.',
      "Step thirty eight. Go back to Manual Test, bring head one over a part "
      "in the lane, and jog it down in small steps until the nozzle touches "
      "the top of the part. NeoDen's own words are: let it just touch, or "
      "press down a little. Either is fine. What is not fine is stopping "
      "short of the part. Then read the drop distance off the display.",
      detail='Just touching, or pressing down a little. Not short of it.',
      expect='A reading between 19.0 and 21.0 mm.',
      warn='Outside 19 to 21 on a strip: bad seating or wrong nozzle.',
      img=_r('ph_01_nozzle_touch.jpg'),
      source='frame: Mia Chen, "NeoDen YY1 Pick height Setting", YouTube',
      cite='Manual 4.4, item 3', hold=8.0),

    S('Pick height', 'Work out the number. Datum minus reading.',
      "Step thirty nine. Datum minus reading. Datum twenty, reading twenty "
      "point five, gives minus nought point five. Enter that. "
      "An earlier version of your pack took a further quarter millimetre off "
      "as a standoff. It has been taken out. We asked NeoDen and they were "
      "clear that the nozzle is meant to reach the part, so that quarter was "
      "pushing every pick a little too deep. "
      "On the minus sign: it is not a rule, it is just the subtraction. "
      "NeoDen's own example reads fourteen point six off a tray and sets plus "
      "five point four. Under twenty gives a plus, over twenty gives a minus, "
      "so read the number before you assume the sign. "
      "And this is a starting number, not a final one. Pick test the feeder "
      "once it is set, and if the nozzle rides high over the part, lower this "
      "value and test again.",
      detail='datum - reading.  20.0 - 20.5 = -0.50.  No standoff.',
      expect='The subtraction, with whatever sign it gives.',
      warn='Riding high? Lower it. Too low rattles the next part.',
      img=_r('ph_02_manual_test.jpg'), source='Manual Test',
      cite='Manual 4.4 item 3  |  NeoDen service, 7 Dec 2026', hold=8.0),

    S('Pick height', 'Repeat for the nine feeders the top file picks from.',
      "Step forty. Now do that for every feeder the top file actually picks "
      "from. There are nine, not twelve. Lanes one and two, then fifty "
      "three, fifty five, fifty six, fifty eight, fifty nine, sixty and "
      "sixty one. Skip fifty four, fifty seven and sixty two. Those three "
      "hold bottom side parts, the bottom side is hand soldered, and the "
      "machine will never pick from them, so a height for them buys you "
      "nothing today. The nine that are left are tedious, and they are the "
      "single thing most likely to cost you a run if you skip one. Pause "
      "here and work through the nine.",
      detail='Nine feeders: 1, 2, 53, 55, 56, 58, 59, 60, 61.  Not 54, 57, 62.',
      expect='Nine feeders, each carrying its own pick height.',
      warn='PAUSE THE VIDEO. This takes longer than the hold.',
      img=_p('YY1_prepower_03_left_feeders_nozzle_station.jpg'), source=OWN,
      cite='Manual 3.4.1', hold=10.0),
]

# =====================================================================
# PART 6  Nozzles, and where each one lives   steps 41-44
# =====================================================================
PART6 = [
    S('Nozzles', 'Pick nozzles by the smallest part they must lift.',
      "Step forty one. Nozzle choice is a table, not a judgement. Across the "
      "whole board, C N one hundred does thirty three of the thirty eight "
      "surface mount parts, C N one forty takes the four MOSFETs, and C N "
      "two twenty takes the Q F N twenty four inertial unit. But only part "
      "of that runs on this machine today. The machine places the top side, "
      "and the top side is seventeen oh eight oh five parts on the C N one "
      "hundred plus the inertial unit on the C N two twenty. That is all. "
      "The C N one forty is the MOSFET nozzle, and the MOSFETs are on side "
      "two, which you solder by hand in part nine, so the C N one forty "
      "never goes near the head in this film. Two nozzles today, not three. "
      "Choose by the smallest part the nozzle has to lift, never the "
      "largest.",
      detail='Top run needs 2: CN100 x17, CN220 x1.  CN140 is side two, by hand.',
      expect='Two nozzles selected for today: CN100 and CN220.',
      img=_f('p28_nozzle_models.png'), source=MANUAL + ', table 1-1',
      cite='Manual 4.5.1  |  ' + MAP + ', section 3', hold=4.0),

    S('Nozzles', 'Fit the CN100 to the head.',
      "Step forty two. The C N one hundred goes on the head, because it does "
      "thirty three of the thirty eight parts and it should be the one that "
      "stays put. It pushes on. Check it is square, check it is seated, and "
      "check the tip is clean. Solder paste on a nozzle tip ruins placement "
      "and you will not see it happening. You have one C N one hundred on "
      "the bench today. A second is on order, and when it arrives put one on "
      "each head and this board runs with far fewer changes.",
      detail='CN100 on the head. It does 33 of the 38 parts.',
      expect='The CN100 seated square on the head, tip clean.',
      warn='Paste on a tip ruins placement invisibly.',
      img=_s('nozzle_fit'), source='illustration',
      cite=MAP + ', section 3  |  Pack sheet 2', hold=8.0,
      illustration=True),

    # The CN140 used to be loaded into slot one here. Nothing in the top
    # job ever collects it: it is the MOSFET nozzle, and the MOSFETs are
    # hand-soldered in part 9. Loading it implied a nozzle change that never
    # happens - the same mistake as calibrating the three feeders the top
    # file never picks from.
    S('Nozzles', 'Put CN220 in the station. Leave a slot EMPTY.',
      "Step forty three. The second nozzle lives in the station, the cream "
      "block front left with three slots. C N two twenty into slot one. Now "
      "leave slot two empty, and leave it empty deliberately, because that "
      "is where the C N one hundred has to land when it comes off the head "
      "to go and collect the C N two twenty for the inertial unit. A nozzle "
      "change needs somewhere to put down the nozzle it is already carrying. "
      "The C N one forty can stay in its box today. It is the MOSFET nozzle, "
      "and the MOSFETs are hand work in part nine.",
      detail='Station, front left: slot 1 CN220, slot 2 EMPTY for the CN100 '
             'coming off the head.',
      expect='CN220 in the station and a slot deliberately empty.',
      warn='The destination slot must be EMPTY before any change.',
      img=_r('nz_01_station.jpg'),
      source='NeoDen, "YY1 Nozzle change Setting" - their machine, not yours; your numbers will differ',
      cite='Manual 4.5.2  |  ' + MAP + ', section 3', hold=8.0),

    S('Nozzles', 'Enter the four nozzle change settings.',
      "Step forty four. Now tell the machine the plan. Four things to enter. "
      "Before which component the change happens, which head does it, where "
      "the old nozzle goes, and which one to collect. The trap is the third "
      "of those. If the slot you are dropping into is occupied, the head "
      "drives a nozzle into a nozzle and you break both. That is exactly why "
      "slot two is sitting empty.",
      detail='Before which part, which head, where the old one goes, which '
             'one to collect.',
      expect='The destination slot EMPTY before any change.',
      warn='Nozzle into nozzle. Both break.',
      img=_r('nz_02_change.jpg'),
      source='NeoDen, "YY1 Nozzle change Setting" - their machine, not yours; your numbers will differ',
      cite='Manual 4.5.2, items 1-4', hold=6.0),
]

# =====================================================================
# PART 7  Paste and the board                 steps 45-51
# =====================================================================
PART7 = [
    S('Paste', 'Take the paste out and let it reach room temperature.',
      "Step forty five. Get the solder paste out of the fridge and leave it "
      "closed until it reaches room temperature. Cold paste prints badly and "
      "opening a cold jar condenses water into it. This is Sn forty two Bi "
      "fifty eight, which melts at a hundred and thirty eight degrees, not "
      "two hundred and seventeen.",
      detail='Sn42/Bi58. Melts at 138 C, not 217 C.',
      expect='A jar at room temperature, still closed.',
      warn='Opening it cold condenses water into the paste.',
      # Was g_print_bed.png: gloved hands lifting a 3D PRINTER BUILD PLATE
      # with printed feeder trays on it, on the step about taking paste out
      # of the fridge. Wrong job, wrong chapter, and the trays in it are
      # black with square pockets rather than the cyan ridged ones on the
      # bench. There is no honest photograph of this step's subject, so the
      # figure carries the fact the narration ends on instead, with every
      # number quoted from COMPLETE_GUIDE.md. See make_paste_fig.py.
      img=_g('g_paste_thermal.png'),
      source='COMPLETE_GUIDE.md, lines 18 and 584-587',
      cite=PACK + ', sheet 4', hold=5.0, illustration=True),

    # Not a numbered step: a teaching beat. The jig was printed back in
    # stage 0 and then never explained, so "put the board in its jig" in the
    # next step referred to a part the viewer had never been shown. The idea
    # is worth thirty seconds because it is the whole reason a print comes
    # out clean. Non-step scenes carry no number, so adding one here does
    # NOT renumber anything after it. See THE NUMBERING TRAP.
    dict(kind='card', id='p07_jig',
         kicker='The stencil jig',
         title='Why the board sits IN something, not on it',
         big=['board top  =  plate top'],
         lines=[
             'The stencil is a 200 mm steel sheet.',
             'The board is 17.75 x 21 mm, and 1.2 mm thick.',
             'On a loose board the sheet bridges that step,',
             'flexes, and smears paste underneath it.',
             '+Pocket 1.2 mm deep. Board flush. One flat plane.',
             '!No jig, no clean print. Print it before build day.',
         ],
         narration=(
             "Before you touch the paste, meet the part that decides whether "
             "the print works at all. This is the stencil jig. You printed "
             "it in stage zero, alongside the board carrier, and then nobody "
             "told you what it was for. Here is the problem it solves. Your "
             "stencil is a steel sheet about two hundred millimetres across. "
             "Your board is seventeen by twenty one millimetres, and one "
             "point two millimetres thick. Lay that sheet over a board "
             "sitting loose on the bench and the steel has to bridge a one "
             "point two millimetre step at every single edge. It flexes "
             "under the squeegee, and instead of filling the apertures it "
             "smears paste sideways, underneath the stencil, across pads "
             "that were supposed to stay clean. The jig fixes that with one "
             "idea. The pocket is exactly one point two millimetres deep, so "
             "when the board drops in, its top face finishes level with the "
             "plate around it. The stencil then lies on one continuous flat "
             "plane. The clamp bar and the lift notch are convenience. The "
             "flush pocket is the part that matters."),
         img=os.path.join(HW, 'stencil_jig_preview.png'),
         illustration=True,
         cite='hardware/stencil_jig.scad  |  SETUP_PLAN stage 0.1',
         hold=4.0),

    S('Paste', 'Clamp ONE edge of the stencil over the board.',
      "Step forty six. Drop the board into the jig pocket, component side "
      "up, against the edge marked TOP EDGE. It should sit flush, not proud. "
      "Now the stencil. The top side stencil is the one with the comb ring "
      "on it, the fine pitch pattern for the Q F N, so you can tell the two "
      "apart at a glance. Lay it over the board and align it by looking "
      "THROUGH it. You are not lining up the outline, you are lining up "
      "copper inside apertures. Work from the Q F N, because its fine pitch "
      "is the least forgiving thing on the board, and if that one is right "
      "the rest will be. Then check the far corners before you commit, "
      "because a stencil can be perfect at one end and a pad's width out at "
      "the other. When every aperture shows copper centred in it, clamp one "
      "edge only, so the stencil hinges. The reason is the lift. The clamped "
      "edge stays down and the stencil swings up off the board like a "
      "page.",
      detail='Board flush, TOP EDGE. Align by the QFN, then check the far '
             'corners. Clamp one edge.',
      expect='Copper centred in every aperture, corners included.',
      img=_s('stencil'), source='illustration', cite=PACK + ', sheet 4',
      hold=10.0, illustration=True),

    S('Paste', 'One squeegee pass, shallow angle, firm.',
      "Step forty seven. Paste goes down first, and nobody ever tells you "
      "how much. A bead about as thick as a pencil lead, running across the "
      "full width of the apertures and about a centimetre clear of them, on "
      "the edge you are going to pull from. It is far less than you think. "
      "Then one pass. Hold the squeegee at a shallow angle, about forty "
      "five degrees, and draw it steadily across, firmly enough that it "
      "wipes the stencil clean behind it. One pass fills "
      "the apertures. Three passes scoop paste back out of them.",
      detail='Bead first, 1 cm clear of the apertures. One pass, about 45 '
             'degrees.',
      expect='Apertures filled flush, no paste left standing on the '
             'stencil.',
      warn='Repeated passes scoop paste back out.',
      img=_s('squeegee'), source='illustration', cite=PACK + ', sheet 4',
      hold=8.0, illustration=True),

    S('Paste', 'Swing the stencil up like a page.',
      "Step forty eight. Leave the clamped edge down and lift the FREE "
      "edge, so the stencil swings up off the board like a page. Do not "
      "try to pull the whole sheet upwards. It is hinged, and fighting "
      "the clamp is exactly what makes it slide. If it slides sideways even "
      "slightly it drags paste across the pads and bridges the fine pitch, "
      "and the inertial unit is where that shows up first.",
      detail='Free edge up, like a page. No sideways movement.',
      expect='Sharp square deposits, one per pad, no bridges.',
      warn='Sideways lift bridges the fine pitch. Check the MPU-6050 first.',
      img=_s('peel'), source='illustration', cite=PACK + ', sheet 4',
      hold=6.0, illustration=True),

    S('Paste', 'Inspect the print before you go near the machine.',
      "Step forty nine. Look at the print under a light before the board "
      "goes anywhere near the machine. Bridges are free to fix now with a "
      "wipe and a reprint. After placement they are not.",
      expect='Every pad covered, nothing joined.',
      warn='A bridge is free to fix now and expensive later.',
      img=_s('paste_inspect'), source='illustration', cite=PACK + ', sheet 4',
      hold=8.0, illustration=True),

    S('The board', 'Set the board into the carrier, component side up.',
      "Step fifty. Board into the paste and place carrier, component side "
      "up, flush with the surface. Then the carrier onto the deck, hard "
      "against the origin plate, exactly as you practised it. The machine "
      "locates the carrier, not the board, so the board has to sit in the "
      "carrier the same way every single run.",
      detail='Component side up, flush. Then the carrier hard against the '
             'ORIGIN plate. The machine locates the CARRIER, not the board.',
      expect='The board seated the same way it will be every run.',
      warn='Board sits 2.5 mm above the bed, plus tape. Measure place height on '
           'the board itself. There is no origin height setting.',
      img=_s('board_set'), source='illustration',
      cite=PACK + ', sheet 4  |  ' + MAP + ', section 4', hold=8.0,
      illustration=True),

    S('The board', "Teach the origin from the board's own lower left corner.",
      "Step fifty one. Jog the head until the down-looking camera sits on "
      "the lower left corner of the green board itself, not the arrow plate "
      "on the deck, read the Logical Coordinate off Manual Test, and type "
      "those two numbers into PCB Origin. The manual is explicit: PCB Origin "
      "means the left bottom corner of the PCB. Your board sits in the middle "
      "of the plate, so teaching the plate instead would put every part off "
      "the board. That is the one number that decides whether every part "
      "lands in the right place or every part lands wrong together.",
      detail='Down-looking camera onto the board\'s own lower left corner, '
             'read Logical Coordinate, enter into PCB Origin.',
      expect='PCB Origin holding the coordinate you just read.',
      warn='Get this wrong and every part is offset in the same direction.',
      img=_r('or_02_camera_corner.jpg'),
      source='Mia Chen, "NeoDen YY1 Reset PCB origin" - their machine, not yours; your numbers will differ',
      cite='Manual 3.5.1, item 4', hold=8.0),
]

# =====================================================================
# PART 8  Run it                              steps 52-57
# =====================================================================
PART8 = [
    S('Rehearsal', 'Run the whole file on double-sided tape first.',
      "Step fifty two. Before you spend any paste, there is a free "
      "rehearsal. Put double sided tape on a blank board and run the whole "
      "file. It proves the file, the nine feeders the top side uses and every "
      "pick height "
      "with nothing at stake. If you have set fiducials, do not cover them.",
      detail='Double-sided tape on a blank board. Do not cover fiducials.',
      expect='All eighteen parts placed on tape, roughly right.',
      img=_r('pv_01_step_button.jpg'), source='Preview mode',
      cite=PACK + ', sheet 4', hold=10.0),

    S('Run', 'Load YY1_TOP.csv and enter Step mode.',
      "Step fifty three. Load the top side file from the card. It is called "
      "Y Y one underscore T O P dot C S V, and it is eighteen parts. Not the "
      "bottom one. Side two is hand soldered later and must never go through "
      "the machine. Then press Step to enter Preview mode. Step places one "
      "part at a time and waits for you. For the first run you want that.",
      detail='YY1_TOP.csv  -  18 parts.  NOT YY1_BOTTOM.csv.',
      expect='Preview mode active, buttons turned green.',
      warn='The bottom file places twenty wrong parts and never errors. '
           'Read the filename.',
      img=_r('pv_01_step_button.jpg'), source='Preview mode',
      cite='Manual 3.2.4', hold=5.0),

    S('Run', 'Step the first few parts and watch where they land.',
      "Step fifty four. Step the first three or four parts and look at where "
      "they actually land. You can fine tune position with the arrow buttons "
      "in Preview and save the adjustment. What you are correcting is the "
      "offset, not trying to centre the image perfectly.",
      detail='Fine-tune with the arrows, then Save.',
      expect='Parts landing on their pads, not beside them.',
      img=_r('pv_03_finetune.jpg'), source='Preview mode',
      cite='Manual 3.2.4, items 4 and 6', hold=10.0),

    S('Run', 'Let the remaining parts run.',
      "Step fifty five. Once the first few are landing correctly, let it "
      "run. Watch it. Listen to it. A new noise from the head or a missed "
      "pick is something you want to catch on part six, not part eighteen.",
      detail='Watch it. Listen to it.',
      expect='All eighteen placed.',
      warn='Stop at the first odd noise. One bad placement becomes forty.',
      img=_r('pv_04_mounting.jpg'), source='Mounting',
      cite='Manual 5.4', hold=10.0),

    S('Reflow', 'Lift the board out of the carrier before any heat.',
      "Step fifty six. Before the board goes anywhere near the hot plate, "
      "lift it out of the carrier. Use the finger notches, grip it by the "
      "edges with tweezers, and keep it flat, because eighteen parts are "
      "sitting loose in wet paste and nothing is holding them but the paste "
      "itself. The carrier stays on the bench. It is P L A, and it will "
      "soften and distort long before your solder melts.",
      detail='Finger notches, by the edges, flat. The carrier never sees '
             'heat.',
      expect='The board off the carrier, parts undisturbed, the carrier back '
             'on the bench.',
      warn='The carrier is PLA. It must never be heated.',
      img=_s('lift_out'), source='illustration',
      cite=PACK + ', sheet 5  |  ' + MAP + ', section 4', hold=10.0,
      illustration=True),

    S('Reflow', 'Reflow board one on the hot plate.',
      "Step fifty seven. Use the hot plate for board one, not the oven. You "
      "watch the paste turn from grey to shiny as it wets and the parts pull "
      "themselves square onto the pads. That is immediate feedback an oven "
      "cannot give you. An oven is blind.",
      detail='Hot plate, not the oven. Grey to shiny. Under 60 s above '
             '138 C.',
      expect='Paste goes shiny and parts pull themselves square, then off '
             'the heat.',
      warn='Under 60 seconds above 138 C. Do not run an oven profile meant '
           'for 217 C.',
      img=_s('hotplate'), source='illustration', cite=PACK + ', sheet 5',
      hold=12.0, illustration=True),
]

# =====================================================================
# PART 9  Side two, by hand                   steps 58-61
# =====================================================================
PART9 = [
    S('Side two', 'Do NOT put side two through reflow.',
      "Step fifty eight. Stop. The bottom side is hand soldered. Both sides "
      "use the same hundred and thirty eight degree alloy, so reflowing side "
      "two re-melts side one with the board upside down and the parts fall "
      "off. There is no margin. This is not a preference.",
      detail='Same 138 C alloy on both sides. There is no margin.',
      expect='Board one cooled, side two still bare.',
      warn='Reflowing side two drops every part off side one.',
      img=_s('side_two_bare'), source='illustration', cite=PACK + ', sheet 6',
      hold=5.0, illustration=True),

    # Until this scene, nothing in the film, the bench pack or any markdown
    # in the project said what to solder side two WITH. The film said "hand
    # solder twenty parts" and stopped. On a board whose other side is held
    # on by a 138 C alloy that is not a detail, and the worst answer - a
    # lead-bearing wire finding its way into a bismuth joint - produces a
    # joint that lets go at about 95 C, below the inside of a parked car.
    dict(kind='shot', id='p09_wire',
         kicker='Side two',
         title='What you solder side two with.',
         contain=True,
         narration=(
             "Before you pick up the iron, the thing nobody has told you "
             "yet: what to solder with. The designer pastes this side "
             "through a stencil. You cannot, and the reason is physical. "
             "Pasting side two means laying the board face down on something "
             "flat, and side one is not flat any more. It has the inertial "
             "unit and seventeen oh eight oh five parts standing proud of "
             "it, and your carrier pocket is flat, so the board would rock "
             "on its own components. Side two is wire and flux. Now read "
             "the ladder, because these four numbers decide the job. Side "
             "one is held on by forty two fifty eight tin bismuth, which "
             "lets go at a hundred and thirty eight degrees. That is very "
             "low. Ordinary leaded wire melts at a hundred and eighty "
             "three, and that is workable, because an iron only heats the "
             "joint you touch. Lead free S A C three oh five melts at two "
             "hundred and seventeen, nearly eighty degrees above side one, "
             "and on a board this small the heat has nowhere to go. Do not "
             "reach for that spool. And then the red line at the bottom, "
             "which is the one most people have never heard of. If lead "
             "finds its way into a bismuth joint, what forms melts at about "
             "ninety five degrees. Below boiling water. So keep leaded wire off "
             "this board altogether, side two as well as side one. Every "
             "joint the machine made is bismuth, and lead must not reach "
             "them. Which wire to use on side two instead is not settled in "
             "this pack yet, so check before you buy a spool."),
         img=os.path.join(HW, 'renders', 'fig_solder_temps.png'),
         source='Sn42/Bi58 138 C; Bi-Pb-Sn eutectic 95.3 C, NIST',
         cite='BUILD_NOTES.md, assembly order',
         hold=4.0),

    S('Side two', 'Hand solder the twenty bottom-side parts.',
      "Step fifty nine. Twenty parts by hand, and the first thing is what "
      "NOT to hold it in. Not the carrier. The carrier pocket is one point "
      "two millimetres deep and perfectly flat, which was exactly right for "
      "pasting a bare board and is exactly wrong now. Turn this board over "
      "and it no longer sits on its own edges, it sits on side one: on the "
      "inertial unit and seventeen oh eight oh fives. It rocks, and the parts "
      "underneath take the load. Hold it on a tacky mat, or in a vice with "
      "soft jaws, or on a pad of blu tack. Then tack one pad, check the "
      "part is square, then do the other pad. It is slower than it sounds "
      "and entirely doable. The machine has already done the hard side for "
      "you.",
      detail='NOT the carrier - flipped, the board rides on side one. '
             'Tacky mat or soft jaws.',
      expect='Twenty parts on, all square.',
      warn='PAUSE THE VIDEO. This takes far longer than the hold.',
      img=_s('handsolder'), source='illustration',
      cite=PACK + ', sheet 6  |  ' + MAP + ', section 4', hold=12.0,
      illustration=True),

    # Side two holds exactly one trap that the Rotation column cannot save
    # you from: HL1/HL2 and TL1/TL2 are both 0805 LEDs in the same body, and
    # an unlit white LED next to an unlit red one is not an obvious
    # difference at this size. Getting them swapped puts the headlights at
    # the back.
    dict(kind='card', id='p09_order',
         kicker='Side two',
         title='Four kinds of part. Two look identical.',
         big=['one kind at a time'],
         lines=[
             '4 resistors + 4 capacitors - symmetric, start here.',
             '4 diodes, SOD-323 - cathode band.',
             '4 MOSFETs, SOT-23 - three legs, so they are keyed.',
             '!HL1 HL2 are WHITE. TL1 TL2 are RED. Same 0805 body.',
             '+Tack one pad. Check it is square. Then the other pad.',
         ],
         narration=(
             "Work one kind of part at a time, and open one strip at a time. "
             "Start with the eight that cannot hurt you: four resistors and "
             "four capacitors, all symmetric. Then the four diodes, which go "
             "by their cathode band. Then the four MOSFETs, which have three "
             "legs, two on one side and one on the other, so the footprint "
             "itself stops you fitting them the wrong way round. Which "
             "leaves the four LEDs, and this is the one trap on this side "
             "that your pick and place file cannot save you from. H L one "
             "and H L two are the white headlights. T L one and T L two are "
             "the red tail lights. They are the same oh eight oh five body, "
             "and an unlit white LED beside an unlit red one at this size is "
             "not an obvious difference. Keep the two strips apart on the "
             "bench and do not open both at once. As for the soldering "
             "itself, the method is the same for all twenty. Tack one pad "
             "only. Look at the part, check it is square and seated. Then do "
             "the other pad. Judge the joint by its shape and not its shine: "
             "you want a fillet that curves up onto the end of the part. If "
             "it sits on top in a ball, it has not wetted and more heat is "
             "not the answer. More flux is."),
         img=_s('strip_led'),
         cite=PACK + ', sheet 6', hold=6.0, illustration=True),

    # The old line here said "twenty seven of the thirty eight are
    # symmetric. Eleven can." Twenty seven plus eleven is thirty eight, so
    # the sentence is forced to file the four SOT-23 MOSFETs under
    # "symmetric", which they are not. Classifying all 38 parts from the two
    # CPLs gives 23 symmetric, 11 that reverse and still look right, and 4
    # that are keyed by their own footprint. Three buckets, not two.
    S('Check', 'Check the eleven that can go in backwards.',
      "Step sixty. Here is the honest arithmetic on this board. Of the "
      "thirty eight parts now on it, twenty three are resistors and ceramic "
      "capacitors. Those are symmetric and you could not fit them wrong if "
      "you tried. Eleven can go in backwards and still look perfect, and "
      "those are the eleven to check right now: the inertial unit, the four "
      "diodes, and the six L E Ds. The last four are the MOSFETs, and they "
      "are a different case. A S O T twenty three has two legs on one side "
      "and one on the other, so turn it around and the legs do not meet the "
      "pads. It will not sit flat. It cannot hide from you. Check it "
      "anyway, because a part that will not sit flat is a part you will "
      "find bridged later. Do all of this before any more heat, because "
      "right now a wrong part is a nudge with tweezers, and later it is "
      "rework on a board the size of a postage stamp.",
      detail='23 symmetric  -  11 reverse and look right  -  4 MOSFETs keyed',
      expect='All eleven confirmed, and four MOSFETs sitting flat.',
      warn='The Rotation column in the CPL is the authority.',
      img=_g('g_tweezers_check.png'), source='illustration',
      cite=PACK + ', sheet 7', hold=10.0, illustration=True),

    S('Check', 'Inspect the whole board under magnification.',
      "Step sixty one. Go over the whole board under a magnifier. Bridges, "
      "tombstones, anything sitting proud. Fix what you find now. This is "
      "the last moment where everything is still easy to reach.",
      expect='No bridges, nothing tombstoned, nothing proud.',
      img=_s('inspect'), source='illustration', cite=PACK + ', sheet 7',
      hold=12.0, illustration=True),

    # J1 was missing from the film entirely. Both YY1 files describe 38
    # parts; the board has 39 placements, and the 39th is the battery
    # connector - through-hole, so no pick and place file contains it and no
    # machine can fit it. The film soldered 38 parts and then, four steps
    # later, spoke of "before the battery goes in", having never installed
    # the thing the battery plugs into.
    S('Side two', 'Solder J1 last. Nothing powers up without it.',
      "Step sixty two, and it is the one the machine never sees. J one is "
      "the battery connector: a two pin J S T P H at ninety degrees, and it "
      "is through hole, not surface mount. It is in neither pick and place "
      "file, because the YY one cannot place a through hole part, which is "
      "why every count so far has said thirty eight parts when the board "
      "actually has thirty nine placements. This is the thirty ninth. It "
      "goes last, and that is deliberate: it stands proud of the board and "
      "it is in the way of everything else while you are working. Two pins "
      "only, so it is quick, but check which one is positive against the "
      "silkscreen before you heat anything. The two pins sit in a line and "
      "they will fit whichever way round you offer them up, so a connector "
      "turned around is a battery connected backwards. Both pins wetted, "
      "the connector square to the board. Then it finally has somewhere to "
      "take power from.",
      detail='J1  -  S2B-PH-K-S  -  2-pin JST-PH, 90 deg, THROUGH HOLE.',
      expect='J1 on, square, both pins wetted.',
      warn='Fitted the wrong way round, the battery goes in backwards.',
      img=os.path.join(HW, 'renders', 'fig_board_map.png'),
      source='Board gerber edge cuts + the designer CPL',
      cite='BUILD_NOTES.md, assembly order  |  ' + PACK + ', sheet 6',
      hold=8.0),
]

# =====================================================================
# PART 10  Make it fly                        steps 62-68
# =====================================================================
PART10 = [
    S('Assembly', 'Assemble the frame and motors.',
      "Step sixty three. Clip the connectors off the motor wires and tin them. "
      "Motors into the frame, wires through the holes and tucked into the "
      "arms, then solder. Superglue the flight controller at its corners, "
      "one drop per corner. Props go on last and they must blow downward. "
      "The two colours are not decoration.",
      detail='Motors in, wires tucked, FC glued at corners. Props LAST.',
      expect='A frame with four motors wired and the board mounted.',
      warn='Props must blow DOWNWARD. Different colours front and rear.',
      img=_s('frame_build'), source='illustration', cite=PACK + ', sheet 8',
      hold=12.0, illustration=True),

    S('Flash', 'Flash the firmware over USB.',
      "Step sixty four. Connect the board by U S B. You want E S P I D F "
      "version five point zero point seven, in PowerShell, with E S P "
      "thirty two S three support, and the designer's own source. Find "
      "which C O M port the board came up on, then the command is i d f "
      "dot p y, dash p, C O M and your number, flash monitor. One command. "
      "It builds, it writes, and then it leaves you in the monitor watching "
      "the board talk. You are looking for ready to fly, sensor OK, and the "
      "access point coming up with a password set. Anything else and it is "
      "not ready, whatever else it says.",
      detail='idf.py -p COM<N> flash monitor      (ESP-IDF 5.0.7, ESP32-S3)',
      expect='"Ready to fly", sensor OK, AP up with a password.',
      img=_g('g_usb_flash.png'), source='illustration', cite=PACK + ', sheet 8',
      hold=10.0, illustration=True),

    S('Before flight', 'Know that this firmware is ARMED AT BOOT.',
      "Step sixty five. Before anything else, understand what you have "
      "built. This firmware is armed at boot. There is no arming step, "
      "because system set armed has zero call sites in the whole repository. "
      "And thrust zero does not guarantee the motors are off, because a non "
      "zero attitude correction still spins whichever motors get a positive "
      "sum. Power means live.",
      detail='There is no arming step. systemSetArmed has zero call sites.',
      expect='You treating a powered board as live, every time.',
      warn='Thrust zero does NOT guarantee motors off.',
      img=_g('g_props_off.png'), source='illustration',
      cite=PACK + ', sheet 9', hold=5.0, illustration=True),

    S('Before flight', 'Take the props OFF for every first test.',
      "Step sixty six. Props off. Every first test, every time, no "
      "exceptions. Two point seven to one thrust to weight means it leaves "
      "faster than you expect, and the first time you power a board you do "
      "not yet know what it will do.",
      detail='Every first test. Every time.',
      expect='Four bare motor shafts.',
      warn='2.7 to 1 thrust to weight. It leaves faster than you expect.',
      img=_s('props_off') if os.path.exists(_s('props_off'))
          else _g('g_props_off.png'),
      source='illustration', cite=PACK + ', sheet 9', hold=6.0,
      illustration=True),

    S('Before flight', 'Test the failsafe on the bench.',
      "Step sixty seven. Test the failsafe on the bench before you trust it, "
      "and know what it does not do. Low battery does nothing on this "
      "firmware. The shutdown function is an empty stub. You get sound and "
      "an LED, and you watch your own clock. About five minutes on two fifty "
      "milliamp hours.",
      detail='Low battery does NOTHING. The shutdown function is an empty '
             'stub.',
      expect='Failsafe behaves as you expect, with props off.',
      warn='Sound and LED only. Watch your own clock. ~5 min on 250 mAh.',
      img=_s('failsafe_test'), source='illustration',
      cite=PACK + ', sheet 9', hold=8.0, illustration=True),

    S('Before flight', 'Know how you actually stop it.',
      "Step sixty eight. Know your two kills before you power up. The "
      "software kill is an emergency stop, bytes six one, zero three, six "
      "four on U D P port twenty three ninety. The gesture controller sends "
      "it on an open palm and holds a one second deadman. But the real kill, "
      "the one that always works, is the battery. If anything goes wrong and "
      "you are not sure, pull the battery.",
      detail='Software kill: bytes 61 03 64 on UDP 2390.',
      expect='You knowing both, before the battery goes in.',
      warn='THE REAL KILL IS THE BATTERY. Pull it.',
      img=_g('g_props_off.png'), source='illustration',
      cite=PACK + ', sheet 9', hold=5.0, illustration=True),

    S('First flight', 'Tether it, indoors, low, over something soft.',
      "Step sixty nine. First flight indoors, low, over something soft, "
      "nobody else in the room. Tether it for the first hover. You have "
      "built the board, you have placed thirty eight parts on it, and the "
      "only thing left to find out is whether it flies. Take your time on "
      "the first one.",
      detail='Indoors, low, over something soft, nobody else in the room.',
      expect='A controlled hover.',
      img=_s('tether') if os.path.exists(_s('tether'))
          else _g('g_tether.png'),
      source='illustration', cite=PACK + ', sheet 9', hold=8.0,
      illustration=True),
]

ALL = (PART1 + PART2 + PART3 + PART4 + PART5
       + PART6 + PART7 + PART8 + PART9 + PART10)

# Chapters exist so the finished film has jump points, but the step numbers
# run straight through 1 to TOTAL regardless of where a chapter breaks.
SHEETS = [
    {'id': 'p01', 'title': 'Part 1 - The machine, cold start', 'steps': PART1},
    {'id': 'p02', 'title': 'Part 2 - Calibration, in order', 'steps': PART2},
    {'id': 'p03', 'title': 'Part 3 - The board carrier', 'steps': PART3},
    {'id': 'p04', 'title': 'Part 4 - Loading the lanes', 'steps': PART4},
    {'id': 'p05', 'title': 'Part 5 - Pick height', 'steps': PART5},
    {'id': 'p06', 'title': 'Part 6 - Nozzles, and where each lives',
     'steps': PART6},
    {'id': 'p07', 'title': 'Part 7 - Paste and the board', 'steps': PART7},
    {'id': 'p08', 'title': 'Part 8 - Run it', 'steps': PART8},
    {'id': 'p09', 'title': 'Part 9 - Side two, by hand', 'steps': PART9},
    {'id': 'p10', 'title': 'Part 10 - Make it fly', 'steps': PART10},
]


# ---------------------------------------------------------------------
# The spoken number has to agree with the printed one.
#
# S() numbers from position; the narration says the number out loud in
# words. Inserting a step shifts every later caption and leaves the audio
# saying the old number. Nobody catches that by reading 68 strings, so it
# is checked here.
# ---------------------------------------------------------------------
_UNITS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6,
          'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11,
          'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
          'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
_TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60,
         'seventy': 70, 'eighty': 80, 'ninety': 90}


# Step.jsx pins the expect block at bottom:232 and the warn block at
# bottom:160, both 860 px wide at 27 px / 1.35 line-height. That is a 72 px
# gap, which holds EXACTLY TWO lines of warn. A third line grows upward into
# the expect and the two render on top of each other, illegible, with the
# green chip buried - and nothing complained, because an overlap is not an
# error anywhere in the pipeline.
#
# Steps 38 and 50 shipped like that on 2026-12-08 and were only caught on
# 12-09 by pulling frames out of the finished mp4. So the budget is a rule
# now. The chip indents the first line only, hence the two widths.
_W1, _WN, _WARN_LINES = 42, 52, 2

# Chrome.jsx draws the scene title at `700 50px`, lineHeight 1.08, maxWidth
# 1180, so it wraps past about 45 characters.
#
# What a wrapped title actually breaks, read out of Chrome.jsx rather than
# assumed: the header is `position: absolute, top: 96`, and its darkening
# backdrop is a FIXED `height: 210` at `top: -34`. The title, kicker and
# cite row inside it are in normal flow, so a second title line pushes the
# cite row DOWN while the backdrop stays 210px tall. The cite slides out from
# behind its own darkening and onto the bright figure underneath.
#
# Reported 2026-12-10 by the bench session after three new titles of 51, 47
# and 46 characters wrapped. Robert saw one of the frames and called it a
# regression. It described the fault as an overlap; the flow layout says it is
# really the fixed-height backdrop. Either way the frame is wrong.
#
# SCOPE, and why it is narrower than it looks: this is asserted only for
# non-step scenes - the `shot` and `card` beats that fill the frame with a
# picture, which is where the breakage was actually seen. 21 of the 69 STEP
# titles are also over 45 characters, and those have been on screen for days
# without complaint, so the step layout evidently has room the big-picture
# layout does not. There is no Step.jsx any more to read that off, so settling
# it needs a rendered still looked at by eye. Until someone does that, do NOT
# widen this to steps and do NOT rewrite 21 of Robert's titles on the strength
# of a number nobody has checked against a frame.
#
# This is the counterpart to the audio check in verify_film_audio.py and it
# fails the same way: valid elements at valid coordinates, no error anywhere,
# and only a human or a model looking at a frame ever finds it.
_TITLE_CHARS = 44


def warn_lines(text):
    """How many lines this warn wraps to in Step.jsx. See _W1/_WN above."""
    n, cur, cap = 1, 0, _W1
    for w in text.split():
        add = len(w) + (1 if cur else 0)
        if cur + add > cap:
            n, cur, cap = n + 1, len(w), _WN
        else:
            cur += add
    return n


def spoken_number(narration):
    """The step number the narration says out loud, or None."""
    m = re.match(r'\s*Step ([a-z ]+?)[.,]', narration)
    if not m:
        return None
    total = 0
    for w in m.group(1).split():
        if w in _TENS:
            total += _TENS[w]
        elif w in _UNITS:
            total += _UNITS[w]
        else:
            return None
    return total or None


def audit():
    bad = []
    seen = set()

    # Titles first, across EVERY scene. The loop below skips anything that is
    # not kind='step', and the scenes added on 10 Dec that actually wrapped
    # were a 'shot' and a 'card' - precisely the ones that filter drops.
    for sh in SHEETS:
        for st in sh['steps']:
            if st.get('kind') == 'step':
                continue            # covered inside the main loop
            if len(st.get('title') or '') > _TITLE_CHARS:
                bad.append((st.get('id', '?'),
                            'TITLE WRAPS and would overlap the scene body: '
                            '%d chars, max %d - "%s"'
                            % (len(st['title']), _TITLE_CHARS, st['title'])))

    for sh in SHEETS:
        for st in sh['steps']:
            # A PART list may hold non-step scenes - a checklist or a card -
            # which carry no number and no expect line. They are teaching
            # beats, not instructions to carry out, so the step rules below
            # do not apply to them. Letting them into a PART list is what
            # allows content to be ADDED without renumbering every later
            # step and re-recording its spoken number. See THE NUMBERING TRAP.
            if st.get('kind') != 'step':
                continue
            if not st.get('expect'):
                bad.append((st['id'], 'no expect'))
            if st['n'] in seen:
                bad.append((st['id'], 'duplicate number %d' % st['n']))
            seen.add(st['n'])
            if st.get('warn'):
                wl = warn_lines(st['warn'])
                if wl > _WARN_LINES:
                    bad.append((st['id'],
                                'warn wraps to %d lines (max %d) and would '
                                'overlap the expect block: %d chars'
                                % (wl, _WARN_LINES, len(st['warn']))))
            said = spoken_number(st['narration'])
            if said is None:
                bad.append((st['id'], 'narration does not say a step number'))
            elif said != st['n']:
                bad.append((st['id'], 'SAYS "step %d" but IS step %d'
                            % (said, st['n'])))
            p = st.get('img')
            if p and not os.path.exists(p):
                bad.append((st['id'], 'MISSING ' + os.path.basename(p)))
    if len(seen) != TOTAL:
        bad.append(('TOTAL', '%d steps but TOTAL says %d' % (len(seen), TOTAL)))
    return bad


if __name__ == '__main__':
    allsc = [st for s in SHEETS for st in s['steps']]
    n = sum(1 for st in allsc if st.get('kind') == 'step')
    extra = len(allsc) - n
    print('%d numbered steps across %d parts (TOTAL=%d), plus %d teaching '
          'scenes' % (n, len(SHEETS), TOTAL, extra))
    for sh in SHEETS:
        print('  %s  %-40s %d steps' % (sh['id'], sh['title'],
                                        len(sh['steps'])))
    hold = sum(st.get('hold', 0) for sh in SHEETS for st in sh['steps'])
    print('  total hold time: %.0f s of silence to work in' % hold)
    imgs = [st.get('img') for sh in SHEETS for st in sh['steps']]
    print('  %d images, %d distinct' % (len(imgs), len(set(imgs))))
    iss = audit()
    print('issues:', iss or 'none')
