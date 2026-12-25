"""The pick-height diagram: a dimensioned section plus the arithmetic.

This is the one figure that has to be a drawing rather than a render. The
subject is a chain of vertical distances and a formula, and OpenSCAD cannot
draw a dimension line or a number.

HONESTY NOTE ON SCALE: the vertical axis is BROKEN. The 20.00 mm datum and a
1.10 mm tape cannot share a true scale and both stay legible, so the detail at
the bottom is drawn large and the gap is marked with a break symbol. The break
is labelled on the drawing itself. Horizontal proportions within the detail
are true.

Sources
  datum 20.00 mm          Parameters, Nozzle Height Datum, serial 249
  reading 19.0-21.0 mm    operator course 5.4 step 4
  formula                 datum - reading.  NO clearance term.
  clearance                 REMOVED 15 Dec 2026 - see the note below.

CORRECTION, 15 Dec 2026
  This figure carried a 0.25 mm standoff: 'pick = 20.00 - reading - 0.25',
  sourced from operator course 5.4 and BENCH_PACK sheet 1. NeoDen's service
  department answered this directly on 7 Dec 2026: the nozzle is meant to
  reach the part - just touching, or pressing down a little - and there is
  no intended gap. The prose carrying that standoff was superseded with
  dated banners on 9 Dec 2026 (BENCH_PACK.md:26, COMPLETE_GUIDE.md:375,
  SETUP_MAP.md:157, FILM.md:154, HANDOFF and TUTORIAL), but THIS DRAWING
  was never regenerated, so the superseded arithmetic survived in print and
  was still being fed to make_bench_video.py and make_tutorial.py. Every
  feeder it was used on was set 0.25 mm too deep.
  (Direction corrected 24 Dec 2026: -0.75 instead of -0.50 travels 20.75, so it presses 0.25 mm too DEEP, not high.) A dated banner cannot be added to a PNG by editing a markdown
  file, which is how the correction reached the prose and missed the
  picture.

  The old render is kept as renders/fig_pick_height.png (superseded).
  This source now writes the corrected figure.
  CN100 1.8 / 1.0 mm      YY1 manual 4.5.1
  tape 1.10, pocket 0.80  EIA-481 8 mm paper carrier
  0805 2.00 x 1.25 x 0.45 EIA nominal
"""
import io, os, sys

W, H = 1680, 1020
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/fig_pick_height.svg'

INK   = '#1b2430'
MUTED = '#5d6b7a'
RULE  = '#9aa7b4'
TRAY  = '#9fa8b4'
TAPE  = '#d8c187'
PART  = '#23262b'
NOZ   = '#6b7580'
HILITE= '#d9541f'
PAPER = '#f7f6f2'
BOX   = '#eceae4'

s = []
a = s.append


def txt(x, y, t, size=20, fill=INK, anchor='start', weight='400',
        family='DejaVu Sans, Segoe UI, sans-serif', style='normal'):
    a(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
      f'text-anchor="{anchor}" font-weight="{weight}" font-family="{family}" '
      f'font-style="{style}">{t}</text>')


def line(x1, y1, x2, y2, stroke=INK, w=2, dash=None, cap='butt'):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
      f'stroke-width="{w}" stroke-linecap="{cap}"{d}/>')


def rect(x, y, w_, h_, fill, stroke=None, sw=1.5, rx=0):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    a(f'<rect x="{x}" y="{y}" width="{w_}" height="{h_}" fill="{fill}" rx="{rx}"{st}/>')


def dim_v(x, y1, y2, label, side='right', colour=INK, tick=9):
    """A vertical dimension with arrowheads and a label."""
    line(x, y1, x, y2, colour, 2)
    for y in (y1, y2):
        line(x - tick, y, x + tick, y, colour, 2)
    ty = (y1 + y2) / 2
    if side == 'right':
        txt(x + 16, ty + 7, label, 21, colour, 'start', '600')
    else:
        txt(x - 16, ty + 7, label, 21, colour, 'end', '600')


# ----------------------------------------------------------------- canvas
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
  f'viewBox="0 0 {W} {H}">')
rect(0, 0, W, H, PAPER)

txt(60, 76, 'Pick height', 46, INK, 'start', '700')
txt(60, 112, 'The one number that decides whether the run works. '
             'It is measured, never guessed.', 23, MUTED)
