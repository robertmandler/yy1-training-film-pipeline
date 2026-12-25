"""ESP-FLY bench pack, as an industrial instructional film.

One chapter per sheet of BENCH_PACK.md, so the film and the paper you carry to
the machine have the same nine sections in the same order. The mp4 carries real
chapter markers, so a phone or VLC can jump straight to a sheet.

Four things this has that the earlier course did not:
  * CHAPTERS - nine, named for the sheets, embedded as mp4 metadata.
  * TICK LISTS - the sheet's own checkboxes rendered as checklist frames, so
    the film and the printed sheet show the same boxes in the same order.
  * ACTION - real YY1 operating footage at every step where something moves.
  * SPECIFICS - the feeder numbers, nozzle assignments, part counts and
    temperatures out of the pack itself, not generic advice.

Everything factual here traces to BENCH_PACK.md. Where the pack and the earlier
generic course disagreed, the pack wins: it is the document written for this
board on this machine.

    py make_benchpack.py             all nine sheets, then the full film
    py make_benchpack.py s01 s05     just those
"""
import io
import os
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)

import make_course as MC
from annotate import (Frame, W, H, BAR_H, SAFE, INK, PAPER, ACCENT, ACCENT2,
                      GOOD, WARN, bold, plain, _text_w, _rounded)
from PIL import Image, ImageDraw

OUT = os.path.join(HW, 'video', 'benchpack')
WORK = os.path.join(OUT, 'work')
MC.E.OUT, MC.E.WORK = OUT, WORK
MC.OUT, MC.WORK = OUT, WORK
FFMPEG, FFPROBE, FPS = MC.FFMPEG, MC.FFPROBE, MC.FPS

P, F, V, G = MC.P, MC.F, MC.V, MC.G
SRC_OWN, SRC_GEN = MC.SRC_OWN, MC.SRC_GEN
SRC_PH, SRC_OR, SRC_NZ, SRC_PV = MC.SRC_PH, MC.SRC_OR, MC.SRC_NZ, MC.SRC_PV
PACK = 'ESP-FLY bench pack'


