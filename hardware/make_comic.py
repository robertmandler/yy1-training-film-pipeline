# -*- coding: utf-8 -*-
"""Content for the YY1 -> ESP-FLY COMIC bench course.

This is the second film. The first one - the 47:36 industrial cut under
hardware/video/film/steps - is the FACTUAL source and is not touched by
anything here. Robert, 2026-12-11: "this last video that you made is an
industrial video and it is a good general reference for you to draw upon."
Its 69 steps are already verified against YY1_TOP.csv and YY1_BOTTOM.csv,
so facts are expanded from it, never reinvented.

WHAT IS DIFFERENT, AND WHY
Robert watched film one and said:

    "it considers that the adult can do a lot of the tasks themselves
     without micro steps... I need more content on precisely what the
     viewer must do... you can focus less on the general discussion about
     why they are doing it and make it about specific tasks."

Film one's step 24 is the clearest case. It teaches FIVE physical actions
in one forty-second step - locate the strip (which itself branches on
whether the lane has a pin), tear the film back, columns, rows, pitch -
ends with "Every strip from here is that same sequence", and then steps 25
through 32 each say "same sequence as the last one". Nine more lanes,
taught once, never shown again.

Here, each of those is its own micro-step with its own picture.

THE TEACHING LEDGER
Repeating all eight actions for all ten lanes would be unwatchable in one
long film. It is fine in SEPARATE SHORT VIDEOS, because nobody watches
them in a row - you are at lane 57, you play the lane 57 video. Robert
asked for exactly that split, for a different reason (cheap re-cuts), and
the two reasons happen to want the same structure.

He then set the decay rule himself:

    "anything with the computer needs four teachings before you do not
     show step by step... physical things are to be given in detail twice"
    "if anything is as critical as this then you will make a full step by
     step instruction everytime and note how critical it is"

So, three tiers:

    physical   full detail in the first TWO videos that use it, then short
    screen     full detail in the first FOUR, then a named item on a list
    critical   full, EVERY time, forever - and says that it is critical

The point of putting this in code rather than in my head is that it
becomes countable. audit() below re-derives the ledger from scratch and
fails the build if a step's rendered form disagrees with it.

STEP IDS ARE NOT POSITIONAL
Film one names steps p01..p69 by position, and the narration cache is keyed
on that name. Insert a step and p17 silently becomes a different step while
p17.mp3 stays put; that shipped a 68-step cut carrying 47 steps of six-day-
old narration, and "Nothing failed. Nothing warned. It just said the wrong
things." (build_film.py:490). Ids here are `<video>.<instruction>` -
`lane53.film_back` - which do not move when something is inserted before
them. This is the cheapest possible moment to not inherit that bug.
"""
import re
import os
import io
import csv

JOB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'YY1_JOB')


def _placements():
    """feeder number -> [(designator, rotation, side)], from the job files.

    Read rather than written down. The before-the-oven check has to tell
    the viewer whether the parts on the board SHOULD match each other, and
    the answer is different for every lane: lane 54 is 180/180/0/0 and lane
    62 is 0/0. A sentence I typed would have been right for one and
    confidently wrong for the other.
    """
    out = {}
    for side, fn in (('top', 'YY1_TOP.csv'), ('bottom', 'YY1_BOTTOM.csv')):
        path = os.path.join(JOB, fn)
        if not os.path.exists(path):
            continue
        for row in csv.reader(io.open(path, encoding='utf-8-sig')):
            if len(row) > 7 and row[0] and row[0] != 'Designator':
                feeder = row[7].strip()
                if not feeder.isdigit():
                    continue
                try:
                    rot = float(row[5])
                except (ValueError, IndexError):
                    continue
                out.setdefault(int(feeder), []).append(
                    (row[0], round(rot % 360, 1), side))
    return out


PLACEMENTS = _placements()


def placed_note(lane):
    """What the viewer should expect to see once these are placed."""
    ps = PLACEMENTS.get(lane, [])
    if not ps:
        return None
    if len(ps) == 1:
        return ("there is only one of these on the board, so you have "
                "nothing to compare it against. Check it against the board "
                "itself")
    rots = sorted(set(r for _, r, _ in ps))
    if len(rots) == 1:
        return ("all of these sit the same way round on the board, so they "
                "should agree with each other. If one disagrees, it is "
                "wrong")
    return ("these do NOT all sit the same way round on the board, because "
            "their footprints are turned apart. They are not supposed to "
            "match each other")

# ---------------------------------------------------------------------
# How many videos teach each tier in full before it is assumed learned.
# None means never decays. Robert set these numbers; do not tune them
# without him.
TEACH = {'physical': 2, 'screen': 4, 'critical': None,
         # Not a teaching tier. The contents film describes the other
         # films; its panels are signposts, not steps, so they must
         # never carry a teaching count. None keeps them out of the
         # ledger entirely rather than giving them a count nobody
         # should read.
         'contents': None}

# Robert's ceiling: "each task will be shown up to 4 times step by step
# before that one task can be understood as having been fully shown."
# Critical sits outside the count rather than being a fifth number.
TEACH_CEILING = 4


class Instruction(object):
    """One thing the viewer must learn to do.

    Taught in `full` form until the ledger says it is learned, then in
    `short` form. Both are templates: `{lane}`, `{qty}`, `{value}` are
    filled per use, so lane 57 and lane 53 share one instruction and one
    teaching count rather than being two unrelated blobs of text.
    """

    def __init__(self, iid, kind, title, full, short=None, body=None,
                 img=None, caption=None, expect=None, critical=None,
                 short_title=None, field=None):
        assert kind in TEACH, 'unknown tier %r' % kind
        if kind == 'critical':
            assert critical, '%s is critical but says nothing about why' % iid
        self.id = iid
        self.kind = kind
        self.title = title
        self.short_title = short_title or title
        self.full = full
        self.short = short or full
        self.has_short = short is not None
        self.body = body
        self.img = img
        self.caption = caption
        self.expect = expect
        self.critical = critical
        # (label, value) drawn as a comic value card when there is no
        # photograph of the real screen. NEVER a mock of the machine's UI:
        # see gen_comic_art.assert_no_ui for why an invented control is a
        # correctness problem, not a styling one.
        self.field = field


def I(*a, **kw):
    ins = Instruction(*a, **kw)
    assert ins.id not in INSTR, 'duplicate instruction id %r' % ins.id
    INSTR[ins.id] = ins
    return ins


INSTR = {}

# Where on the feeder screenshot each step's control actually is, as
# (x, y, zoom) in fractions of the IMAGE. The panel pushes in on this and
# ScreenMark rings it, so a wrong row here points the viewer at blank
# background while the narration names a button.
#
# EVERY ROW MEASURED, 14 Dec 2026. Not estimated off a grid, not nudged
# against a rendered frame: each control was found by region-growing its
# own pixels in comic/public/img/manual/feeder_screen.jpeg and taking the
# centre of the resulting box. Two independent detectors agree on the
# Matrix row to within 0.0004.
#
# WHY IT WAS DONE TWICE. The first pass read coordinates off a tenth-grid
# overlay by eye. That found three gross faults but left errors of 0.003
# to 0.021 in six rows - and Robert saw them. He said the Pitch ring was
# "a little off center to far to the right": it was out by 0.005, which
# at that step's 3.0 zoom is about 30 screen pixels. He was right and the
# eyeball was wrong. The worst was `save`, out by 0.021, because the
# earlier value sat on the AND SAVE lettering instead of the house above
# it.
#
# So: a control is measured, never estimated. If a row is ever
# re-measured, grow the region in the screenshot. Do not adjust it by eye
# against a rendered frame - the push-in magnifies by up to 3x, so a
# small data error looks like a large placement error and tempts a nudge
# in the wrong units.
#
# ONE ROW PER LINE. An earlier edit appended `select_feeder` after a
# trailing comment and it vanished into it, so step 7 drew no ring at
# all for weeks without anyone noticing.
FOCUS = {
 # --- APPENDIX, measured 17 Dec 2026 ---------------------------------
 # mount_screen.jpeg is 1269x698, page 13 of the manual, the Mount page.
 # Each control isolated by colour inside a window that only has to
 # CONTAIN it, then the bounding box of the surviving pixels taken and
 # its centre used. Boxes printed too, so a window that clipped a
 # control would have shown as a box touching its own edge.
 #     STEP     x 350-447  y 588-668
 #     counter  x 866-1101 y  32- 90   (the 1 / 1 box, arrows excluded)
 #     SAVE     x 541-610  y 177-222   (largest connected grey region)
 # STEP sits at y 0.8997, inside the caption band, so it takes 2.6 -
 # the value every other bottom-band row in this table already uses
 # (save 0.8991, goto_flexible 0.8700, pick_test 0.8580).
 # The counter is 0.185 of image width; a lift card at 2.6 holds only
 # 0.202, which is too little margin, so that row is 2.4 (0.219).
 'miss_designator':  None,
 'miss_when':        (0.5500, 0.5200, 1.6),   # st_inspect, as inspect_all
 'miss_preview':     (0.3140, 0.8997, 2.6),   # mount_screen, STEP
 'miss_type_it':     (0.7750, 0.0874, 2.4),   # mount_screen, the counter
 'miss_one_not_all': (0.4535, 0.2858, 2.6),   # mount_screen, SAVE
 'miss_why':         (0.4600, 0.4600, 1.5),   # ph_01, as jog_touch
 'miss_by_hand':     (0.7200, 0.5500, 1.8),   # st_handsolder, as not_the_carrier
 # MEASURED ON A DIFFERENT SCREENSHOT. Every other row below is a
 # fraction of manual/feeder_screen.jpeg. This one is a fraction of
 # manual/tape_screen.jpeg, because goto_flexible is the step BEFORE the
 # flexible feeder page opens and it shows the tape feeder page. Check
 # which image a step uses before touching its row.
 #
 # Robert found this one by watching, 14 Dec 2026: "you spoil me with the
 # red circle but none on this step". There was no row at all - the step
 # said "Press FLEXIBLE FEEDER, near the bottom" and rang nothing. It was
 # missed by the audit that found the other faults because that audit
 # compared rows against controls, and a step with no row has no row to
 # compare. Absence is the one fault that kind of check cannot see.
 # The measured centre of this button is (0.3629, 0.8983). The row aims
 # at 0.8700 instead, and that is deliberate, documented and still inside
 # the button, whose measured box runs y 0.8478 to 0.9488.
 #
 # The button sits at the very bottom of the screenshot, and the caption
 # band covers the lower part of the panel. At the button's true centre
 # the ring is half hidden behind the caption. Raising the zoom does not
 # rescue it on its own: the pan is already CLAMPED against the bottom
 # edge of the image, so no amount of panning lifts the control further -
 # only magnification does, and this button is 24% of the frame wide, so
 # a big zoom fills the panel and throws away the "near the bottom"
 # context the instruction depends on.
 #
 # So: 2.6 zoom, matching the other buttons, and aim 22% down from the
 # button's top edge rather than at its middle. The ring is small next to
 # a button this wide, so it still reads as marking the button.
 'goto_flexible':   (0.3629, 0.8700, 2.6),  # FLEXIBLE FEEDER, tape_screen
 # --- the rest are fractions of feeder_screen.jpeg ---
 'select_feeder':   (0.7742, 0.0767, 2.6),  # the 53 / 80 counter
 'jog_head':        (0.7730, 0.4815, 1.9),  # the SLOW circle
 'pick_position':   (0.1517, 0.2749, 2.3),  # the green PICK POSITION button
 'vibration_skip':  (0.1757, 0.4922, 2.6),  # the 400ms Vibration box
 'direction':       (0.4137, 0.4979, 2.8),  # the Direction chooser's blue field
 'matrix_order':    (0.1706, 0.6470, 1.9),  # Rows AND Columns together
 'rows':            (0.1194, 0.6470, 3.0),  # the LEFT Matrix box
 'columns':         (0.2218, 0.6470, 3.0),  # the RIGHT Matrix box
 'pitch':           (0.4247, 0.6470, 3.0),  # the Pitch box
 'pick_test':       (0.0780, 0.8580, 2.6),  # the PICK TEST button
 'save':            (0.9326, 0.8991, 2.6),  # the house, marked AND SAVE

 # PART ONE, measured 15 Dec 2026 the same way as the rows above: each
 # control found by growing its own pixels (bright green on teal, orange
 # on dark teal) and taking the centre of the resulting box. NOT read off
 # a grid - an eyeballed first pass put MANUAL TEST at y=0.496 against a
 # measured 0.4887, an error of 0.0073, larger than the 0.005 Robert
 # spotted unaided on the Pitch ring.
 #
 # WHICH IMAGE EACH ROW BELONGS TO - these are NOT all one screenshot:
 # ZOOMS CORRECTED 15 Dec 2026, after watching the first cut. All six
 # Part One rows were written with a flat 2.0, chosen as a default
 # rather than derived - and `cameras` sits at y=0.9001, which at 2.0
 # projects to y/H = 0.844 on the panel. The caption band covers
 # everything below 0.817, so the two buttons the step NAMES were
 # hidden behind the caption in the delivered file.
 #
 # Where a control lands, for a 'cover' panel at the end of the push:
 #     y/H = 1.0 + z * (iy - 1 + 0.026 + ky/100),   z = zoom * 1.16
 # At zoom 2.6 the same buttons land at 0.797 and clear the band. That
 # is not a coincidence: every bottom-band row already in this table -
 # save 0.8991, goto_flexible 0.8700, pick_test 0.8580 - is 2.6.
 #
 # These three are NO_LIFT, so the panel is the ONLY view of the
 # control; there is no magnified card to rescue an unreadable one.
 'home_files':       (0.3400, 0.4500, 1.9),   # p09_x58, widest view
 'open_manual_test': (0.8392, 0.4887, 2.0),   # p09_x58, has a card
 'pump_valve':       (0.1225, 0.7656, 2.0),   # p14_x77, has a card
 # RETARGETED 15 Dec 2026, second cut. Was the MIDPOINT of the two
 # buttons (0.3790) with no card. At 2.6 that put the button bodies
 # above the caption but left their LABELS behind it, and with no
 # card there was nothing else to read. Only zoom 4.3 clears the
 # labels AND still spans the pair - a one-value window that fails
 # during the push-in itself. So this now points at UP-LOOKING
 # alone and takes a card, which holds it whole (0.110 x 0.102 in a
 # 0.161 x 0.152 window). The panel still shows both buttons; the
 # caption and the title name both. One control shown whole beats
 # two shown illegibly.
 'cameras':          (0.3140, 0.9006, 2.6),   # p14_x77, UP-LOOKING
 'peelers_needle':   (0.1228, 0.5000, 2.3),   # p14_x77, no card
 'jog_coord':        (0.7825, 0.0859, 2.4),   # p14_x77, small text

 # --- PART 2, measured 15 Dec 2026 -----------------------------------
 # Found by growing each control's own pixels (scratchpad/measure.py),
 # then each zoom SOLVED against the caption band rather than chosen
 # (scratchpad/place.py).  Part 1 shipped a flat 2.0 on six rows and
 # two of them had to be re-cut; a zoom is a number with a constraint.
 'params_open':      (0.8416, 0.8156, 2.0),   # p09_x58, 3rd orange button
 'params_password':  (0.7000, 0.4300, 2.4),   # or_00, Password + its note
 'params_record':    (0.4300, 0.5400, 1.9),   # ph_04, the value block
 # 1.3, not 2.0: at 2.0 the panel showed DONE and nothing else, and
 # the step is about what the screen ASKS FOR. DONE and the
 # instruction band are in opposite corners, so one focus cannot
 # hold both; 1.3 reaches the figure's own 'magnetic platen' and
 # 'a new piece of marking paper' labels, and the card still lifts
 # DONE because the card's zoom has a floor of its own.
 'cal_headneedle':   (0.8349, 0.5695, 1.3),   # p19_x94, DONE
 # 1.2 shows picture x 0.175-0.792: the crosshair target, the mark
 # AND the DONE button. At 2.0 it started at 0.299 and the target -
 # the thing the step is named after - was off the panel entirely.
 'cal_marks':        (0.4838, 0.6091, 1.2),   # p20_x97, target + DONE
 'cal_noise':        (0.4866, 0.6096, 2.0),   # p20_x98, DONE + the warning
 'cal_uplook':       (0.2600, 0.4862, 1.8),   # p21_x102, camera view box
 'cal_rotate':       (0.2620, 0.4823, 1.8),   # p22_x105, same box, turned
 # 3.0, not 2.2. The block is a small part of a wide frame and the
 # clamp stops the push centring on it, so magnification is the only
 # lever left: 2.2 showed a 0.343-wide slice, 3.0 shows 0.251.
 'nozzle_station':   (0.1770, 0.3430, 3.0),   # nz_01, the block, not the deck
 'cal_order':        (0.1881, 0.1900, 2.2),   # p18_x90, BOTH cyan buttons

 # --- PART 3, 15 Dec 2026 --------------------------------------------
 # Each one checked by cropping the EXACT window the focus produces,
 # across the whole push and the drift wobble, before any render.
 # carrier_one was 1.4 first: it cut 'PASTE + PLACE' at the top and
 # 'NOT FOR REFLOW' to 'OT FOR REFL', on the one step whose whole
 # point is that you read both labels.
 'carrier_one':        (0.5000, 0.4800, 1.0),   # both labels, whole
 'carrier_heat':       (0.4000, 0.6200, 2.0),   # the hot plate
 'magnet_one':         (0.4200, 0.6000, 1.8),   # strip into the channel
 'shove_test':         (0.4500, 0.6200, 1.8),   # thumb on the carrier
 'origin_push':        (0.1100, 0.7200, 2.0),   # ORIGIN label, card-framed
 'tape_before_heights':(0.4700, 0.6600, 1.9),   # the carrier seen edge on

 # --- PART 5, 15 Dec 2026 --------------------------------------------
 # Every card window and every panel window cropped out of the source
 # and looked at before rendering. Two were wrong on the first try:
 #   height_elsewhere  was 0.597 - the card's right edge then caught the
 #                     filmed machine's own reading. A number on a screen
 #                     is read as an instruction whatever the voice says,
 #                     so the card is framed to cut it off entirely.
 #   height_sum        the 'enter this' column sat within a hair of the
 #                     figure's right margin, and the panel's cover crop
 #                     took the last digit off -0.50. Fixed in the FIGURE
 #                     rather than the framing, where it also protects
 #                     the bench and tutorial videos.
 'tape_needle_first':  (0.1550, 0.4150, 1.3),   # NEEDLE POSITION button
 'tape_pick_order':    (0.0820, 0.8850, 1.3),   # PICK TEST, bottom left
 'height_elsewhere':   (0.5850, 0.4700, 1.4),   # UP and DOWN, head one
 'jog_touch':          (0.4600, 0.4600, 1.5),   # the descending nozzle
 'height_sum':         (0.7200, 0.3000, 1.3),   # the sum and the three rows
 'height_each':        (0.4000, 0.5500, 1.3),   # the numbered feeder bank

 # --- PART 6, 15 Dec 2026 --------------------------------------------
 # nozzle_table sat at fy 0.45 first and cut the External Diameter row
 # off the bottom - the one row that carries the decision. 0.54 keeps
 # the model names, the illustrations and the diameters together.
 # station_empty and change_four are the SAME photograph framed at
 # opposite corners: the station block at far left, the AUTO NOZZLE
 # CHANGE screen at right. The screen's right edge (the Pick Up column)
 # is past 0.9147, which a cover crop on this aspect can never reach,
 # so the card does that reading instead - it crops the source file and
 # has no such limit.
 'nozzle_table':       (0.5000, 0.5400, 1.0),   # whole table, diameters in
 'nozzle_fit':         (0.4500, 0.5000, 1.5),   # hands on the nozzle
 'station_empty':      (0.1770, 0.3430, 2.6),   # the station block
 # Was (0.8900, 0.7800, 1.6) with a lift. The card can reach the
 # corner the panel cannot, but ScreenLift puts the card on the side
 # AWAY from the ring, and with the ring at the frame's right edge
 # that side is the screen itself - the card covered the thing it was
 # magnifying. Ring the Tips line instead: it is the manufacturer's
 # own collision warning, it is what the narration quotes, and it sits
 # clear of the caption band.
 'change_four':        (0.7500, 0.7950, 1.7),   # the Tips line itself
 'two_heads':          (0.4700, 0.4200, 1.6),   # his own two heads
 'one_today':          (0.6625, 0.5400, 1.0),   # the CN220 column

 # --- PART 7, 15 Dec 2026 --------------------------------------------
 # g_paste_thermal.png is 1920x1080, aspect 1.778 in a 1.556 panel, so
 # 'cover' crops the sides and ate the first letter of every headline
 # line - "Your" became "our". No focus fixes that: the pan clamp pins
 # the window and zoom 1.0 is already the widest. So the IMAGE was
 # padded to 1920x1234, aspect 1.556, as g_paste_thermal_pad.png, with
 # 20 px on top and 134 below so the content rides above the caption
 # band. The original is untouched and still used by film one.
 #
 # lift_straight was first framed at (0.42, 0.56, 1.5), which centred
 # the board rather than the lift, and on that board the deposits read
 # ambiguously as placed parts. Moved up and left onto the hand and the
 # parting foil, which is what the step is actually about.
 'paste_warm':         (0.5000, 0.5000, 1.0),   # the whole figure
 'jig_why':            (0.5000, 0.4500, 1.3),   # pocket and TOP EDGE
 'stencil_one_sheet':  (0.5000, 0.5700, 1.6),   # foil down over board
 'squeegee_pass':      (0.5300, 0.6300, 1.6),   # the blade and the bead
 'lift_straight':      (0.3300, 0.3800, 1.7),   # the foil parting
 'print_inspect':      (0.5500, 0.6800, 1.8),   # deposits, in the hand
 'foil_clean':         (0.6000, 0.6800, 1.5),   # paste left on the foil
 # fy was 0.4200, which left a band of overhead ceiling light across
 # the top eighth of the panel. 0.4800 drops it out of frame and the
 # coordinate line still sits well clear of the caption band.
 'pcb_origin':         (0.6200, 0.4800, 1.9),   # Logical Coordinate

 # --- PART 8, 15 Dec 2026 --------------------------------------------
 # Every window here was checked against the SUBTITLE BAND first, per
 # the rule part seven added: pv_01, pv_03 and pv_04 all carry burned-in
 # captions from the source video at picture y 0.90 to 0.96.
 #   pv_03 window ends 0.859  - subtitle out of frame
 #   pv_04 window ends 0.687  - subtitle well out of frame
 #   pv_01 window ends 0.916, caption band starts 0.837 - the sliver in
 #         frame sits behind the caption
 'tape_rehearsal':     (0.4700, 0.6000, 1.7),   # board onto the rail
 'read_the_filename':  (0.8000, 0.7000, 2.0),   # the loaded job screen
 'step_first_few':     (0.7800, 0.6200, 1.8),   # down-looking crosshair
 'let_it_run':         (0.6500, 0.4000, 1.5),   # the head, mid-run
 'lift_before_heat':   (0.4200, 0.6200, 1.7),   # tweezers on the board
 'hotplate_not_oven':  (0.5500, 0.6800, 1.7),   # board on the plate

 # --- PART 9, 15 Dec 2026 --------------------------------------------
 # fig_solder_temps.png is 1155x840, aspect 1.375 in a 1.556 panel, so
 # 'cover' crops top and bottom AND the caption band then eats the 95 C
 # row - the single most important line on the figure. Split in two,
 # each half padded to 1271x817 (aspect 1.556) with the slack BELOW the
 # content, so the caption lands on padding: fig_wire_top.png and
 # fig_wire_bot.png. fig_solder_temps.png itself is untouched.
 #   top  content y 0.055..0.569, window caption starts 0.730
 #   bot  content y 0.055..0.590, window caption starts 0.730
 # The top crop first ended at 0.46 of the figure and cut the Sn63/Pb37
 # description in half; 0.50 keeps it whole.
 #
 # not_the_carrier was first framed at (0.42, 0.55, 1.7), which filled
 # the panel with machine and left the hands and iron small in a corner.
 # Moving it to (0.72, 0.55) fixed the framing and broke the ring: 0.72
 # is bare glove. Measured, an eighty by eighty patch there is mean RGB
 # 1.1/5.0/5.6, standard deviation 3.7 - a flat black field with nothing
 # in it - while the board reads 94/108/105 at deviation 82.4. The ring
 # sat on nothing for the whole step and the board was outside it.
 # (0.5509, 0.5736) is the centre of the board's own green pixels, grown
 # from a window three times its size and checked not to touch that
 # window. Zoom stays 1.8: 2.2 framed a little tighter but costs about a
 # quarter more upscaling on a 1376-pixel source, which shows at 4K.
 # fig_board_map at zoom 1.25 clipped "TOP", "18 parts" and the end of
 # the bottom caption; 1.1 holds the whole figure with the legend clear.
 'why_by_hand':        (0.3000, 0.5200, 1.6),   # the bare second side
 'wire_choice':        (0.5000, 0.3000, 1.0),   # 217 avoid, 183 workable
 'wire_never':         (0.5000, 0.3200, 1.0),   # 138 the limit, 95 never
 'not_the_carrier':    (0.5509, 0.5736, 1.8),   # measured: the board itself
 'one_kind':           (0.4500, 0.6200, 1.6),   # white strip, red strip
 'check_eleven':       (0.4500, 0.6800, 1.6),   # tweezers on a part
 'inspect_all':        (0.5500, 0.5200, 1.6),   # board at the magnifier
 'j1_last':            (0.5200, 0.5000, 1.1),   # both sides, and the key

 # --- PART 10, 15 Dec 2026 -------------------------------------------
 # g_props_off.png is used twice and the two windows must not be the
 # same picture. The quad sits left of centre and the four props lie
 # to its RIGHT, so (0.33, 0.52) is the aircraft with four bare motor
 # shafts, and (0.72, 0.55) is the props on the bench. First measured
 # as (0.16,0.72) and (0.35,0.74) - both landed on the aircraft and
 # NEITHER showed the props, which is the whole point of step four.
 # st_failsafe_test.png likewise twice: the transmitter in hand, then
 # the aircraft itself, where the battery goes.
 'frame_and_props':    (0.2200, 0.4500, 1.6),   # hands on the frame
 'flash_it':           (0.5200, 0.5000, 1.7),   # the USB going in
 'armed_at_boot':      (0.3300, 0.5200, 1.7),   # four bare shafts
 'props_off':          (0.7200, 0.5500, 1.9),   # the props, set aside
 'failsafe_gaps':      (0.1900, 0.5900, 1.8),   # the transmitter
 'two_kills':          (0.3100, 0.7600, 1.8),   # the aircraft itself
 'first_flight':       (0.4200, 0.6000, 1.5),   # the tether, tied on

 # --- PART 4 COMPLETION, 15 Dec 2026 ---------------------------------
 # NeoDen_YY1_deck_feeders.jpg is a real photo, 2576x1932, aspect 1.333,
 # NARROWER than the 1.556 panel, so cover crops top and bottom. At
 # zoom 1.0 the whole deck still reads: feeder banks left and right,
 # blue strip trays down the middle. That is the picture the numbering
 # rule needs, so no push.
 # st_reel_load.png is used TWICE and must differ: the reel held in the
 # hands, then the tape going flat into the lane.
 'lane_numbers':       (0.5000, 0.5000, 1.0),   # the whole deck
 'reel_one':           (0.4700, 0.3500, 1.5),   # the reel in the hands
 'reel_two':           (0.6200, 0.5000, 1.8),   # tape flat into the lane
 'reel_three':         (0.6200, 0.5000, 1.8),   # same picture, the tape into the lane
 'tray_check':         (0.5000, 0.6200, 1.4),   # the loaded tray
}