line(60, 134, W - 60, 134, RULE, 2)

# ============================================================ LEFT: section
# Screen y grows DOWNWARD, so "above" means a smaller y. Build the stack from
# the tape's top face and derive everything else, rather than guessing offsets:
# that is what put the part above the tape in the first draft.
LX = 250              # centre of the nozzle
MM = 44.0             # pixels per mm, DETAIL ONLY
TAPE_TOP = 612.0
LANE_FLOOR  = TAPE_TOP + 1.10 * MM     # tape is 1.10 thick
POCKET_FL   = TAPE_TOP + 0.80 * MM     # pocket is 0.80 deep
PART_TOP    = POCKET_FL - 0.45 * MM    # 0805 is 0.45 high, sat on the floor
NOZ_BOT     = PART_TOP                 # contact

txt(60, 180, 'WHAT YOU ARE MEASURING', 19, MUTED, 'start', '700')

# --- the datum, with a broken axis below it
DATUM_Y = 232
line(70, DATUM_Y, 520, DATUM_Y, INK, 3)
txt(70, DATUM_Y - 14, 'NOZZLE HEIGHT DATUM  20.00 mm', 21, INK, 'start', '700')
txt(70, DATUM_Y + 26, 'fixed in Parameters. The machine never measures it.',
    18, MUTED)

BRK = 318
a(f'<path d="M 70 {BRK} q 56 -16 112 0 q 56 16 112 0 q 56 -16 112 0 '
  f'q 56 16 112 0" fill="none" stroke="{RULE}" stroke-width="2.5"/>')
txt(70, BRK + 34, 'axis broken here', 17, MUTED, 'start', '400', style='italic')

# --- tray body
rect(70, LANE_FLOOR, 400, 96, TRAY, '#78828f', 1.5)
txt(84, LANE_FLOOR + 38, 'printed tray, lane floor', 18, '#3e4752')

# --- tape either side of the pocket, plus the pocket's two walls
rect(70, TAPE_TOP, (LX - 52) - 70, 1.10 * MM, TAPE, '#a98f4e', 1.5)
rect(LX + 52, TAPE_TOP, 470 - (LX + 52), 1.10 * MM, TAPE, '#a98f4e', 1.5)
rect(LX - 52, POCKET_FL, 104, LANE_FLOOR - POCKET_FL, TAPE, '#a98f4e', 1.5)
txt(352, TAPE_TOP - 16, '8 mm tape, 1.10 thick', 18, '#7a6734')
txt(352, POCKET_FL + 30, 'pocket 0.80 deep', 17, '#7a6734')

# --- the 0805 part, sitting on the pocket floor
rect(LX - 44, PART_TOP, 88, 0.45 * MM, PART)
txt(LX + 58, PART_TOP + 14, '0805, 0.45 high', 18, '#3e4752')

# --- the nozzle, tip just touching the part
NOZ_W, BORE_W = 1.80 * MM, 1.00 * MM
rect(LX - NOZ_W / 2, NOZ_BOT - 196, NOZ_W, 196, NOZ, '#4a5460', 1.5)
rect(LX - BORE_W / 2, NOZ_BOT - 196, BORE_W, 196, PAPER, '#4a5460', 1.2)
txt(LX + NOZ_W / 2 + 18, NOZ_BOT - 170, 'CN100', 20, INK, 'start', '700')
txt(LX + NOZ_W / 2 + 18, NOZ_BOT - 146, '1.8 outer, 1.0 bore', 17, MUTED)

# --- contact call-out
a(f'<circle cx="{LX}" cy="{NOZ_BOT}" r="14" fill="none" stroke="{HILITE}" '
  f'stroke-width="3"/>')
line(LX - 14, NOZ_BOT, LX - 96, NOZ_BOT - 62, HILITE, 2.5)
# Anchored 'start' from the left margin, not 'end' at the nozzle. An
# end-anchored label grows leftward and silently walks off the canvas when
# the renderer's font is a shade wider than the one it was tuned against -
# which is exactly what clipped 'JUST' to 'UST' on 15 Dec 2026.
txt(60, NOZ_BOT - 70, 'lower until it', 20, HILITE, 'start', '700')
txt(60, NOZ_BOT - 46, 'JUST touches,', 20, HILITE, 'start', '700')
txt(60, NOZ_BOT - 22, 'then read Z', 19, MUTED, 'start')

