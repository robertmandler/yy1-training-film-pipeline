"""Your YY1, box to first board - version 2, built on real pictures.

WHAT CHANGED FROM v1
v1 drew everything as vector cards. It was legible and completely synthetic:
a diagram of a machine rather than the machine. v2 is built from two real
sources and nothing invented:

  1. Nine photographs of Delia's own YY1, serial 249, taken before power-on.
  2. Frames lifted from published NeoDen YY1 operating footage, chosen by
     measured sharpness (see pickframe.py), with every borrowed screen
     credited on the frame and its on-screen values struck through, because
     those numbers belong to the machine that was filmed and copying one into
     this machine drives a nozzle into a feeder.

THE TWO CLIP KINDS, AND WHY
  'shot'  a still you have to READ - a parameter page, a field, a value.
          Held absolutely steady. A slow push-in on 24px screen text looks
          cinematic and makes the digits shimmer; legibility wins.
  'live'  a few seconds of real motion you have to WATCH - the needle coming
          down, the head swapping a nozzle, a board being mounted one part at
          a time. Muted, re-narrated, with the chrome composited over it.

Narration is still rendered first and the picture built to its exact length,
which is the one thing v1 got right.

    py make_course.py            all ten, then the full cut
    py make_course.py m07 m08    just those, for a quick turnaround
"""
import importlib.util
import io
import json
import os
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HW, 'video', 'course')
WORK = os.path.join(OUT, 'work')
MEDIA = os.path.join(HW, 'media')
PHOTO = os.path.join(MEDIA, 'photos')
FRAME = os.path.join(MEDIA, 'frames')
# Source footage lives with the project, not in the scratchpad it was
# downloaded to. A reboot or a routine cleanup empties the scratchpad, which
# would have taken 274 MB of YY1 operating footage with it and broken every
# future build. The scratchpad path is kept only as a fallback for a machine
# where the durable copy has not been made yet.
RAW = os.path.join(MEDIA, 'vid', 'source')
if not os.path.isdir(RAW):
    RAW = ("C:/Users/willa/AppData/Local/Temp/claude/2f41ce372095b5dd"
           "/559f10c3-9994-4a42-b604-a913bbf4e55e/scratchpad/yy1_video")

sys.path.insert(0, HW)
from annotate import (Frame, W, H, BAR_H, SAFE, INK, PAPER, ACCENT, ACCENT2,
                      GOOD, WARN, bold, plain, _text_w, _rounded)
from PIL import Image, ImageDraw

# reuse the proven narration + subtitle engine rather than copying it
_spec = importlib.util.spec_from_file_location(
    'bench_engine', os.path.join(HW, 'make_bench_video.py'))
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
E.OUT, E.WORK = OUT, WORK
FFMPEG, FFPROBE = E.FFMPEG, E.FFPROBE
FPS = 25

SRC_PH = 'frame: Mia Chen, "NeoDen YY1 Pick height Setting", YouTube'
SRC_OR = 'frame: Mia Chen, "NeoDen YY1 Reset PCB origin", YouTube'
SRC_NZ = 'frame: NeoDen, "YY1 Nozzle change Setting", YouTube'
SRC_PV = 'frame: NeoDen, "YY1 Adjustment in Preview mode", YouTube'
SRC_OWN = 'Delia Distributing  ·  YY1 serial 249'
SRC_GEN = 'generated illustration, not a photo of this bench'