# --- loading a strip lane ---------------------------------------------
# Every fact here comes from film one's step 24 (make_steps.py, 'Lane 53')
# and SETUP_MAP section 2. Nothing is invented.

I('no_part_yet', 'critical',
  title='Check the strip exists',
  critical='ON 14 DECEMBER 2026 THERE WAS NOTHING TO LOAD IN THIS LANE',
  body='Everything after this is worth knowing. None of it is worth doing '
       'until the strip is in your hand.',
  full="Before anything else, something about this lane in particular. On "
       "the day this film was made, the fourteenth of December twenty "
       "twenty six, there was no strip of {value} here to put in it. The "
       "reason is worth hearing, because it catches people out: "
       "{missing}.{stakes} Now, if you are holding the strip today, "
       "then good - "
       "that check has passed, and you can forget this and carry straight "
       "on. If you are not, stop here and order it first. Everything that "
       "follows sets the machine up to pick from this lane, and it will "
       "do exactly that whether or not there is anything in it. The "
       "procedure is still worth watching and it does not change when the "
       "part arrives. Just do not walk away believing lane {lane_word} is "
       "loaded when it is empty.",
  short='On 14 Dec 2026 there was no strip of {value} here. Check first.',
  short_title='Got the strip?',
  img='g_load_lane.png',
  caption='A lane set up with nothing in it is still set up',
  # NOT 'a {value} strip': lane 58's spoken value is 'the M P U six oh
  # five oh', which made this read 'a the M P U...'. {value} carries its
  # own article on some lanes and not others, so it can never follow one.
  expect='A strip of {value} is in your hand, or you stop here.'),

I('find_lane', 'physical',
  title='Find lane {lane}',
  body='Nine lanes take strips: fifty three, and fifty five to sixty two. '
       'They all load the same way.',
  full="Lane {lane_word}. Before you pick anything up, put your finger on "
       "it. "
       "The strip lanes start at fifty three. A strip lane has no number "
       "on the machine. You choose the number on the screen, and you "
       "teach the machine where that lane is. So put your own label on "
       "it now. Nine strip lanes are used on this board, and they all "
       "load the same way.",
  short="Lane {lane_word}. Find it first.",
  short_title='Lane {lane}',
  img='toon/lane53_find.png',
  # Caption rewritten 12 Dec 2026. It used to read "(2) is the strip
  # feeder tray", which pointed at a numbered callout on the manual's
  # own page-24 figure. That figure has been replaced by a photograph
  # of Robert's actual machine, labelled in words rather than numbers
  # - his own request: "it would be nice to see what 1 thru 8 are
  # meaning as a written word on the page". There is no "(2)" to point
  # at any more, so the caption must not name one.
  caption='A sketch. Put your own label on the lane',
  expect='Your finger is on lane {lane}.'),

I('read_label', 'critical',
  title='Read the label',
  body='The parts cannot be told apart by eye. The label is the only thing '
       'that can tell you.',
  full="Now read the label on the strip. This one is {value}. There is "
       "another strip in the same tray whose parts look exactly the same "
       "sitting in the pocket, and you cannot tell them apart by eye, not "
       "with the best light in the world. The label is the only thing that "
       "knows. Read it every time, on every strip, even when you are sure.",
  # critical never decays, so `short` is never reached - but it is set
  # anyway so that a future tier change cannot silently produce no words.
  short="Read the label. It is {value}.",
  img='toon/lane53_label.png',
  caption='{value}',
  critical='Two strips look identical in the pocket. '
           'The label is the only way to tell. Read it.'),

I('check_pin', 'physical',
  title='Pin, or no pin?',
  body='Which one you have changes what you do next, so look before your '
       'hands are full.',
  full="Look at the front of the lane. You want to know whether there is a "
       "small pin standing up. Some lanes have one and some do not, and "
       "which one you have changes the very next step. Look now, while your "
       "hands are still empty.",
  short="Look at the front of the lane. Pin, or no pin?",
  img='toon/lane53_pin.png',
  caption='Look for an upright pin',
  expect='You know whether this lane has a pin.'),

I('locate', 'physical',
  title='Locate the strip',
  body='Both methods do the same job: put the parts back in the same place '
       'every time you change a strip.',
  full="If there is a pin, drop one of the sprocket holes in the strip over "
       "it. If there is no pin, this is a lane you printed yourself, so "
       "slide the strip in through the mouth until it stops against the "
       "ridge at the far end. Both do the same job. They stop the strip "
       "sliding, so the parts are in the same place every time.",
  short="Locate the strip so it cannot slide. Hole over the pin, or slide "
        "it to the far ridge.",
  img='toon/lane53_locate.png',
  caption='Sprocket hole over the pin',
  expect='The strip is located and will not slide.'),

I('film_back', 'physical',
  title='Tear the film back',
  body='Plastic embossed tape slides more than paper. Tension it tighter.',
  full="Tear the cover film back. Pull it low and flat along the strip, "
       "not upward, and pull it slowly. If you snatch it, the parts come "
       "up out of the pockets with the film.",
  short="Film back, low and flat.",
  img='toon/lane53_film.png',
  caption='Pull low and flat — never upward',
  expect='The pockets are open and the parts are still in them.'),

# --- the screen half --------------------------------------------------
# Robert, 2026-12-11: "we are teaching someone who has never worked with
# this machine and with any part of this knowledge. you must show every
# step and give detailed step by step instructions."
#
# The earlier draft of this file went straight to "set columns to one",
# which silently assumed the learner had already found the Feeder Settings
# page, pressed FLEXIBLE FEEDER, and selected feeder 53. It also never told
# them to SAVE. Every step below is sourced from the manual, pages 15 and
# 16, sections 3.4 / 3.4.1 / 3.4.2 - not invented, not remembered.
#
# IMAGERY: the real manual figure, authorised by Robert - "well use the
# company manual picture of a feeder screen if that is what you need."
# Never a generated screen: see gen_comic_art.assert_no_ui.
SCREEN = 'manual/feeder_screen.jpeg'
TAPE_SCREEN = 'manual/tape_screen.jpeg'

I('band_check', 'physical',
  title='Every {mark1} the same way',
  critical='EVERY {mark1} MUST POINT THE SAME WAY',
  body='Check the strip before you touch the screen. Nothing on the screen '
       'can rescue a part that is turned round in the tape.',
  # REWRITTEN 14 Dec 2026. This used to open "Each one carries a band
  # printed across one end. That {mark1} marks the cathode" - with the
  # band and the cathode HARDCODED, whatever part the lane held. That is
  # right for lane 54 and wrong for every other mark lane: lane 57 is a
  # MOSFET and has no cathode, and lane 58 is an IMU whose dot marks pin
  # one. The bug predates lane 58 and was already reaching lane 57.
  # It survived because the sentence reads perfectly well - it just
  # describes the wrong part. {mark} and {marks} now come from ORIENT.
  full="Before you go near the screen, look along the open strip at the "
       "parts themselves. Each one carries {mark}. That {marks}, and it is "
       "the only thing telling you "
       "which way round the part is. {compare} The screen setting you are "
       "about to make describes the "
       "whole strip at once, so it can tell the machine which way they all "
       "face, but it cannot know that one of them disagrees. That part will "
       "be fitted backwards, the board will not work, and nothing will warn "
       "you.",
  short="{short_line}",
  img='g_cut_strip.png',
  caption='Every {mark1} the same way along the tape',
  expect='{expect_line}'),

I('verify_placed', 'physical',
  title='Check them before the oven',
  critical='THE MACHINE CANNOT SEE WHICH WAY ROUND A PART IS '
           '- YOU ARE THE ONLY CHECK',
  body='The paste is still wet. This is the last moment a wrong one costs '
       'you nothing.',
  full="One last thing, and it is the answer to the warning you have just "
       "been given. The feeder setting tells the machine which way the "
       "parts lie in the strip, and it believes that about all of them. It "
       "has a camera, but the camera is there to find the board and to be "
       "calibrated, not to read the printing on a part. You can prove that "
       "to yourself from the setting itself: if the machine could see which "
       "way round a part was, it would not need you to tell it the "
       "Direction. It is told, and it believes what it is told. So you are "
       "the check, and the moment "
       "to do it is after the machine has placed these and before anything "
       "goes near the oven, while the paste is still wet and a part lifts "
       "off with tweezers. Be careful here: "
       "{placed}. So do not simply check that they all agree with each "
       "other. Check each one against the place it is sitting in.",
  short="Before the oven, check each one against the board. {placed}.",
  img='st_strip_load.png',
  caption='Check each against the board, not against each other',
  expect='Each part matches its own footprint, not its neighbour.'),

I('led_test', 'physical',
  title='Do not trust the marking',
  critical='AN L E D MARKING IS NOT DEPENDABLE - TEST ONE',
  body='Different makers mark L E D s differently. The meter is the only '
       'answer that is true for every one of them.',
  full="This is the one you cannot do by eye, and it is worth knowing why. "
       "A diode tells you which way round it is with a band printed across "
       "one end, and that band means the same thing on everybody's diodes. "
       "An L E D does not. One maker uses a green line, another a notch, "
       "another a chamfered corner, another a dot, and there are real cases "
       "of one colour in a family being marked the opposite way round from "
       "the rest. You have three different L E D part numbers on this "
       "machine, from different makers, so a rule you learn on one of them "
       "can be wrong on the next. Do this instead. Take one part off the "
       "strip, set a multimeter to diode test, and touch a probe to each "
       "end. Red lead on the anode, black lead on the cathode, and the part "
       "will glow, faintly, but you will see it. Now you know which end is "
       "which on this part, from this reel. Put it back the way it came "
       "out, look along the strip, and you can see which way they all lie.",
  short="Test one with a meter on diode test. Do not go by the marking.",
  img='g_cut_strip.png',
  caption='Diode test. Red on anode, black on cathode. It glows.',
  expect='You know which end is the cathode on this reel.'),

I('goto_flexible', 'screen',
  title='Open the Flexible Feeder page',
  body='Lanes 1 to 52 are tape reels and live on a different page. Yours '
       'are not there.',
  full="The settings live on a screen, and there is more than one. The page "
       "you start on is Tape Feeder, which is lanes one to fifty two, and "
       "your lane is not on it. Near the bottom of that page is a wide "
       "button marked Flexible Feeder with a down arrow. Press it. The "
       "page changes, and the heading at the top left now reads Flexible "
       "Feeder. Lanes fifty three to eighty live here.",
  short="Open the Flexible Feeder page.",
  img=TAPE_SCREEN,
  caption='Press FLEXIBLE FEEDER, near the bottom',
  expect='The heading reads FLEXIBLE FEEDER.'),

I('select_feeder', 'screen',
  title='Select feeder {lane}',
  body='The counter at the top right says which lane you are editing. '
       'Check it before you change anything.',
  full="Top right of the page there is a counter. It reads a number, then a "
       "slash, then eighty. That is which feeder you are about to edit. "
       "Get it to {lane_word} in one of two ways: press the green left and "
       "right arrows either side of it until it reads {lane_word}, or tap "
       "the number itself and type {lane_word} in. Check it before you "
       "touch anything else, because every setting below belongs to "
       "whichever feeder that counter is showing.",
  short="Set the counter at the top right to {lane_word}.",
  img=SCREEN,
  caption='The counter must read {lane} / 80',
  expect='The counter reads {lane} / 80.'),

I('jog_head', 'screen',
  title='Drive the head over the first part',
  body='The four big arrows move the head. Watch the machine, not the '
       'screen.',
  full="Right side of the page, four big white arrows around a round button "
       "marked SLOW. Those arrows drive the head. Press them until the "
       "nozzle is sitting directly over the first part on your strip, the "
       "one nearest the front. Watch the head itself while you do this, not "
       "the screen. Get it as close to the centre of that part as you can. "
       "If it is moving too fast to place accurately, the round button "
       "marked SLOW is there for exactly that.",
  short="Arrows on the right. Drive the nozzle over the first part, the "
        "one nearest the front.",
  img=SCREEN,
  caption='The four arrows drive the head. SLOW is in the middle.',
  expect='The nozzle sits over the centre of the first part.'),

I('pick_position', 'screen',
  title='Press PICK POSITION',
  body='This is the machine writing down where your strip is. Nothing else '
       'on this page does that.',
  full="With the nozzle over that first part, press the green button marked "
       "Pick Position, top left. The X and the Y underneath it change to "
       "where the head is standing right now. That is the whole point of "
       "this step: everything else on this page describes what your strip "
       "looks like, how many parts and how far apart, but this is the only "
       "setting that says where on the table it actually is. Get this wrong "
       "and the machine will pick beautifully from empty air.",
  short="Nozzle over that first part, then press Pick Position, top left.",
  img=SCREEN,
  caption='PICK POSITION records where the head is standing',
  expect='X and Y have changed to the position you drove to.'),

I('vibration_skip', 'screen',
  title='Leave Vibration alone',
  body='It belongs to a vibration feeder. Yours is a strip.',
  full="You will see a box marked Vibration, with a number of milliseconds "
       "in it. Do not change it. That setting belongs to a vibration "
       "feeder, which is a different kind of feeder that shakes parts "
       "loose. Yours is a strip. The manual is plain about it: other "
       "feeders do not need this parameter. Leave it exactly as you found "
       "it and move on.",
  short="Vibration is not yours. Leave it.",
  img=SCREEN,
  caption='Vibration — not for strips. Do not touch.',
  expect='Vibration is unchanged.'),

I('direction', 'screen',
  title='Choose the Direction',
  # REWRITTEN 14 Dec 2026. Both of these were hardcoded for lane 53 and
  # SPOKEN ON ALL TEN LANES: "it does not matter which you choose,
  # because a resistor works the same way round either way". On lanes
  # 54, 57, 58, 59, 61 and 62 that is the opposite of the truth, and it
  # played UNDER the red banner this same file injects for those lanes -
  # "THIS LANE HAS A RIGHT WAY ROUND - GET THE DIRECTION EXACTLY RIGHT".
  # The banner was already per-lane; the narration never was.
  #
  # Found by extracting a frame from the finished lane 58 render and
  # reading the screen against the subtitle cue. It is in the shipped
  # lane54 files too - the diode lane - so those are wrong on disk.
  #
  # The non-polarity wording no longer says "a resistor" either: lane 55
  # is a ceramic capacitor and lanes 53, 56 and 60 are resistors, so the
  # sentence now says "this part", which is true of all four.
  #
  # The polarity wording does NOT name an angle. Which angle is right
  # depends on how the strip is lying in the lane, which no file here
  # knows - see the lane 58 banner. It stays a look-and-set, then
  # PICK TEST.
  body='{direction_body}',
  full="Next to Vibration is Direction, with Choose underneath it. Direction "
       "is the angle the part lies at on the strip. The manual gives you "
       "four angles and you pick one by clicking it. {direction_note}",
  short="Set Direction to match the way the parts lie in the strip.",
  img=SCREEN,
  caption='Direction — four angles, click to choose',
  expect='One of the Direction arrows is selected.'),

I('matrix_order', 'screen',
  title='Read the Matrix row',
  body='The screen lays them out backwards from the way people say them. '
       'Look before you type.',
  full="Find the row labelled Matrix. There are two boxes with a times sign "
       "between them, and the order on the screen is the opposite of the "
       "way people say it. The box on the LEFT is Rows. The box on the "
       "RIGHT is Columns. Everyone says columns and rows, in that order, "
       "so the words point you at the wrong box first. Read the small "
       "label under each box before you touch either of them.",
  short="Matrix row: Rows on the left, Columns on the right.",
  img=SCREEN,
  caption='LEFT is Rows.  RIGHT is Columns.',
  expect='You can point at the Rows box and the Columns box.'),

# Rows BEFORE columns, deliberately. The screen reads left to right as
# Rows then Columns, so teaching them in that order matches what the eye
# does. Film one says "columns one, rows two", which is correct and points
# at the right-hand box first - safe for Robert, not safe for a beginner.
I('rows', 'screen',
  title='Rows = {qty}',
  body='Rows is the LEFT box. It is always the number of parts on the '
       'strip.',
  full="Start with the left box, the one labelled Rows. Tap it and enter "
       "the number of parts on your strip, which here is {qty_word}. Rows "
       "is always the part count, never a fixed number. The manual calls "
       "this the number of horizontals. If you load a strip of four later "
       "on, rows is four. Count the parts if you are not certain.",
  short="Rows, the left box, {qty_word}.",
  short_title='Rows = {qty}',
  img=SCREEN,
  # {qty_parts}, not '{qty} parts': lanes 58 and 59 hold ONE part and
  # the caption read "1 parts". The only numeral-plural mismatch in
  # any on-screen string, found by rendering a lane-58 frame and
  # reading the caption off it.
  caption='Rows — the LEFT box. {qty_parts}.',
  expect='The left box reads {qty}pcs.'),

I('columns', 'screen',
  title='Columns = 1',
  body='Columns is the RIGHT box. On a strip it is always one.',
  full="Now the right box, the one labelled Columns. Tap it and enter one. "
       "On a strip it is always one, on every strip, every time. A strip is "
       "a single line of parts, so there is only ever one column. The "
       "manual calls this the number of verticals and says it is one. If "
       "you ever find yourself typing a two in here, you are not looking at "
       "a strip.",
  short="Columns, the right box, one.",
  img=SCREEN,
  caption='Columns — the RIGHT box. Always 1 on a strip.',
  expect='The right box reads 1pcs.'),

I('pitch', 'screen',
  title='Set the pitch',
  body='Pitch is the distance from the centre of one part to the centre of '
       'the next.',
  full="To the right of the Matrix boxes is Pitch. Pitch is the distance "
       "from one part to the next one along the strip, measured centre to "
       "centre, in millimetres. The manual calls it the spacing. Measure it "
       "if you do not know it, and type it in.",
  short="Set the pitch.",
  img=SCREEN,
  caption='Pitch — to the right of the Matrix boxes',
  expect='Pitch holds the spacing of your strip.'),

I('pick_test', 'screen',
  title='Press Pick Test',
  body='It rehearses the pick without touching the part, so a wrong '
       'setting costs you nothing.',
  full="Bottom left there is a button marked Pick Test, and underneath it, "
       "simulate from first position. Press it. The head will go through "
       "the motion of picking from this lane without actually picking "
       "anything up. The manual is explicit: the nozzle will not pick the "
       "component. Watch where the head goes. If it arrives over your "
       "strip, your settings are right. If it goes somewhere else, "
       "something above is wrong, and it has cost you nothing to find out.",
  short="Press Pick Test and watch where the head goes.",
  img=SCREEN,
  caption='PICK TEST — rehearses, picks nothing',
  expect='The head arrives over your strip.'),

I('save', 'screen',
  title='Save before you leave',
  body='Leaving any other way throws the lane away and the screen will not '
       'warn you.',
  full="Last, and do not skip it. Bottom right there is a blue house "
       "button, and underneath it the words AND SAVE. That is how you "
       "leave this page. Press it. Everything you just typed is written "
       "down. If you walk away any other way, the lane you just set up is "
       "gone, the screen will not stop you, and you will not find out "
       "until the machine picks from the wrong place.",
  short="Leave by the house button marked AND SAVE.",
  img=SCREEN,
  caption='The house button, marked AND SAVE',
  expect='You are back at the home screen and lane {lane} is saved.'),


# ---------------------------------------------------------------------
# Videos. One short video per bench task, which is what makes "assume
# nothing" affordable and a bad step cheap to re-cut.

WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six',
         7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}

TENS = {50: 'fifty', 60: 'sixty', 70: 'seventy', 80: 'eighty', 90: 'ninety'}


