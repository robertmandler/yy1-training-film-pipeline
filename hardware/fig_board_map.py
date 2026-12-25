"""The ESP-FLY board, both sides, drawn from the project's own files.

Robert, 2026-12-10: "you must visually show me what is going to be done to
build the esp-fly board." The do-along opened by asking him to clear a deck
without ever showing him the thing he was building. This is that picture,
and nothing in it is drawn from imagination.

WHERE EVERY NUMBER COMES FROM
  outline      gerbers/imu-plus-motor-driver-2-edge_cuts.gbr, plotted as the
               real contour, not a bounding box. 17.750 x 21.000 mm.
  positions    the designer's own CPL (the JLCPCB PickandPlace file), which
               carries a Layer column, so top and bottom are not guessed.
  body sizes   EIA / JEDEC nominals for 0805, SOD-323, SOT-23 and QFN-24.

HANDEDNESS, WHICH IS THE EASY THING TO GET WRONG HERE
  A bottom-side drawing is only useful if it matches what you see when you
  turn the board over, and a mirrored one would send someone to solder a
  diode the wrong way round. The direction was not assumed. It was derived
  by comparing the designer's CPL against YY1_BOTTOM.csv for four parts:

      R1   design -1.516  ->  YY1 10.39        HL1  design  5.855 -> 3.02
      C1   design -0.746  ->  YY1  9.62        Q1   design -1.554 -> 10.43

  dX of -1.516 -> 5.855 is +7.371 in the design frame and -7.37 in the YY1
  frame: slope -1. X is mirrored, Y is not. Doing the same on the top side
  gives slope +1 on both axes. So the machine's bottom file is written as
  the machine sees the FLIPPED board, and the bottom panel here is drawn
  that way too: this is the view you get when you turn the board over.
"""
import io, os, re, csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HW = os.path.dirname(os.path.abspath(__file__))
# 2026-12-10: inverted to the film's dark ground. Robert: "no slides
# or drawings if you can help it". A near-white figure CONTAINed into a
# dark 1080p frame reads as a slide pasted into the film no matter how
# good the drawing is. The names keep their roles - INK is still what
# text is drawn in, PAPER still the ground - so only the two values
# swap. MUTED moves to the film's own DIM, because #5d6b7a was chosen
# against white and goes nearly invisible on #0d1014.
INK, MUTED, PAPER = '#f2f4f6', '#9aa3ad', '#0d1014'
COPPER, EDGE = '#3f9b6f', '#8e9aa6'
SYM, POLAR, KEYED, THRU = '#9aa7b4', '#d9541f', '#2f6aa8', '#7b4fa8'

# body w, h in mm, and how the part can go wrong
PKG = {
    'FRC0805F1002TS':     (2.00, 1.25, SYM),
    'CL21B104KBCNNNC':    (2.00, 1.25, SYM),
    'CC0805KRX7R9BB103':  (2.00, 1.25, SYM),
    '0805W8F2000T5E':     (2.00, 1.25, SYM),
    'CRCW0805100RFKEA':   (2.00, 1.25, SYM),
    'RMS10FT1500':        (2.00, 1.25, SYM),
    '1N4148WS-7-F':       (1.70, 1.25, POLAR),
    'TZ-P2-0805RTCS2-0.8T': (2.00, 1.25, POLAR),
    'TZ-P2-0805WYCS2-0.8T': (2.00, 1.25, POLAR),
    'ORH-G35A':           (2.00, 1.25, POLAR),
    'MPU-6050':           (4.00, 4.00, POLAR),
    'KSI2300DS-T1-GE3':   (2.90, 1.30, KEYED),
}
# J1 is through-hole and absent from both YY1 files. Body drawn at the
# 2 mm-pitch PH nominal footprint and labelled, not measured off a part.
J1_BODY = (7.80, 4.50)