# ===================================================================== chrome
def chrome_overlay(path, title, kicker='', source=''):
    """Transparent title bar + bottom subtitle bar, to lay over live video."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, BAR_H], fill=(*INK, 255))
    d.rectangle([0, BAR_H - 5, W, BAR_H], fill=(*ACCENT, 255))
    if kicker:
        d.text((44, 18), kicker.upper(), font=bold(26), fill=(*ACCENT, 255))
        d.text((44, 50), title, font=bold(34), fill=(*PAPER, 255))
    else:
        d.text((44, 28), title, font=bold(40), fill=(*PAPER, 255))
    if source:
        f = plain(20)
        d.text((W - 44 - _text_w(d, source, f), 36), source, font=f,
               fill=(150, 155, 160, 255))
    d.rectangle([0, H - SAFE, W, H], fill=(*INK, 255))
    im.save(path)
    return path


def text_card(path, title, lines=None, kicker='', big=None, tone=ACCENT):
    """For the moments with nothing to photograph: a formula, a rule, a table."""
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

    nlines = (len(big) if big else 0) * 96 + (len(lines) if lines else 0) * 66
    y = BAR_H + max(40, (H - BAR_H - SAFE - nlines) // 2)
    if big:
        f = bold(74)
        for ln in big:
            d.text(((W - _text_w(d, ln, f)) / 2, y), ln, font=f, fill=INK)
            y += 96
        y += 24
    if lines:
        f = bold(38)
        for ln in lines:
            if ln.startswith('!'):
                t = ln[1:].strip()
                w = _text_w(d, t, f) + 48
                _rounded(d, [(W - w) / 2, y - 10, (W + w) / 2, y + 56], 12,
                         fill=WARN)
                d.text(((W - _text_w(d, t, f)) / 2, y), t, font=f,
                       fill=(255, 255, 255))
            elif ln.startswith('+'):
                t = ln[1:].strip()
                w = _text_w(d, t, f) + 48
                _rounded(d, [(W - w) / 2, y - 10, (W + w) / 2, y + 56], 12,
                         fill=GOOD)
                d.text(((W - _text_w(d, t, f)) / 2, y), t, font=f,
                       fill=(255, 255, 255))
            else:
                d.text(((W - _text_w(d, ln, f)) / 2, y), ln, font=f, fill=INK)
            y += 66
    im.save(path, quality=95)
    return path


def table_card(path, title, rows, kicker='', head=None, tone=ACCENT):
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

    ncol = max(len(r) for r in rows)
    colw = (W - 200) // ncol
    fh, fr = bold(34), bold(36)
    n = len(rows) + (1 if head else 0)
    lh = min(72, (H - BAR_H - SAFE - 80) // max(1, n))
    y = BAR_H + (H - BAR_H - SAFE - lh * n) // 2
    if head:
        for i, c in enumerate(head):
            d.text((100 + i * colw, y + 8), c, font=fh, fill=tone)
        y += lh
        d.line([(100, y - 6), (W - 100, y - 6)], fill=(200, 198, 194), width=3)
    for r in rows:
        warn = r[0].startswith('!')
        for i, c in enumerate(r):
            c = c[1:] if (i == 0 and warn) else c
            d.text((100 + i * colw, y + 8), c, font=fr,
                   fill=WARN if warn else INK)
        y += lh
    im.save(path, quality=95)
    return path


# ================================================================== rendering
def still_to_clip(png, secs, dst):
    """Hold a still. Deliberately no motion: these frames exist to be read."""
    E.run([FFMPEG, '-y', '-v', 'error', '-loop', '1', '-i', png,
           '-t', f'{secs:.3f}', '-r', str(FPS),
           '-vf', f'scale={W}:{H},format=yuv420p',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', dst])
    return dst


def live_to_clip(vid, start, secs, overlay, dst, speed=1.0):
    """A real segment, muted, fitted to the content area, chrome on top."""
    ch = H - BAR_H - SAFE
    vf = (f'[0:v]trim=start={start}:duration={secs * speed:.3f},'
          f'setpts=(PTS-STARTPTS)/{speed},'
          f'scale={W}:{ch}:force_original_aspect_ratio=increase,'
          # top-aligned crop, not centred: the borrowed footage carries its own
          # burnt-in captions along the bottom edge, and a centred crop leaves
          # the top of that lettering peeking above our subtitle bar.
          f'crop={W}:{ch}:0:0,fps={FPS}[v];'
          f'color=c=0x16191e:s={W}x{H}:d={secs:.3f}:r={FPS}[bg];'
          f'[bg][v]overlay=0:{BAR_H}[b];'
          f'[b][1:v]overlay=0:0,format=yuv420p[o]')
    E.run([FFMPEG, '-y', '-v', 'error', '-i', vid, '-i', overlay,
           '-filter_complex', vf, '-map', '[o]', '-t', f'{secs:.3f}',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', dst])
    return dst


def build_visual(step, secs, sid):
    """Produce one mp4 of exactly `secs`, whatever the step kind."""
    dst = os.path.join(WORK, sid + '.mp4')
    kind = step['kind']
    if kind == 'shot':
        png = os.path.join(WORK, sid + '.jpg')
        f = Frame(step['img'], kicker=step.get('kicker', ''),
                  title=step['title'], source=step.get('source', ''),
                  trim=step.get('trim', 0.0),
                  illustration=step.get('illustration', False))
        for verb, args, kw in step.get('anns', []):
            getattr(f, verb)(*args, **kw)
        f.render(png)
        return still_to_clip(png, secs, dst)
    if kind == 'card':
        png = os.path.join(WORK, sid + '.jpg')
        text_card(png, step['title'], step.get('lines'),
                  step.get('kicker', ''), step.get('big'),
                  step.get('tone', ACCENT))
        return still_to_clip(png, secs, dst)
    if kind == 'table':
        png = os.path.join(WORK, sid + '.jpg')
        table_card(png, step['title'], step['rows'], step.get('kicker', ''),
                   step.get('head'), step.get('tone', ACCENT))
        return still_to_clip(png, secs, dst)
    if kind == 'live':
        ov = os.path.join(WORK, sid + '_ov.png')
        chrome_overlay(ov, step['title'], step.get('kicker', ''),
                       step.get('source', ''))
        avail = step.get('avail', 1e9)
        speed = 1.0
        if secs > avail:                      # stretch rather than loop
            speed = max(0.45, avail / secs)
        return live_to_clip(step['vid'], step['start'], secs, ov, dst, speed)
    raise ValueError(kind)


# ==================================================================== modules
def M(mid, title, steps):
    for i, s in enumerate(steps, 1):
        s.setdefault('kind', 'shot')
        s['id'] = f'{mid}_{i:02d}'
    return dict(id=mid, title=title, steps=steps)


P = lambda n: os.path.join(PHOTO, n)
F = lambda n: os.path.join(FRAME, n + '.jpg')
V = lambda n: os.path.join(RAW, n + '.mp4')
R = lambda n: os.path.join(HW, 'renders', n)
G = lambda n: os.path.join(MEDIA, 'gen', n + '.png')


MODULES = [

 M('m01', 'Where you actually stand', [
   dict(kind='shot', img=P('NeoDen_YY1_nameplate.jpg'),
        kicker='Module 1  ·  step 1',
        title='This machine. Not a YY1 in general.',
        source=SRC_OWN,
        anns=[('inset', (0.19, 0.38, 0.33, 0.10),
               dict(at='tr', zoom=2.4, label='serial 249', color=ACCENT)),
              ('note', ('Origin, nozzle station and every pick height in this course belong to serial 249 alone.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Start here, because it matters more than it sounds. This is your "
          "machine's plate: a NeoDen YY1, serial two four nine, running on "
          "standard mains at fifty watts. Every number in this course that is "
          "specific to a machine is specific to this one. The board origin, the "
          "nozzle station position and all twelve pick heights live in this "
          "serial number and nowhere else. When you see a number on a screen in "
          "somebody else's video, it is theirs, not yours.")),

   dict(kind='table', kicker='Module 1  ·  step 2',
        title='The job: three boards',
        head=['', ''],
        rows=[['Board', 'ESP-FLY, 17.75 x 21.00 x 1.2 mm'],
              ['By machine', '18 parts, top side only'],
              ['By hand', '20 parts on the bottom, plus J1'],
              ['Boards', '3'],
              ['Total', '54 machine placements, 63 by hand']],
        narration=(
          "The job is three ESP-FLY boards, each one seventeen point seven five "
          "by twenty one millimetres, barely bigger than a postage stamp. Be "
          "clear about the split, because it decides how you plan the day. The "
          "machine places eighteen parts, and only on the top side. The twenty "
          "on the bottom are soldered by hand, because both sides use the same "
          "low temperature alloy and putting side two through reflow would melt "
          "side one. J1, the JST battery connector, is through hole and also "
          "goes in by hand. So across three boards: fifty four machine "
          "placements, and sixty three joints you make yourself.")),

   dict(kind='table', kicker='Module 1  ·  step 3',
        title='Still to buy. Everything else is in the kit.',
        head=['Part', 'Per board', 'For three'],
        rows=[['SI2300 N-MOSFET SOT-23', '4', '12'],
              ['MPU-6050 QFN-24', '1', '3'],
              ['0.01 uF 0805 X7R', '2', '6'],
              ['JST S2B-PH-K-S (hand)', '1', '3']],
        narration=(
          "Three parts are still missing, and the kit photos closed everything "
          "else. You need twelve SI2300 transistors, three MPU six oh five zero "
          "inertial units, and six of the ten nanofarad capacitors. The "
          "resistor kit covers every resistor value on the board including the "
          "two hundred ohms, and the LED pack covers the LEDs. Order those "
          "three lines and nothing else.")),
 ]),

 M('m02', 'Print the tooling', [
   dict(kind='shot', img=G('g_print_bed'), illustration=True,
        kicker='Module 2  ·  step 1',
        title='What you are printing: the strip feeders',
        source=SRC_GEN,
        anns=[('note', ('Long blocks with a row of slots. One slot per cut tape strip.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "The YY1 takes full reels, and you are not running full reels. You "
          "are running short cut strips, so you print the feeders that hold "
          "them: long blocks with a row of slots down their length, one slot "
          "per strip. Plain PLA is fine. These are fixtures, not flight "
          "hardware, and nothing about them needs to be strong.")),

   dict(kind='shot', img=P('YY1_prepower_03_left_feeders_nozzle_station.jpg'),
        kicker='Module 2  ·  step 2',
        title='Yours are already printed and already on the deck',
        source=SRC_OWN,
        anns=[('note', ('Two blocks, slots numbered along the edge. The lane number you read here is the Feeder No. you type in module 7.',),
               dict(at='br', color=ACCENT, wide=True))],
        narration=(
          "And here they are on your own deck, printed and fitted, with the "
          "lane numbers moulded along the edge. Those numbers are not "
          "decoration. The number you read off the block is the feeder number "
          "you type into the component page in module seven, so whatever you "
          "put in lane four has to be the part the job thinks is in lane four.")),

   dict(kind='card', kicker='Module 2  ·  step 3',
        title='The trap that wasted a print',
        lines=['Bambu base profiles default to COOL PLATE and bake M190 S35 into the gcode.',
               'PLA on Textured PEI needs 55 C. At 35 C it will not stick.',
               '!The printer then reports COMPLETED with an empty plate.',
               '+Check the bed temperature in the sliced gcode before you send it.'],
        tone=WARN,
        narration=(
          "One trap, and it already cost a print here. The base process "
          "profiles default to the Cool Plate, which bakes a thirty five degree "
          "bed command into the gcode. PLA on a textured PEI sheet needs fifty "
          "five, and at thirty five it simply will not stick. What makes it "
          "nasty is the ending: the printer runs the whole job and reports it "
          "completed, with nothing on the plate. Check the bed temperature in "
          "the sliced file before you send it, every time.")),
 ]),

 M('m03', 'Parts prep, and the SD card', [
   dict(kind='shot', img=G('g_cut_strip'), illustration=True,
        kicker='Module 3  ·  step 1',
        title='Cut strips a little longer than you think',
        source=SRC_GEN,
        anns=[('note', ('Leave a few empty pockets at each end. The first and last pocket are the ones that rock.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Cut your strips longer than the part count needs. Leave a few empty "
          "pockets at each end, because the ends are where a strip lifts and "
          "rocks in the lane, and a rocking strip is the single most common "
          "reason a pick fails for no apparent reason. Tape is cheap. A "
          "mystified half hour at the machine is not.")),

   dict(kind='shot', img=G('g_peel_tape'), illustration=True,
        kicker='Module 3  ·  step 2',
        title='Decide now: peel by hand, or let the peeler do it',
        source=SRC_GEN,
        narration=(
          "You have a choice about the cover tape. The machine has a peeler "
          "needle that opens it as it goes, or you can peel the film off by "
          "hand before loading and leave the pockets open. For board one, "
          "peeling by hand is the simpler path: one less mechanism to have "
          "working correctly while you are still learning what a good pick "
          "looks like. Open pockets do mean parts can jump out if you knock "
          "the lane, so load gently.")),

   dict(kind='shot', img=G('g_load_lane'), illustration=True,
        kicker='Module 3  ·  step 3',
        title='Seat the strip flat, and write down which lane',
        source=SRC_GEN,
        anns=[('note', ('Flat and fully seated. Any rock here becomes a failed pick you will blame on pick height.',),
               dict(at='br', color=WARN, wide=True))],
        narration=(
          "Lay each strip into its lane and press it fully down. It has to sit "
          "flat along its whole length. Any rock at this stage turns into a "
          "failed pick later, and you will spend that failure hunting the pick "
          "height instead of the strip. As you load each one, write down the "
          "lane number against the part. That list is what you will be typing "
          "into the job, and reconstructing it later from memory is miserable.")),

   dict(kind='shot', img=G('g_sdcard'), illustration=True,
        kicker='Module 3  ·  step 4',
        title='The SD card is the only way in',
        source=SRC_GEN,
        anns=[('note', ('No USB. No ethernet. No wifi. The card is the entire interface for getting a job onto this machine.',),
               dict(at='bl', color=WARN, wide=True))],
        narration=(
          "The job file reaches the machine on an SD card, and only on an SD "
          "card. There is no USB path, no ethernet, no wireless. If a job is "
          "not on the card, it is not on the machine. Get into the habit of "
          "editing the file on the computer, writing the card, and ejecting it "
          "properly, because a half written card looks exactly like a corrupt "
          "job once it is in the machine.")),
 ]),

 M('m04', 'Power on, and the three numbers', [
   dict(kind='shot', img=F('or_01_home'), trim=0.10,
        kicker='Module 4  ·  step 1',
        title='The home screen has three doors. You need two of them.',
        source=SRC_OR,
        anns=[('mark', (0.817, 0.338, 0.143, 0.078, 1), dict(color=ACCENT, badge='l')),
              ('mark', (0.817, 0.448, 0.143, 0.080, 3), dict(color=ACCENT2, badge='l')),
              ('mark', (0.817, 0.558, 0.143, 0.078, 2), dict(color=ACCENT, badge='l')),
              ('steps', ([
                  'MANUAL TEST drives the head by hand. Every number you measure is read here.',
                  'PARAMETERS is where those numbers get typed back in. Password 2022.',
                  'FEEDER SETTINGS you do not touch on board one.'],), dict(at='l'))],
        narration=(
          "Power on and you land on the home screen. Three doors, and you only "
          "need two of them for the first board. Manual Test is where you drive "
          "the head by hand, and every number you are about to measure gets read "
          "off that screen. Parameters is where those numbers get typed back in, "
          "and it wants the password two zero two two. Feeder Settings you can "
          "leave alone entirely on board one.")),

   dict(kind='shot', img=F('ph_04_parameters'),
        kicker='Module 4  ·  step 2',
        title='Parameter page. Check four values, change nothing else.',
        source=SRC_PH,
        anns=[('mark', (0.499, 0.420, 0.090, 0.042, 1), dict(strike=True, badge='tr')),
              ('mark', (0.498, 0.483, 0.091, 0.042, 2), dict(strike=True, badge='br')),
              ('mark', (0.766, 0.425, 0.090, 0.042, 3), dict(strike=True, badge='tr')),
              ('mark', (0.767, 0.488, 0.092, 0.042, 4), dict(strike=True, badge='br')),
              ('mark', (0.497, 0.550, 0.093, 0.044, 5), dict(color=ACCENT2, badge='tr')),
              ('steps', ([
                  'PCB Origin X  ->  69.53',
                  'PCB Origin Y  ->  81.65',
                  'Nozzle Station X  ->  35.85',
                  'Nozzle Station Y  ->  7.17',
                  'Nozzle Height Datum  ->  20.00, leave it'],), dict(at='l'))],
        narration=(
          "This is the Parameter page. Everything struck through in red is the "
          "machine that was filmed, not yours. Yours reads sixty nine point five "
          "three and eighty one point six five for PCB Origin, and thirty five "
          "point eight five and seven point one seven for the Nozzle Station. "
          "Check those four against the panel on the left. The fifth one, Nozzle "
          "Height Datum, should say twenty point zero zero. That is the factory "
          "value, it is the same on the filmed machine, and the whole pick height "
          "calculation is built on it. Do not change it.")),

   dict(kind='card', kicker='Module 4  ·  step 3',
        title='Why twenty millimetres matters',
        big=['Datum  20.00 mm'],
        lines=['Every height you type is measured DOWN from this.',
               'Change the datum and every pick height in the job is wrong.',
               '!Read it. Do not edit it.'],
        narration=(
          "It is worth being clear about what that datum is. Twenty millimetres "
          "is the reference the machine measures every other height down from. "
          "Every pick height and every place height in the job file is relative "
          "to it. If you ever change that one field, every height in every job "
          "you have already taught becomes wrong at the same moment, and nothing "
          "on screen will tell you. Read it, confirm it says twenty, and leave "
          "it alone.")),
 ]),

 M('m05', 'Calibration, and when not to do it', [
   dict(kind='shot', img=F('ph_04_parameters'),
        kicker='Module 5  ·  step 1',
        title='Two calibrations, both behind the password',
        source=SRC_PH,
        anns=[('mark', (0.388, 0.215, 0.161, 0.068, 1), dict(color=ACCENT, badge='l')),
              ('mark', (0.386, 0.303, 0.162, 0.068, 2), dict(color=ACCENT2, badge='l')),
              ('steps', ([
                  'HEAD AND NEEDLE: teaches the machine where the needle is relative to each nozzle.',
                  'UP-LOOKING CAMERA: teaches it where the part camera is.',
                  'Both are factory set. You are confirming, not improving.'],),
               dict(at='l'))],
        narration=(
          "Two calibration routines live at the top of the Parameter page. Head "
          "and needle teaches the machine where the peeler needle sits relative "
          "to each nozzle. Up-looking camera teaches it where the part camera "
          "sits. Both arrive set from the factory. On a new machine you are "
          "confirming them, not improving them.")),

   dict(kind='shot', img=P('YY1_prepower_06_bottom_camera.jpg'),
        kicker='Module 5  ·  step 2',
        title='The up-looking camera. Keep the glass clean.',
        source=SRC_OWN,
        anns=[('note', ('Lens up, ringed with LEDs. A part is lit from below and photographed through this.',),
               dict(at='tl', color=ACCENT, wide=True)),
              ('note', ('Confirm it is seated in its bracket and the lens is clean before you power up.',),
               dict(at='br', color=WARN, wide=True))],
        narration=(
          "This is the up-looking camera from your own machine. The lens points "
          "straight up and the ring of white LEDs around it lights the part from "
          "below. Every component the machine picks gets carried over this and "
          "photographed from underneath, and that picture is what decides how "
          "far to rotate the part before placing it. Dust or flux on the lens "
          "reads as a defective part, so the machine rejects good components all "
          "day and never tells you why. Before you power up, confirm it is "
          "seated in its bracket and the lens is clean.")),

   dict(kind='card', kicker='Module 5  ·  step 3',
        title='When to run a calibration',
        lines=['After a crash, or after anything hits the head.',
               'After the machine has been moved or shipped.',
               'When placements drift in a way origin does not explain.',
               '!Not routinely. Not to fix a pick that you have not measured.'],
        narration=(
          "Run a calibration after a crash, after anything physically hits the "
          "head, or after the machine has been moved. Run it if placements start "
          "drifting in a way the board origin does not explain. Do not run it "
          "routinely, and do not reach for it to fix a pick problem you have not "
          "measured yet. Recalibrating to chase a symptom you do not understand "
          "turns one unknown into two.")),
 ]),

 M('m06', 'Nozzles', [
   dict(kind='shot', img=P('YY1_prepower_05_nozzles_over_left_feeder.jpg'),
        kicker='Module 6  ·  step 1',
        title='Two heads, two nozzles, and one way to tell them apart',
        source=SRC_OWN,
        anns=[('mark', (0.455, 0.295, 0.085, 0.165, 1), dict(color=ACCENT, badge='tl')),
              ('mark', (0.570, 0.285, 0.085, 0.160, 2), dict(color=ACCENT2, badge='tr')),
              ('inset', (0.405, 0.230, 0.130, 0.100),
               dict(at='tl', zoom=2.6, label='the peeler needle', color=ACCENT)),
              ('note', ('Do not guess which is head 1. Jog HEAD 1 down in Manual Test and watch which nozzle moves.',),
               dict(at='br', color=WARN, wide=True))],
        narration=(
          "Your machine has two heads, each carrying its own nozzle, and the "
          "thin pointed arm to their left is the peeler needle that opens the "
          "cover tape. Do not guess which nozzle is head one from looking at it. "
          "Go into Manual Test, press down under head one, and watch which "
          "nozzle actually moves. That takes five seconds and it removes an "
          "assumption that would otherwise poison every height you measure.")),

   dict(kind='table', kicker='Module 6  ·  step 2',
        title='Which tip picks which part',
        head=['Nozzle', 'Bore', 'Picks'],
        rows=[['CN030', '0.6 / 0.3', '0201'],
              ['CN040', '0.8 / 0.4', '0402'],
              ['CN065', '1.0 / 0.7', '0603'],
              ['CN100', '1.8 / 1.0', '0805  <- your caps, resistors, LEDs'],
              ['CN140', '2.0 / 1.4', 'SOT-23  <- SI2300, four of them'],
              ['CN220', '3.6 / 2.2', 'QFN  <- MPU-6050']],
        narration=(
          "These are the CP45 nozzles, the same family the YY1 takes. For this "
          "board you need three of them. The CN one hundred handles every eight "
          "oh five part, which is most of the board: the capacitors, the "
          "resistors and the LEDs. The CN one forty picks the SOT twenty three "
          "transistors, and there are four of those. The CN two twenty picks the "
          "QFN, which is the inertial measurement unit. Three nozzles, thirty "
          "eight placements.")),

   dict(kind='shot', img=F('nz_01_station'), trim=0.10,
        kicker='Module 6  ·  step 3',
        title='The nozzle station holds the ones you are not using',
        source=SRC_NZ,
        anns=[('note', ('Stations are numbered. The job file calls a station number, so what is parked where matters.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Spare nozzles live in the nozzle station, and the positions are "
          "numbered. This matters more than it looks, because when the job file "
          "asks for a nozzle change it calls a station number, not a nozzle "
          "name. If the physical tip in station two is not the one the job "
          "thinks is there, the machine will fetch the wrong tip and keep going "
          "without complaint.")),

   dict(kind='live', vid=V('S07YUv3CCk0'), start=70.0, avail=18.0,
        kicker='Module 6  ·  step 4',
        title='What an automatic change looks like',
        source=SRC_NZ,
        narration=(
          "This is a change running. The head parks the tip it is holding in an "
          "empty station, moves across, and collects the one the job asked for. "
          "On board one you can avoid changes entirely by grouping the work: do "
          "all the eight oh five parts, then swap by hand, then the transistors. "
          "Fewer moving parts while you are still learning the machine.")),
 ]),

 M('m07', 'Pick height, per feeder', [
   dict(kind='card', kicker='Module 7  ·  the only measurement you repeat',
        title='Twelve feeders, twelve separate measurements',
        lines=['Pick height is a property of the FEEDER, not the machine.',
               'Tape thickness, carrier depth, how the strip sits: all differ.',
               'One number per lane. There is no global setting that saves you.'],
        narration=(
          "Pick height is the one measurement you take over and over. It belongs "
          "to the feeder, not to the machine. The tape thickness differs, the "
          "depth of the carrier pocket differs, and how flat the strip sits in "
          "the lane differs. Twelve lanes means twelve measurements. There is no "
          "global setting that rescues you from this, and guessing is what puts "
          "parts on the floor.")),

   dict(kind='live', vid=V('U0pyI3KGBts'), start=21.0, avail=19.0,
        kicker='Module 7  ·  step 1',
        title='Jog the nozzle down until it just touches the part',
        source=SRC_PH,
        narration=(
          "Go into Manual Test and drive nozzle one until it sits directly over "
          "a part in the lane. Then come down in small steps. You are looking for "
          "the moment the tip just kisses the top of the part. Not pressing into "
          "it, not hovering above it. If you go too far you will see the strip "
          "flex, and that is already too deep. Back off and come down again.")),

   dict(kind='shot', img=F('or_03_logical_coord'), trim=0.11,
        kicker='Module 7  ·  step 2',
        title='Read the Z number for HEAD 1. That is your reading.',
        source=SRC_OR,
        anns=[('mark', (0.348, 0.465, 0.058, 0.035, 1), dict(color=ACCENT, badge='tr')),
              ('inset', (0.145, 0.435, 0.270, 0.075),
               dict(at='bl', zoom=2.3, label='HEAD 1  up / down / Z', color=ACCENT)),
              ('mark', (0.462, 0.385, 0.308, 0.042, 2),
               dict(color=ACCENT2, badge='br')),
              ('steps', ([
                  'The Z reading. This is the number the formula wants.',
                  'Logical Coordinate is X and Y. Different job, module 8.'],),
               dict(at='r'))],
        narration=(
          "Now read the number beside head one's up and down buttons. That is the "
          "Z reading, and that is what the formula wants. Be careful here, because "
          "this screen shows a second pair of numbers at the top called Logical "
          "Coordinate. Those are X and Y, they are for teaching the board origin "
          "in module eight, and they have nothing to do with height. Reading the "
          "wrong pair is the most common mistake on this screen.")),

   dict(kind='card', kicker='Module 7  ·  step 3',
        title='The arithmetic, once',
        big=['pick  =  20.00  -  reading'],
        lines=['20.00 is the datum. Nothing else comes off.',   # corrected 24 Dec 2026: the extra 0.25 is gone (NeoDen service, 7 Dec 2026)
               'Expect the reading to land between 19.0 and 21.0 mm.',
               'Worked: reading 20.50  ->  20.00 - 20.50  =  -0.50',
               '+Under 20 gives a plus. Over 20 gives a minus. Keep the sign.'],
        tone=ACCENT,
        narration=(
          "The arithmetic is one line. Pick height equals twenty, minus your "
          "reading. The twenty is the datum you "
          "confirmed in module four. Nothing else comes off it: the nozzle just "
          "touches the part, or presses down a little. Your "
          "reading should land between nineteen and twenty one millimetres. "
          "Worked through, a reading of twenty point five gives minus nought "
          "point five. A reading of nineteen point six gives plus nought "
          "point four. Type in the sign you get. And a reading outside nineteen to "
          "twenty one is telling you something else is wrong.")),

   dict(kind='shot', img=F('ph_05_component_edit'), trim=0.11,
        kicker='Module 7  ·  step 4',
        title='Type it into Pick Height on the component, not the machine',
        source=SRC_PH,
        anns=[('mark', (0.594, 0.635, 0.097, 0.038, 1), dict(color=ACCENT)),
              ('inset', (0.500, 0.620, 0.215, 0.072),
               dict(at='bl', zoom=2.4, label='the only field you are changing',
                    color=ACCENT)),
              ('mark', (0.590, 0.510, 0.098, 0.037, 2),
               dict(color=ACCENT2, badge='tr')),
              ('mark', (0.561, 0.219, 0.106, 0.037, 3),
               dict(color=ACCENT2, badge='br')),
              ('steps', ([
                  'Pick Height. Your number, with its plus or minus sign.',
                  'Feeder No. must match the lane the strip is really in.',
                  'Designator says which part you are editing. Check it first.'],),
               dict(at='l'))],
        narration=(
          "Pick height lives on the component, not on the machine. Open the job, "
          "step to the part you just measured, and check the designator at the "
          "top before you touch anything. Then type your number into Pick Height. "
          "While you are on this page, confirm the feeder number matches the lane "
          "the strip is physically sitting in. A correct height against the wrong "
          "lane number fails exactly like a wrong height.")),

   dict(kind='table', kicker='Module 7  ·  step 5',
        title='What a good pick looks like, and what each failure means',
        head=['What you see', 'What it is'],
        rows=[['Part lifts clean, stays on', 'Right. Move to the next lane.'],
              ['!Never picks at all', 'Too high, or the strip is rocking'],
              ['!Picks then drops in flight', 'Seal. Check the tip and the vacuum'],
              ['!Strip flexes as it touches', 'Too deep. Add back 0.2 and retest'],
              ['!Whole board offset', 'Origin, not height. See module 8.']],
        narration=(
          "Test it before you move on, and read the failure by its symptom. If it "
          "never picks at all, you are too high or the strip is rocking in the "
          "lane. If it picks and then drops the part in flight, that is a seal "
          "problem, so check the tip and the vacuum, not the height. If the strip "
          "visibly flexes as the tip lands, you are too deep: add two tenths back "
          "and test again. And if every part lands in the same wrong place, that "
          "is not pick height at all, that is the board origin, which is the next "
          "module.")),
 ]),

 M('m08', 'Teach the PCB origin', [
   dict(kind='shot', img=P('YY1_prepower_02_pcb_holder_origin_right.jpg'),
        kicker='Module 8  ·  step 1',
        title='Your deck, and the rail the board registers against',
        source=SRC_OWN,
        anns=[('inset', (0.012, 0.688, 0.235, 0.085),
               dict(at='tl', zoom=2.8, label='the ORIGIN rail', color=ACCENT)),
              ('note', ('Push the carrier against this rail every time. Same corner, same board, every run.',),
               dict(at='br', color=ACCENT, wide=True))],
        narration=(
          "This is your deck, photographed before power-on. The aluminium rail on "
          "the left is labelled origin, and it is the edge your carrier registers "
          "against. Push the carrier up to it the same way every single time. The "
          "whole point of teaching an origin is that the board lands in a known "
          "place, and that only holds if you load it identically on every run.")),

   dict(kind='live', vid=V('smQ1hNgxP1k'), start=28.0, avail=16.0,
        kicker='Module 8  ·  step 2',
        title='Drive the head until the camera sits on the corner',
        source=SRC_OR,
        narration=(
          "In Manual Test, drive the placement head until the down-looking camera "
          "is over the bottom left corner of the board. Use the slow setting as "
          "you get close. You are not aiming at the middle of a pad or at a "
          "fiducial, you are aiming at the corner of the board itself.")),

   dict(kind='shot', img=F('or_02_camera_corner'), trim=0.10,
        kicker='Module 8  ·  step 3',
        title='Put the crosshair exactly on the corner',
        source=SRC_OR,
        anns=[('note', ('Crosshair on the board corner. Not a pad, not a fiducial, not close enough.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Look at the down-looking camera and land the crosshair on the corner. "
          "Close enough is not a standard here. Every part in the job is placed "
          "relative to this one point, so an error of half a millimetre now is an "
          "error of half a millimetre on all thirty eight placements.")),

   dict(kind='shot', img=F('or_03_logical_coord'), trim=0.11,
        kicker='Module 8  ·  step 4',
        title='Now read the OTHER number: Logical Coordinate',
        source=SRC_OR,
        anns=[('mark', (0.462, 0.385, 0.308, 0.042, 1),
               dict(color=ACCENT, badge='br')),
              ('inset', (0.455, 0.378, 0.320, 0.055),
               dict(at='bl', zoom=2.0, label='X and Y: this is the origin',
                    color=ACCENT)),
              ('mark', (0.348, 0.465, 0.058, 0.035, 2),
               dict(color=ACCENT2, badge='tr')),
              ('steps', ([
                  'Logical Coordinate X and Y. Write both down.',
                  'The Z number is pick height. Not this job.'],), dict(at='l'))],
        narration=(
          "Same screen as module seven, different number. This time you want "
          "Logical Coordinate, the X and Y pair along the top. Write both down. "
          "The Z reading beside head one, the one you used for pick height, is "
          "not what you want here. One screen, two numbers, two completely "
          "different jobs.")),

   dict(kind='shot', img=F('or_05_updated'), trim=0.10,
        kicker='Module 8  ·  step 5',
        title='Type them into PCB Origin, and only PCB Origin',
        source=SRC_OR,
        anns=[('note', ('Back to PARAMETERS, password 2022. Replace PCB Origin X and Y with what you just read.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Go back into Parameters with the password, and replace PCB Origin X "
          "and Y with the two numbers you just read. Nothing else on that page "
          "changes. Save, then reload the board and step a single part to confirm "
          "it lands where you expect before you commit to a full run.")),
 ]),

 M('m09', 'Dry run, no paste', [
   dict(kind='card', kicker='Module 9  ·  why this module exists',
        title='The run that costs you nothing',
        lines=['No paste. No parts you cannot afford to lose.',
               'You are testing the numbers, not the board.',
               'Every fault below is cheaper to find now than at reflow.'],
        narration=(
          "Before any paste goes anywhere near a board, you do a dry run. No "
          "paste, nothing you cannot afford to throw away. You are not testing "
          "the board, you are testing the twelve pick heights and the origin you "
          "just taught. Everything that goes wrong here costs you a few minutes. "
          "The same faults found after reflow cost you a board.")),

   dict(kind='shot', img=F('pv_01_step_button'), trim=0.10,
        kicker='Module 9  ·  step 1',
        title='Load the job, press mount, then press STEP',
        source=SRC_PV,
        anns=[('note', ('STEP puts the machine in preview. It does one placement, then waits for you.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Load the job and press mount, but then press step instead of letting "
          "it run. Step puts the machine into preview mode, where it performs one "
          "placement and then stops and waits for you. That pause is the entire "
          "value of this module. You get to look at every single placement before "
          "the next one happens.")),

   dict(kind='shot', img=F('pv_02_cameras'),
        kicker='Module 9  ·  step 2',
        title='Two cameras, two different questions',
        source=SRC_PV,
        anns=[('mark', (0.172, 0.500, 0.332, 0.450, 1),
               dict(color=ACCENT, badge='tr')),
              ('mark', (0.583, 0.500, 0.357, 0.455, 2),
               dict(color=ACCENT2, badge='tr')),
              ('inset', (0.270, 0.660, 0.075, 0.120),
               dict(at='tl', zoom=3.2, label='the part, on the tip', color=ACCENT)),
              ('steps', ([
                  'UP-LOOKING: did it pick, and how is it rotated?',
                  'DOWN-LOOKING: where exactly is the board?'],), dict(at='l'))],
        narration=(
          "The two screens answer two different questions. The up-looking camera "
          "is looking at the underside of the nozzle, so it tells you whether a "
          "part actually got picked and how it is sitting on the tip. The X, Y "
          "and rotation it prints is the correction the machine is about to apply. "
          "The down-looking camera is looking at the board, and that is what tells "
          "it where the pads actually are. If the up-looking screen is empty, you "
          "have a pick problem, and you are back in module seven.")),

   dict(kind='live', vid=V('6zVQZAum8-o'), start=88.0, avail=20.0,
        kicker='Module 9  ·  step 3',
        title='One part at a time, until you trust it',
        source=SRC_PV,
        narration=(
          "Step through the board one part at a time. Watch where the tip goes "
          "down, not just whether the machine looks busy. You are checking three "
          "things on every placement: that it picked, that it went to the right "
          "pad, and that it let go. Only once you have stepped a full board "
          "without surprises do you let it run on its own.")),

   dict(kind='table', kicker='Module 9  ·  step 4',
        title='Read the failure by its symptom',
        head=['Symptom', 'Where to look'],
        rows=[['!Never picks', 'Pick height, or a rocking strip'],
              ['!Picks, drops in flight', 'Nozzle seal and vacuum'],
              ['!Lands beside the pad, one part', 'That part XY in the job file'],
              ['!Lands beside the pad, all parts', 'PCB origin. Module 8.'],
              ['!Rotated 90 degrees', 'Rotation in the job, not the machine'],
              ['+Picks, places, lets go', 'Correct. Next part.']],
        narration=(
          "This table is the one to have open at the bench. The symptom tells you "
          "which module to go back to. If it never picks, that is pick height. If "
          "it picks and drops, that is the nozzle seal. If one part lands beside "
          "its pad, that part's coordinates are wrong in the job file. If every "
          "part lands beside its pad by the same amount, that is the origin. And "
          "if something comes down rotated, that is the rotation field in the job, "
          "not anything you need to calibrate on the machine.")),
 ]),

 M('m10', 'Paste, place, reflow', [
   dict(kind='shot', img=G('g_paste_squeegee'), illustration=True,
        kicker='Module 10  ·  step 1',
        title='Paste first, then the machine, then heat',
        source=SRC_GEN,
        anns=[('note', ('One firm pass at a shallow angle. Going back over it smears the apertures.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "The order is paste, then placement, then heat. Clamp the board in "
          "the jig, lay the stencil so the apertures sit over the pads, and "
          "draw the squeegee across in one firm pass at a shallow angle. One "
          "pass. Going back over it a second time smears paste under the "
          "stencil and bridges the fine pitch pads, and the inertial unit is "
          "the part that will punish you for it.")),

   dict(kind='table', kicker='Module 10  ·  step 2',
        title='Sn42Bi58 is not ordinary paste',
        head=['', ''],
        rows=[['Melts at', '138 C'],
              ['Peak', '165 to 180 C'],
              ['Above 138 C for', 'under 60 seconds'],
              ['!T-962A stock profiles', 'peak 210 to 240 C'],
              ['!So a stock profile', 'will cook this paste']],
        tone=WARN,
        narration=(
          "Your paste is tin bismuth, and it is not ordinary paste. It melts at "
          "a hundred and thirty eight degrees, wants a peak between a hundred "
          "and sixty five and a hundred and eighty, and should spend under a "
          "minute above melting. Now look at the reflow oven: its stock "
          "profiles peak between two hundred and ten and two hundred and forty, "
          "because they are written for tin lead silver. Run a stock profile on "
          "this paste and you will cook it.")),

   dict(kind='shot', img=G('g_hotplate'), illustration=True,
        kicker='Module 10  ·  step 3',
        title='Use the hot plate for board one',
        source=SRC_GEN,
        anns=[('note', ('You can watch it. The moment the joints go shiny and pull in, it is done. Take it off.',),
               dict(at='br', color=GOOD, wide=True))],
        narration=(
          "For board one, use the hot plate instead of the oven. Not because "
          "the oven cannot do it, but because the hot plate lets you watch. You "
          "will see the paste go from dull grey to wet and shiny and pull the "
          "parts square onto their pads, all within a second or two. The moment "
          "that happens the joint is made and the board comes off the heat. An "
          "oven hides all of that behind a door and a profile you have not "
          "proved yet.")),

   dict(kind='shot', img=G('g_tweezers_check'), illustration=True,
        kicker='Module 10  ·  step 4',
        title='Top side by machine. The bottom side is soldered by hand.',
        source=SRC_GEN,
        anns=[('note', ('18 parts by machine on top. The 20 on the bottom are hand soldered, not a second machine pass.',),
               dict(at='bl', color=ACCENT, wide=True))],
        narration=(
          "Do the top side completely, reflow it, and inspect it before you "
          "turn the board over. Eighteen parts on the top, twenty on the "
          "bottom. A bridge or a tombstone is easy to fix while it is the only "
          "thing on the board and genuinely awkward once the other side is "
          "populated and the board will not sit flat. And then stop, because "
          "the bottom side does not go back through the machine. Both sides "
          "use the same hundred and thirty eight degree alloy, so reflowing "
          "side two would re-melt side one with the board inverted. Those "
          "twenty parts are soldered by hand.")),
 ]),
]


def rewrap(path, width=68):
    """The engine wraps at 54 characters, which was right for a 1280 canvas.
    At 1920 that produces three-line cues that climb out of the reserved
    bottom bar and over the picture. Two lines is the hard ceiling here."""
    import textwrap
    out, block = [], []
    for ln in io.open(path, encoding='utf-8').read().split(chr(10)):
        if ln.strip() == '':
            if len(block) > 2:
                txt = ' '.join(x.strip() for x in block[2:])
                block = block[:2] + textwrap.wrap(txt, width)[:2]
            out.extend(block + [''])
            block = []
        else:
            block.append(ln)
    io.open(path, 'w', encoding='utf-8').write(chr(10).join(out))


# ======================================================================= main
def main():
    want = [a for a in sys.argv[1:] if a.startswith('m')]
    mods = [m for m in MODULES if not want or m['id'] in want]
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    built = []

    for mod in mods:
        print('\n==', mod['id'], mod['title'])
        parts, timeline, t = [], [], 0.0
        for step in mod['steps']:
            print('  -', step['id'])
            audio = E.narrate(step)
            secs = E.duration(audio) + 0.45      # a beat after each sentence
            vis = build_visual(step, secs, step['id'])
            seg = os.path.join(WORK, step['id'] + '_av.mp4')
            E.run([FFMPEG, '-y', '-v', 'error', '-i', vis, '-i', audio,
                   '-filter_complex',
                   f'[1:a]apad=pad_dur=0.45,aresample=48000[a]',
                   '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                   '-c:a', 'aac', '-b:a', '160k', '-shortest', seg])
            parts.append(seg)
            timeline.append((step, t, secs))
            t += secs

        lst = os.path.join(WORK, mod['id'] + '.txt')
        io.open(lst, 'w', encoding='utf-8').write(
            chr(10).join("file '%s'" % p.replace('\\', '/') for p in parts))
        raw = os.path.join(WORK, mod['id'] + '_raw.mp4')
        E.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
               '-i', lst, '-c', 'copy', raw])

        sub = os.path.join(WORK, mod['id'] + '.srt')
        E.srt(timeline, sub)
        rewrap(sub)
        name = mod['id'] + '_' + mod['title'].lower().replace(',', '') \
            .replace(' ', '_') + '.mp4'
        final = os.path.join(OUT, name)
        # ffmpeg converts SRT to ASS with PlayResY=288, so libass scales every
        # size here by 1080/288 = 3.75. Fontsize 12 lands at ~45px, which is a
        # normal subtitle on a 1080 canvas; 22 rendered at 82px and covered the
        # picture. MarginV 9 keeps two lines inside the reserved bottom bar.
        style = ("FontName=Arial,Fontsize=12,Bold=1,PrimaryColour=&H00FFFFFF,"
                 "OutlineColour=&H00101418,BorderStyle=1,Outline=1,Shadow=0,"
                 "MarginV=9,Alignment=2")
        E.run([FFMPEG, '-y', '-v', 'error', '-i', raw, '-vf',
               "subtitles='%s':force_style='%s'"
               % (sub.replace('\\', '/').replace(':', r'\:'), style),
               '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
               '-c:a', 'copy', final])
        built.append(final)
        print('   ->', os.path.basename(final), f'{t:.1f}s')

    # Only re-cut the full course when every module is present, otherwise a
    # partial rebuild silently overwrites the complete film with two modules.
    allm = [os.path.join(OUT, m['id'] + '_' + m['title'].lower().replace(',', '')
                         .replace(' ', '_') + '.mp4') for m in MODULES]
    if all(os.path.exists(p) for p in allm):
        built = allm
    if len(built) > 1:
        lst = os.path.join(WORK, 'full.txt')
        io.open(lst, 'w', encoding='utf-8').write(
            chr(10).join("file '%s'" % p.replace('\\', '/') for p in built))
        full = os.path.join(OUT, 'YY1_course_v2.mp4')
        E.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
               '-i', lst, '-c', 'copy', full])
        print('\nfull course ->', full, f'{E.duration(full):.1f}s')


if __name__ == '__main__':
    main()