def spoken(n):
    """53 -> 'fifty three'. The voice must never read a numeral."""
    n = int(n)
    if n in WORDS:
        return WORDS[n]
    t, u = (n // 10) * 10, n % 10
    if t in TENS:
        return TENS[t] + (' ' + WORDS[u] if u else '')
    return str(n)


class Video(object):
    def __init__(self, vid, title, subtitle, uses):
        self.id = vid
        self.title = title
        self.subtitle = subtitle
        self.uses = uses          # [(instruction_id, params), ...]


def V(vid, title, subtitle, uses):
    v = Video(vid, title, subtitle, uses)
    VIDEOS.append(v)
    return v


VIDEOS = []

# The ten strip lanes, read straight out of YY1_JOB/YY1_TOP.csv and
# YY1_BOTTOM.csv on 2026-12-11, not from memory and not from film one.
# `value` is SPOKEN - written the way Natasha has to say it, not the way
# the reel is printed.
#
# Lanes 53 and 56 are the pair the critical step exists for:
# 0805W8F2000T5E is 200 ohm, CRCW0805100RFKEA is 100 ohm. Both 0805, both
# plain black chips, nothing on the part itself to tell them apart.
# CAUGHT 2026-12-11, before any of lanes 54-62 were rendered: an earlier
# version of this table carried only lane, qty and value, and would have
# silently DROPPED three things film one already teaches - the nozzle, the
# side-two flag, and lane 58 being the 12 mm lane at pitch 8. A second film
# that quietly knows less than the first one is a regression dressed as a
# restyle. Nozzle/side/note are read from make_steps.py:558-698 and agree
# with YY1_TOP.csv / YY1_BOTTOM.csv.
#
# `side2` means the part is placed by the machine but belongs to the hand-
# soldered side; `note` is a lane that does not behave like the other nine.
LANES = [
    # lane qty  spoken value                          short subtitle        nozzle  side2 note
    (53, 2, 'two hundred ohm',                   'Two hundred ohm',     'CN100', False, None),
    (54, 4, 'a one N four one four eight diode', 'Diodes D1 to D4',     'CN100', True,  'polarity'),
    (55, 2, 'nought point oh one microfarad',    'Point oh one microfarad', 'CN100', False, None),
    (56, 2, 'one hundred ohm',                   'One hundred ohm',     'CN100', False, None),
    (57, 4, 'an S I twenty three hundred, S O T twenty three',
            'Transistors Q1 to Q4',                                     'CN140', True,  'polarity'),
    (58, 1, 'the M P U six oh five oh',          'The M P U',           'CN220', False,
            'twelve millimetre lane, pitch eight'),
    (59, 1, 'the green L E D',                   'Green L E D',         'CN100', False, 'polarity'),
    (60, 2, 'one hundred and fifty ohm',         'One fifty ohm',       'CN100', False, None),
    (61, 3, 'the red L E D and the two tail lights',
            'Red L E D and tails',                                      'CN100', False, 'polarity'),
    (62, 2, 'the two head lights',               'Head lights',         'CN100', True,  'polarity'),
]

# Only lane 53 is RENDERED for now - Robert: "since we are making one video
# at a time that I will review let us simply start." The other nine are
# entered anyway, because the ledger is only correct if it can see the real
# running order: what has decayed by lane 57 depends on lanes 53 to 56
# existing before it. Entering them costs nothing and rendering them is a
# separate decision.
#
# STILL TO ADD, and deliberately not invented here: lanes 54, 57, 58, 59,
# 61 and 62 hold orientation-sensitive parts - diodes, transistors, the
# MPU-6050, three LEDs. Each needs its own critical instruction about which
# way round the part goes, taken from the real procedure.
# An instruction that is merely useful on a plain lane becomes critical on
# a lane whose parts have a right way round. Direction is the clearest
# case: on lane 53's resistors it does nothing, and on lane 54's diodes it
# decides whether all four go in backwards. So criticality is a property of
# the INSTRUCTION AND THE LANE TOGETHER, not of the instruction alone.
LANE_NOTE = {}
POLARITY_CRITICAL = {'direction'}

# WHICH LANES HOLD A PART WITH A RIGHT WAY ROUND.
#
# Read off YY1_JOB/YY1_TOP.csv and YY1_JOB/YY1_BOTTOM.csv - the machine's
# own job files, which name the part and its feeder lane - cross-checked
# against the BOM. Diodes, MOSFETs, an IMU and four LEDs.
#
# THIS USED TO BE DERIVED FROM `note` AND THAT WAS A BUG. `note` holds one
# value per lane, and lane 58's slot is taken by 'twelve millimetre lane,
# pitch eight', which is a real fact film one teaches and cannot be
# dropped. So lane 58 - the MPU-6050, the single most orientation-critical
# part on the board - failed the `note == 'polarity'` test and was built
# as an ordinary lane: 17 scenes instead of 19, and a Direction step of
# 155 frames where lanes 57 and 59 get 1019.
#
# Nothing looked wrong. The lane built, rendered and played. It just
# quietly taught less, on the one part where getting it backwards gives
# you a flight controller with rotated axes rather than a board that is
# obviously dead. Found 14 Dec 2026 while measuring the series runtime
# and wondering why lane 58 was 1:39 when its neighbours were 4:30.
#
# A lane is a polarity lane because of what sits in it, so it is stated
# here as its own fact and never inferred from a field that means
# something else.
POLARITY_LANES = {54, 57, 58, 59, 61, 62}
POLARITY_IDS = {'lane%d' % n for n in POLARITY_LANES}

# Lanes that had NO STRIP TO LOAD when this film was made, 14 Dec 2026.
#
# SOURCED, not inferred. PARTS_ON_HAND_2026-12-12.md:68 and :71 (the
# feeder gap table), :95-102 (why the capacitor kit does not fit), and
# hardware/INVENTORY_CHECKLIST.md:28 and :62-65. Both files were written
# from labels Robert photographed at the bench, and PARTS_ON_HAND says in
# terms at :120 to treat the list as closed and not re-ask. Do not ask
# him about stock; grep these two files.
#
# WHY THE VIDEO SAYS THIS AT ALL. A lane video teaches the operator to
# set a feeder up. If the strip does not exist, the whole setup is
# theatre: the machine ends up configured to pick from an empty lane.
# That is worth thirty seconds at the top of the film.
#
# WHY IT IS WORDED AS A DATED CHECK. A file can be superseded in place
# with a banner. A 400 MB video cannot. So the narration states a dated
# observation and asks the operator to check, rather than asserting a
# stock level that goes stale the day the parts arrive. Bought the part?
# The check passes and the film is still true.
#
# WORTH NOTICING: both lanes fail the same way. What is on hand is the
# right COMPONENT in the wrong BODY - a GY-521 carries a real MPU-6050,
# the electrolytic kit carries real capacitance. Neither can come off a
# strip, so neither is the part. "Do you have one?" is the wrong
# question; "can the machine feed it?" is the right one.
# WHICH LANES GET THIS, AND WHY 53 AND 59 DO NOT.
#
# The test is STRUCTURAL, not confidence. The advisory fires when the
# part on hand cannot be fed from a strip however long you look in the
# bags - wrong body, wrong pitch, wrong form. It does NOT fire on an
# inventory question a human settles at the bench in ten seconds.
#
#   55  electrolytic cans where 0805 chips are needed  -> STRUCTURAL, fires
#   58  the chip already soldered to a breakout board  -> STRUCTURAL, fires
#   53  200 ohm "should be in the CHANZON kit, confirm by eye"
#         -> right form, right tape. Confidence. Does not fire.
#   59  green LED "PROBABLY - 5-colour 0805 assortment"
#         -> right form, right tape. Either the bag holds a green 0805 or
#            it does not, and looking settles it. Confidence. Does not
#            fire. A dated advisory here would be noise, and noise in a
#            warning slot is how warnings stop being read.
#
# Lanes 53 and 59 were measured against this test and deliberately
# excluded. Recorded here because the next lane this decides must be
# decided by the rule, not by whichever rows happened to be in view.
#
# Outside the lane videos the same test catches J1 (XH 2.54 where PH 2.0
# is needed - right function, wrong pitch) and the solder paste
# (Sn42Bi58 - real solder, wrong alloy for this profile). One question in
# all four: not "do you have one" but "can this process consume it".
NO_PART_YET = {
    55: 'the only eight-oh-five kit here is resistors, and the capacitor '
        'kit beside it is aluminium electrolytic - cans, polarised, and '
        'starting at one microfarad, which is a hundred times this value. '
        'They will not sit on the pads and they do not come on tape',
    # 'GY-521' is spelled out because this string is SPOKEN. The ledger
    # audit rejects a numeral in narration, and it is right to: the
    # voice cannot read a part number.
    58: 'the three on hand are G Y five two one breakout boards - the '
        'chip already '
        'soldered onto a little circuit board about the size of a postage '
        'stamp. The chip on it is the right chip. The board underneath it '
        'is what stops it going into a strip',
}

# What is at stake if the lane stays empty. LANE 58 ONLY.
#
# PARTS_ON_HAND_2026-12-12.md:141 - "Without the MPU-6050 the board has
# no gyro and cannot fly." That belongs in the narration, because it is
# the difference between a lane worth stopping for and one worth
# skipping past. Lane 55 gets no equivalent line on purpose: a missing
# decoupling capacitor degrades a board, it does not ground the
# aircraft, and a warning that sounds the same alarm for both teaches
# the operator to discount it.
NO_PART_STAKES = {
    58: ' And it is worth knowing what rides on this one. Without it the '
        'board has no gyro at all, and a drone with no gyro does not fly '
        'badly. It does not fly. '
        'It also needs a wider lane than the others. This part comes on '
        'twelve millimetre tape, so it goes in the twelve millimetre lane '
        'of the NeoDen tray, never in an eight millimetre one.',
}


# WHAT the right way round actually looks like, per lane. A near-miss on
# 2026-12-12: band_check was gated on note=='polarity', which also catches
# lanes 59, 61 and 62 - and those are LEDs, which have no cathode band. The
# step would have told the viewer in detail to look for a mark that is not
# on the part. "Polarity" is a tier; the MARK is a fact, and facts are
# per-lane and must be sourced.
#
# Lane 54 is here because film one states it: "4 diodes, SOD-323 - cathode
# band." The others are deliberately absent until their mark is sourced
# the same way - transistors are keyed by their three legs, the MPU by its
# pin-one corner, the LEDs by something I have not yet confirmed on the
# real part. A lane with no entry still gets the critical Direction step;
# it just does not get told to look for a mark nobody has verified.
# How you tell which way round this lane's parts go. Two methods, because
# the honest answer differs by part:
#
#   'mark' - the part carries a visible marking and film one names it.
#            Lane 54: "4 diodes, SOD-323 - cathode band."
#   'test' - the part has a right way round but its marking is NOT
#            dependable. SMD LED cathode marking is vendor-specific: a
#            green line, a notch, a chamfer or a dot, and documented cases
#            exist of one colour in a family being reversed against the
#            others. Three different LED part numbers sit on lanes 59, 61
#            and 62, so "look for the green line" would be a guess wearing
#            the clothes of an instruction - on exactly the lanes film one
#            already calls the one trap on this side. Teach the meter
#            instead: it is true for any LED from any supplier.
#
# A lane with no entry claims no method and simply gets critical Direction.
ORIENT = {
    # SOURCED 14 Dec 2026 from the board's own files, not from memory:
    #   YY1_JOB/YY1_TOP.csv and YY1_JOB/YY1_BOTTOM.csv - the machine's own
    #     job, which carries FeederNo (the lane), Rotation and side for
    #     every part. This is what the YY1 actually runs.
    #   gerbers/imu-plus-motor-driver-2-{b_paste,b_silks,f_silks}.gbr - pad
    #     geometry and silkscreen polarity marks.
    # The two agree, and they independently confirm the LANES table above
    # (lane 53 = R10, R11, 200 ohm, qty 2, and so on down the list).
    54: {'method': 'mark', 'mark': 'a band printed across one end',
         'mark1': 'band', 'markn': 'bands',
         'marks': 'marks the cathode, the end the current has to leave by'},
    57: {'method': 'mark',
         'mark': 'three legs - two along one side, one on its own opposite',
         'mark1': 'single leg', 'markn': 'single legs',
         # NOT 'the cathode'. This is a MOSFET; it has no cathode. Which
         # leg is gate, drain and source is NOT sourced anywhere in this
         # tree, so the wording says only what the geometry shows.
         'marks': 'tells you which way round it goes, and its three legs '
                  'are not interchangeable'},
    59: {'method': 'test'},
    61: {'method': 'test'},
    62: {'method': 'test'},
    # 58 SOURCED 14 Dec 2026 off Robert's own part - see the banner below.
    58: {'method': 'mark',
         'mark': 'a small round dot printed in one corner of the black body',
         'mark1': 'dot', 'markn': 'dots',
         'marks': 'marks pin one'},
}

# Lane 58 has no ORIENT entry and that is a finding, not an oversight.
#
# The MPU-6050 is a QFN whose 24 paste pads are symmetric to within a
# micron: extent -1.97..+1.97 mm in BOTH axes, so the footprint carries no
# handedness at all. The front silkscreen offers two candidate pin-one
# marks and they disagree - a 0.06 x 0.10 mm blob at (-2.93, +1.26) and a
# corner tick at (+1.93, +1.92) relative to the part centre. One of those
# is pin one and the other is probably a courtyard corner, but nothing in
# the gerbers says which.
#
# Getting this wrong does not produce a dead board that announces itself.
# It produces a flight controller whose axes are rotated, which flies and
# fights back. So lane 58 gets the critical Direction step and the uniform
# -loading rule like every other polarity lane, and is NOT told to look
# for a pin-one corner that has not been confirmed on the real part.
# SUPERSEDED 14 Dec 2026. The paragraph above stands as written - it was
# true of the gerbers and it is why this was held open - but the question
# is now answered, and lane 58 HAS an ORIENT entry.
#
# Robert photographed an MPU-6050 he has in hand (on a GY-521 breakout)
# and two independent things agree:
#
#   1. THE PART. A crisp round white dot is printed in one corner of the
#      black body - same ink and same crispness as the lettering, so it is
#      printed, not dirt. With the lettering upright it sits top-left,
#      directly above the first letter of INVENSENSE.
#   2. THE BOARD. Of the five candidate silk marks near U1, four are the
#      SAME corner bracket repeated at all four corners - (+-2.62, +-2.62)
#      and (+-2.05, +-2.05), symmetric to the micron. A mark that appears
#      at every corner cannot indicate one. That leaves exactly one
#      asymmetric feature on the whole footprint: the dot at (-3.00,
#      +1.30), left side, upper half.
#
# Upper-left on the part, upper-left on the board, and the job's rotation
# for U1 is 0, which is what those two agreeing predict. Three sources,
# no conflict.
#
# The earlier note called the top-right bracket a rival candidate. That
# was an error of method, not of measurement: the coordinates were right,
# but they were read as a list instead of drawn. Drawn, the four-fold
# symmetry is instant. A symmetric mark and an asymmetric one look alike
# as numbers and nothing alike as a picture.
#
# STILL NOT SOURCED, and still must not be guessed: which Direction angle
# to set on the machine. That depends on how the strip is laid in the
# lane, which no file can know. It stays a look-and-set, then PICK TEST.
LANE_58_UNSOURCED = None  # was: 'which corner of the MPU-6050 is pin one'

# What the board files DO settle, and what they do not.
#
# SETTLED, per lane, from YY1_JOB:
#   54  D1 D2 D3 D4   bottom   rotations 180, 180, 0, 0   <- NOT uniform
#   57  Q1 Q2 Q3 Q4   bottom   all 90
#   58  U1            top      0
#   59  G-LED         top      0
#   61  R-LED top 180 + TL1 TL2 bottom 0   <- SPANS BOTH SIDES
#   62  HL1 HL2       bottom   both 0
#
# Lane 54's four diodes do not all sit the same way round on the board,
# and lane 61 feeds the top side AND the bottom side from one lane of the
# same part number. Both are worth saying out loud, because an operator
# who notices either could reasonably conclude the parts must be loaded
# differently from one another. They must not: the machine applies each
# part's own rotation from the job file. The strip is loaded uniformly.
#
# NOT SETTLED by any file here, and not invented: the numeric Direction
# angle to select for a given lane. Direction describes how the parts
# happen to be sitting in the strip the operator laid, so no file can
# know it. The procedure is: lay every part the same way, set Direction
# to match what was laid, then PICK TEST before running the board.

for _lane, _qty, _value, _sub, _nozzle, _side2, _note in LANES:
    _p = dict(lane=_lane, qty=_qty, value=_value, nozzle=_nozzle,
              # Lanes 58 and 59 hold ONE part, so '{qty} parts' read
              # "1 parts" on screen. Any caption naming a count uses
              # this slot instead of pairing the numeral with a
              # hard-coded plural.
              qty_parts='%d part%s' % (_qty, '' if _qty == 1 else 's'))
    LANE_NOTE['lane%d' % _lane] = _note
    _polar = _lane in POLARITY_LANES
    # The Direction wording, per lane. See the note on the instruction.
    # No numerals: the ledger audit rejects a digit in spoken narration,
    # and it is right to - the voice cannot read a part number.
    if _polar:
        _p = dict(
            _p,
            direction_body='Which way up the part lies. On this lane it '
                           'decides whether the part goes down the right '
                           'way or backwards.',
            direction_note='For this lane it matters, and it matters more '
                           'than anything else on this screen, because this '
                           'part has a right way round. Set the angle to '
                           'match the way the parts are actually lying in '
                           'your strip - the way you looked at them a '
                           'moment ago - and then prove it with Pick Test '
                           'before you trust it. Nothing on this screen '
                           'can tell you which angle is right. Only the '
                           'strip in front of you can.')
    else:
        _p = dict(
            _p,
            direction_body='Which way up the part lies. It does not matter '
                           'for this one. It will matter very much later.',
            direction_note='For this lane it does not matter which you '
                           'choose, because this part works the same way '
                           'round either way. Learn where the control is '
                           'now, while it is harmless, because on a lane of '
                           'diodes or transistors this is the setting that '
                           'decides whether the part goes down the right '
                           'way or backwards.')
    _or = ORIENT.get(_lane)
    _placed = placed_note(_lane)
    if _or or _polar:
        _p = dict(_p, placed=_placed or 'check it against the board',
                  **{k: v for k, v in (_or or {}).items()
                     if k != 'method'})
    if _or and _or['method'] == 'mark':
        # band_check compares the parts against EACH OTHER, which only
        # means anything when there is more than one. Lane 58 holds a
        # single MPU-6050, and the old wording would have said "All 1
        # dots point the same way" and asked the operator to look at
        # "all one of them". Worse than clumsy: it implies the check is
        # a comparison, when for a lone part the only reference is the
        # board itself.
        _m1, _mn = _or['mark1'], _or['markn']
        if _qty > 1:
            _p = dict(
                _p,
                compare='Every single %s on this strip must point the same '
                        'way along the tape. Look at all %s of them, one at '
                        'a time, not just the first. If one is turned round, '
                        'take it out now.' % (_m1, spoken(_qty)),
                short_line='Check all %s %s point the same way.'
                           % (spoken(_qty), _mn),
                expect_line='All %d %s point the same way.' % (_qty, _mn))
        else:
            _p = dict(
                _p,
                compare='There is only one of these in the strip, so there '
                        'is nothing to compare it against - which makes it '
                        'easier to get wrong, not harder. Find the %s now '
                        'and note which way it points, because in a moment '
                        'you will have to tell the machine.' % _m1,
                short_line='Find the %s and note which way it points.' % _m1,
                expect_line='You have found the %s and know which way it '
                            'points.' % _m1)
    if _lane in NO_PART_YET:
        _p = dict(_p, missing=NO_PART_YET[_lane],
                  stakes=NO_PART_STAKES.get(_lane, ''))
    V('lane%d' % _lane, 'Lane %d' % _lane, _sub,
      ([('no_part_yet', _p)] if _lane in NO_PART_YET else []) + [
        ('find_lane', _p), ('read_label', _p), ('check_pin', _p),
        ('locate', _p), ('film_back', _p),
    ] + ([('band_check', _p)]
         if _or and _or['method'] == 'mark' else []) + (
        [('led_test', _p)]
        if _or and _or['method'] == 'test' else []) + [
        ('goto_flexible', _p), ('select_feeder', _p),
        ('jog_head', _p), ('pick_position', _p),
        ('vibration_skip', _p), ('direction', _p),
        ('matrix_order', _p),
        ('rows', _p), ('columns', _p), ('pitch', _p),
        ('pick_test', _p), ('save', _p),
    ] + ([('verify_placed', _p)] if (_or or _polar) else []))


# WHICH FILMS GET A STANDALONE CUT.
#
# The ten lane films, and only those. They are the ones somebody opens on
# its own: you are loading lane 60 this afternoon, so you open lane 60.
# Every other film in the programme is watched where it sits in its part,
# and its decay is the decay of the part it belongs to.
#
# This is also why it is derived from LANES rather than typed out. A lane
# added to LANES gets a solo cut and the audit's standalone check without
# anybody remembering to add it in a second place.
SOLO_FILMS = ['lane%d' % l[0] for l in LANES]


# =====================================================================
# PART ONE - THE MACHINE, COLD START.            Written 15 Dec 2026.
#
# The comic taught only Part 4 (loading the lanes) until today. Film one
# teaches ten parts; this is the first of the nine the comic was missing.
#
# Every narration line below is re-taught from film one's OWN approved
# text in video/film/steps/INDEX.json, scenes p00_board and p01-p09, and
# not written fresh. Film one shipped; its claims about this machine have
# already been checked against the manual and against Robert's machine.
# Inventing new claims here would mean two films that disagree.
#
# ARTWORK. Every image below was opened and LOOKED AT before it was
# named here, not chosen by filename. That is not caution for its own
# sake: make_machine.py:132 records a Chinese-captioned figure that was
# "picked by file size instead of by looking, and it shipped".
#   - p24_x112 and p24_x113 are DISQUALIFIED. Both carry large Chinese
#     captions, and the house rule is no Chinese on screen. p24_x113 is
#     a trap, because it shows the ORIGIN plate and PCB fixing and is
#     the obvious pick for a board-carrier step.
#   - p24_worktable_en is DISQUALIFIED for the deck step. It labels the
#     worktable with callout numbers (1) to (8), and Robert asked for
#     words instead - see the note at find_lane. A photograph of his own
#     machine is used instead.
#   - p09_x58 shows the home screen with an EMPTY file list, which is
#     the very failure the step warns about. Rather than caption a
#     picture that contradicts its own caption, home_files TEACHES the
#     empty list as the symptom it is.
# =====================================================================

I('board_map', 'physical',
  title='Your board, before anything else',
  # NOT '39 parts...'. ComicStep sets the first CHARACTER of the body
  # as a decorative drop cap, so a leading digit renders as a large
  # blue '3' with '9 parts.' beside it - verified on screen in the
  # 15 Dec cut, where it reads as nine parts, not thirty nine. A body
  # must begin with a letter.
  body='The machine can place 38 of these 39 parts. You solder one.',
  full="Before you touch the machine, look at what you are building. "
       "The E S P fly is smaller than a postage stamp and it carries "
       "thirty nine parts. Twenty of them go on the bottom side and "
       "eighteen on the top. The machine can place every one of those, "
       "and the only part that is yours is the connector, which is "
       "soldered by hand at the end. The bottom is the side that goes "
       "first, while the board is still bare and perfectly flat. The "
       "top comes second. The colours are the whole "
       "difficulty of this "
       "board. Grey is symmetric, and you could not fit one wrong if "
       "you tried. Orange goes in backwards and still looks perfect, "
       "and those are the ones that cost you an evening.",
  short='Thirty nine parts. The machine can place all but the connector.',
  short_title='Your board',
  img='fig_board_map.png',
  caption='BOTTOM side first, 20 parts. TOP side second, 18.',
  expect='You can tell the top side from the bottom.'),

I('bench_ready', 'critical',
  title='Six things must already exist',
  body='Everything after this assumes a bench that is already stocked.',
  # COUNTED, 15 Dec 2026. The title says six, so the narration must
  # name six. The first draft merged the carrier and the stencil jig
  # into one "printed parts" clause and listed FIVE under a heading
  # that promised six - a viewer who counts along finds the film
  # wrong. Film one's own scene p01_before has the same mismatch; it
  # is frozen and cannot be fixed there, but it must not be inherited.
  full="Before step one, a short list, because everything after this "
       "assumes a bench that is already stocked. One. You need the "
       "board carrier printed. Two. You need both halves of the "
       "stencil jig. Three. You need the strip feeder trays printed. "
       "Four. You need the bench pack on paper, because you write "
       "measured numbers onto it as you go and they are different for "
       "every machine. Five. You need the parts sorted into labelled "
       "bags, one per feeder number, done at a table rather than "
       "leaning over the machine. And six. You need both job files "
       "written to the card, the bottom one and the top one. That last "
       "one matters more than it "
       "sounds. The card is the only way into this machine. There is "
       "no U S B, no ethernet and no wifi. If the file is not on the "
       "card, it does not exist.",
  short='Printed parts, trays, bench pack, sorted bags, both CSVs.',
  short_title='Before you start',
  img='g_sdcard.png',
  caption='The card is the only road into this machine',
  critical='No USB, no ethernet, no wifi. If the file is not on the '
           'card, it does not exist.',
  expect='YY1_BOTTOM_1ST and YY1_TOP on the card, and the card seated.'),

I('clear_deck', 'critical',
  title='Clear the deck and close the cover',
  body='Nothing under the gantry. Not a reel, not a tool, not your hand.',
  full="Step one. Clear the deck and close the cover. Nothing under "
       "the gantry at all. Not a reel, not a tool, not your hand. If "
       "you have had fingers on the rails, wipe them dry. You are "
       "looking for an empty bed with the cover down. The gantry does "
       "not stop for obstructions. It does not know your hand is "
       "there, and it will not find out.",
  short='Empty bed, cover down, nothing under the gantry.',
  short_title='Clear the deck',
  img='YY1_prepower_01_center_deck_clear.jpg',
  caption='An empty bed, cover down',
  critical='The gantry does not stop for obstructions.',
  expect='An empty bed, cover down.'),

I('learn_deck', 'physical',
  title='Learn the deck, left to right',
  body='Every instruction from here on names a place. Learn the places.',
  full="Before you power anything, learn where things live, because "
       "every instruction from here on names a place. On the left hand "
       "side, the feeder bank, with the tape lanes. At the front left, "
       "the cream nozzle station and its slots. In the centre, the "
       "arrow origin plate, and your board carrier sits against it. In "
       "front of that plate, the strip feeder tray, which holds the "
       "lanes you load by hand. And on the right, the trash tray, whose "
       "arrow points up when it is in correctly.",
  short='Feeders left, nozzles front left, origin centre, strips in front.',
  short_title='The deck',
  img='YY1_prepower_03_left_feeders_nozzle_station.jpg',
  caption='Feeder bank on the left, nozzle station at the front left',
  expect='You can point at all five without looking them up.'),

I('power_home', 'critical',
  title='Press power, then let it finish homing',
  body='Press it once. Then touch nothing until it stops moving.',
  full="Press the power button, and then leave the machine alone. The "
       "head will travel to its home corner and stop, and then the "
       "home screen appears. Do not touch the screen, do not open the "
       "cover, and do not press anything while it is still moving. "
       "Interrupting the home move loses the origin, and every "
       "measurement the machine makes afterwards is counted from that "
       "origin. If you do interrupt it, power the machine down and "
       "start this step again.",
  short='Press power. Let the head finish homing before you touch it.',
  short_title='Power on',
  img='st_power.png',
  caption='Press it once, then let it finish',
  critical='Interrupting the home move loses the origin.',
  expect='The head homes, stops, and the Home screen appears.'),

I('home_files', 'screen',
  title='Check your files are listed',
  body='Your own file names belong down the left hand side.',
  full="The home screen puts your files down the left hand side and "
       "three buttons down the right. Look at the left side now. You "
       "are expecting your own file names there. The screen in this "
       "picture is empty, and that is exactly what you must not see. "
       "An empty list almost never means the file is missing. It "
       "usually means the card is not seated. Push the card home and "
       "look again.",
  short='Your file names, down the left. Empty means the card is loose.',
  short_title='Home screen',
  img='p09_x58.jpeg',
  caption='Your file names belong on the left. This one is empty.',
  expect='Your file names are listed down the left side.'),

I('open_manual_test', 'screen',
  title='Press MANUAL TEST',
  body='The first of the three orange buttons on the right.',
  full="Press manual test. It is the first of the three orange buttons "
       "down the right hand side. This is the screen where you check "
       "that every moving part of the machine actually moves, before "
       "you ever trust it with a board. You will be on this screen for "
       "the rest of this film.",
  short='Press MANUAL TEST, the first orange button on the right.',
  short_title='Manual Test',
  img='p09_x58.jpeg',
  caption='MANUAL TEST - the first orange button',
  expect='Two head panels, green buttons left, coordinates top right.'),

I('pump_valve', 'screen',
  title='Press VACUUM PUMP, then AIR VALVE 1',
  body='This one you judge with your ears, not your eyes.',
  full="Press vacuum pump, and then air valve one. This one you judge "
       "with your ears. The pump should audibly run, and the valve "
       "should click. If the pump is silent, nothing will be picked up "
       "later, and the machine will work its way through the entire "
       "job placing nothing at all and telling you that nothing is "
       "wrong.",
  short='Press VACUUM PUMP, then AIR VALVE 1. Listen for both.',
  short_title='Pump and valve',
  img='p14_x77.jpeg',
  caption='VACUUM PUMP, then AIR VALVE 1',
  expect='The pump audibly runs. The valve clicks.'),

I('cameras', 'screen',
  title='Press UP-LOOKING, then DOWN-LOOKING',
  body='A picture must appear for each one. If not, stop here.',
  full="Press up looking, and then down looking. They are the two "
       "buttons along the bottom of the screen. A picture should "
       "appear for each one. If either camera shows you nothing, stop "
       "here and fix it before you go on. A blind camera does not "
       "refuse to work. It places parts in the wrong place and reports "
       "success, and you will not find out until you are holding a "
       "finished board with everything very slightly off.",
  short='Press UP-LOOKING and DOWN-LOOKING. A picture for each.',
  short_title='Cameras',
  img='p14_x77.jpeg',
  caption='UP-LOOKING and DOWN-LOOKING, along the bottom',
  critical='A blind camera places nothing correctly. Stop and fix it.',
  expect='A picture appears for each camera.'),

I('peelers_needle', 'screen',
  title='Press PEELER L, PEELER R, and NEEDLE',
  body='Both peelers turn. The needle springs back cleanly.',
  full="Press peeler left, peeler right, and then needle. Both peelers "
       "should turn. The needle should drop and spring back cleanly, "
       "with no hesitation at the bottom of its travel. A sticking "
       "needle mis feeds the tape, and it looks exactly like a feeder "
       "fault. You will spend an hour on the feeder, and the fault "
       "will be here.",
  short='Press PEELER L, PEELER R, NEEDLE. Watch the needle spring back.',
  short_title='Peelers and needle',
  img='p14_x77.jpeg',
  caption='PEELER L, PEELER R, NEEDLE',
  expect='Both peelers turn. The needle springs back cleanly.'),

I('jog_coord', 'screen',
  title='Jog head 1 and watch the coordinate',
  body='The numbers must change as the head moves.',
  full="Last one. Use the arrows on the right to jog head one, and "
       "watch the coordinate readout at the top right of the screen. "
       "The numbers must change as the head moves. The numbers printed "
       "on this picture are not the numbers you will see, and they do "
       "not need to match. What matters is that yours move at all. If "
       "the head moves and the readout sits still, the machine does "
       "not know where its own head is, and nothing you do after this "
       "point can be trusted.",
  short='Jog head 1. The coordinate readout must change as it moves.',
  short_title='Jog and watch',
  img='p14_x77.jpeg',
  caption='The readout at the top right must change as you jog',
  expect='The coordinate numbers change as the head moves.'),


# The video id carries NO DIGITS, deliberately. build_comic.py:386 sets
# animTarget by stripping non-digits out of the video id, so an id of
# 'part1' would hand every drawn motion a target of 1 - and the lane
# ladder would count to lane one under a caption about the deck. That is
# the same fault that shipped in lane54_motion5 (see VERSIONS.md, D2),
# arriving by a different route. 'coldstart' yields zero, and the guard
# added to FindLane on 14 Dec draws nothing when target is falsy.
V('coldstart', 'Cold Start', 'Part one - the machine, cold start', [
    ('board_map', {}), ('bench_ready', {}),
    ('clear_deck', {}), ('learn_deck', {}), ('power_home', {}),
    ('home_files', {}), ('open_manual_test', {}),
    ('pump_valve', {}), ('cameras', {}), ('peelers_needle', {}),
    ('jog_coord', {}),
])

# =====================================================================
# PART TWO  Calibration, in order           film one's steps 10-15
# =====================================================================
# RE-TAUGHT from film one's INDEX.json, plus what the machine's own
# screens say. Three things were found by looking at the figures rather
# than reading the filenames, and all three are fixed here:
#
#  1. Film one illustrates step thirteen, the UP-LOOKING CAMERA
#     calibration, with p21_x101 - which is Step 4/4 of the HEAD AND
#     NEEDLE calibration, the needle's mark on paper. The up-looking
#     sequence is p21_x102 -> p23_x109 and is a different job: it aligns
#     on the nozzle itself, seen from below. x101 and x102 are adjacent
#     in the manual and differ by one digit. That is the p24_x113 trap
#     (make_machine.py:132) a second time, in a different place.
#  2. Step 1/4 of head and needle asks for TWO SMALL NOZZLES on the head
#     before anything else. Film one never says so, and its own warning
#     is that stopping halfway is worse than not starting.
#  3. Step 3/4 carries a line the machine prints itself - "The next step
#     will be noisy. Please be prepared." Film one never says so either.
#     An unexpected noise is exactly what makes a beginner stop halfway.
#
# The four figures above were copied into comic/public/img on 15 Dec
# 2026; the comic library did not have them.

I('params_open', 'screen',
  title='Open PARAMETERS from the Home screen',
  body='The third orange button, under FEEDER SETTINGS.',
  full="Go back to the home screen, and press parameters. It is the "
       "third of the three orange buttons down the right hand side, "
       "under manual test and feeder settings. This is the page where "
       "the machine keeps its own measurements of itself, and it is the "
       "one page in this film where a wrong number will not announce "
       "itself. Everything else either works or visibly does not.",
  short='Home, then PARAMETERS - the third orange button.',
  short_title='Open PARAMETERS',
  img='p09_x58.jpeg',
  caption='PARAMETERS - the third orange button',
  expect='The parameters page, with speed, threshold and origin values.'),

I('params_password', 'screen',
  title='The password is the year version',
  body='Two zero two two. It is not security.',
  full="The machine asks for a password. It is the year version, two "
       "zero two two, and it is not security. It is there so that you "
       "cannot open this page by accident, which is a different job and "
       "a much more useful one. The screen itself tells you to check "
       "the user manual, and the manual gives you the same four digits.",
  short='Password two zero two two. An accident guard, not security.',
  short_title='The password',
  img='or_00_password.jpg',
  caption='The password, and the machine saying where to find it',
  expect='The parameters page opens and the values become editable.'),

# CRITICAL, and the one step in this part that cannot be undone later.
#
# The picture is a borrowed frame: media/frames holds stills cut from
# other people's YY1 videos, and this one reads PCB Origin 70.73 / 77.20
# while serial 249 reads 69.53 / 81.65. FILM.md calls that out and says
# borrowed numbers must be struck through and marked NOT YOURS - but
# make_steps.py's S() has no annotation argument at all, so film one
# shows this page with no such mark while the narration recites serial
# 249's numbers. The bench pack and the course both strike them; the
# do-along film is the one deliverable that does not.
#
# The comic has no strike-through either, so it says it instead, in the
# loudest channel it has. And it deliberately recites NO numbers: a
# number spoken over a stranger's parameters page, in a step about
# restoring from a written note, is how somebody types the wrong origin
# into a working machine. Serial 249's own values live in BENCH_PACK.md
# and SETUP_MAP.md, which is where you would actually go looking.
I('params_record', 'critical',
  title='Write down every value before you touch one',
  body='Yours will not match this picture. Yours are the ones that matter.',
  full="Before you change a single number on this page, write down what "
       "is already on it. The origin, the nozzle height datum, the "
       "nozzle station, and the password. Write them somewhere that is "
       "not this machine, because if the only copy lives in the machine, "
       "then a machine that will not start has taken them with it. And "
       "understand what you are looking at here. This page came off a "
       "different machine. Every number on it belongs to that machine "
       "and not to yours. Copy nothing. Read your own.",
  img='ph_04_parameters.jpg',
  caption='A different machine. Write down what is on yours.',
  critical='THESE NUMBERS ARE NOT YOURS - WRITE DOWN WHAT IS ON YOUR OWN '
           'SCREEN',
  expect='A written note, off the machine, you could restore from.'),

I('cal_headneedle', 'screen',
  title='Start head and needle calibration',
  body='Two small nozzles on the head, and marking paper on the platen.',
  full="Press head and needle calibration. Then stop, and read what the "
       "first screen is asking for, because it asks for two things and "
       "most people only hear one. It wants a piece of marking paper "
       "laid beside the up looking camera, and it wants two small "
       "nozzles already fitted to the head. There is a bag of black "
       "paper in the accessory box for the first, and any paper that "
       "takes a visible mark will do. Fit the nozzles before you press "
       "done. The sequence does not stop and wait for you.",
  short='Marking paper beside the camera, two small nozzles on the head.',
  short_title='Head and needle',
  img='p19_x94.jpeg',
  caption='Step one of four: nozzles on the head, paper on the platen',
  expect='Step one of four, asking for nozzles and marking paper.'),

I('cal_marks', 'screen',
  title='Centre the crosshairs on each mark',
  body='Head one, then head two, then the needle.',
  full="Now the machine makes a mark and asks you to find it. Head one "
       "leaves a mark on the paper. Move the mounting head with the "
       "arrows until the crosshairs sit on the centre of that mark, and "
       "press done. Then head two does the same thing, and then the "
       "needle. The first of the four screens was the one asking for "
       "paper and nozzles, so it is three marks, not four. It "
       "does not have to be perfect to the eye, but it does have to be "
       "the best you can honestly do, because every part the machine "
       "places afterwards is measured from where you just put it.",
  short='Centre the crosshairs on each mark, press DONE. Three marks.',
  short_title='Centre and press DONE',
  img='p20_x97.jpeg',
  caption='Centre the crosshairs on the mark, then DONE',
  expect='Each screen advances when you press DONE.'),

I('cal_noise', 'screen',
  title='The machine warns you before the loud one',
  body='It prints the warning itself, under the DONE button.',
  full="On the third screen there is a line printed under the done "
       "button saying the next step will be noisy, please be prepared. "
       "The next step is the needle. The machine is telling you, in "
       "advance, that it is about to make a sound you have not heard it "
       "make before, and it is telling you so that you do not stop it. "
       "Let it finish. A calibration stopped halfway is worse than one "
       "never started, because the machine now believes something that "
       "is only partly true, and it will not tell you which part.",
  short='The machine says the next step is noisy. Let it finish.',
  short_title='The noisy one',
  img='p20_x98.jpeg',
  caption='The machine, warning you itself',
  expect='A noise you have not heard before, then the last screen.'),

I('cal_uplook', 'screen',
  title='Now the up-looking camera',
  body='This one aligns on the nozzle itself, not on a mark.',
  full="Back on the parameters page, press up looking camera "
       "calibration. This is the camera that looks up at a part after "
       "it has been picked and before it is placed, so its centre has "
       "to be true. It is four screens again, but it is not the same "
       "job as the last one. There is no mark and no paper here. The "
       "camera looks up at the nozzle, and you move the head until the "
       "crosshairs sit on the centre of the nozzle.",
  short='Up-looking camera: crosshairs on the centre of the nozzle.',
  short_title='Up-looking camera',
  img='p21_x102.jpeg',
  caption='Head one, crosshairs on the centre of the nozzle',
  expect='The nozzle seen from below, with crosshairs over it.'),

I('cal_rotate', 'screen',
  title='It turns the nozzle and asks you again',
  body='Twice per head. That is what finds the true centre.',
  full="On the next screen the nozzle has turned half a turn, and the "
       "machine asks you to centre the crosshairs again. This is not "
       "the machine checking your work. A nozzle that sits slightly off "
       "centre sweeps a small circle as it turns, and from one view "
       "there is no way to tell where the middle of that circle is. Two "
       "views, half a turn apart, give it away. So it is head one "
       "twice, then head two twice. Four screens, and the last two look "
       "exactly like the first two on purpose.",
  short='The nozzle turns half a turn and you align again. Twice per head.',
  short_title='Half a turn, again',
  img='p22_x105.jpeg',
  caption='The same nozzle, turned half a turn',
  expect='Four screens: head one twice, then head two twice.'),

I('nozzle_station', 'physical',
  title='Teach the nozzle station position',
  body='The cream block at the front left, with three numbered slots.',
  full="Set the nozzle station position. The station is the cream block "
       "at the front left of the deck, and it has three slots with "
       "numbers on them. It holds the nozzles the head is "
       "not carrying, so the machine can change nozzle part way through "
       "a job instead of stopping to ask you. You teach it one spot, not "
       "three. In Manual Test, bring a nozzle over the screw between "
       "slots one and two. Go to slow speed, and lower it until it is "
       "just above the screw, not touching. Then type that X and that Y "
       "into Nozzle Station, on the parameters page. The machine works "
       "out all three slots from that one spot. And before you send a "
       "nozzle to a "
       "slot, look into the slot. If there is already a nozzle sitting "
       "in it, you will drive one nozzle down onto another, and you "
       "will be buying two.",
  short='One spot: the screw between slots one and two. Look before you fill a slot.',
  short_title='The nozzle station',
  img='nz_01_station.jpg',
  caption='Two nozzles parked in the station block',
  expect='One X and one Y, typed into Nozzle Station.'),

# CRITICAL because getting this wrong wastes everything above it rather
# than breaking something you can see. The panel is the parameters page
# itself: the two calibration buttons sit one above the other in the
# order you press them, so the page is its own diagram.
I('cal_order', 'critical',
  title='The order is not a preference',
  body='Each step assumes the one above it is already true.',
  full="Before you go any further, understand the order, because it is "
       "not a preference and it is not a style. Head and needle first. "
       "Then the up looking camera. Then the nozzle station. Then the "
       "board carrier, with its magnetic tape already fitted, because "
       "the tape changes the height of everything that sits on it and "
       "you cannot measure through a layer you have not put down yet. "
       "Then pick height, feeder by feeder. Then place height. Each one "
       "is measured against the ones above it. Out of order, you will "
       "measure very carefully against something that is still wrong, "
       "and every number you write will be confidently useless. The "
       "page shows you the first two in order, one above the other. The "
       "carrier is on that list on purpose, and it is next.",
  img='p18_x90.jpeg',
  caption='The two calibration buttons, in the order you press them',
  critical='OUT OF ORDER MEANS MEASURING CAREFULLY AGAINST SOMETHING '
           'STILL WRONG',
  expect='Three of six done. The carrier next, then the two heights.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('calibrate', 'Calibration', 'Part two - calibration, in order', [
    ('params_open', {}), ('params_password', {}), ('params_record', {}),
    ('cal_headneedle', {}), ('cal_marks', {}), ('cal_noise', {}),
    ('cal_uplook', {}), ('cal_rotate', {}),
    ('nozzle_station', {}), ('cal_order', {}),
])