def outline():
    s = io.open(os.path.join(HW, 'gerbers',
                'imu-plus-motor-driver-2-edge_cuts.gbr'),
                encoding='utf-8', errors='replace').read()
    segs, cur = [], []
    for line in s.splitlines():
        m = re.match(r'^X(-?\d+)Y(-?\d+)D0([12])\*$', line.strip())
        if not m:
            continue
        x, y, d = int(m.group(1))/1e6, int(m.group(2))/1e6, m.group(3)
        if d == '2':
            if len(cur) > 1:
                segs.append(cur)
            cur = [(x, y)]
        else:
            cur.append((x, y))
    if len(cur) > 1:
        segs.append(cur)
    return segs


def designer_cpl():
    rows = []
    p = os.path.join(HW, 'maximagination-imu-plus-motor-driver-esp-fly-'
                         'drone-PickandPlace-Versionee21d38d-JLCPCB.csv')
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        rows.append((r['Designator'].strip('"'), r['Layer'].strip('"'),
                     float(r['Rotation']),
                     float(r['Mid X'].strip('"').replace('mm', '')),
                     float(r['Mid Y'].strip('"').replace('mm', ''))))
    return rows


def bom():
    p = os.path.join(HW, 'maximagination-imu-plus-motor-driver-2-BOM-'
                         'V2025-03-29T150502246Z-JLCPCB.csv')
    out = {}
    for r in csv.reader(io.open(p, encoding='utf-8-sig')):
        if len(r) < 2 or not r[0].strip():
            continue
        pn = r[0].strip().strip('"')
        for d in r[1].strip().strip('"').split(','):
            d = d.strip()
            if d:
                out[d] = pn
    return out


GX, GY = 2.238, -2.645      # gerber origin -> designer CPL origin
HALF_X, HALF_Y = 8.875, 10.500   # board half-size; YY1 frame is 0..17.75 x 0..21


def to_frame(x, y, mirror):
    """Designer-CPL millimetres -> the YY1 frame the operator's files use."""
    return ((-x if mirror else x) + HALF_X, y + HALF_Y)


def panel(ax, side, mirror, title, sub):
    segs, rows, pn = outline(), designer_cpl(), bom()
    for seg in segs:
        pts = [to_frame(px + GX, py + GY, mirror) for px, py in seg]
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=EDGE, lw=1.7, solid_capstyle='round', zorder=3)
    n = 0
    for des, layer, rot, x, y in rows:
        if layer != side:
            continue
        n += 1
        thru = (des == 'J1')
        w, h, col = (J1_BODY[0], J1_BODY[1], THRU) if thru else PKG[pn[des]]
        fx, fy = to_frame(x, y, mirror)
        r = (180.0 - rot) if mirror else rot
        # J1 is drawn as an outline, not a filled block. Its body size is a
        # nominal for a 2 mm-pitch PH shell, not something measured off the
        # part, and a solid box would both overstate that and hide the two
        # capacitors it sits next to.
        ax.add_patch(Rectangle((-w / 2.0, -h / 2.0), w, h, angle=r,
                               rotation_point='center',
                               facecolor='none' if thru else col,
                               edgecolor=THRU if thru else 'none',
                               lw=1.8 if thru else 0,
                               linestyle=(0, (4, 2)) if thru else '-',
                               alpha=0.95, zorder=5 if thru else 4,
                               transform=(matplotlib.transforms.Affine2D()
                                          .translate(fx, fy) + ax.transData)))
        # Only the two parts a first-time builder has to find by name are
        # labelled. Thirty-nine designators are unreadable at video size and
        # collided with each other on the crowded bottom side.
        if des in ('U1', 'J1'):
            ax.text(fx, fy + max(w, h) / 2.0 + 0.45, des, ha='center',
                    va='bottom', color=INK, fontsize=12,
                    fontweight='bold', family=FAM, zorder=6)
    ax.set_xlim(-1.2, 18.95)
    ax.set_ylim(-1.2, 22.2)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title, color=INK, fontsize=16.5, fontweight='bold',
                 family=FAM, pad=20)
    ax.text(8.875, -0.9, sub, ha='center', va='top', color=MUTED,
            fontsize=12.5, family=FAM)
    return n


FAM = ['DejaVu Sans', 'Segoe UI', 'sans-serif']