# --- the reading dimension: datum down to the contact point
dim_v(520, DATUM_Y, NOZ_BOT, 'reading', 'right', INK)
txt(536, (DATUM_Y + NOZ_BOT) / 2 + 34, '19.0 to 21.0', 19, MUTED)

# ========================================================== RIGHT: the maths
RX = 740
txt(RX, 180, 'THE ARITHMETIC', 19, MUTED, 'start', '700')

rect(RX, 205, W - RX - 60, 108, BOX, '#d8d4cb', 1.5, rx=10)
txt(RX + 28, 252, 'pick height  =  20.00  −  reading',
    30, INK, 'start', '700')
txt(RX + 42, 288, 'datum', 16, MUTED, 'middle')
txt(RX + 258, 288, 'what you read', 16, MUTED, 'middle')
txt(RX + 436, 288, 'and nothing else', 16, HILITE, 'middle')

txt(RX, 364, 'WORKED, FOR THREE READINGS', 19, MUTED, 'start', '700')
rows = [
    ('19.50', '20.00 − 19.50', '+0.50', False),
    ('20.00', '20.00 − 20.00', ' 0.00', False),
    ('20.50', '20.00 − 20.50', '−0.50', True),
]
y = 400
txt(RX + 8, y, 'reading', 17, MUTED, 'start', '700')
txt(RX + 150, y, 'working', 17, MUTED, 'start', '700')
# Pulled in from W-80 on 15 Dec 2026. The comic panel shows this figure
# with object-fit: cover at a 1.5556 aspect, which crops ~2.8% off each
# side; a column right-aligned at W-80 lost its last digit, turning -0.50
# into something a reader could take for -0.5 or -0.0. Numbers that decide
# a machine setting do not go within a hair of a margin.
txt(W - 150, y, 'enter this', 17, MUTED, 'end', '700')
y += 14
for rd, wk, res, neg in rows:
    line(RX, y, W - 60, y, RULE, 1.2)
    y += 44
    txt(RX + 8, y, rd, 24, INK, 'start', '600')
    txt(RX + 150, y, wk, 22, MUTED)
    txt(W - 150, y, res, 26, HILITE if neg else INK, 'end', '700')
    y += 14
line(RX, y, W - 60, y, RULE, 1.2)

# the warning
y += 46
rect(RX, y, W - RX - 60, 132, '#fdf0e8', HILITE, 2, rx=10)
txt(RX + 26, y + 42, 'KEEP THE SIGN YOU GET. PLUS OR MINUS.', 24, HILITE, 'start', '700')
txt(RX + 26, y + 76, 'A minus looks wrong the first time. The instinct is to zero', 20, INK)
txt(RX + 26, y + 102, 'the field — which stops the nozzle short of the part.', 20, INK)

# place height
y += 176
txt(RX, y, 'PLACE HEIGHT, SAME METHOD OVER A BARE BOARD', 19, MUTED, 'start', '700')
y += 16
rect(RX, y, W - RX - 60, 76, BOX, '#d8d4cb', 1.5, rx=10)
txt(RX + 28, y + 48, 'place height = 20.00 − reading + part thickness',
    22, INK, 'start', '600')

# ------------------------------------------------------------------ footer
txt(60, H - 94, 'NINE FEEDERS FOR THE TOP FILE. TWELVE IF YOU RUN BOTH SIDES.',
    21, INK, 'start', '700')
txt(60, H - 70,
    'YY1_TOP.csv picks from 1, 2, 53, 55, 56, 58, 59, 60, 61.  '
    'YY1_BOTTOM_1ST.csv adds 3, 57, 62.', 19, MUTED)
txt(60, H - 48,
    'Same tray does not mean same number: a 0.1 mm bow across a printed '
    'plate is a 0.1 mm error. Write each one on Sheet 1.', 19, MUTED)
txt(60, H - 30,
    'Scale note: the vertical axis is broken between the datum and the detail. '
    'The detail is drawn at 44 px/mm; the gap is not to scale.',
    17, MUTED, 'start', '400', style='italic')
txt(W - 60, H - 30, 'ESP-FLY / NeoDen YY1 serial 249', 17, MUTED, 'end')

a('</svg>')

os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(s))
print('wrote', OUT)