# =====================================================================
# PART THREE  The board carrier             film one's steps 16-20
# =====================================================================
# Six steps from film one's five. The split is p16, which carried two
# different things in one 47-second step: "there is only ONE carrier"
# and "it is PLA, never heat it". The second is the only way in this
# part to destroy hardware, so it gets its own step and its own banner.
#
# DISQUALIFIED for this part: st_carrier_pair.png. It shows TWO blue
# objects on the bench, and p16 exists precisely to stop somebody
# hunting for a second carrier. Same category as p24_x113 - a file
# whose NAME suits the step and whose PIXELS argue against it.
#
# The p24_x113 trap itself does not bite here. It shows the ORIGIN
# plate and is the obvious pick for origin_push, but Robert photographed
# his own plate (YY1_prepower_02) and the label reads clearly, so the
# Chinese-captioned figure is not needed.

I('carrier_one', 'physical',
  title='One carrier. Two labels. Read both.',
  body='They are two instructions, not the names of two parts.',
  full="One carrier, and it carries two labels. Read them both, because "
       "people have mistaken them for the names of two different parts. "
       "One edge says paste and place. The other edge says not for "
       "reflow. Those are not two carriers. They are two instructions "
       "about the same piece of plastic. This is the thing you paste "
       "and place on, and it is also the thing that must never be "
       "heated. You printed one. One is all you need. So if you are "
       "hunting the bench for a second one, stop looking.",
  short='One carrier, two labels. Both are instructions, not names.',
  short_title='The carrier',
  img='board_carrier_labels.png',
  caption='Both labels. One piece of plastic.',
  expect='One carrier in front of you, and both labels found.'),

I('carrier_heat', 'critical',
  title='It is PLA. It never goes near heat.',
  body='Not the hot plate, not the oven, not a heat gun. Ever.',
  full="The carrier is printed in P L A, and that one fact decides "
       "everywhere it is allowed to go. It never goes on the hot plate. "
       "It never goes in the oven. It never meets a heat gun, at any "
       "point, for any reason. P L A softens far below the temperature "
       "solder needs to melt, so there is no oven setting where the "
       "reflow works and the carrier survives. Both cannot be true at "
       "once. And when it goes, it sags with your board sitting in it. "
       "Place in the carrier. Reflow somewhere else.",
  img='st_hotplate.png',
  caption='The one place the carrier never goes',
  critical='THE CARRIER NEVER GOES ON THE HOT PLATE, IN THE OVEN, OR '
           'NEAR A HEAT GUN',
  expect='The board on the plate, and the carrier nowhere near it.'),

I('magnet_one', 'physical',
  title='Stick ONE magnetic strip underneath',
  body='Adhesive to the blue plastic. Magnet face out to the steel.',
  full="One strip. Not two. Turn the carrier over. The underside is flat, so "
       "lay the strip flat along it, adhesive face onto the blue plastic, magnet face "
       "outward so that it is the magnet that meets the steel deck. "
       "Press it down along its whole length, so there are no bubbles. "
       "Now, one thing worth knowing about this tape. It is a matched "
       "pair, an A strip and a B strip, red and blue, and a single "
       "strip of a matched pair grips bare steel less well than "
       "ordinary magnetic tape would. Its poles are tuned to grip its "
       "partner strip, so more of the field closes inside the tape "
       "instead of reaching down into your deck. That is not a fault. "
       "It is a reason to test it rather than assume it.",
  short='One strip. Adhesive to the plastic, magnet face to the deck.',
  short_title='The magnetic strip',
  img='st_magnet_fit.png',
  caption='One strip, flat on the underside, adhesive to the plastic',
  expect='One strip bonded flat along the underside, with no bubbles.'),

I('shove_test', 'physical',
  title='Shove it sideways with your thumb',
  body='Magnets resist lifting well and resist sliding badly.',
  full="Test it before you trust it. Put the carrier down on the deck "
       "and shove it sideways with your thumb, hard. Sideways is the "
       "test that matters, because magnetic friction resists lifting "
       "well and resists sliding badly, and sliding is the only thing "
       "the gantry is ever going to do to it. If it moves under your "
       "hand, it will certainly move under gantry acceleration, and "
       "every part placed after that creep lands in the wrong place. "
       "If the hold feels weak, go to two parallel strips, or put the "
       "B strip down on the deck as well and accept the extra "
       "millimetre and a half of height.",
  short='Shove it sideways, hard. If it moves under your hand, fix it.',
  short_title='The shove test',
  img='st_shove_test.png',
  caption='Push it sideways, hard, before you trust it',
  expect='The carrier stays put under a hard sideways push.'),

# The ORIGIN label sits at picture x 0.03-0.12, which the push-in clamp
# can never bring to the centre of the panel - an edge feature stays at
# the edge however far you zoom. The CARD does not care: it crops the
# source directly, so the focus is set at 0.11 to put the whole label
# inside the card with margin, rather than at the label's own centre,
# which would have hung the card's left edge off the picture.
I('origin_push', 'critical',
  title='The plate positions. The magnet holds.',
  body='Push it hard against the ORIGIN plate, every single run.',
  full="The carrier goes centre deck, registered hard against the arrow "
       "origin plate. Understand the division of labour here, because "
       "it is the thing people get wrong. The origin plate positions "
       "the carrier. The magnet only holds it down. The magnet is not "
       "locating anything at all. Put the carrier down roughly and "
       "trust the magnet to have sorted it out, and every coordinate in "
       "your job file is being measured from a starting point that has "
       "quietly moved. So push it firmly against that plate. Not just "
       "this run. Every run.",
  img='YY1_prepower_02_pcb_holder_origin_right.jpg',
  caption='The ORIGIN plate - push the carrier hard against it',
  critical='THE MAGNET LOCATES NOTHING. THE PLATE DOES. PUSH IT HOME '
           'EVERY RUN.',
  expect='The carrier flat on the deck and hard against the ORIGIN plate.'),

I('tape_before_heights', 'critical',
  title='Measure no height until the tape is on',
  body='About 2.5 mm by the drawing. Nobody has measured it here yet.',
  full="Here is the rule that protects everything after it. The board "
       "sits about two and a half millimetres above the bed when it is "
       "in the carrier, and the magnetic strip adds roughly another one "
       "and a half underneath it. Those two figures come from the "
       "drawing, not from a ruler, so measure your own. A constant offset does no harm at "
       "all, but only if it is already there when you measure. Pick "
       "height is read off the tape in the feeder lane, so the carrier "
       "does not move it. Place height is read off the board in the "
       "carrier, so the carrier moves it by the whole thickness. "
       "Measure either one before the tape is fitted, and you are "
       "working to a board that has since risen.",
  img='st_carrier_stack.png',
  caption='Board, carrier, tape, deck - measure once it is all there',
  critical='FIT THE TAPE AND SHOVE TEST IT BEFORE YOU MEASURE ANY HEIGHT',
  expect='Tape fitted and shove tested, before any height is measured.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('carrier', 'The Board Carrier', 'Part three - the board carrier', [
    ('carrier_one', {}), ('carrier_heat', {}), ('magnet_one', {}),
    ('shove_test', {}), ('origin_push', {}), ('tape_before_heights', {}),
])

# =====================================================================
# PART FIVE  Pick height                    film one's steps 35-40
# =====================================================================
# NOT a straight port. Film one's p35-p37 teach the FEEDER SETTINGS
# screen - needle position, pick test, pick position - and the comic
# already covers that screen in part four, once per lane, in the ten
# lane films. Repeating it here would be the third telling.
#
# What part four does NOT cover, and what reading the figures turned
# up, is that there are TWO feeder screens and they are not the same:
#
#   p15_x80  TAPE FEEDER, lanes 1-52
#            PICK POSITION, NEEDLE POSITION, Pitch, Direction,
#            PICK TEST "Simulate with 4mm Pitch"
#   p16_x83  FLEXIBLE FEEDER, lanes 53-80
#            PICK POSITION, Vibration, Direction, Matrix, Pitch,
#            PICK TEST "Simulate from 1st position"
#            and NO NEEDLE POSITION AT ALL
#
# A needle pokes a sprocket hole to drag tape along. Strip trays have
# no sprocket holes, so they have no needle and no needle position.
# Film one's "set the needle position first" is therefore true of lanes
# 1 and 2 and of nothing else Robert owns - seven of his nine top-side
# lanes are flexible. Followed literally on lane 55 it sends a builder
# hunting a control that is not on the screen. So this part scopes that
# rule to the tape lanes and spends the rest on the thing nothing else
# covers: the height itself, which is not a feeder setting at all.

