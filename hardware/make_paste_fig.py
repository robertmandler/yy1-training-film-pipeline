"""The temperature figure for the first solder paste step.

WHY THIS EXISTS
The step whose narration says "Step forty five. Get the solder paste out of
the fridge" carried `g_print_bed.png`: a generated photograph of gloved
hands lifting a 3D PRINTER BUILD PLATE with printed feeder trays on it. A
different job, a different chapter, and the trays in it are black with
square pockets rather than the cyan ridged ones on the bench. Robert spotted
it from the screen.

WHY NOT JUST FIND A BETTER PHOTOGRAPH
There isn't one. No document in this project records what the paste is
packaged in - jar, syringe, tub - only the alloy. Drawing a container would
be inventing, which is the same fault as the picture being replaced, and
this project already stamps generated imagery ILLUSTRATION because it cannot
be trusted as evidence.

So the figure carries the one thing that step is really about, and every
number in it is quoted from COMPLETE_GUIDE.md rather than recalled:

    line  18   Sn42Bi58 melts at 138 C, not 217 C
    line 584   Peak 165 to 180 C
    line 585   Time above 138 C: under 60 seconds
    line 587   The T-962A's stock profiles peak at about 210 C and 240 C

That last one is why this matters at the bench and not just on screen: the
oven's own factory presets run 30 to 60 C past the point where this board's
parts are in trouble, and they are the presets a person reaches for.

Styled from film/src/theme.js so it sits in the cut without looking bolted
on.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HW = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HW, 'media', 'gen', 'g_paste_thermal.png')

# film/src/theme.js
INK = '#0d1014'
INK_2 = '#161b21'
PAPER = '#f2f4f6'
DIM = '#9aa3ad'
ACCENT = '#ff6b35'
ACCENT2 = '#4cc9f0'
GOOD = '#2ecc71'
WARN = '#ff3b47'
MUTED = '#6b7681'
FONT = ['Segoe UI Variable Display', 'Segoe UI', 'DejaVu Sans']

T_MIN, T_MAX = 100, 260
BAR_Y, BAR_H = 0.0, 1.0


def main():
    plt.rcParams['font.family'] = FONT
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor(INK)
    ax = fig.add_axes([0.07, 0.30, 0.86, 0.26])
    ax.set_facecolor(INK)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_yticks([])
    ax.set_xlim(T_MIN, T_MAX)
    ax.set_ylim(-0.2, 1.4)

    # the scale itself
    ax.add_patch(Rectangle((T_MIN, BAR_Y), T_MAX - T_MIN, BAR_H,
                           facecolor=INK_2, edgecolor='none'))
    # the working window, 165 to 180
    ax.add_patch(Rectangle((165, BAR_Y), 15, BAR_H,
                           facecolor=GOOD, alpha=0.90, edgecolor='none'))

    def mark(t, label, sub, colour, up=True, weight='bold'):
        ax.plot([t, t], [BAR_Y - 0.12, BAR_H + 0.12], color=colour, lw=3,
                solid_capstyle='butt', zorder=5)
        y = BAR_H + 0.26 if up else BAR_Y - 0.26
        va = 'bottom' if up else 'top'
        ax.text(t, y, label, color=colour, fontsize=23, fontweight=weight,
                ha='center', va=va)
        ax.text(t, y + (0.20 if up else -0.20), sub, color=DIM, fontsize=16,
                ha='center', va=va)

    mark(138, '138 C', 'Sn42Bi58 melts. Your paste.', ACCENT, up=True)
    mark(217, '217 C', 'SAC305 melts. Not your paste.', WARN, up=True)
    mark(210, '210 C', 'T-962A stock profile', MUTED, up=False,
         weight='normal')
    mark(240, '240 C', 'T-962A stock profile', MUTED, up=False,
         weight='normal')

    ax.text(172.5, BAR_H + 0.26, '165 - 180 C', color=GOOD, fontsize=23,
            fontweight='bold', ha='center', va='bottom')
    ax.text(172.5, BAR_H + 0.46, 'reflow peak, under 60 s above 138 C',
            color=DIM, fontsize=16, ha='center', va='bottom')

    for t in range(T_MIN, T_MAX + 1, 20):
        ax.text(t, BAR_Y - 0.72, str(t) + (' C' if t == T_MAX else ''),
                color=MUTED, fontsize=14, ha='center', va='top')
    ax.tick_params(bottom=False, labelbottom=False)

    fig.text(0.07, 0.80, 'Your paste is Sn42Bi58.',
             color=PAPER, fontsize=58, fontweight='bold', va='top')
    fig.text(0.07, 0.715, 'It melts at 138 C, not 217 C.',
             color=ACCENT, fontsize=58, fontweight='bold', va='top')
    fig.text(0.07, 0.635,
             'Every reflow instruction you will find online is written for '
             '217 C paste.',
             color=DIM, fontsize=26, va='top')
    fig.text(0.07, 0.175,
             'The oven’s own factory presets peak 30 to 60 C past the '
             'point this board is in trouble.',
             color=PAPER, fontsize=26, va='top')
    fig.text(0.07, 0.085, 'Source: COMPLETE_GUIDE.md, lines 18, 584, 585, 587',
             color=MUTED, fontsize=18, va='top')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, facecolor=INK)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