# ------------------------------------------------------------- checklist card
def checklist_card(path, title, items, kicker='', tone=ACCENT, note=None):
    """The sheet's own tick boxes. Same items, same order as the paper."""
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, BAR_H], fill=INK)
    d.rectangle([0, BAR_H - 5, W, BAR_H], fill=tone)
    if kicker:
        d.text((44, 18), kicker.upper(), font=bold(26), fill=tone)
        d.text((44, 50), title, font=bold(34), fill=PAPER)
    else:
        d.text((44, 28), title, font=bold(40), fill=PAPER)
    d.rectangle([0, H - SAFE, W, H], fill=INK)

    import textwrap
    rows = [(it.startswith('!'), it.lstrip('!')) for it in items]
    wrapped = [(w, textwrap.wrap(t, 54) or ['']) for w, t in rows]
    nl = sum(len(x[1]) for x in wrapped)
    avail = H - BAR_H - SAFE - (80 if note else 40)
    lh = min(46, max(26, (avail - 22 * len(wrapped)) // max(1, nl)))
    blk = nl * lh + 22 * len(wrapped)
    y = BAR_H + max(26, (avail - blk) // 2)
    f = bold(min(36, lh - 6))
    for warn, lines in wrapped:
        bx, by = 70, y + 2
        s = lh - 10
        d.rounded_rectangle([bx, by, bx + s, by + s], radius=5,
                            outline=WARN if warn else INK, width=4)
        col = WARN if warn else INK
        for j, ln in enumerate(lines):
            d.text((bx + s + 26, y + j * lh), ln, font=f, fill=col)
        y += lh * len(lines) + 22
    if note:
        fn = bold(30)
        w = _text_w(d, note, fn) + 44
        _rounded(d, [(W - w) / 2, H - SAFE - 72, (W + w) / 2, H - SAFE - 14],
                 10, fill=tone)
        d.text(((W - _text_w(d, note, fn)) / 2, H - SAFE - 62), note,
               font=fn, fill=(255, 255, 255))
    im.save(path, quality=95)
    return path


def build_visual(step, secs, sid):
    if step['kind'] == 'check':
        png = os.path.join(WORK, sid + '.jpg')
        checklist_card(png, step['title'], step['items'],
                       step.get('kicker', ''), step.get('tone', ACCENT),
                       step.get('note'))
        return MC.still_to_clip(png, secs, os.path.join(WORK, sid + '.mp4'))
    return MC.build_visual(step, secs, sid)


def S(sid, title, steps):
    for i, s in enumerate(steps, 1):
        s.setdefault('kind', 'shot')
        s['id'] = f'{sid}_{i:02d}'
    return dict(id=sid, title=title, steps=steps)


# ===================================================================== sheets
SHEETS = [

 S('s01', 'Sheet 1 - Feeder setup', [
   dict(kind='table', kicker=PACK + '  ·  sheet 1',
        title='Twelve feeders. These twelve, these nozzles.',
        head=['Fdr', 'Part', 'Qty', 'Nozzle'],
        rows=[['1  tape', '10 k 0805', '9', 'CN100'],
              ['2  tape', '0.1 uF 0805', '6', 'CN100'],
              ['53', '200 R 0805', '2', 'CN100'],
              ['54', '1N4148WS SOD-323', '4', 'CN100'],
              ['55', '0.01 uF 0805', '2', 'CN100'],
              ['56', '100 R 0805', '2', 'CN100'],
              ['57', 'SI2300 SOT-23', '4', 'CN140'],
              ['58  12 mm', 'MPU-6050 QFN-24', '1', 'CN220'],
              ['59', 'Green LED 0805', '1', 'CN100'],
              ['60', '150 R 0805', '2', 'CN100'],
              ['61', 'Red LED 0805', '3', 'CN100'],
              ['62', 'White LED 0805', '2', 'CN100']],
        narration=(
          "Twelve feeders, and the pack names every one of them. Feeders one "
          "and two are tape: ten kilohm and one tenth microfarad, the two parts "
          "you use most. Fifty three through sixty two are your cut strips. "
          "Only two of the twelve need a nozzle that is not the CN one "
          "hundred: feeder fifty seven, the SOT twenty three transistors, takes "
          "the CN one forty, and feeder fifty eight, the inertial unit, takes "
          "the CN two twenty. Everything else is CN one hundred. "
          "And look at the twelve millimetre against feeder fifty eight, "
          "because it is the only one. Nine of your ten strips are eight "
          "millimetre tape. The inertial unit is a four millimetre square "
          "body, so it comes on twelve millimetre tape, and it will not seat "
          "in an eight millimetre lane at all. That one goes in the twelve "
          "millimetre lane of the NeoDen twelve plus sixteen tray. Nothing "
          "else on this board is wider than eight, so that lane is free and "
          "it stays free for this part.")),

   dict(kind='live', vid=V('U0pyI3KGBts'), start=21.0, avail=19.0,
        kicker=PACK + '  ·  sheet 1',
        title='The method: jog down until the nozzle just touches',
        source=SRC_PH,
        narration=(
          "The method is on page ten of the course and it is the same for every "
          "feeder. Manual Test, head one over the next part in the lane, then "
          "down in small steps until the nozzle just touches the top of the "
          "part. NeoDen say just touching, or pressing down a little, are both "
          "fine. What you must not do is stop short of contact. Then read the "
          "display.")),

   dict(kind='card', kicker=PACK + '  ·  sheet 1',
        title='The formula, and the number that tells you it is right',
        big=['pick  =  20.00  -  reading'],
        lines=['Nozzle height datum is 20.00 on this machine.',
               'A 20.5 reading gives  -0.50.  Confirmed by NeoDen.',
               'The sign is just the subtraction: theirs is +5.4.',
               'Expect 19 to 21. Under 20 is plus, over 20 is minus.',
               '+SET IT, PICK TEST, THEN TRIM IT.',
               '!Riding high on the pick? Lower it and test again.'],
        narration=(
          "Pick height equals twenty, minus the reading. That is the whole "
          "formula. An earlier version of this pack took a further quarter "
          "millimetre off as a standoff. Take that out. NeoDen have confirmed "
          "the nozzle is meant to just touch the part, or press down a little, so "
          "the quarter millimetre was pushing every pick too deep. "
          "Reading of twenty point five gives minus nought point five, and "
          "that is the number you enter. "
          "About the minus sign. It is not a rule, it is just the "
          "subtraction. NeoDen's own worked example reads fourteen point six "
          "off a tray, which gives plus five point four. Your lanes should "
          "read nineteen to twenty one. Under twenty gives a plus. Over twenty "
          "gives a minus. Keep the sign you get. If a "
          "reading comes back outside that range on a strip, stop. That is not "
          "a pick height problem, that is a strip sitting wrong or a nozzle "
          "that is not what you think it is. "
          "And treat the number as a starting point. Run a pick test, and if "
          "the nozzle is riding high over the part, lower the value and test "
          "again.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 1',
        title='Strip feeders 53 to 62: get these four right',
        items=['Locate the strip: hole over the front pin, or slide to the far ridge',
               'Tear the cover film carefully',
               'Columns = 1,  rows = the part count',
               'Pitch set correctly for the tape',
               'Plastic embossed tape has less friction than paper. Tension it tighter.'],
        narration=(
          "The strip feeders, fifty three to sixty two, have four settings that "
          "have to be right. First, locate the strip so it cannot slide. If the "
          "lane has a pin at the front, drop a sprocket hole over it. If it has "
          "no pin, slide the strip in until it stops against the ridge at the far "
          "end. Tear the "
          "cover film carefully. Columns equals one and rows equals the part "
          "count, not the other way around. And the pitch has to match the "
          "tape. One more thing worth knowing: plastic embossed tape slides "
          "more easily than paper tape, so it wants tighter tension.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 1',
        title='Pick test every feeder before you run anything',
        items=['Run the pick test on all twelve',
               'It only simulates. The nozzle does not actually pick.',
               '!All twelve must pass before anything else happens'],
        tone=WARN,
        note='Twelve passes, or you do not move on',
        narration=(
          "Then pick test every single feeder before you run anything. Be clear "
          "about what the test does: it simulates the motion, it does not "
          "actually pick a part. So a pass means the geometry is right, not "
          "that the vacuum works. All twelve have to pass. If one fails, fix "
          "that one now, because finding it in the middle of a run costs you "
          "the board.")),
 ]),

 S('s02', 'Sheet 2 - Nozzles', [
   # CUT 2026-12-04 at Robert's request: an inventory count is provenance,
   # not instruction - it does not help anyone build a board. Kept here
   # rather than deleted so the record of why the count mattered survives
   # (an earlier count found six and wrongly concluded two CN065 were
   # missing; the signed packing list for SN 249 is the authority).
   # dict(kind='shot', img=P('YY1_prepower_05_nozzles_over_left_feeder.jpg'),
   # kicker=PACK + '  ·  sheet 2',
   # title='All eight nozzles are present. Counted by hand.',
   # source=SRC_OWN,
   # anns=[('note', ('Counted 21 Nov 2026 against the signed packing list for SN 249. Nothing is missing.',),
   # dict(at='bl', color=GOOD, wide=True))],
   # narration=(
   # "All eight nozzles shipped and all eight are here. They were counted "
   # "by hand on the twenty first of November against the signed packing "
   # "list for serial two four nine. This matters because an earlier count "
   # "found only six and concluded the two CN sixty fives were missing. "
   # "That was wrong. They were simply not in the first handful pulled out "
   # "of the box. Treat the signed packing list as the authority on what "
   # "shipped, and keep looking before you conclude anything is short.")),

   dict(kind='table', kicker=PACK + '  ·  sheet 2',
        title='Three nozzles do this whole board',
        head=['Nozzle', 'Bore', 'On this board'],
        rows=[['CN100', '1.8 / 1.0', '33 of 38 parts'],
              ['CN140', '2.0 / 1.4', 'the 4 MOSFETs'],
              ['CN220', '3.6 / 2.2', 'the QFN-24 MPU-6050'],
              ['CN040', '0.8 / 0.4', 'height reference only'],
              ['CN065 CN400', '-', 'not used on this board']],
        narration=(
          "Three nozzles do the entire board. The CN one hundred places thirty "
          "three of the thirty eight parts on its own. The CN one forty does "
          "the four MOSFETs. The CN two twenty does the inertial unit. That is "
          "it. All three were confirmed by the marking on the body, and all "
          "three are on the bench now, so there is nothing to wait for.")),

   dict(kind='live', vid=V('S07YUv3CCk0'), start=70.0, avail=18.0,
        kicker=PACK + '  ·  sheet 2',
        title='An automatic change, if you choose to use one',
        source=SRC_NZ,
        narration=(
          "If you let the machine change nozzles it parks the one it is holding "
          "and collects the next from the station. For board one you can avoid "
          "that entirely by grouping the work: run everything that needs the CN "
          "one hundred, swap by hand, then the four MOSFETs, swap again, then "
          "the inertial unit. Three groups, two hand swaps, no automatic "
          "changer to get right while you are still learning the machine.")),
 ]),

 S('s03', 'Sheet 3 - Calibration order', [
   dict(kind='check', kicker=PACK + '  ·  sheet 3',
        title='Five, in this order, before the first run',
        items=['Head and needle. Parameters, then the on-screen steps. Imprint on the black marking paper.',
               'Up-looking camera. Parameters, then the on-screen steps.',
               'Nozzle station, as sheet 2',
               'Pick height, per feeder, as sheet 1',
               'Place height, same method over a bare board'],
        note='The order is not a suggestion',
        narration=(
          "Five calibrations, in this order, before the first run. Head and "
          "needle first, from the Parameter page, following the on-screen steps "
          "and imprinting on the black marking paper. Then the up-looking "
          "camera, same place. Then the nozzle station. Then pick height per "
          "feeder. Then place height, using the same touch-down method but over "
          "a bare board. The order matters because each one assumes the "
          "previous is already true.")),

   dict(kind='shot', img=F('ph_04_parameters'),
        kicker=PACK + '  ·  sheet 3',
        title='As-found parameters for serial 249. Restore these if anything is lost.',
        source=SRC_PH,
        anns=[('mark', (0.499, 0.420, 0.090, 0.042, 1), dict(strike=True, badge='tr')),
              ('mark', (0.498, 0.483, 0.091, 0.042, 2), dict(strike=True, badge='br')),
              ('mark', (0.766, 0.425, 0.090, 0.042, 3), dict(strike=True, badge='tr')),
              ('mark', (0.767, 0.488, 0.092, 0.042, 4), dict(strike=True, badge='br')),
              ('mark', (0.497, 0.550, 0.093, 0.044, 5), dict(color=ACCENT2, badge='tr')),
              ('steps', ([
                  'PCB Origin X 69.53   Y 81.65',
                  'Nozzle Station X 35.85   Y 7.17',
                  'Nozzle Height Datum 20.00',
                  'Password 2022',
                  'Everything else stays at default'],), dict(at='l'))],
        narration=(
          "These are the as-found parameters for your machine, and the pack "
          "lists them so you can put them back if anything ever gets lost. PCB "
          "origin sixty nine point five three and eighty one point six five. "
          "Nozzle station thirty five point eight five and seven point one "
          "seven. Nozzle height datum twenty. Password two zero two two. "
          "Everything else on that page stays at its default: mount speed "
          "seventy percent, needle speed ninety, camera thresholds fifty and "
          "fifty five, photograph delay sixty milliseconds, pick and place "
          "delay twenty. The numbers struck through in red belong to the "
          "machine in this video, not to yours.")),

   dict(kind='live', vid=V('smQ1hNgxP1k'), start=28.0, avail=16.0,
        kicker=PACK + '  ·  sheet 3',
        title="Teaching the origin: the board's own corner",
        source=SRC_OR,
        narration=(
          "Origin is taught by driving the head until the down-looking camera "
          "sits on the reference corner, then reading Logical Coordinate off "
          "the Manual Test screen and typing those two numbers into PCB Origin. "
          "On your machine, that is the green board's own front left corner. "
          "Not the metal origin plate on the deck.")),
 ]),

 S('s04', 'Sheet 4 - Running the top side', [
   dict(kind='check', kicker=PACK + '  ·  sheet 4',
        title='Paste and stencil',
        items=['Board into the carrier, component side up, flush with the surface',
               '!Stencil over it. TOP is the side with the comb-ring, the QFN.',
               'Align apertures to pads by eye through the openings',
               'Clamp ONE edge only, so it hinges',
               'Squeegee about 45 degrees, one firm pass',
               'Lift the FREE edge, clamped edge stays down',
               'Inspect: every aperture filled, no bridges'],
        narration=(
          "Board into the carrier, component side up, sitting flush. Then the "
          "stencil, and here is the one that catches people: the top side is "
          "the side with the comb ring, which is the inertial unit's footprint. "
          "Align the apertures to the pads by eye through the openings. Clamp "
          "one edge only so the stencil hinges. Squeegee at about forty five "
          "degrees, one firm pass. Lift the free edge, never sideways. Then look "
          "at it: every aperture filled, no bridges.")),

   dict(kind='shot', img=G('g_paste_squeegee'), illustration=True,
        kicker=PACK + '  ·  sheet 4',
        title='One pass, shallow angle, lift the free edge',
        source=SRC_GEN,
        anns=[('note', ('Clamp one edge so it hinges. Lifting sideways drags paste across the pads.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Leave the clamped edge down, and lift the free edge. It swings up "
          "like a page. If it slides sideways even slightly as you lift it, "
          "it drags paste across the pads and bridges the fine pitch, and the "
          "inertial unit is where that will show up first.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 4',
        title='Onto the machine',
        items=['Carrier onto the machine. It locates the CARRIER, not the board.',
               "Teach origin on the green board's own corner",
               '!Board sits higher than the deck. Measure place height on the board itself.',
               'Load YY1_TOP.csv. Eighteen parts.',
               'Step mode for the first few components',
               'Run'],
        note='18 parts on the top side, by machine',
        narration=(
          "Now onto the machine. Remember the machine locates the carrier, not "
          "the board, so the board has to sit in the carrier the same way every "
          "time. Teach the origin on the green board's own corner. And this "
          "one is easy to forget: the board sits two and a half millimetres "
          "above the bed because the carrier holds it there, so measure "
          "place height on the board itself, and never assume it. Load YY1 top dot csv, "
          "which is eighteen parts. Step mode for the first few, then let it "
          "run.")),

   dict(kind='live', vid=V('6zVQZAum8-o'), start=88.0, avail=20.0,
        kicker=PACK + '  ·  sheet 4',
        title='Step mode: one part, then it waits for you',
        source=SRC_PV,
        narration=(
          "This is step mode. One placement, then it stops and waits. Use it "
          "for the first few components on every board until you trust the "
          "file. You are checking three things each time: that it picked, that "
          "it went to the right pad, and that it let go.")),

   dict(kind='card', kicker=PACK + '  ·  sheet 4',
        title='The free rehearsal',
        lines=['Double-sided tape on a blank board instead of paste.',
               'Proves the file and the nine feeders it uses.',
               '!Do not cover the fiducials.'],
        tone=GOOD,
        narration=(
          "Before you spend any paste, there is a free rehearsal available. Put "
          "double sided tape on a blank board instead of paste and run the "
          "whole job. The parts stick where they land, so you can prove the "
          "file and the nine feeders it uses, and peel it all "
          "off afterwards. One rule: do not cover the fiducials, or the vision "
          "system has nothing to find.")),
 ]),

 S('s05', 'Sheet 5 - Reflow', [
   dict(kind='table', kicker=PACK + '  ·  sheet 5',
        title='Sn42/Bi58 melts at 138 C, not 217 C',
        head=['Stage', 'Target'],
        rows=[['Soak', '110 to 130 C'],
              ['Peak', '165 to 180 C'],
              ['Above 138 C', 'under 60 seconds'],
              ['!T-962A stock profiles', 'peak about 210 C and 240 C'],
              ['!Using one', 'will cook this paste']],
        tone=WARN,
        narration=(
          "Your paste is tin forty two bismuth fifty eight. It melts at a "
          "hundred and thirty eight degrees, not two hundred and seventeen. "
          "Soak between a hundred and ten and a hundred and thirty. Peak "
          "between a hundred and sixty five and a hundred and eighty. Under a "
          "minute above melting. Now the warning: the T nine six two A's stock "
          "profiles peak around two hundred and ten and two hundred and forty, "
          "because they are written for tin lead silver. Use one on this paste "
          "and you will cook it. If you use the oven at all, it needs a custom "
          "profile.")),

   dict(kind='shot', img=G('g_hotplate'), illustration=True,
        kicker=PACK + '  ·  sheet 5',
        title='Board one goes on the hot plate',
        source=SRC_GEN,
        anns=[('note', ('Grey to shiny, and the parts pull square onto their pads. An oven is blind.',),
               dict(at='br', color=GOOD, wide=True))],
        narration=(
          "For board one, use the hot plate. You watch the paste turn from grey "
          "to shiny as it wets and the parts pull themselves square onto the "
          "pads, and that is immediate feedback you simply do not get from an "
          "oven. An oven is blind. Worth knowing: the designer of this board "
          "reflows it on a hot plate too.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 5',
        title='Before you apply any heat',
        items=['Lift the board out of the carrier by its EDGES, tweezers, using the notches',
               '!The carrier is PLA. It must not be heated.',
               'Reflow the bare board',
               'Ventilate'],
        tone=WARN,
        note='PLA carrier never goes near the heat',
        narration=(
          "One thing to get right before any heat goes anywhere near this. The "
          "carrier is printed in PLA. It must not be heated. Lift the board out "
          "of it by the edges, with tweezers, using the notches provided, and "
          "reflow the bare board on its own. And ventilate, because flux fumes "
          "in a small room are genuinely unpleasant.")),
 ]),

 S('s06', 'Sheet 6 - The bottom side is hand soldered', [
   dict(kind='card', kicker=PACK + '  ·  sheet 6',
        title='Do NOT reflow side two',
        big=['Same 138 C alloy', 'on both sides'],
        lines=['So there is no margin. Side one re-melts.',
               '!Inverted, parts fall off.'],
        tone=WARN,
        narration=(
          "This is the one that changes how the whole job finishes. Do not "
          "reflow the second side. Both sides use the same hundred and thirty "
          "eight degree alloy, so there is no temperature margin between them. "
          "Heating side two re-melts side one, and because the board is "
          "inverted at that point, parts can simply fall off. The designer's "
          "own words: since the components on the other side prevent us from "
          "reflow soldering, we solder each component by hand with an iron and "
          "a pair of tweezers.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 6',
        title='Twenty parts, by hand',
        items=['Paste the bottom through the WIDER stencil pattern, the one with no comb ring',
               'Hand-solder 20 parts: 4 MOSFETs, 4 diodes, 4 caps, 4 resistors, 4 LEDs',
               'J1, the 90 degree JST, through-hole, goes LAST'],
        note='Iron and tweezers, not the machine',
        narration=(
          "Paste the bottom through the wider stencil pattern, the one without "
          "the comb ring. Then hand solder twenty parts: four MOSFETs, four "
          "diodes, four capacitors, four resistors and four LEDs. J one, the "
          "ninety degree JST through-hole connector, goes last, because it "
          "stands proud of the board and gets in the way of everything else "
          "while you are working.")),

   dict(kind='shot', img=G('g_tweezers_check'), illustration=True,
        kicker=PACK + '  ·  sheet 6',
        title='Iron and tweezers, one part at a time',
        source=SRC_GEN,
        narration=(
          "Twenty parts by hand on a board this size is slower than it sounds "
          "but entirely doable. Tack one pad, check the part is square, then do "
          "the other pad. The machine has already done the hard side for you.")),
 ]),

 S('s07', 'Sheet 7 - The 11 parts that can go in backwards', [
   dict(kind='card', kicker=PACK + '  ·  sheet 7',
        title='23 of 39 cannot be wrong. These 11 can.',
        big=['Check all 11', 'before reflow'],
        lines=['After reflow it is rework. Before, it is a nudge with tweezers.',
               'Q1-Q4 and J1 are a third case: they fit badly, not invisibly.'],
        narration=(
          "Twenty three of the thirty nine parts are resistors and ceramic "
          "capacitors. Those are symmetric and cannot go in backwards. Eleven "
          "can go in backwards and still look perfect, and those are the ones "
          "to check before reflow, because before reflow a wrong part is a "
          "nudge with tweezers and after reflow it is rework on a board the "
          "size of a postage stamp. The remaining five are a third case. The "
          "four S O T twenty three MOSFETs are keyed by their own footprint, "
          "so a turned one will not sit flat. And J one, the battery "
          "connector, has two pins in a line that fit either way round, which "
          "means a connector turned around is a battery connected backwards.")),

   dict(kind='table', kicker=PACK + '  ·  sheet 7',
        title='The eleven, and what to check',
        head=['Part', 'Side', 'Check'],
        rows=[['!U1 MPU-6050', 'Top', 'Dot on chip to dot on PCB'],
              ['D1 D2 D3 D4', 'Bottom', 'Cathode band'],
              ['G-LED,  R-LED', 'Top', 'Polarity'],
              ['TL1 TL2', 'Bottom', 'Polarity  -  RED'],
              ['HL1 HL2', 'Bottom', 'Polarity  -  WHITE'],
              ['Q1-Q4  (keyed)', 'Bottom', 'Will not sit flat if turned'],
              ['!J1  (keyed)', 'Bottom', 'Reversed = battery backwards']],
        note='The Rotation column in the CPL is the authority',
        narration=(
          "U one, the inertial unit, is the one that really matters: dot on the "
          "chip to dot on the board. Get that wrong and the drone does not know "
          "which way is up. Then the four diodes on the bottom, checked by their "
          "cathode band, and the six LEDs, checked by polarity. If you are ever "
          "unsure which way round a part goes, the rotation column in the pick "
          "and place file is the authority, not your memory of the last one.")),

   dict(kind='shot', img=G('g_tweezers_check'), illustration=True,
        kicker=PACK + '  ·  sheet 7',
        title='Check them under magnification, before heat',
        source=SRC_GEN,
        anns=[('note', ('The dot on a QFN-24 is small. Use magnification, not a guess.',),
               dict(at='bl', color=WARN, wide=True))],
        narration=(
          "The orientation dot on a QFN twenty four is very small. Use "
          "magnification for that one rather than squinting at it, and compare "
          "it against the silkscreen marking on the board rather than against "
          "what you expect to see.")),
 ]),

 S('s08', 'Sheet 8 - After the board works', [
   dict(kind='check', kicker=PACK + '  ·  sheet 8',
        title='Assembly',
        items=['XIAO on pin headers, not soldered flat. Orientation matters.',
               'Motors: clip the JST connectors off, tin the wires',
               'Motors into the frame first, wires through the holes, tuck into arms, then solder',
               'Superglue: FC corners, one drop per motor',
               '!Props: air must blow DOWNWARD. Different colours on the rear two.',
               'Landing gear: four 25 mm wires, V-bent',
               'Battery: 150 to 300 mAh, 25C minimum, no BMS board'],
        narration=(
          "Once the board works, the airframe. Put the XIAO on pin headers "
          "rather than soldering it flat, and mind its orientation. Clip the "
          "JST connectors off the motors and tin the wires. Motors go into the "
          "frame first, then the wires through the holes and tucked into the "
          "arms, and you solder last. A drop of superglue on each flight "
          "controller corner and one per motor. Props so the air blows "
          "downward, with different colours on the rear two so you can see "
          "which way it is facing. Landing gear is four twenty five millimetre "
          "wires, V bent. Battery a hundred and fifty to three hundred "
          "milliamp hours, twenty five C minimum, and no BMS board.")),

   dict(kind='table', kicker=PACK + '  ·  sheet 8',
        title='Motor direction and wire colours',
        head=['Position', 'Spin', 'Wires'],
        rows=[['Front left', 'CW', 'blue / red'],
              ['Front right', 'CCW', 'black / white'],
              ['Rear left', 'CCW', 'black / white'],
              ['Rear right', 'CW', 'blue / red']],
        narration=(
          "Motor directions, straight off the sheet. Front left clockwise, blue "
          "and red. Front right counter clockwise, black and white. Rear left "
          "counter clockwise, black and white. Rear right clockwise, blue and "
          "red. The wire colours and the direction go together, which makes "
          "this one of the few things on the build you can check at a glance.")),

   dict(kind='card', kicker=PACK + '  ·  sheet 8',
        title='Flashing it',
        lines=['ESP-IDF 5.0.7, PowerShell, ESP32-S3 support.',
               'idf.py -p COM<N> flash monitor',
               '+Success = "ready to fly", sensor OK, AP and password in green.',
               'Network: ESP-DRONE_<AP MAC>, password 12345678, 192.168.43.42, UDP 2390'],
        narration=(
          "Flash it with ESP IDF five point zero point seven under PowerShell "
          "with ESP32 S3 support, using the designer's firmware. The command is "
          "idf dot py, dash p, your COM port, flash monitor. You are looking "
          "for the words ready to fly, with the motion sensor reporting OK and "
          "the access point name and password showing in green. It brings up "
          "its own network with the password one two three four five six seven "
          "eight, on one ninety two dot one six eight dot forty three dot forty "
          "two, UDP port twenty three ninety.")),
 ]),

 S('s09', 'Sheet 9 - Before it ever flies', [
   dict(kind='card', kicker=PACK + '  ·  sheet 9',
        title='The firmware is ARMED AT BOOT',
        big=['There is no', 'arming step'],
        lines=['systemSetArmed has zero call sites in the whole repo.',
               '!Thrust zero does not guarantee motors off.',
               'Non-zero attitude correction still spins whichever motors get a positive sum.'],
        tone=WARN,
        narration=(
          "Read this sheet before the first power up, not after. The firmware "
          "is armed at boot. There is no arming step, and that is not an "
          "oversight in the documentation: the function that would arm it has "
          "zero call sites anywhere in the repository. Worse, thrust at zero "
          "does not guarantee the motors are off, because a non-zero attitude "
          "correction will still spin whichever motors get a positive sum. "
          "Treat the board as live from the moment the battery goes on.")),

   dict(kind='card', kicker=PACK + '  ·  sheet 9',
        title='How you actually stop it',
        lines=['Software kill: emergency stop, bytes 61 03 64 on UDP 2390.',
               'The gesture controller sends it on an open palm, with a 1 second deadman.',
               '+REAL KILL: THE BATTERY.'],
        tone=WARN,
        narration=(
          "There is a software kill: an emergency stop, bytes six one, zero "
          "three, six four, on UDP twenty three ninety. The gesture controller "
          "sends it on an open palm and holds a one second deadman. Use it. But "
          "understand what it is. The real kill, the one that cannot fail, is "
          "pulling the battery. Never let yourself be in a position where the "
          "software stop is the only thing between you and a spinning "
          "propeller.")),

   dict(kind='check', kicker=PACK + '  ·  sheet 9',
        title='Every first test',
        items=['!PROPS OFF for every first test',
               'Test the failsafe on the bench before trusting it',
               'First flights indoors, low, over something soft, nobody else in the room',
               'About 5 minutes on 250 mAh',
               '2.7 to 1 thrust-to-weight. It leaves faster than you expect.',
               '!Low battery does nothing. The shutdown function is an empty stub.',
               'Sound and LED only. Watch your own clock.'],
        tone=WARN,
        note='Props off. Every time.',
        narration=(
          "Props off for every first test. Test the failsafe on the bench "
          "before you trust it. First flights indoors, low, over something "
          "soft, with nobody else in the room. You get about five minutes on a "
          "two hundred and fifty milliamp hour pack, and the thrust to weight "
          "is two point seven to one, which means it leaves the ground a great "
          "deal faster than you are expecting. And the last one, which is the "
          "reason this sheet exists: low battery does nothing. The shutdown "
          "function is an empty stub. You get a sound and an LED and that is "
          "all. Watch your own clock.")),
 ]),
]


# ================================================================== chapters
def write_chapters(path, marks, total):
    """ffmetadata with one chapter per sheet, so players can jump."""
    out = [';FFMETADATA1', 'title=ESP-FLY bench pack']
    for i, (title, start) in enumerate(marks):
        end = marks[i + 1][1] if i + 1 < len(marks) else total
        out += ['[CHAPTER]', 'TIMEBASE=1/1000',
                'START=%d' % int(start * 1000),
                'END=%d' % int(end * 1000),
                'title=%s' % title]
    io.open(path, 'w', encoding='utf-8').write(chr(10).join(out))
    return path


# ======================================================================= main
def main():
    want = [a for a in sys.argv[1:] if a.startswith('s')]
    sheets = [s for s in SHEETS if not want or s['id'] in want]
    os.makedirs(WORK, exist_ok=True)
    built = []

    for sh in sheets:
        print('\n==', sh['id'], sh['title'])
        parts, timeline, t = [], [], 0.0
        for step in sh['steps']:
            print('  -', step['id'])
            audio = MC.E.narrate(step)
            secs = MC.E.duration(audio) + 0.45
            vis = build_visual(step, secs, step['id'])
            seg = os.path.join(WORK, step['id'] + '_av.mp4')
            MC.E.run([FFMPEG, '-y', '-v', 'error', '-i', vis, '-i', audio,
                      '-filter_complex', '[1:a]apad=pad_dur=0.45,aresample=48000[a]',
                      '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                      '-c:a', 'aac', '-b:a', '160k', '-shortest', seg])
            parts.append(seg)
            timeline.append((step, t, secs))
            t += secs

        lst = os.path.join(WORK, sh['id'] + '.txt')
        io.open(lst, 'w', encoding='utf-8').write(
            chr(10).join("file '%s'" % p.replace(chr(92), '/') for p in parts))
        raw = os.path.join(WORK, sh['id'] + '_raw.mp4')
        MC.E.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                  '-i', lst, '-c', 'copy', raw])

        sub = os.path.join(WORK, sh['id'] + '.srt')
        MC.E.srt(timeline, sub)
        MC.rewrap(sub)
        final = os.path.join(OUT, sh['id'] + '.mp4')
        style = ("FontName=Arial,Fontsize=12,Bold=1,PrimaryColour=&H00FFFFFF,"
                 "OutlineColour=&H00101418,BorderStyle=1,Outline=1,Shadow=0,"
                 "MarginV=9,Alignment=2")
        MC.E.run([FFMPEG, '-y', '-v', 'error', '-i', raw, '-vf',
                  "subtitles='%s':force_style='%s'"
                  % (sub.replace(chr(92), '/').replace(':', r'\:'), style),
                  '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                  '-c:a', 'copy', final])
        built.append((sh['title'], final))
        print('   ->', os.path.basename(final), '%.1fs' % t)

    allf = [(s['title'], os.path.join(OUT, s['id'] + '.mp4')) for s in SHEETS]
    if all(os.path.exists(p) for _, p in allf):
        lst = os.path.join(WORK, 'full.txt')
        io.open(lst, 'w', encoding='utf-8').write(
            chr(10).join("file '%s'" % p.replace(chr(92), '/') for _, p in allf))
        body = os.path.join(WORK, 'full_body.mp4')
        MC.E.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                  '-i', lst, '-c', 'copy', body])
        marks, acc = [], 0.0
        for title, p in allf:
            marks.append((title, acc))
            acc += MC.E.duration(p)
        meta = write_chapters(os.path.join(WORK, 'chapters.txt'), marks, acc)
        full = os.path.join(OUT, 'ESP-FLY_bench_pack.mp4')
        MC.E.run([FFMPEG, '-y', '-v', 'error', '-i', body, '-i', meta,
                  '-map_metadata', '1', '-c', 'copy', full])
        print('\nFULL FILM  %.1f s  with %d chapters' % (acc, len(marks)))
        for title, st in marks:
            print('   %5.1f  %s' % (st, title))


if __name__ == '__main__':
    main()