I('tape_needle_first', 'screen',
  title='Lanes one and two have a needle',
  body='The strip lanes do not. Set it before the pick position.',
  full="Lanes one and two are tape feeders, and a tape feeder has "
       "something your strip lanes simply do not have: a needle, which "
       "drops into a sprocket hole and drags the tape along. It has a "
       "position of its own, and you set that one first, before the "
       "pick position. Not after. Tapes differ in material and in "
       "thickness, so the holes do not sit in quite the same place on "
       "every reel, and until the needle has actually advanced the "
       "tape, you do not know where the part is going to end up. Set "
       "the pick position first and you are aiming at where the part "
       "used to be. On your strip lanes there is no needle on the "
       "screen at all. Do not go looking for it.",
  short='Needle position first - but only on lanes one and two.',
  short_title='The needle position',
  img='p15_x80.jpeg',
  caption='NEEDLE POSITION - on the tape feeder screen only',
  expect='The needle sitting cleanly in a sprocket hole.'),

I('tape_pick_order', 'screen',
  title='Pick test before pick position',
  body='It only simulates. The nozzle will not lift the part.',
  full="Now press Pick test, and know what it does before it worries "
       "you. It only simulates. The nozzle moves, but it will not lift "
       "the part, so it costs you nothing at all to run it twice. What "
       "you are watching for is that the tape advances, and that a "
       "part arrives where you expected one. Only once that is true do "
       "you set the pick position. And for the very small parts, the "
       "oh four oh twos, put it as close as you can get to the place "
       "where the part first comes out of the tape. The nearer you are "
       "to that point, the better the outfeed behaves.",
  short='Pick test first - it only simulates. Then set the position.',
  short_title='Pick test',
  img='p15_x80.jpeg',
  caption='PICK TEST - it simulates, it does not pick',
  expect='The tape advancing, and a part arriving in the window.'),

# The panel shows the filmed machine's own reading. The CARD is framed
# to exclude it - see the FOCUS note - because a number on screen is
# read as an instruction whatever the narration says.
I('height_elsewhere', 'screen',
  title='Pick height is not a feeder setting',
  body='It lives in Manual Test, with the UP and DOWN buttons.',
  full="Here is where people lose an afternoon. Pick height is not on "
       "the feeder screen at all. You will not find it there however "
       "long you look for it, because it is not there to find. It "
       "lives in Manual Test, which is a different screen, with its "
       "own up and down buttons for each head. Bring head one over a "
       "part in the lane you are setting, and use Down to walk the "
       "nozzle towards it in small steps. The reading you want appears "
       "on that same screen, beside the head you are moving. And one "
       "thing about the number you can see on this one: it belongs to "
       "the machine that was filmed, not to yours. Read your own.",
  short='Pick height lives in Manual Test, not in Feeder Settings.',
  short_title='Where it lives',
  img='ph_02_manual_test.jpg',
  caption='Manual Test - not the feeder screen',
  expect='The Manual Test screen open, with head one selected.'),

I('jog_touch', 'physical',
  title='Lower it until it just touches',
  body='Touching, or pressing a little. Never stopping short.',
  full="Jog it down in small steps until the nozzle touches the top of "
       "the part. NeoDen's own words for this are: let it just touch, "
       "or press down a little. Either of those is fine. What is not "
       "fine is stopping short of the part, leaving a gap you cannot "
       "see and calling it done, because the machine will then reach "
       "for every part on that lane from slightly too high, and come "
       "back with nothing but air. Once it is touching, read the drop "
       "distance off the display. On a strip lane it should land "
       "somewhere around twenty millimetres. A long way outside that "
       "and the trouble is not the number, it is the seating or the "
       "nozzle.",
  short='Jog down until it touches, then read the drop distance.',
  short_title='Jog and read',
  img='ph_01_nozzle_touch.jpg',
  caption='Down in small steps, until it just touches',
  expect='A reading between 19.0 and 21.0 mm on a strip lane.'),

# The one figure in this part that is a drawing. It was regenerated on
# 15 Dec 2026: the version that had been in renders/ since before the
# correction still printed 'datum - reading - 0.25'.
I('height_sum', 'critical',
  title='Datum minus reading. Nothing else.',
  body='No standoff, no clearance. The nozzle is meant to reach the part.',
  full="Take the datum, subtract what you just read, and enter the "
       "answer. That is the whole sum. Now, your own bench pack used "
       "to take a further quarter of a millimetre off on top of that, "
       "as a clearance. It is gone. NeoDen's service department were "
       "asked about it directly, and they were clear: the nozzle is "
       "meant to reach the part, and no gap is intended. That quarter "
       "was pushing every single pick a little too deep, on every lane, on "
       "every run. The sign is simply what the subtraction gives you. "
       "Read under twenty, and the answer is a plus. Read over twenty, "
       "and it is a minus. Both are right, so keep the sign you get. "
       "With a minus, the instinct is to zero the field instead. "
       "Zeroing it stops the nozzle short, and it picks up air.",
  img='fig_pick_height_corrected_v2.png',
  caption='The sum, and three readings worked through',
  critical='DATUM MINUS READING. NOTHING COMES OFF FOR CLEARANCE.',
  expect='Your own answer entered, with its plus or minus sign.'),

I('height_each', 'critical',
  title='One height per lane you pick from',
  body='Nine lanes for the top file. Read the job file; do not guess.',
  full="And now the tedious part, which is also the part most likely "
       "to cost you a run. Every lane you pick from needs its own "
       "height, measured on its own. Do not copy one across to "
       "another. The same printed tray does not give you the same "
       "number twice: a tenth of a millimetre of bow across a plate is "
       "a tenth of a millimetre of error. How many lanes is it? Open "
       "the top job file and read the feeder column, rather than "
       "taking anybody's word for it, this film included. For the top "
       "side it comes to nine. The three lanes missing from that list "
       "carry parts for the other side of the board, and you will set "
       "their heights when you come to run the bottom file. Pause here "
       "and work through the nine.",
  img='YY1_prepower_03_left_feeders_nozzle_station.jpg',
  caption='Nine lanes. Each measured on its own.',
  critical='EVERY LANE YOU PICK FROM GETS ITS OWN MEASURED HEIGHT',
  expect='Nine feeders, each carrying a height you measured yourself.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('pickheight', 'Pick Height', 'Part five - pick height', [
    ('tape_needle_first', {}), ('tape_pick_order', {}),
    ('height_elsewhere', {}), ('jog_touch', {}),
    ('height_sum', {}), ('height_each', {}),
])

# =====================================================================
# PART SIX  Nozzles, and where each lives     film one's steps 41-44
# =====================================================================
# Film one's four steps, plus a fifth that film one could not have:
# the honest state of the bench today.
#
# EVERY NUMBER IN THIS PART WAS RECHECKED AGAINST THE JOB FILES, not
# carried across. YY1_TOP.csv places 18, YY1_BOTTOM.csv places 20, so
# 38 surface mount parts, exactly as film one says. The top 18 are 17
# small passives plus U1, the MPU-6050 on lane 58. The bottom holds
# Q1-Q4, the four MOSFETs, on lane 57. So CN100 33, CN140 4, CN220 1,
# and 33 + 4 + 1 = 38. Film one's part six is arithmetically sound.
#
# WHAT IS NOT SOUND is the reason film one gives for skipping the
# CN140: "the MOSFETs are on side two, which you solder by hand in
# part nine". YY1_BOTTOM.csv exists and places all four of them from
# lane 57. Same superseded premise as part five's lane list, handled
# the same way - say the checkable thing instead: they are not in the
# TOP file. That stays true whichever way side two is finally run.
#
# nz_02_change.jpg is MISNAMED. Its screen is the component list
# (designator, comment, mid X, mid Y, rotation, feeder), not the
# nozzle change. The real AUTO NOZZLE CHANGE screen is in
# nz_01_station.jpg, on the right-hand side of the same frame - which
# is why that one photograph carries two steps here, framed at
# opposite corners.

I('nozzle_table', 'physical',
  title='Nozzle choice is a table, not a guess',
  body='Pick by the smallest part it must lift. Never the largest.',
  full="Nozzle choice is a table, and the manual prints it. Eight "
       "models, and what separates them is the diameter of the tip. "
       "Three of them matter to this board. The C N one hundred does "
       "thirty three of your thirty eight surface mount parts. The C N "
       "two twenty takes the inertial unit. The C N one forty takes "
       "the four MOSFETs. Now, where does that split come from? Your "
       "bench pack, and the full guide. It does not come from the job "
       "files, because the job files do not name a nozzle anywhere. "
       "There is no nozzle column in them at all. So if you open one "
       "looking for it, you have not missed it. It is not there. And "
       "the rule for choosing is the one people get backwards: choose "
       "by the smallest part the nozzle has to lift, never the "
       "largest. A tip too big for a small part covers the pads beside "
       "it and lifts two things at once.",
  short='Read the table. Choose by the smallest part, not the largest.',
  short_title='The nozzle table',
  img='p28_nozzle_models.png',
  caption='Manual table 1-1. Eight models, by tip diameter.',
  expect='CN100, CN140 and CN220 found in the table.'),

I('nozzle_fit', 'physical',
  title='Fit the CN100 to the head',
  body='It pushes on. Square, seated, and the tip clean.',
  full="The C N one hundred goes on the head, because it does the "
       "great majority of the parts and it is the one that should stay "
       "put. It pushes on. Check three things and then leave it alone. "
       "That it is square. That it is seated the whole way. And that "
       "the tip is clean. Paste on a nozzle tip ruins placement, and "
       "here is why it is worth a proper look rather than a glance: it "
       "ruins it invisibly. The machine reports nothing at all. The "
       "parts simply land slightly wrong, and go on landing slightly "
       "wrong, until somebody looks at a finished board and wonders.",
  short='CN100 on the head. Square, seated, and the tip clean.',
  short_title='Fit the CN100',
  img='st_nozzle_fit.png',
  caption='It pushes on. Check it is square and seated.',
  expect='The CN100 seated square on the head, with a clean tip.'),

I('station_empty', 'critical',
  title='Leave the landing slot empty',
  body='A change needs somewhere to put down what it is already carrying.',
  full="The second nozzle lives in the station, the cream block at the "
       "front left, and it has three slots. The C N two twenty goes "
       "into one of them. Now the part that is easy to skip: leave the "
       "next slot empty, and leave it empty on purpose. Here is the "
       "reasoning. When the head goes to collect the C N two twenty, "
       "it is already carrying the C N one hundred, and it has to put "
       "that one down somewhere first. That somewhere is the empty "
       "slot. In this picture the machine has two nozzles parked. "
       "Yours wants one nozzle, and a gap you left deliberately.",
  img='nz_01_station.jpg',
  caption='The station block. Three slots, and a gap that matters.',
  critical='THE SLOT THE OLD NOZZLE LANDS IN MUST BE EMPTY FIRST',
  expect='CN220 in a slot, and the next slot deliberately empty.'),

I('change_four', 'critical',
  title='Four settings, and one of them bites',
  body='Before which part, which head, where it drops, what it collects.',
  full="Now tell the machine the plan. There are four things to enter, "
       "and the screen names all four. Before which component the "
       "change happens. Which head does it. Where the old nozzle gets "
       "dropped. And which one to pick up. The third is the one that "
       "bites. If the slot you are dropping into already has a nozzle "
       "standing in it, the head drives a nozzle down onto a nozzle, "
       "and you break both of them. You do not have to take my word "
       "for that. Read the machine's own note along the foot of this "
       "screen: check the file carefully to ensure that the station to "
       "be placed is empty, to avoid collision. That is NeoDen telling "
       "you, on the screen, while you are typing it in.",
  img='nz_01_station.jpg',
  caption='The machine says it itself, along the foot.',
  critical='DROP INTO AN OCCUPIED SLOT AND YOU BREAK BOTH NOZZLES',
  expect='Four settings entered, with the drop slot confirmed empty.'),

I('one_today', 'physical',
  title='Today it is one nozzle, not two',
  body='The bare QFN-24 is not on the bench, so no change happens.',
  full="And now the honest state of your bench. Everything you have "
       "just set up exists for exactly one part: the inertial unit, "
       "which is the only thing on the top side needing the C N two "
       "twenty. That chip is not here. What is here is three breakout "
       "boards, which are small circuit boards with the chip already "
       "soldered onto them, and the machine cannot place one of "
       "those. But there is a second reason, and it holds even if the "
       "chip turns up tomorrow. Open either job file and look near the "
       "top. Nozzle change is listed four times, and all four are "
       "switched off. Neither file asks for a change at any point. So "
       "nothing you have just set up in the station runs today, "
       "whatever is sitting on the bench. Set it up anyway. The day "
       "the bare chip arrives is not the day to be working out where "
       "the empty slot goes.",
  short='One nozzle today. The bare IMU chip is not on the bench.',
  short_title='What runs today',
  img='p28_nozzle_models.png',
  caption='The CN220 stays in its box today.',
  expect='CN100 on the head, and the run set up without a change.'),


# Added 15 Dec 2026 after reading the Head column, which neither film
# one nor this part had looked at. It is the thing in part six most
# likely to stop a run, and it was sitting in the file the whole time.
I('two_heads', 'physical',
  title='The file uses both heads',
  body='Eleven parts on head one, seven on head two. Both need a nozzle.',
  full="One more thing before you start, and it is the one most likely "
       "to stop the run. Open the top job file and look at the head "
       "column. Eleven parts are given to head one and seven to head "
       "two, and the machine alternates between them as it goes. That "
       "means both heads need a nozzle fitted, and you have one C N "
       "one hundred. Two more are on order, and your bench pack "
       "already says to put one on each head when they arrive. Until "
       "then there is a choice to make, and it is yours, at the bench, "
       "not mine. Fit something else to head two and accept a tip that "
       "is the wrong size for an oh eight oh five. Or move those seven "
       "parts onto head one in the file, and run slower. What you "
       "cannot do is leave head two bare and expect seven parts to "
       "place themselves.",
  short='The top file uses both heads. Both need a nozzle fitted.',
  short_title='Both heads',
  img='YY1_prepower_05_nozzles_over_left_feeder.jpg',
  caption='Two heads. The file uses both of them.',
  expect='A nozzle on each head, or those seven parts re-assigned.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('nozzles', 'Nozzles', 'Part six - nozzles, and where each lives', [
    ('nozzle_table', {}), ('nozzle_fit', {}), ('station_empty', {}),
    ('change_four', {}), ('two_heads', {}), ('one_today', {}),
])

# =====================================================================
# PART SEVEN  Paste and the board          film one's steps 45-51
# =====================================================================
# Film one's seven steps plus its unnumbered jig card, re-cut as eight.
# Everything here was checked against source before it was written.
#
# VERIFIED: Sn42Bi58 melts at 138 C, not 217 C (COMPLETE_GUIDE.md:18).
# Board 17.75 x 21.00 x 1.20 mm, from the edge_cuts gerber, and the jig
# pocket depth is PCB_T exactly (stencil_jig.scad:79), so "flush" is
# designed in, not hoped for. Stencil ~200 mm (COMPLETE_GUIDE.md:554).
#
# CORRECTED: film one's step 46 says "the top side stencil is the one
# with the comb ring ... so you can tell the two apart at a glance".
# There are not two. COMPLETE_GUIDE.md:554 is explicit - one frameless
# foil with BOTH sides' patterns on the one sheet. A viewer hunting for
# a second stencil either wastes the session or prints the bottom
# pattern onto a top-side board. stencil_one_sheet says so outright.
#
# TWO GAPS FILLED, both absent from make_steps.py entirely:
#   1. No squeegee TOOL is ever named. COMPLETE_GUIDE.md:567 - a stiff
#      metal blade or a 2-3 inch putty knife, and explicitly NOT a
#      credit card, which flexes and scoops paste back out. That is the
#      exact mistake a first-timer makes, and film one never warns of it.
#   2. Cleaning the foil appears NOWHERE in film one. Zero matches for
#      IPA, isopropyl, lint-free or clogged. COMPLETE_GUIDE.md:574 calls
#      a clogged aperture "the single most common cause of a missing
#      joint", and says Sn42Bi58 is stickier than SAC305. A whole step.

I('paste_warm', 'physical',
  title='Your paste is not the usual paste',
  body='Sn42Bi58 melts at 138 C. Almost everything online assumes 217.',
  full="Take the solder paste out of the fridge and leave it shut "
       "until it comes up to room temperature. Shut, not open. Opening "
       "a cold jar condenses water into the paste, and wet paste spits "
       "and balls up when it melts. While it warms, learn the one fact "
       "about it that catches people out. Yours is tin forty two "
       "bismuth fifty eight, and it melts at a hundred and thirty "
       "eight degrees. Almost every reflow instruction you will find "
       "online is written for the other kind, which melts at two "
       "hundred and seventeen, and your oven's own factory presets "
       "peak well past the point this board is in trouble. Never run "
       "this paste at those numbers.",
  short='Paste out, lid shut, to room temperature. Yours melts at 138 C.',
  short_title='Warm the paste',
  img='g_paste_thermal_pad.png',
  caption='Yours is the 138 C paste, not the 217 C kind.',
  expect='A closed jar coming up to room temperature.'),

I('jig_why', 'physical',
  title='Why the board sits IN something',
  body='The pocket is cut exactly board-deep, so the foil lies flat.',
  full="Before the paste, meet the part that decides whether the print "
       "works at all. The stencil jig. You printed it right at the "
       "start, alongside the board carrier, and nobody has told you "
       "yet what it is for. Here is the problem it solves. Your "
       "stencil is a steel sheet about two hundred millimetres across. "
       "Your board is under eighteen millimetres by twenty one, and "
       "barely over a millimetre thick. Lay that sheet over a board "
       "sitting loose on the bench and the steel has to bridge a cliff "
       "at every edge. It flexes under the squeegee, and instead of "
       "filling the openings it pushes paste sideways underneath, "
       "across pads that were meant to stay clean. The jig fixes it "
       "with one idea. The pocket is cut exactly as deep as the board "
       "is thick, so when the board drops in, its top face finishes "
       "level with the plate around it. The foil then lies on one "
       "continuous flat plane. The clamp bar and the lift notch are "
       "convenience. The flush pocket is the whole point.",
  short='Board flush in the pocket. The foil lies on one flat plane.',
  short_title='The stencil jig',
  img='stencil_jig_preview.png',
  caption='Pocket cut to board thickness. Board sits flush.',
  expect='The board dropped in level with the plate around it.'),

I('stencil_one_sheet', 'critical',
  title='One sheet, two patterns on it',
  body='Not two stencils. The top side is the one with the comb-ring.',
  full="Now the foil, and here is where the earlier film could mislead "
       "you. It talks about telling the two stencils apart. There are "
       "not two. You have one sheet, with both sides' patterns printed "
       "on it side by side. So the job is not picking up the right "
       "stencil. It is laying the right part of the one you have over "
       "your board. The top side is the pattern with the comb ring, "
       "which is the fine pitch block for the inertial unit. Drop the "
       "board into the pocket, component side up, against the edge "
       "marked top edge. Lay the foil over it and align by looking "
       "through the openings. You are not lining up an outline. You "
       "are lining up copper inside openings. Work from the comb ring "
       "first, because fine pitch is the least forgiving thing on the "
       "board, and if that one is right the rest will follow. Then "
       "check the far corners before you commit, because a foil can be "
       "perfect at one end and a pad's width out at the other. When "
       "every opening shows copper centred in it, clamp one edge only, "
       "so the foil hinges.",
  img='st_stencil.png',
  caption='Align through the openings, not by the outline.',
  critical='ONE SHEET, BOTH PATTERNS. TOP SIDE HAS THE COMB-RING',
  expect='Copper centred in every opening, far corners included.'),

I('squeegee_pass', 'physical',
  title='The tool matters as much as the pass',
  body='A stiff blade or a putty knife. Never a credit card.',
  full="The earlier film tells you to hold the squeegee at a shallow "
       "angle and never says what the squeegee is, so here it is. A "
       "stiff metal blade, or a putty knife a couple of inches wide. "
       "Not a credit card. A card flexes in the middle of the pass, "
       "dips down into the openings, and scoops the paste back out of "
       "the ones it has just filled, and you will not see it happen. "
       "Paste goes down first, and nobody tells you how much either. A "
       "bead about as thick as a pencil lead, running the full width "
       "of the openings and about a centimetre clear of them, on the "
       "edge you are going to pull from. It is far less than you "
       "think. Then one pass. Shallow angle, roughly forty five "
       "degrees, drawn steadily, firm enough that it wipes the foil "
       "clean behind it. One pass fills the openings. Three passes "
       "empty them again.",
  short='Stiff blade, not a card. One firm pass at about 45 degrees.',
  short_title='The squeegee',
  img='st_squeegee.png',
  caption='A metal blade. A card flexes and scoops paste out.',
  expect='Openings filled flush, no paste left on the foil.'),

I('lift_straight', 'critical',
  title='Lift the free edge, never sideways',
  body='This is what clamping only one edge was for.',
  full="Leave the clamped edge down, and lift the free edge. The foil "
       "swings up like a page, and that is why you clamped one edge "
       "and not two. If it slides sideways even slightly on "
       "the way up it drags paste across the pads and bridges the fine "
       "pitch, and the inertial unit is where that shows first, "
       "because its pads sit closest together. Keep it moving in one "
       "direction only, and do not set it "
       "back down to have another look.",
  img='st_peel.png',
  caption='The clamped edge is the hinge. Lift the other one.',
  critical='A SIDEWAYS LIFT BRIDGES THE FINE PITCH',
  expect='Sharp square deposits, one per pad, nothing joined.'),

I('print_inspect', 'physical',
  title='Look at it before the machine does',
  body='A bridge is free to fix now and expensive after placement.',
  full="Take the board out and look at the print under a light before "
       "it goes anywhere near the machine. What you want is every pad "
       "covered and nothing joined to its neighbour. Check the fine "
       "pitch block first, for the same reason as before. Now the part "
       "worth being honest about. If you find a bridge here it costs "
       "you nothing: wipe the board, clean the foil, print again. If "
       "you find it after placement you are picking parts out of wet "
       "paste and starting over anyway. And if you find it after "
       "reflow you are reworking a joint on a board the size of a "
       "postage stamp. The cheapest minute in this whole build is the "
       "one you spend right here.",
  short='Every pad covered, nothing joined. Fine pitch first.',
  short_title='Inspect the print',
  img='st_paste_inspect.png',
  caption='Every pad covered. Nothing joined to its neighbour.',
  expect='A clean print, checked under a light.'),

I('foil_clean', 'critical',
  title='Clean the foil between every print',
  body='A clogged opening is the commonest cause of a missing joint.',
  full="This one is not in the earlier film at all, and it should be. "
       "Clean the foil between every single print. Isopropyl alcohol "
       "and a lint free wipe, both sides, until nothing grey comes "
       "away. Here is why it matters more with your paste than with "
       "the usual kind. Tin bismuth is stickier than the tin silver "
       "copper that most guides are written around. It clings inside "
       "the openings, dries there, and the next print simply skips "
       "those pads. Your own guide calls a clogged opening the single "
       "most common cause of a missing joint, and the cruel part is "
       "that it is invisible. The print looks fine. The parts go down "
       "fine. One joint comes out of the oven bare. Between every "
       "print. Not at the end of the session.",
  img='st_squeegee.png',
  caption='Both sides, until nothing grey comes away.',
  critical='IPA AND A LINT-FREE WIPE, BETWEEN EVERY PRINT',
  expect='A foil with every opening clear.'),

I('pcb_origin', 'critical',
  title='Teach the machine where the board is',
  body='Camera on the green board\'s own front left corner. Read it, type it in.',
  full="Last thing, and it is the one that decides whether every part "
       "lands right or every part lands wrong together. The board goes "
       "into the carrier, component side up, flush, and the carrier "
       "onto the deck hard against the origin plate, exactly as you "
       "practised it in part three. Remember that the machine locates "
       "the carrier, not the board, so the board has to sit in the "
       "carrier the same way every single run. Then teach the origin. "
       "Jog the head until the down looking camera sits on the green "
       "board's own front left corner. Not on the metal origin plate. "
       "That plate only positions the carrier, and the board sits well "
       "in from it. Read the logical coordinate off "
       "manual test, the pair of numbers along the top of the screen. "
       "Type that pair into P C B origin. Get this wrong and nothing "
       "errors. Every part simply lands offset, all of them the same "
       "way by the same amount, and the board looks very nearly right "
       "until you try to fit anything to it.",
  img='or_03_logical_coord.jpg',
  caption='Read this pair. Type it into PCB Origin.',
  critical='EVERY PART IS OFFSET TOGETHER IF THIS PAIR IS WRONG',
  expect='PCB Origin holding the pair you just read.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('pasteboard', 'Paste and the Board', 'Part seven - paste and the board', [
    ('paste_warm', {}), ('jig_why', {}), ('stencil_one_sheet', {}),
    ('squeegee_pass', {}), ('lift_straight', {}), ('print_inspect', {}),
    ('foil_clean', {}), ('pcb_origin', {}),
])