if __name__ == '__main__':
    import matplotlib.transforms
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 9.2), dpi=100)
    fig.patch.set_facecolor(PAPER)
    for a in axes:
        a.set_facecolor(PAPER)
    # 19 Dec 2026: these four strings carried the top-side-only rule and
    # contradicted the panel's own caption once the script was corrected.
    # The machine can place all 38; J1 is the only part that cannot be
    # machine placed, because it is through-hole. Which side runs first
    # is a question about paste, and it is answered in part nine, not here.
    nt = panel(axes[0], 'Top', False, 'TOP  -  18 parts, all machine placed',
               'Placed by the YY1, then reflowed')
    nb = panel(axes[1], 'Bottom', True, 'BOTTOM  -  20 parts, plus the J1 connector',
               'The machine can place the 20.  J1 is yours.  Drawn flipped')
    # SUPTITLE REMOVED 2026-12-10. See the safe-band note below. It sat at
    # y=0.975, which lands about 27 px from the top of the video frame, under
    # Chrome's header backdrop, and Shot.jsx's 4 % push-in walked it off the
    # top edge over the scene. It also duplicated the scene title the Chrome
    # already prints ('Your board: 18 by machine, 21 by hand.'), so it is not
    # replaced, just gone. The dimensions it carried are in the narration.
    leg = [Line2D([], [], marker='s', ls='', ms=12, mfc=SYM, mec='none',
                  label='symmetric  -  cannot go in wrong'),
           Line2D([], [], marker='s', ls='', ms=12, mfc=POLAR, mec='none',
                  label='can go in backwards and still look right'),
           Line2D([], [], marker='s', ls='', ms=12, mfc=KEYED, mec='none',
                  label='keyed  -  will not sit flat if turned'),
           Line2D([], [], marker='s', ls='', ms=12, mfc=THRU, mec='none',
                  label='through-hole  -  no machine can place it')]
    fig.legend(handles=leg, loc='lower center', ncol=2, frameon=False,
               fontsize=13.5, labelcolor=INK, handletextpad=0.6,
               columnspacing=2.4, bbox_to_anchor=(0.5, 0.26))
    # THE SAFE BAND, 2026-12-10. Do not widen this back out.
    #
    # This figure is placed by Shot.jsx with contain=True. Its aspect (1.58)
    # is below the frame's 1.78, so it is fitted by HEIGHT: figure y maps
    # straight onto frame y, 0..1080, letterboxed left and right.
    #
    # Chrome then draws on top of it:
    #     header backdrop   frame y   62 .. 272
    #     BottomScrim       frame y  820 .. 1080   (the subtitles live here)
    #
    # and Shot.jsx scales the picture 1.04 about its centre across the scene
    # while shifting it up 6 px, which pushes the top content a further ~22 px
    # up and the bottom content ~22 px down by the last frame. Allowing for
    # that, content must stay inside frame y 300..803, i.e. figure y 0.26 and
    # 0.72. Hence top=0.66 (the panel titles carry pad=20, which reaches
    # another ~0.05 above the axes) and a legend anchored at 0.26 rather than
    # 0.012.
    #
    # What this cost: the boards are smaller than they were. That is the right
    # trade. At top=0.86/bottom=0.12 the boards were big and the colour legend
    # was underneath the subtitle band, unreadable - and the narration spends
    # forty seconds walking that exact legend ('Grey is a resistor... Orange
    # goes in backwards and still looks perfect'). A big picture with an
    # unreadable key is a broken scene, not a generous one.
    # bottom raised 0.34 -> 0.42 after looking at a rendered frame: the
    # per-panel caption ('18 parts, placed by the YY1...') is drawn inside
    # the axes at data y=-0.9, so squeezing the axes pushed it down onto
    # the legend's first row. Arithmetic said they cleared; the frame said
    # they did not. Look at the frame.
    fig.subplots_adjust(top=0.66, bottom=0.42, wspace=0.02)
    out = os.path.join('renders', 'fig_board_map.png')
    fig.savefig(out, facecolor=PAPER)
    print('wrote %s   top=%d bottom=%d' % (out, nt, nb))