# =====================================================================
# PART EIGHT  Run it                       film one's steps 52-57
# =====================================================================
# CORRECTED: make_steps.py:1047 says the tape rehearsal "proves the
# file, all twelve feeders and every pick height". It does not. Counted
# from the file itself, YY1_TOP.csv picks from NINE lanes - 1, 2, 53,
# 55, 56, 58, 59, 60, 61. Twelve is the UNION of both files; lanes 54,
# 57 and 62 appear only in YY1_BOTTOM.csv. A top-side rehearsal proves
# nine feeders and nine pick heights. Same miscount as part five's.
#
# ROUTED AROUND: make_steps.py:1057 - "Side two is hand soldered later
# and must never go through the machine." YY1_BOTTOM.csv exists and
# places all twenty. Its own warn line already carries the checkable
# version - the bottom file places twenty different parts and never
# errors - so this part keeps that and drops the assertion, exactly as
# parts five and six did. Stays true whichever way side two is run.
#
# pv_01_step_button.jpg shows the filmed machine with TF316-1op.csv
# loaded, not YY1_TOP.csv. On a step whose whole instruction is READ
# THE FILENAME, a picture of the wrong filename would undercut it, so
# the narration names that outright - same handling as height_elsewhere
# in part five, where the panel showed another machine's reading.
# It is also why this step takes no lift card: magnifying the wrong
# filename is worse than not magnifying it.
#
# SUBTITLE CHECK (the rule from part seven): pv_01, pv_03 and pv_04 all
# carry burned-in captions from the source video at picture y 0.90-0.96.
# Windows verified before writing - pv_03 ends at 0.859 and pv_04 at
# 0.687, both clear; pv_01 ends at 0.916 with its caption band starting
# at 0.837, so the sliver that is in frame sits behind the caption.

I('tape_rehearsal', 'physical',
  title='The rehearsal that costs nothing',
  body='Double-sided tape on a blank board, and run the whole file.',
  full="Before you spend any paste there is a free rehearsal, and "
       "almost nobody does it. Put double sided tape on a blank board, "
       "set it in the carrier, and run the whole top file. Every part "
       "gets picked and placed onto tape instead of paste. If a feeder "
       "jams, if a pick height is wrong, if the origin is out, you "
       "find all of it with nothing at stake and nothing to clean up. "
       "One correction to what the earlier film says about this. It "
       "tells you the rehearsal proves all twelve feeders. It does "
       "not. The top file picks from nine lanes. The other three are "
       "only ever touched by the bottom file, so if you want those "
       "proved you have to rehearse that one as well. And if you have "
       "set fiducials, do not let the tape cover them.",
  short='Tape on a blank board. Run the file with nothing at stake.',
  short_title='The free rehearsal',
  img='st_board_set.png',
  caption='A blank board on tape proves the file for free.',
  expect='Eighteen parts placed on tape, roughly right.'),

I('read_the_filename', 'critical',
  title='Read the filename before you run',
  body='The top file is eighteen parts. The bottom one is twenty.',
  full="Load the top side file from the card, then read its name back "
       "to yourself before you touch anything else, because this is "
       "the one mistake the machine will not catch for you. Load the "
       "wrong file and nothing errors at all. The head simply picks "
       "twenty different parts, from different lanes, and places them "
       "in the wrong positions on a board that was printed for the "
       "other side, and you find out at inspection. Now look at the "
       "screen here, because it is not yours. This is the machine that "
       "was filmed, with its own job loaded, so the name along the top "
       "is that machine's file. Yours reads Y Y one, underscore, T O "
       "P. Once it is loaded, press step. That puts you in preview "
       "mode, which places one part and then waits for you. For a "
       "first run that is exactly what you want.",
  img='pv_01_step_button.jpg',
  caption="The filmed machine, with its own file loaded.",
  critical='YY1_TOP.csv - 18 PARTS. NOT YY1_BOTTOM.csv',
  expect='The top file loaded, and Preview mode active.'),

I('step_first_few', 'critical',
  title='Step a few, then look',
  body='Correct the offset with the arrows, then Save.',
  full="Step the first three or four parts and look at where they "
       "actually land. The down looking camera gives you this view, "
       "with the part, the pads, and a crosshair laid over them. If "
       "everything is sitting consistently off to one side, that is an "
       "offset, and you fix it with the arrow buttons in preview and "
       "then save it. But be careful what you are correcting. You are "
       "nudging the whole job until parts sit on their pads. You are "
       "not trying to centre the camera image perfectly, and you are "
       "not chasing one part that looks slightly rotated. One offset, "
       "applied once, saved once.",
  img='pv_03_finetune.jpg',
  caption='Parts on their pads. Not the image centred.',
  critical='FIX THE OFFSET, NOT ONE PART',
  expect='Parts landing on their pads, not beside them.'),

I('let_it_run', 'physical',
  title='Let it run, and listen to it',
  body='A new noise on part six is cheaper than one on part eighteen.',
  full="Once the first few are landing correctly, let the rest run. "
       "And now the part of this job that is written down nowhere: "
       "watch it, and listen to it. The machine has a rhythm when it "
       "is working properly. A pick, a move, a place, and the same "
       "sound every time. A changed note from the head, a pause that "
       "runs slightly too long, a pick that comes up empty - every one "
       "of those is the machine telling you something before it tells "
       "you with a ruined board. Stop at the first odd noise. One bad "
       "placement caught early costs you a minute. The same fault left "
       "alone becomes every part that follows it.",
  short='Watch it and listen. Stop at the first odd noise.',
  short_title='Watch the run',
  img='pv_04_mounting.jpg',
  caption='It has a rhythm. Learn it, then trust it.',
  expect='All eighteen placed, and nothing sounding wrong.'),

I('lift_before_heat', 'critical',
  title='The carrier never sees heat',
  body='It is printed plastic. It softens long before solder melts.',
  full="Before the board goes anywhere near the hot plate, lift it out "
       "of the carrier. Use the finger notches, grip it by the edges "
       "with tweezers, and keep it flat, because every part on it is "
       "sitting loose in wet paste and nothing is holding any of them "
       "but the paste itself. A tilt will slide them. The carrier "
       "stays on the bench. It is printed plastic, it softens at "
       "around sixty degrees, and your reflow runs at well over twice "
       "that. A carrier that goes onto the plate once is a carrier you "
       "print again.",
  img='st_lift_out.png',
  caption='By the edges, flat. The carrier stays behind.',
  critical='THE CARRIER IS PLA. IT MUST NEVER BE HEATED',
  expect='The board off the carrier, parts undisturbed.'),

I('hotplate_not_oven', 'critical',
  title='Hot plate for board one, not the oven',
  body='You watch the paste turn shiny. An oven is blind.',
  full="Use the hot plate for your first board, not the oven, and the "
       "reason is not about which one gets hotter. On a plate you "
       "watch it happen. The paste goes from grey and matt to bright "
       "and liquid, and as it wets the pads every part pulls itself "
       "square, which is surface tension doing your alignment for you. "
       "That is immediate feedback. An oven is blind. You set a "
       "profile, you shut a door, and you find out at the end. And "
       "remember which alloy you are running. Your peak sits around a "
       "hundred and seventy, and you want under a minute above the "
       "melting point. Do not run an oven profile written for the "
       "other paste. It peaks far past anything this paste should "
       "ever see.",
  img='st_hotplate.png',
  caption='Grey to shiny, and the parts pull themselves square.',
  critical='UNDER 60 s ABOVE 138 C. NOT A 217 C PROFILE',
  expect='Paste shiny, parts square, then off the heat.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('runit', 'Run It', 'Part eight - run it', [
    ('tape_rehearsal', {}), ('read_the_filename', {}),
    ('step_first_few', {}), ('let_it_run', {}),
    ('lift_before_heat', {}), ('hotplate_not_oven', {}),
])

# =====================================================================
# PART NINE  Side two, by hand             film one's steps 58-62
# =====================================================================
# This part was blocked until 15 Dec 2026, because three sources looked
# like rival claims about one question: six documents say side two is
# hand soldered, YY1_BOTTOM.csv exists and places all twenty, and
# REEL_INVENTORY.md:138-141 records a decision of 12 Dec 2026 to run
# BOTH sides through the T-962A. Any choice made two of them wrong.
#
# They are answers to three DIFFERENT questions and all three hold:
#   - the six documents describe what you do with Sn42Bi58
#   - YY1_BOTTOM.csv is correct, for a both-sides run
#   - the 12 Dec decision is a plan contingent on a purchase not made
#
# The deciding fact is the ALLOY, on record twice.
# REEL_INVENTORY.md:138-141 - the decision "needs a 217 C alloy. The
# paste on hand is Wonderway Sn42/Bi58, 138 C - keep that for hand
# work." :174 lists SAC305 in the STILL TO BUY table. PARTS_ON_HAND:154
# repeats it. Checked 15 Dec: no SAC305 order anywhere in the repo and
# no statement about the reflow decision dated after 12 Dec.
# SAC305 IS TRUE ABOUT THE PLAN AND FALSE ABOUT THE BENCH.
#
# Film one carries a SECOND reason, independent of the alloy, at
# make_steps.py:1142-1150: side two cannot be pasted at all, because
# pasting means laying the board face down on something flat and side
# one is no longer flat. Checkable by looking at a finished side one.
#
# NOT ASSERTED, deliberately: anything about what the T-962A does, or
# what a second pass does to side one's joints. The only temperature
# claim kept is definitional, not predictive.
#
# ARITHMETIC RECHECKED from both CPLs, not carried across:
#   R 15 + C 8       = 23  symmetric, cannot fit wrong
#   D 4 + LED 6 + U1 = 11  reverse and still look right
#   Q 4, SOT-23      =  4  keyed by their own footprint
#                      --  38, plus J1 through-hole = 39 placements
# Film one's corrected three-bucket line is exactly right.

I('why_by_hand', 'critical',
  title='Why this side is by hand today',
  body='One reason, and it is the paste. Not the board, not the file.',
  full="Side two is hand soldered today, and the reason is not that "
       "somebody preferred it that way. There is exactly one reason, "
       "and it is the paste. Your own notes record a decision, taken "
       "this month, to run both sides through the oven, the bottom "
       "first while the board is still bare and flat, and the top "
       "second. That needs a different alloy, one that melts at two "
       "hundred and seventeen. It is on your shopping list. It is not "
       "on your bench. The only paste in the building is the low "
       "temperature one, and it will not survive being heated twice. "
       "So the machine could place these twenty parts, and the file to "
       "do it already exists and is correct. What is missing is the "
       "paste, and nothing else. When it arrives, that file is the "
       "one you run first.",
  img='st_side_two_bare.png',
  caption='Side two bare. The file for it already exists.',
  critical='THE MACHINE CAN DO THIS SIDE. THE PASTE FOR IT IS NOT HERE',
  expect='Side one finished, side two still bare.'),

I('wire_choice', 'critical',
  title='What you may solder it with',
  body='Low melt wire, the same metal as your paste.',
  full="Before you pick up the iron, the thing nobody tells you: what "
       "to solder with. Read this ladder from the top. Lead free S A C "
       "three oh five wire melts at two hundred and seventeen, which "
       "is nearly eighty degrees above the alloy holding side one "
       "together, and on a board the size of a postage stamp that heat "
       "has nowhere to go. Do not reach for that spool. Ordinary "
       "leaded wire, the sixty three thirty seven kind, melts at a "
       "hundred and eighty three. That is wrong too, and the next step "
       "is why. The right spool is the low melt kind, tin forty two "
       "bismuth fifty eight, the same metal as your paste. Keep the "
       "iron on the joint, and keep it brief.",
  img='fig_wire_top_v2.png',
  caption='Three spools. Only the green one is right.',
  critical='SN42 BI58 WIRE ONLY. NOT SAC305. NOT LEADED',
  expect='The right spool on the bench, the wrong one away.'),

I('wire_never', 'critical',
  title='The line nobody warns you about',
  body='Lead into a bismuth joint makes one that lets go at 95 C.',
  full="Now the two lines that matter most, and the lower one is the "
       "reason this part of the film exists. The orange line is where "
       "side one is held on. Every single part the machine placed is "
       "holding at a hundred and thirty eight degrees, and that is "
       "very low. Below it is the red line, and this is the one most "
       "people have never heard of. If lead finds its way into one of "
       "those bismuth joints, what forms melts at about ninety five "
       "degrees. Below boiling water. Below the inside of a parked car "
       "on a warm day. So no leaded wire on this board at all. Not to "
       "touch up a joint the machine made, and not on side two either.",
  img='fig_wire_bot_v2.png',
  caption='Below boiling water. Below a parked car.',
  critical='NO LEADED WIRE ANYWHERE ON THIS BOARD',
  expect='No leaded wire on the bench at all.'),

I('not_the_carrier', 'critical',
  title='Hold it on anything but the carrier',
  body='Flipped, the board rides on side one, not on its own edges.',
  full="Twenty parts by hand, and the first decision is what not to "
       "hold it in. Not the carrier. That pocket is exactly board deep "
       "and perfectly flat, which was precisely right for pasting a "
       "bare board and is precisely wrong now. Turn this board over "
       "and it no longer rests on its own edges. It rests on side one, "
       "on the inertial unit and a row of oh eight oh fives. It rocks, "
       "and those parts underneath take all of the load. Hold it on a "
       "tacky mat, or in a vice with soft jaws, or on a pad of putty. "
       "Then the method, which is the same for all twenty. Tack one "
       "pad only. Stop, and look at the part, and check it is square "
       "and seated. Then do the other pad. Judge the joint by its "
       "shape and not its shine: you want a fillet that curves up onto "
       "the end of the part. If it sits on top in a ball it has not "
       "wetted, and more heat is not the answer. More flux is.",
  img='st_handsolder.png',
  caption='Tack one pad. Look at it. Then the other.',
  critical='NOT THE CARRIER. FLIPPED, IT RIDES ON SIDE ONE',
  expect='Twenty parts on, every one of them square.'),

I('one_kind', 'physical',
  title='Four kinds of part, two identical',
  body='White headlights and red tail lights share one body.',
  full="Work one kind of part at a time, and open one strip at a time. "
       "Start with the eight that cannot hurt you: four resistors and "
       "four capacitors, all symmetric. Then the four diodes, which go "
       "by their cathode band. Then the four transistors, which have "
       "three legs, two on one side and one on the other, so the "
       "footprint itself stops you fitting them the wrong way round. "
       "Which leaves the four L E Ds, and this is the one trap on this "
       "side that your job file cannot save you from, because it is "
       "not an orientation error at all and the rotation column knows "
       "nothing about it. H L one and H L two are the white "
       "headlights. T L one and T L two are the red tail lights. Same "
       "body, same size, and unlit at this scale they do not look "
       "different. Keep the two strips apart on the bench and do not "
       "open both at once. Get them swapped and your headlights are at "
       "the back.",
  short='One kind at a time. Keep the two LED strips apart.',
  short_title='One kind at a time',
  img='st_strip_led.png',
  caption='Same body. White in front, red behind.',
  expect='Four LEDs on, white forward and red aft.'),

I('check_eleven', 'critical',
  title='Eleven parts can lie to you',
  # The body takes a DROP CAP on its first character. Starting it with
  # "23" rendered a giant 2 followed by "3 symmetric", on the one step
  # in the film that is entirely about counts. Start bodies with a
  # letter wherever the first word is a number.
  body='Symmetric 23. Reverse and look right 11. Keyed 4.',
  full="Here is the honest arithmetic on this board. Of the thirty "
       "eight parts now on it, twenty three are resistors and ceramic "
       "capacitors. Those are symmetric, and you could not fit one the "
       "wrong way round if you tried. Eleven can go in backwards and "
       "still look perfect, and those eleven are the ones to check "
       "right now: the inertial unit, the four diodes, and the six L E "
       "Ds. The last four are the transistors, and they are a "
       "different case. Turn one around and its legs do not meet the "
       "pads, so it will not sit flat and it cannot hide from you. "
       "Check them anyway, because a part that will not sit flat is a "
       "part you will find bridged later. Do all of this before any "
       "more heat. Right now a wrong part is a nudge with tweezers. "
       "Later it is rework on a board the size of a postage stamp.",
  img='g_tweezers_check.png',
  caption='The eleven that reverse and still look right.',
  critical='THE ROTATION COLUMN IN THE CPL IS THE AUTHORITY',
  expect='Eleven confirmed, four transistors sitting flat.'),

I('inspect_all', 'physical',
  title='The last easy look',
  body='Bridges, tombstones, and anything sitting proud.',
  full="Go over the whole board under a magnifier, both sides. You are "
       "looking for three things. Bridges, where solder has joined two "
       "pads that were meant to stay apart. Tombstones, where a part "
       "has stood up on one end like a little headstone, which happens "
       "when one pad wets before the other and pulls it upright. And "
       "anything sitting proud, not flat to the board. Fix what you "
       "find now. This is the last moment where every part of this "
       "board is still easy to reach, because after the next step "
       "there is a connector standing in the way of half of it.",
  short='Both sides under a magnifier. Fix what you find now.',
  short_title='Inspect it all',
  img='st_inspect.png',
  caption='Bridges, tombstones, anything proud.',
  expect='No bridges, nothing tombstoned, nothing proud.'),

I('j1_last', 'critical',
  title='The part no machine can place',
  body='J1 is through-hole. It is the thirty-ninth placement.',
  full="Last of all, and it is the one the machine never sees. J one "
       "is the battery connector, a two pin plug at ninety degrees, "
       "and it is through hole, not surface mount. It is in neither "
       "job file, because the machine cannot place a through hole "
       "part, and that is exactly why every count so far has said "
       "thirty eight parts when this board actually has thirty nine "
       "placements. This is the thirty ninth. It goes last on purpose: "
       "it stands proud of the board and it is in the way of "
       "everything else while you are still working. Two pins, so it "
       "is quick. But check which one is positive against the "
       "silkscreen before you heat anything, because the two pins sit "
       "in a line and they will fit whichever way round you offer them "
       "up. A connector turned around is a battery connected "
       "backwards.",
  img='fig_board_map.png',
  caption='38 placed, 39 on the board. This is the 39th.',
  critical='J1 FITS EITHER WAY ROUND. CHECK THE SILKSCREEN FIRST',
  expect='J1 on, square, and both pins wetted.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('sidetwo', 'Side Two, By Hand', 'Part nine - side two, by hand', [
    ('why_by_hand', {}), ('wire_choice', {}), ('wire_never', {}),
    ('not_the_carrier', {}), ('one_kind', {}), ('check_eleven', {}),
    ('inspect_all', {}), ('j1_last', {}),
])

# =====================================================================
# PART TEN  Make it fly                    film one's steps 63-69
# =====================================================================
# The safety part. Every firmware claim here was verified against the
# actual source in upstream/Co-Create_ESP-FLY/Firmware/esp-drone on
# 15 Dec 2026, not carried across from the docs. Two turned out to be
# UNDERSTATED by film one, and this part states the stronger version.
#
# 1. ARMED AT BOOT. system.c:85 `static bool armed = ARM_INIT`.
#    ARM_INIT is `true` unless START_DISARMED is defined (system.c:76).
#    START_DISARMED has exactly ONE occurrence in the whole repository:
#    the #ifndef that tests for it. It is never defined. So armed
#    starts TRUE. systemSetArmed has exactly two occurrences, the
#    declaration (system.h:43) and the definition (system.c:307) -
#    ZERO call sites, so nothing ever clears it. systemIsArmed()
#    returns `armed || forceArm`, which can therefore never be false,
#    which makes the second half of stabilizer.c:307
#      if (emergencyStop || (systemIsArmed() == false)) powerStop();
#    UNREACHABLE. Film one says "there is no arming step". True, and
#    weaker than the code: the disarm path is dead.
#
# 2. THRUST ZERO DOES NOT MEAN MOTORS OFF. power_distribution_stock.c
#    mixes m1 = limitThrust(thrust - r + p + yaw) and so on, so with
#    thrust at zero and any non-zero attitude correction, some motors
#    get a positive sum. Verified. (DEFAULT_IDLE_THRUST is 0, so the
#    idle clamp does not spin them by itself - film one does not claim
#    it does, correctly.)
#
# 3. LOW BATTERY DOES NOTHING. pm_esplane.c:157
#      static void pmSystemShutdown(void) {
#      #ifdef ACTIVATE_AUTO_SHUTDOWN
#      //TODO: Implement syslink call to shutdown
#      #endif
#      }
#    The body is empty, and what the #ifdef guards is a COMMENT, so it
#    is empty even with the flag on. Called at :409 (battery critical)
#    and :417 (inactivity). Film one says "an empty stub". True, and
#    weaker than the code: the compile switch cannot rescue it.
#
# 4. KILL PACKET. UDP port 2390 at wifi_esp32.c:22. CRTP header 0x61
#    decodes as port 6 (localization), channel 1. 0x03 is
#    EMERGENCY_STOP (crtp_localization_service.h:58). 0x64 is the
#    CHECKSUM: calculate_cksum (wifi_esp32.c:56) is a plain additive
#    sum and 0x61 + 0x03 = 0x64 exactly. The narration therefore calls
#    the third byte what it is rather than reciting three magic
#    numbers, which also keeps numerals out of the spoken line.
#
# 5. "Ready to fly." is a real string, stabilizer.c:266.
# 6. 2.7:1 and ~5 min on 250 mAh are DOC-sourced, not derived here:
#    BENCH_PACK.md:288 and COMPLETE_GUIDE.md:713. Stated as "about".
#
# PART COUNT CORRECTED. Film one's step 69 says "you have placed
# thirty eight parts on it". That is the SMD count. J1 is through-hole
# and in neither CPL, so the board carries 39 placements - established
# in part nine and used here.

I('frame_and_props', 'critical',
  title='The frame, and the props last',
  body='Props go on last, and the two colours are not decoration.',
  full="Clip the connectors off the motor wires and tin them. Motors "
       "into the frame, wires through the holes and tucked into the "
       "arms, then solder. Glue the flight controller down at its "
       "corners, one drop per corner and no more, because there will "
       "come a day when you want it off again. Props go on last. And "
       "when they do, they must blow downward, and the two colours are "
       "not decoration. They tell you which way a prop is meant to "
       "turn. A quadcopter with one prop on the wrong arm does not fly "
       "badly. It flips, immediately, on the ground.",
  img='st_frame_build.png',
  caption='One drop of glue per corner. Props last.',
  critical='PROPS BLOW DOWNWARD. THE COLOURS ARE NOT DECORATION',
  expect='Four motors wired, board mounted, no props yet.'),

I('flash_it', 'physical',
  title='Flash it over USB',
  body='ESP-IDF 5.0.7, ESP32-S3 support, the designer\'s own source.',
  full="Connect the board by U S B. You want E S P I D F version five "
       "point zero point seven, in PowerShell, with E S P thirty two S "
       "three support, and the designer's own source rather than a "
       "fork. Find which C O M port the board came up on. Then it is "
       "one command: i d f dot p y, dash p, C O M and your number, "
       "flash monitor. It builds, it writes, and then it leaves you in "
       "the monitor watching the board talk to you. You are looking "
       "for three things. Ready to fly. Sensor O K. And the access "
       "point coming up with a password set. Anything else and it is "
       "not ready, whatever else it tells you.",
  short='idf.py -p COM<N> flash monitor',
  short_title='Flash it',
  img='g_usb_flash.png',
  caption='Ready to fly. Sensor OK. AP with a password.',
  expect='"Ready to fly", sensor OK, AP up with a password.'),

I('armed_at_boot', 'critical',
  title='It is armed the moment it boots',
  body='There is no arming step. Power means live.',
  full="Before anything else, understand what you have built. This "
       "firmware is armed the moment it boots, and that is not an "
       "opinion about it. The function that would arm it is never "
       "called from anywhere in the whole of the source, and the flag "
       "it would set starts switched on. Which means the check in the "
       "stabiliser that asks whether you are armed can never answer "
       "no, and the line that would stop the motors because you are "
       "disarmed is a line that can never run. And thrust at zero does "
       "not mean the motors are off either, because the mixer adds the "
       "attitude correction on top of the thrust, so if the board is "
       "tilted even slightly, some motors get a positive number and "
       "they spin. Power means live. There is no moment on this "
       "aircraft where it is powered and also safe.",
  img='g_props_off.png',
  caption='Four bare shafts. This is how it should sit.',
  critical='POWER MEANS LIVE. THERE IS NO ARMING STEP',
  expect='You treating a powered board as live, every time.'),

I('props_off', 'critical',
  title='Props off for every first test',
  body='It leaves fast - 2.7 to 1 thrust-to-weight.',
  full="Props off. Every first test, every time, no exceptions, and "
       "that includes the test you are sure about. This aircraft has a "
       "thrust to weight of about two point seven to one, which means "
       "it can lift nearly three times its own weight, and it leaves "
       "the ground a great deal faster than you expect. The first time "
       "you power a board that you built yourself, you do not yet know "
       "what it is going to do. Find that out with the props lying on "
       "the bench, where the worst thing that can happen to you is a "
       "noise.",
  img='g_props_off.png',
  caption='The props belong on the bench, not the motors.',
  critical='EVERY FIRST TEST. EVERY TIME. NO EXCEPTIONS',
  expect='Four bare motor shafts, four props set aside.'),

I('failsafe_gaps', 'critical',
  title='Test the failsafe, and know its gaps',
  body='Low battery does nothing. The shutdown function is empty.',
  full="Test the failsafe on the bench before you trust it, props off, "
       "and know what it does not do. Low battery does nothing on this "
       "firmware. Nothing at all. The function that would shut the "
       "system down is an empty stub, and it is empty even with its "
       "own compile switch turned on, because what sits inside that "
       "switch is a comment saying somebody ought to write this. It "
       "gets called when the battery goes critical, and it returns "
       "having done nothing. What you actually get is a sound and a "
       "light, and after that you are watching your own clock. About "
       "five minutes on a two hundred and fifty milliamp hour pack. "
       "Set a timer. Do not wait for the aircraft to tell you.",
  img='st_failsafe_test.png',
  caption='Sound and light only. About 5 min on 250 mAh.',
  critical='LOW BATTERY DOES NOTHING. WATCH YOUR OWN CLOCK',
  expect='Failsafe behaving as you expect, with props off.'),

I('two_kills', 'critical',
  title='Know how you stop it',
  body='Software kill: bytes 61 03 64 on UDP 2390.',
  full="Know your two kills before you power up. The software kill is "
       "an emergency stop sent over the air, three bytes, on U D P "
       "port twenty three ninety. The first byte says which part of "
       "the firmware is listening, the second is the stop command "
       "itself, and the third is just the sum of the other two, a "
       "checksum. The gesture controller sends that on an open palm, "
       "and it holds a deadman for one second. But know what it "
       "depends on. It depends on the wifi link, and the gesture "
       "controller, and the firmware, all working. If one of those is "
       "the thing that went wrong, then your software kill went wrong "
       "with it. So the real kill, the one that always works, is the "
       "battery. If something is happening that you do not understand, "
       "do not debug it in the air. Pull the battery.",
  img='st_failsafe_test.png',
  caption='If you are not sure, pull the battery.',
  critical='THE REAL KILL IS THE BATTERY. PULL IT',
  expect='You knowing both, before the battery goes in.'),

I('first_flight', 'physical',
  title='The first hover',
  body='Indoors, low, over something soft, tethered, alone.',
  full="First flight indoors, low, over something soft, and nobody "
       "else in the room. Tether it for the first hover, so that if it "
       "decides to leave, it cannot. And then the last thing. You "
       "started this with a cold machine and a box of reels. You "
       "levelled a table. You taught a camera where the lanes were. "
       "You found the height where a nozzle just touches a tape. You "
       "printed paste through a foil thinner than a business card. You "
       "let the machine place eighteen parts, and then you placed "
       "twenty more by hand, and one connector that no machine could "
       "place at all. Thirty nine parts. The only thing left to find "
       "out is whether it flies. Take your time on this one.",
  short='Indoors, low, over something soft, nobody else in the room.',
  short_title='First hover',
  img='g_tether.png',
  caption='Tethered, low, over something soft.',
  expect='A controlled hover.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('makeitfly', 'Make It Fly', 'Part ten - make it fly', [
    ('frame_and_props', {}), ('flash_it', {}), ('armed_at_boot', {}),
    ('props_off', {}), ('failsafe_gaps', {}), ('two_kills', {}),
    ('first_flight', {}),
])

# =====================================================================
# PART FOUR, THE MISSING PIECE             film one's steps 21-23, 34
# =====================================================================
# FOUND 15 Dec 2026 by auditing coverage rather than trusting the
# PART_PLAN table. Film one's PART4 has FOURTEEN steps, 21 to 34:
#   21        the feeder-numbering rule
#   22, 23    lane 1 and lane 2, the two TAPE REELS
#   24-33     lanes 53-62, the ten strips
#   34        check the whole tray against the map
# The comic shipped ten lane videos, lane53..lane62, which are steps
# 24-33 ONLY. Steps 21, 22, 23 and 34 had no comic coverage at all.
#
# That is not a cosmetic gap. Feeders 1 and 2 are REEL feeders, a
# different piece of hardware from the strip trays, with a different
# loading drill - and counted from the job files they place FIFTEEN of
# the thirty eight machine-placed parts (lane 1 x9, lane 2 x6), more
# than any other pair of lanes on the deck. The two busiest feeders on
# the board had no training video.
#
# EVERY NUMBER HERE RECOUNTED FROM YY1_TOP.csv + YY1_BOTTOM.csv on
# 15 Dec 2026, not carried from the docs:
#   lane 1   TOP x5 + BOTTOM x4 =  9   film one says nine     OK
#   lane 2   TOP x2 + BOTTOM x4 =  6   film one says six      OK
#   lane 57  BOTTOM x4          =  4   MOSFETs, CN140         OK
#   lane 58  TOP x1             =  1   MPU-6050, CN220        OK
#   all parts                   = 38
#   CN100 share  38 - 4 - 1     = 33   film one says 33       OK
# So 33/4/1 IS derivable from the job files given the lane-to-nozzle
# map in BENCH_PACK.md:33-42. An earlier note in this file called it
# docs-only. That note was too cautious; the arithmetic closes.
#
# TWELVE vs NINE, settled. The union of both job files is exactly
# twelve lanes - 1, 2, 53-62 - and all twelve are used across the
# build. A TOP run picks from nine of them; lanes 54, 57 and 62 are
# bottom-only. 9 + 6 - 3 (lanes 1, 2, 61 are in both) = 12. So film
# one's step 34 is RIGHT and its step 52 is WRONG, and film one
# therefore contradicts itself. Part eight of this comic corrects step
# 52; this part carries step 34's correct version, as film one has it.
#
# IMAGE NOTE. Film one illustrates step 23 (lane 2, a REEL) with
# g_load_lane.png, which shows a cut STRIP going into a strip tray -
# the wrong hardware for a reel step. This part uses st_reel_load.png
# for both reel steps instead, framed differently: the reel in the
# hands, then the tape going flat into the lane. g_load_lane.png is
# left unused here rather than teach the wrong gesture.

I('lane_numbers', 'critical',
  title='Which lane numbers you may use',
  body='Tape reels 1-52. Strips 53-80. Bulk 81-99.',
  full="Feeder numbers on this machine are fixed by type, and you "
       "cannot move them. One to fifty two are tape reel feeders. "
       "Fifty three to eighty are the flexible range, which is where "
       "strip feeders live. Eighty one to ninety nine are bulk. This "
       "board uses two blocks and nothing else. Three tape reels, at "
       "one, two and three. And nine strip lanes, fifty three, and "
       "fifty five to sixty two. Twelve feeders in all. Lane fifty "
       "four stays empty. It used to hold the diodes, and they are on "
       "reel three now. Nine of the twelve are strips, which is where "
       "most of your setup time goes, and each of those has a film of "
       "its own. The reels are a different piece of hardware with a "
       "different drill, and they place nineteen of the thirty eight "
       "parts, exactly half, so they get this one.",
  img='NeoDen_YY1_deck_feeders.jpg',
  caption='Three reels at 1, 2 and 3. Nine strips: 53, and 55 to 62.',
  critical='FEEDER NUMBERS ARE FIXED BY TYPE. YOU CANNOT MOVE THEM',
  expect='Reels at 1, 2 and 3. Strips at 53, and 55 to 62.'),

I('reel_one', 'physical',
  title='Lane one, the first reel',
  body='Lane 1 - 10 kOhm 0805 - nine of them - CN100.',
  full="Lane one, left hand bank, and it is a tape reel, not a strip. "
       "Ten kilohm oh eight oh five resistors. Nine of them, and that "
       "is the largest single count on this board. Picked with the C N "
       "one hundred nozzle. Switch the machine off first. Pull out the "
       "long bar low on the left, put the reel on it, and slide the bar "
       "back until it locks. Bring the tape up, parts facing up, under "
       "the white peeler, under the metal rail, and along its own lane "
       "until you see it in the opening beside the lane number. It has "
       "to lie flat, with no slack in it at all. Slack is the thing "
       "that bites you here, and it does not bite you now. A tape with "
       "slack in it loads perfectly happily. It fails thirty parts into "
       "a run, when the feeder advances and the tape does not come "
       "with it.",
  short='Lane 1 - 10 kOhm 0805 - qty 9 - CN100. Thread it flat.',
  short_title='Lane one',
  img='st_reel_load.png',
  caption='Seat the reel. Thread it flat. No slack.',
  expect='The reel seated in lane 1, tape flat, no slack.'),

I('reel_two', 'physical',
  title='Lane two, the second reel',
  body='Lane 2 - 0.1 uF 0805 - six of them - CN100.',
  full="Lane two, the second reel. Nought point one microfarad oh eight "
       "oh five capacitors. Six of them, C N one hundred again. Same "
       "drill exactly. On the bar, under the peeler, under the rail, "
       "flat. These first two reels between them place fifteen of the "
       "thirty eight parts the machine puts down, so they are worth the "
       "care. And both of them feed both sides of the board, so they "
       "stay in until the whole build is finished.",
  short='Lane 2 - 0.1 uF 0805 - qty 6 - CN100. Same drill.',
  short_title='Lane two',
  img='st_reel_load.png',
  caption='Same drill. Lane two.',
  expect='The reel seated in lane 2, tape flat, no slack.'),

# ADDED 24 Dec 2026. The diodes moved off strip lane 54 onto reel feeder 3
# on 22 Dec (YY1_BOTTOM_1ST.csv, D1 to D4, FeederNo 3, head 1).
I('reel_three', 'critical',
  title='Lane three, the diodes',
  body='Lane 3 - 1N4148WS diode - four of them - CN100.',
  full="Lane three, and the last of the reels. The diodes. Four of "
       "them, C N one hundred again, and all four go on the bottom side "
       "of the board. Load this one exactly like the other two. The "
       "difference is that a diode has a right way round. Each one "
       "carries a band across one end, and that end is the cathode. "
       "Look at the first few in the tape and see which way the band "
       "points. Then, on the tape feeder screen, choose the Direction "
       "that matches what you see. The four do not all face the same "
       "way on the board, and that is correct. The job file turns each "
       "one. After they are placed, and before any heat, check each "
       "one against the board map.",
  short='Lane 3 - diodes - qty 4 - CN100. The band is the cathode.',
  short_title='Lane three',
  img='st_reel_load.png',
  caption='Three reels in. Everything after this is strips.',
  critical='A DIODE HAS A RIGHT WAY ROUND. SET THE DIRECTION TO MATCH THE TAPE',
  expect='Three reels seated, lanes 1, 2 and 3.'),

I('tray_check', 'critical',
  title='Check every lane before you measure',
  body='Twelve feeders loaded. Six feed the bottom, nine feed the top.',
  full="Stop and check the whole thing before you measure anything. "
       "Twelve feeders. Three reels at one, two and three. Nine strips, "
       "at fifty three, and fifty five to sixty two. On nozzles: thirty "
       "three of the thirty eight parts come off a C N one hundred "
       "lane, four MOSFETs come off lane fifty seven on the C N one "
       "forty, and one inertial unit comes off lane fifty eight on the "
       "C N two twenty. Now the part that saves you time in a moment. "
       "No run uses all twelve. The bottom side goes first. That is "
       "twenty parts, from six feeders: one, two, three, fifty seven, "
       "sixty one and sixty two. The top side comes second. That is "
       "eighteen parts, from nine feeders: one, two, fifty three, fifty "
       "five, fifty six, fifty eight, fifty nine, sixty and sixty one. "
       "So measure the first six first. And check every label against "
       "the map while you are here, because a part loaded into the "
       "wrong lane does not throw an error. It places the wrong "
       "component, perfectly, every time.",
  img='st_strip_tray.png',
  caption='Every lane against the map, label by label.',
  critical='A WRONG LANE NEVER ERRORS. IT PLACES THE WRONG PART',
  expect='Every lane matching the map, label by label.'),

# No digits in the id: build_comic.py:386 derives animTarget from it.
# SEQUENCING DEFECT, found 15 Dec 2026 by laying the parts out in
# VIEWING order instead of listing them. These four steps were first
# built as ONE video. They cannot be: steps 21-23 come BEFORE the ten
# strip lanes, and step 34 - "check the whole thing", which counts all
# twelve lanes - only makes sense AFTER them. One video would have
# asked the viewer to watch it, go away and load ten lanes, then come
# back for the last seventy seconds. Split in two, so part four runs
# reels -> the ten lane films -> traycheck, in that order.
# reels.mp4 (the four-step cut) is kept, superseded, never deleted.
V('reels', 'The Three Reels', 'Part four - the three reels', [
    ('lane_numbers', {}), ('reel_one', {}), ('reel_two', {}),
    ('reel_three', {}),
])

V('traycheck', 'Check the Tray', 'Part four - the final check', [
    ('tray_check', {}),
])


# =====================================================================
# APPENDIX  Missing a part                    Written 17 Dec 2026.
# =====================================================================
# Robert, 17 Dec 2026: "How do I program to place a small part that I
# can see was not picked or was misplaced or missing? if you can either
# make a troubleshooting short film for the back of the film if you do
# not have that information and you can not find it in a manual tell
# me."
#
# The information IS in the manual, and in one sentence. Page 13,
# section 3.2.4 Mount, item 5, verbatim:
#
#   "In the Preview mode, input the designator and then continue to
#    mount, it will start to mount from this component. This function
#    can realize to start mounting from midway or mount a certain
#    individual component."
#
# That last clause is the whole answer. Everything else in this film is
# either the manual's own surrounding items (3 locate, 4 fine-tune and
# Save, 6 what fine-tuning is actually for) or a fact checked against
# this board's own files.
#
# WHAT IS NOT ASSERTED, deliberately:
#   - which on-screen box the designator is typed into. The manual's
#     item 3 pairs "directly enter the designator" with the Align and
#     arrow buttons, which sit beside the Component counter, so this
#     film rings the counter and names the designator - it does not
#     claim a keyboard or a field it has not seen.
#   - what the machine does with a part it fails to recognise. p33 has
#     a trash box and p31 has vacuum detection; neither says what
#     happens on a reject, so this film says nothing about it.
#   - any retry behaviour, any error message, any counter.
#
# THE BOARD FACT in miss_by_hand was counted from YY1_JOB/YY1_TOP.csv
# on 17 Dec 2026, not carried across from the lane films:
#     R10, R11  0805W8F2000T5E      feeder 53   -> 200 ohm
#     R12, R13  CRCW0805100RFKEA    feeder 56   -> 100 ohm
# and LANES above agrees: 53 is 'two hundred ohm', 56 is 'one hundred
# ohm'. Both are plain black 0805s. The machine cannot confuse them
# because it reads the feeder number out of the file; a hand reaching
# into a tray can, which is why that is the step's criticality note and
# not a line of narration.
#
# THE REFLOW GATE in miss_when is physical reasoning, not a manual
# claim: the machine places into wet paste, and a reflowed pad is solid
# solder, so a nozzle pressing a part onto it leaves nothing behind.
# Checkable on any finished board.

I('miss_designator', 'physical',
  title='Name it before you fix it',
  body='Your eye knows which pads are bare. The machine has no idea.',
  full="Here is the thing that stops most people before they start. "
       "You can see the gap. You are looking straight at it, a pair of "
       "bare pads with nothing sitting on them, and you know exactly "
       "which one it is. The machine does not, and there is no way to "
       "point at a spot on the board and say that one. Every part in "
       "the file has a name, and the name is the only handle you are "
       "given. So before you touch anything else, find the name. Put "
       "the board down next to the map, count across from a part you "
       "can identify, and write it down on paper. R twelve. C seven. "
       "Whatever it turns out to be. One name, written down rather "
       "than remembered, and the rest of this is easy. Guess it, and "
       "you will put a part somewhere it does not belong and believe "
       "you have fixed something.",
  short='Find it on the map and write the designator down. One name, '
        'on paper.',
  short_title='Name it first',
  img='fig_board_map.png',
  caption='Count across from a part you can name.',
  expect='One designator, written down, not held in your head.'),

I('miss_when', 'critical',
  title='Before the heat, or not at all',
  body='Wet paste is the only window the machine has.',
  full="Now the decision that settles everything after it, and it is "
       "about timing rather than skill. The machine can only help you "
       "while the paste is still wet. A part sitting in wet paste is a "
       "part a nozzle can press down and the reflow can pull square. "
       "Once that board has been through heat, every pad on it is hard "
       "solder, and a nozzle pressing a part onto hard solder does "
       "nothing whatever. It will not stick, the machine will not know "
       "that it did not stick, and you will have spent the setup for "
       "nothing. So look at the board in your hand and answer one "
       "question. Has it been heated yet. If the answer is no, put it "
       "straight back in the carrier and carry on with this film. If "
       "the answer is yes, this film is over and the iron is the only "
       "tool left. There is no third way, and trying to find one is "
       "how an afternoon disappears.",
  img='st_inspect.png',
  caption='Wet paste, or hard solder. The answer picks your tool.',
  critical='MACHINE FIX = BEFORE REFLOW. AFTER REFLOW = IRON ONLY',
  expect='The board back in the carrier, or on the bench by the iron.'),

I('miss_preview', 'screen',
  title='Step into Preview',
  body='One press, and the machine stops insisting on the whole file.',
  full="Load the file that part belongs to, open Mount, and press "
       "Step. That single press is the trick the rest of this depends "
       "on. It puts the machine into preview mode, and preview mode is "
       "the one place where it will do what you tell it rather than "
       "what the file says. You will see the buttons change colour as "
       "it arms. If you have set fiducials, it goes and finds them "
       "first, before it lets you near anything, and that is exactly "
       "what you want, because a repair that lands in the wrong place "
       "is worse than no repair at all. One thing about this panel. "
       "The screen you are looking at is the manual's machine with "
       "nothing real loaded, so the file name along the top and the "
       "empty card below it are not yours. The buttons are. Those are "
       "the same on every one of these.",
  short="Open Mount, press Step, let it find the fiducials first.",
  short_title='Into Preview',
  img='manual/mount_screen.jpeg',
  caption="The manual's machine. The buttons are yours.",
  expect='Preview mode active, fiducials found.'),

I('miss_type_it', 'screen',
  title='Name the part, and mount from there',
  body='Enter the designator, and it goes and does that one part.',
  full="This is the answer to the whole question, and it is one line "
       "of input on one screen. In preview mode you can walk to a part "
       "with the arrows either side of the component counter, and on a "
       "file of eighteen that is up to eighteen presses and a good "
       "chance of miscounting. Or you can simply enter the designator "
       "and go straight there. Then tell it to carry on mounting, and "
       "it starts from the part you named. The manual says this "
       "outright, and it is worth hearing close to the way it puts it, because "
       "almost everyone assumes a machine like this can only run a "
       "file from the top. It says the function can start mounting "
       "from midway, or mount a certain individual component. That "
       "second half is your missing part. Look at the counter in this "
       "panel reading one of one. That is the manual's empty file. "
       "Yours will read one of eighteen, and the number you want is "
       "somewhere in that range.",
  short='In preview, enter the designator and continue. It mounts from '
        'that part.',
  short_title='Name the part',
  img='manual/mount_screen.jpeg',
  caption='The component counter. Arrow to it, or name it outright.',
  expect='The head over the right pads with the right part on it.'),

I('miss_one_not_all', 'critical',
  title='One part, or the whole job - never both',
  body='Save is a small word covering two different corrections.',
  full="Part eight taught you to step the first few parts and correct "
       "an offset with the arrows. This is the same set of controls "
       "and a completely different job, so be certain which one you "
       "are doing. If every part is landing off in the same direction "
       "by the same amount, that is the job. You fix it once and you "
       "save it once. If one part is crooked and everything around it "
       "is fine, that is one part, and preview will adjust that "
       "component on its own, including its rotation. The mistake that "
       "costs a whole board is treating the second case as the first. "
       "One part sitting rotated is not a reason to twist the entire "
       "file, and if you do it anyway you will straighten that one "
       "part and quietly ruin seventeen others. And one more thing the "
       "manual is firm about, because it catches people out. When you "
       "nudge, you are correcting how far the part is off its pads. "
       "You are not centring a picture.",
  img='manual/mount_screen.jpeg',
  caption='Save stores what you just changed. Know what that was.',
  critical='ONE PART CROOKED = ONE PART. ALL OF THEM = THE JOB',
  expect='The right correction saved, and the other one left alone.'),

I('miss_why', 'physical',
  title='Ask why it missed',
  body='Putting the part back is half the job. The cause is the half '
       'that matters tomorrow.',
  full="The part is on the board. Now find out why it was not there in "
       "the first place, because the next board will do exactly the "
       "same thing to you. Work down a short list, and almost all of "
       "it is mechanical. Is there anything left in that lane, or has "
       "it simply run out. Is the tape advancing, or is it jamming "
       "because the needle is missing its hole. Is the pick height "
       "right for that lane, because a nozzle that stops a fraction "
       "high picks up nothing at all, and one that goes too low shoves "
       "the part sideways before it ever grips it. Is the nozzle the "
       "right size for that part. And while the machine is running, "
       "watch the two small displays on the head and the light strips "
       "on the cover. That is the vacuum reading, and a pick that "
       "never held shows up there well before it shows up as a gap on "
       "your board.",
  short='Lane empty, tape jammed, pick height, nozzle size, vacuum. '
        'Five things, in that order.',
  short_title='Why it missed',
  img='ph_01_nozzle_touch.jpg',
  caption='Lane, tape, height, nozzle, vacuum.',
  expect='A cause named, not just a part replaced.'),

I('miss_by_hand', 'critical',
  title='When the iron is the right answer',
  body='One resistor is a minute with an iron and twenty with a setup.',
  full="Sometimes the honest answer is not to use the machine at all. "
       "If the board has already seen heat you have no choice anyway. "
       "And even when it has not, one small part is about a minute "
       "with an iron against a good deal longer than that spent "
       "loading a file and stepping to it, so use your judgement. But "
       "if you are going to reach into the tray and pick the part out "
       "by hand, stop and read this first, because this board has a "
       "trap in it. Two of the parts on it are the same black chip at "
       "the same size, and nothing printed on either one will tell you "
       "which is which. The two hundred ohm lives in lane fifty three. "
       "The one hundred ohm lives in lane fifty six. R ten and R "
       "eleven take the first. R twelve and R thirteen take the "
       "second. The machine never once gets this wrong, because it "
       "reads the lane number out of the file and never looks at the "
       "part. A hand can, and a board built that way will work right "
       "up until it does not. Read the lane, not the part. And the "
       "rule from part nine has not gone anywhere. Never use "
       "leaded wire on this board. Not on either side.",
  img='st_handsolder.png',
  caption='Read the lane number. The part itself tells you nothing.',
  critical='R10 AND R12 ARE THE SAME BLACK CHIP - CHECK THE LANE',
  expect='The part on its pads, from the lane the file names.'),


# No digits in the id: build_comic.py:386 derives animTarget from it.
V('missingpart', 'Missing a Part',
  'Appendix - when one part did not land', [
    ('miss_designator', {}), ('miss_when', {}), ('miss_preview', {}),
    ('miss_type_it', {}), ('miss_one_not_all', {}), ('miss_why', {}),
    ('miss_by_hand', {}),
])


# =====================================================================
# THE CONTENTS FILM                           Written 16 Dec 2026.
# =====================================================================
# Robert, 16 Dec 2026: "I want an intro film that tells me everything it
# will be the table of contents for the Manuel of films so I know what is
# in there and how to find the part I am looking for."
#
# So this film has two jobs, and they are different jobs: WHAT IS IN
# THERE, and HOW TO FIND IT. One panel per part does the first. The
# navigation panels at the front, and the two-ways panel on part four, do
# the second.
#
# A NEW TIER, and why it is not a teaching tier. Every other panel in the
# programme is a step: something you do, counted against a ledger that
# decides when it has been taught enough times. A contents panel is a
# signpost. Giving one a teaching count would put "taught in full 1 of 2"
# under a panel that teaches nothing and will never be taught again, and
# the badge is load-bearing everywhere else - it is how Robert reads the
# ledger off the picture. So `contents` sits outside the ledger, carries
# no badge, and is the one tier drawn in green, which is the only hue in
# the palette that signals neither a warning nor a teaching.
#
# WHERE THE NUMBERS LIVE, and why only some of them are in the film.
#
# This film is a description of other files, so every number in it can go
# stale the moment a film is recut. That is the drift problem that has
# bitten this project before, so the numbers are split deliberately:
#
#   IN THE FILM      rounded minutes per part, and step counts. Rounded
#                    minutes survive a recut; step counts only change if
#                    the teaching changes, which is a real edit.
#   IN THE INDEX     exact runtimes, every file name, total length. The
#                    index ffprobes the files on every generation, so it
#                    cannot drift from disk at all.
#
# And the rounded minutes still live in ONE place - TOC_MIN below - which
# make_comic_index.py checks against the measured durations. So a recut
# large enough to move a rounded minute is reported by the tool that is
# run anyway whenever a film is recut, rather than sitting wrong in a
# film nobody re-watches.
#
# NO RUNTIME IS QUOTED FOR THE STANDALONE LANE CUTS. Ten films, each
# about eight to ten minutes depending on the lane, and quoting a figure
# for "a lane film" would be wrong for most lanes. The film says what is
# stable - that each lane film teaches the whole drill on its own - and
# the index carries the ten real numbers.
TOC_MIN = {1: 6, 2: 6, 3: 4, 4: 54, 5: 5, 6: 5, 7: 8, 8: 5, 9: 8, 10: 6,
           # The appendix is not a numbered part, so it is keyed by name.
           # make_comic_index.check_stated_minutes() reads this key too:
           # a spoken figure that nothing re-measures is the exact thing
           # this table exists to prevent.
           'appendix': 8}

# ---- what is in there, and how to find it ---------------------------

I('toc_what', 'contents', 'What this manual is',
  'This is the manual of films for building this board on the machine. '
  'There are ten parts, and they run in the order you would actually '
  'build in, from a machine that is switched off to an aircraft that '
  'flies. Watched end to end the ten run about an hour and three '
  'quarters. There is also an appendix at the back, outside the '
  'numbering. One thing to know before you start. Some of the plan '
  'changed after these films were made. Where it did, you will see a '
  'yellow bar across the top of the picture. When the bar and the '
  'voice disagree, follow the bar.',
  body='Ten parts, in build order, and one appendix. A yellow bar means '
       'the plan changed: follow the bar, not the voice.',
  img='fig_board_map.png',
  caption='The board you are building',
  expect='You know what the programme covers.')

I('toc_order', 'contents', 'Numbered in build order',
  'The parts are numbered in the order you build in, not by subject. '
  'Part one starts at a machine that is switched off and ends with it '
  'homed and clear. Part ten ends with the aircraft in the air. If you '
  'are building the whole board for the first time, watch them in '
  'order, because each part leaves the bench in the state the next one '
  'expects to find it in.',
  body='Part 1 is a cold machine. Part 10 is a first hover. Each part '
       'leaves the bench ready for the next.',
  img='YY1_prepower_01_center_deck_clear.jpg',
  caption='The deck, before anything is loaded',
  expect='You know why the parts are numbered the way they are.')

I('toc_find', 'contents', 'How to find your part',
  'There is an index page beside the films. Open it, and every part is '
  'listed in order, with each film, how long it runs, and one line on '
  'what it covers. Every title on it is a link straight to the film. If '
  'you know which part you need, go to it. If you do not, read down the '
  'list - the line under each film is there so you can tell from it '
  'whether that is the one you want.',
  body='Open INDEX.html. Every part, every film, its length, and one '
       'line on what it covers. Each title is a link.',
  img='NeoDen_YY1_deck_feeders.jpg',
  caption='Twelve feeder lanes, and the deck they sit in',
  expect='You can find any film without hunting through the folder.')

# ---- one panel per part ---------------------------------------------

I('toc_p1', 'contents', 'Part one: cold start',
  'Part one is the cold machine. Power on, the card in, the heads '
  'homed, and the deck left clear so nothing is standing where the '
  'gantry is about to go. Eleven steps, about six minutes. If the '
  'machine has been sitting since the last run, this is where you '
  'start, every time - not because the steps are hard, but because the '
  'order they are in is what keeps the head from hitting something.',
  body='Power on, card in, axes homed, deck clear. '
       'About %d minutes, 11 steps.' % TOC_MIN[1],
  img='g_sdcard.png',
  caption='The card, in before the machine is switched on',
  expect='Open this one whenever the machine has been off.')

I('toc_p2', 'contents', 'Part two: calibration',
  'Part two is calibration, and the order is the lesson. Ten steps, '
  'about six minutes. Each setting here is measured against the one '
  'before it, so doing them out of order gives you numbers that look '
  'perfectly reasonable and are wrong. Open this after the machine has '
  'been moved or knocked, and the first time you ever use it.',
  body='Camera, nozzle and head offsets - in the order that makes them '
       'hold. About %d minutes, 10 steps.' % TOC_MIN[2],
  img='p09_x58.jpeg',
  caption='A calibration figure, from the machine manual',
  expect='Open this after the machine is moved or knocked.')

I('toc_p3', 'contents', 'Part three: the carrier',
  'Part three is the board carrier, the plate the bare board rides on '
  'through the machine. Six steps, about four minutes. Which way round '
  'the carrier goes, why the origin plate positions it and the magnet '
  'strip only holds it down, and the shove test that proves it will '
  'not slide when the head moves.',
  body='The carrier, the magnet strip, and the shove test. '
       'About %d minutes, 6 steps.' % TOC_MIN[3],
  img='board_carrier_labels.png',
  caption='The carrier, with its edges labelled',
  expect='Open this before the first board of a run.')

I('toc_p4', 'contents', 'Part four: loading lanes',
  'Part four is loading the feeders, and it is about half of '
  'everything here, across eleven films. There is a '
  'reason it is that big. Twelve feeders get loaded, every one holds a '
  'different part, and every one has its own screen settings that have '
  'to match the part actually lying in front of you. Nobody watches '
  'this part in one sitting, and it was never meant to be watched that '
  'way.',
  body='Three reels and nine strips. Eleven films, about %d minutes.' % TOC_MIN[4],
  img='st_reel_load.png',
  caption='A reel going into its lane',
  expect='Open this whenever you load a lane.')

I('toc_p4_two_ways', 'contents', 'Part four, two ways in',
  'There are two ways to watch part four and you should know both. If '
  'you are loading the whole deck, watch it in order: the three reels '
  'first, then the nine strip lanes, then the check of every lane '
  'last. If you are loading one lane this afternoon, open that lane\'s own '
  'film and nothing else. Every lane film teaches the whole drill by '
  'itself, start to finish, assuming you have watched nothing before '
  'it.',
  body='Whole deck: reels, then the strip lanes, then the final check '
       'LAST. One lane: open that lane\u2019s own film, on its own.',
  img='st_strip_tray.png',
  caption='All twelve lanes, checked against the map',
  expect='You know which single film to open for one lane.')

I('toc_p5', 'contents', 'Part five: pick height',
  'Part five is pick height - how far the nozzle comes down before it '
  'takes a part. Six steps, about five minutes. It is measured lane by '
  'lane, and only for the lanes the run will actually feed from. That '
  'is six for the bottom side, which goes first, and nine for the top.',
  body='Measured per lane, for the lanes this run feeds from. '
       'About %d minutes, 6 steps.' % TOC_MIN[5],
  img='ph_01_nozzle_touch.jpg',
  caption='The nozzle, touching down on the tape',
  expect='Open this once the lanes are loaded.')

I('toc_p6', 'contents', 'Part six: the nozzles',
  'Part six is nozzles. Six steps, about five minutes. Which nozzle '
  'each lane needs, where each one sits in the station, and why nearly '
  'every part on this board goes down on the same one. Open it before a '
  'run, and open it again any time you change which lane holds which '
  'part.',
  body='Which nozzle each lane needs, and where each one lives. '
       'About %d minutes, 6 steps.' % TOC_MIN[6],
  img='p28_nozzle_models.png',
  caption='The nozzle models, from the machine manual',
  expect='Open this before a run, and after any lane swap.')

I('toc_p7', 'contents', 'Part seven: paste',
  'Part seven is solder paste and the board. Eight steps, about eight '
  'minutes. The jig, the stencil, clamping it along one edge only, the '
  'squeegee stroke, and lifting the free edge so the paste '
  'stays where you put it. This is the part where a mistake stays '
  'invisible until the board comes off the plate.',
  body='Jig, stencil, one edge clamped, lift the free edge. '
       'About %d minutes, 8 steps.' % TOC_MIN[7],
  img='st_stencil.png',
  caption='The stencil, clamped along one edge',
  expect='Open this immediately before you paste a board.')

I('toc_p8', 'contents', 'Part eight: run it',
  'Part eight runs the job. Six steps, about five minutes. The dry '
  'rehearsal before a single part is placed, the fine tune, and what '
  'the rehearsal does and does not prove. It only exercises the lanes '
  'that one file feeds from. That is six for the bottom side and nine '
  'for the top.',
  body='Rehearse dry, fine tune, then run. It proves the lanes that '
       'file uses, and no others. About %d minutes, 6 steps.' % TOC_MIN[8],
  img='st_board_set.png',
  caption='The board, set in its carrier for the run',
  expect='Open this when the board is pasted and in the carrier.')

I('toc_p9', 'contents', 'Part nine: side two',
  'Part nine is hand soldering. It was made when one whole side of the '
  'board was going to be soldered by hand. That changed. The machine '
  'now places both sides, and only the battery connector is left for '
  'the iron. Watch it for that connector, for which wire to use and '
  'which to keep away from this board, and for how to fix a part by '
  'hand. Eight steps, about eight minutes.',
  body='The iron, the right wire, and the battery connector. '
       'About %d minutes, 8 steps.' % TOC_MIN[9],
  img='st_handsolder.png',
  caption='The iron, on the joint and not the carrier',
  expect='Open this when both sides have been placed and heated.')

I('toc_p10', 'contents', 'Part ten: make it fly',
  'Part ten is the aircraft. Seven steps, about six minutes. Building '
  'the frame, flashing the firmware, testing the failsafe and knowing '
  'exactly where it does not protect you, the two ways you can stop the '
  'machine, and the first hover on a tether. Read the safety part of it '
  'twice.',
  body='Frame, firmware, failsafe, and the first hover. '
       'About %d minutes, 7 steps.' % TOC_MIN[10],
  img='st_frame_build.png',
  caption='The frame, going together',
  expect='Open this before you ever power the aircraft up.')

# ---- the film that is not a part --------------------------------------
#
# Written 17 Dec, after the ten parts were finished, which is why it sits
# at the back rather than between parts eight and nine where its subject
# would otherwise belong. Saying so out loud is cheaper than pretending
# the programme was always planned this way: a viewer who finds a film
# outside the numbering should be told why it is outside it.
I('toc_appendix', 'contents', 'Appendix: a part that did not land',
  'There is one film outside the numbering, an appendix, for the board '
  'that comes off the machine with a gap in it, or with one part '
  'sitting crooked. Seven steps, about eight minutes. How to name the '
  'part you mean, how to mount that one component without running the '
  'whole file again, and when the iron is the better answer.',
  body='One part missed, or crooked, and how to place just that one. '
       "About %d minutes, 7 steps." % TOC_MIN['appendix'],
  img='manual/mount_screen.jpeg',
  caption='Name the part, and mount from there',
  expect='Open this when a board comes off with a gap in it.')

# ---- the one warning that outranks the running order -----------------
#
# Hoisted into the contents film deliberately. Every other warning in the
# programme is true at the step it sits on. This one is true from the
# moment the board has firmware, which is a condition the viewer can be
# in while watching ANY later part - so the one film that gets opened
# first is the right place to say it.
#
# Every claim in it was verified against the firmware on 15 Dec 2026, not
# taken from the documentation: START_DISARMED is defined nowhere, so
# ARM_INIT is true and `armed` starts true; systemSetArmed has no call
# sites at all; and systemIsArmed returns armed OR forceArm, so it can
# never return false. The disarm branch in stabilizer.c is dead code.
# Film one understates this, which is the rarer direction for a safety
# claim to be wrong in, and the more dangerous one.
I('toc_safety', 'critical', 'One thing not to skip',
  'One warning sits outside the running order, because it is true from '
  'the moment this board has firmware on it. This board arms itself as '
  'soon as it powers up. There is no arming switch to forget, and the '
  'code that would disarm it never runs at all. So the props come off '
  'for every single bench test, every time, and they go back on only '
  'when the aircraft is standing where you actually intend to fly it.',
  body='This board arms itself the moment it boots. There is no arming '
       'switch. Props off for every bench test.',
  img='g_props_off.png',
  caption='The props, off and set aside',
  critical='THE BOARD IS ARMED THE MOMENT IT BOOTS - '
           'PROPS OFF FOR EVERY BENCH TEST')

# ---- the honest edges -------------------------------------------------

I('toc_assumes', 'contents', 'What is not in here',
  'What this manual does not cover is worth saying plainly. It starts '
  'from a fabricated board, a stencil cut for that board, the parts in '
  'hand, and a machine that works. Getting boards made, getting the '
  'stencil cut, buying the parts, and repairing the machine when it is '
  'broken are all outside it. Everything from a bare board on the bench '
  'to an aircraft in the air is inside it.',
  body='Assumes a fabricated board, a stencil, the parts, and a working '
       'machine. None of those four are filmed.',
  img='fig_board_map.png',
  caption='The board map - what you start from',
  expect='You know where the programme starts and where it stops.')

I('toc_where', 'contents', 'Where the films live',
  'Every film sits in one folder beside the index page. Nothing here '
  'has been deleted: where a film has been recut, the older cut is '
  'still there under its own name, and the index always points at the '
  'one to watch. And if a film ever disagrees with the machine standing '
  'in front of you, the machine is right and the film is what needs '
  'correcting.',
  body='hardware/video/comic/ - start at INDEX.html. Older cuts are '
       'kept, never deleted; the index points at the current one.',
  img='NeoDen_YY1_deck_feeders.jpg',
  caption='The deck, ready for the next run',
  expect='You know where everything lives.')


V('contents', 'The Manual of Films', 'What is in here, and how to find it', [
    ('toc_what', {}), ('toc_order', {}), ('toc_find', {}),
    ('toc_p1', {}), ('toc_p2', {}), ('toc_p3', {}),
    ('toc_p4', {}), ('toc_p4_two_ways', {}),
    ('toc_p5', {}), ('toc_p6', {}), ('toc_p7', {}), ('toc_p8', {}),
    ('toc_p9', {}), ('toc_p10', {}),
    ('toc_appendix', {}), ('toc_safety', {}), ('toc_assumes', {}), ('toc_where', {}),
])


# ---------------------------------------------------------------------
def _spoken_params(params):
    """Add a `<name>_word` spelling for every numeric parameter.

    The screen wants "Lane 53" and the voice wants "lane fifty three", and
    the two must never be typed separately - that is how a film ends up
    saying one number and showing another. Derive the spoken form from the
    same value the screen uses, so they cannot drift.
    """
    out = dict(params)
    for k, v in list(params.items()):
        if isinstance(v, int) and (k + '_word') not in out:
            out[k + '_word'] = spoken(v)
    return out


def _fill(text, params):
    if text is None:
        return None
    out = text
    for k, v in params.items():
        out = out.replace('{%s}' % k, str(v))
    # a template slot that survived is a bug, not a typo to ignore
    left = re.findall(r'\{(\w+)\}', out)
    if left:
        raise SystemExit('unfilled template slot(s) %s in: %r'
                         % (', '.join(sorted(set(left))), text))
    return out


def build(solo=None):
    """Walk the videos in order, keeping the ledger, and emit the steps.

    Returns [(video, [step, ...]), ...]. The ledger is the only thing that
    decides full vs short; no step carries a hand-set flag that could
    disagree with it.
    """
    # STANDALONE FILMS, added 16 Dec 2026 at Robert's instruction: "make
    # the lane films standalone so jumping to one works."
    #
    # The decay is right for someone watching the programme in order and
    # wrong for someone at a bench. Loading lane 60 today, you open
    # lane60 and get one-liners, because the ledger believes you watched
    # the fifty minutes of lane films in front of it. You did not.
    #
    # A video named in `solo` has every one of its steps taught in full.
    #
    # THE SUBTLETY, and the audit caught me getting it wrong. The first
    # version of this gave a solo film an empty ledger AND stopped it
    # contributing to the shared one. The second half was the bug: the
    # films after it then decayed LATER, because the ledger no longer knew
    # they had seen those steps. Asking for a solo cut of lane 53 silently
    # rewrote lane 55 and lane 57.
    #
    # So the ledger advances exactly as the running order says, always,
    # whatever is being cut solo. `ledger_full` is what the running order
    # believes and is the only thing that moves the count; `full` is what
    # this cut actually shows. For a sequential film they are the same
    # value. For a solo film `full` is simply True, and the badge drops
    # its count, because a count of where you are in a running order means
    # nothing to someone who is not in that running order.
    #
    # The TEACH numbers are untouched. This is not a tuning of Robert's
    # decay rule - it is a second cut of the same films with the rule
    # switched off, for a different way of watching them.
    solo = set(solo or ())
    taught = {}            # instruction id -> number of videos taught full
    out = []
    for v in VIDEOS:
        steps = []
        is_solo = v.id in solo
        # count per VIDEO, not per step: an instruction used twice in one
        # video is still only one teaching of it.
        taught_here = set()
        for iid, params in v.uses:
            ins = INSTR[iid]
            params = _spoken_params(params)
            # promotion, per the note above
            crit = ins.critical
            if crit is None and v.id in POLARITY_IDS \
                    and iid in POLARITY_CRITICAL:
                crit = ('THIS LANE HAS A RIGHT WAY ROUND - '
                        'GET THE DIRECTION EXACTLY RIGHT')
            cap = None if crit else TEACH[ins.kind]
            seen = taught.get(iid, 0)
            ledger_full = (cap is None) or (seen < cap)
            full = ledger_full or is_solo
            steps.append({
                'id': '%s.%s' % (v.id, iid),
                'instruction': iid,
                'kind': ins.kind,
                'full': full,
                'solo': is_solo,
                'teaching': (seen + 1
                             if (ledger_full and not is_solo) else None),
                'of': None if is_solo else cap,
                'title': _fill(ins.title if full else ins.short_title,
                               params),
                'narration': _fill(ins.full if full else ins.short, params),
                'body': _fill(ins.body, params) if full else None,
                'img': ins.img,
                'caption': _fill(ins.caption, params),
                'expect': _fill(ins.expect, params),
                'critical': _fill(crit, params),
                'field': ([_fill(x, params) for x in ins.field]
                          if ins.field else None),
                'focus': FOCUS.get(iid),
            })
            if ledger_full:
                taught_here.add(iid)
        for iid in taught_here:
            taught[iid] = taught.get(iid, 0) + 1
        out.append((v, steps))
    return out


def lane_facts():
    """Every fact each lane carries, for the audit below.

    Exists so that "does film two still know what film one knew?" is a
    question the build can answer, rather than one somebody has to
    remember to ask.
    """
    return {l[0]: dict(qty=l[1], value=l[2], nozzle=l[4], side2=l[5],
                       note=l[6]) for l in LANES}


def audit():
    """Re-derive the ledger independently and fail on any disagreement.

    This exists because every expensive mistake in this project has had the
    same shape: a derived artifact that nobody checked against its inputs.
    A teaching rule that lives only in my judgement is exactly that shape
    again, so it gets checked.
    """
    bad = []
    # Facts film one already teaches, which film two must not lose. These
    # are not style decisions; a wrong nozzle jams the head and a missed
    # side-two flag puts a hand-solder part through the machine.
    for ln, f in lane_facts().items():
        if not f['nozzle']:
            bad.append('lane %d: no nozzle' % ln)
        if f['qty'] < 1:
            bad.append('lane %d: qty %r' % (ln, f['qty']))
    # A step the ledger has shortened must ACTUALLY be shorter. Instruction
    # fell back to the full text when no short form was written, so three
    # screen steps kept lecturing for half a minute each while every badge
    # and every check agreed they had been shortened. The experience and
    # the bookkeeping disagreed, and nothing could see it, because every
    # check read the bookkeeping. This one reads the words.
    for iid, ins in INSTR.items():
        # Keyed off the ceiling, not off the tier. The rule exists so that
        # a step the ledger SHORTENS is really shorter; a tier that never
        # decays never reaches its short form, so demanding one of it is
        # bookkeeping for its own sake. critical was the only such tier
        # when this was written and is no longer.
        if ins.critical or TEACH[ins.kind] is None:
            continue
        if not ins.has_short:
            bad.append('%s: no short form - it would fall back to the full '
                       'text and lecture at a viewer the ledger believes '
                       'has already learned it' % iid)
        elif len(ins.short.split()) > max(30, len(ins.full.split()) // 3):
            bad.append('%s: "short" form is %d words against a full form of '
                       '%d - not a reminder' % (iid, len(ins.short.split()),
                                                len(ins.full.split())))
    counts = {}
    for v, steps in build():
        here = set()
        for st in steps:
            ins = INSTR[st['instruction']]
            # Derived from the OUTPUT, not by re-running the promotion:
            # anything that carries a criticality note is taught in full
            # every time, whatever tier it nominally belongs to.
            cap = None if st['critical'] else TEACH[ins.kind]
            seen = counts.get(st['instruction'], 0)
            want_full = (cap is None) or (seen < cap)
            if st['full'] != want_full:
                bad.append('%s: rendered %s, ledger says %s'
                           % (st['id'], 'full' if st['full'] else 'short',
                              'full' if want_full else 'short'))
            if cap is not None and cap > TEACH_CEILING:
                bad.append('%s: tier %s teaches %d times, over the ceiling '
                           'of %d' % (st['id'], ins.kind, cap,
                                      TEACH_CEILING))
            if ins.kind == 'critical' and not st['critical']:
                bad.append('%s: critical with no criticality note' % st['id'])
            if st['full'] and here.add(st['instruction']) is None:
                pass
            if not st['narration'].strip():
                bad.append('%s: no narration' % st['id'])
            if re.search(r'\d', st['narration']):
                bad.append('%s: narration contains a numeral; the voice '
                           'must read words: %r'
                           % (st['id'], st['narration'][:60]))
        # INTENT, checked separately from how it was produced: a lane whose
        # parts have a right way round must treat Direction as critical, and
        # must never claim a mark that lane has no sourced entry for.
        if v.id in POLARITY_IDS:
            for st in steps:
                if st['instruction'] in POLARITY_CRITICAL \
                        and not st['critical']:
                    bad.append('%s: polarity lane, but %s is not critical'
                               % (st['id'], st['instruction']))
        for st in steps:
            if st['instruction'] in ('band_check', 'led_test'):
                ln = int(v.id.replace('lane', ''))
                want = ('mark' if st['instruction'] == 'band_check'
                        else 'test')
                if ORIENT.get(ln, {}).get('method') != want:
                    bad.append('%s: claims an orientation mark that is not '
                               'sourced for this lane' % st['id'])
        for iid in set(s['instruction'] for s in steps if s['full']):
            counts[iid] = counts.get(iid, 0) + 1

    # THE STANDALONE PROMISE, checked rather than trusted.
    #
    # Everything above audits the SEQUENTIAL plan, because that is what
    # build() returns by default. The solo cuts are produced by a second
    # call nothing was checking, which is the exact shape of defect this
    # whole function exists to catch: a derived artifact audited only in
    # the configuration it was first written for.
    #
    # The promise a solo cut makes is narrow enough to state exactly:
    #   1. every step of it is taught in full, no matter where its film
    #      sits in the running order; and
    #   2. asking for it changes no other film.
    # Both are checked here, on the real output, for every film that can
    # be cut solo. If this ever fails, a solo film is lying to a viewer
    # who has watched nothing else.
    base = {v.id: steps for v, steps in build()}
    for vid in SOLO_FILMS:
        plan = dict((v.id, steps) for v, steps in build(solo=[vid]))
        for st in plan[vid]:
            if not st['full']:
                bad.append('%s: solo cut of %s still teaches this short, so '
                           'a viewer who watched nothing else gets a '
                           'reminder of something never taught'
                           % (st['id'], vid))
        for other, steps in plan.items():
            if other == vid:
                continue
            if [x['full'] for x in steps] != [x['full'] for x in base[other]]:
                bad.append('%s: asking for a solo cut of %s changed it - the '
                           'two sets of films are not independent'
                           % (other, vid))
    return bad


def summary():
    lines = []
    for v, steps in build():
        lines.append('%s  %s - %s' % (v.id, v.title, v.subtitle))
        for st in steps:
            tag = ('CRITICAL' if st['critical']
                   # A tier outside the ledger has no count to print, and
                   # "contents 1/None" in the console reads like a bug.
                   else st['kind'] if st['of'] is None and st['full']
                   else ('%s %d/%s' % (st['kind'], st['teaching'], st['of']))
                   if st['full'] else '%s short' % st['kind'])
            lines.append('   %-22s %-16s %s'
                         % (st['id'].split('.', 1)[1], tag, st['title']))
    return '\n'.join(lines)


if __name__ == '__main__':
    problems = audit()
    print(summary())
    print()
    if problems:
        print('AUDIT FAILED:')
        for p in problems:
            print('  ' + p)
        raise SystemExit(1)
    print('audit clean: %d instruction(s), %d video(s)'
          % (len(INSTR), len(VIDEOS)))
