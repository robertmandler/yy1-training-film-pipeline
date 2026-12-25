"""The solder temperature ladder for side two of the ESP-FLY board.

Part 9 tells the operator to hand-solder twenty parts onto a board whose
OTHER side is held on by a 138 C alloy. Until this figure existed, no
document in the project said what to solder side two WITH. That is not a
detail here: the choice of wire decides whether side one survives, and one
combination produces a joint that lets go below the temperature of a hot
car.

Sources
  95.3 +/- 0.5 C   Bi-Pb-Sn ternary eutectic, NIST, as cited in JLCPCB's
                   low-temperature Sn-Bi guide. This is what you get if
                   LEAD-bearing wire mixes into the bismuth joints.
  138 C            Sn42/Bi58 eutectic - the alloy holding side one on.
                   Established throughout this project; see COMPLETE_GUIDE.
  183 C            Sn63/Pb37 eutectic. Standard leaded wire.
  217 C            SAC305 (Sn96.5/Ag3.0/Cu0.5) liquidus, nominal.

HONESTY NOTE ON SCALE: the axis is linear and unbroken from 80 to 240 C, so
the gaps between the bands are true. Nothing here is exaggerated for effect
- the 95 C band really does sit below the 138 C one, which is the whole
point of the drawing.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# 2026-12-10: inverted to the film's dark ground. Robert: "no slides
# or drawings if you can help it". A near-white figure CONTAINed into a
# dark 1080p frame reads as a slide pasted into the film no matter how
# good the drawing is. The names keep their roles - INK is still what
# text is drawn in, PAPER still the ground - so only the two values
# swap. MUTED moves to the film's own DIM, because #5d6b7a was chosen
# against white and goes nearly invisible on #0d1014.
INK, MUTED, PAPER = '#f2f4f6', '#9aa3ad', '#0d1014'
BAD, WARN_, OK, GREY = '#c62828', '#d9541f', '#2e7d32', '#9aa7b4'
FAM = ['DejaVu Sans', 'Segoe UI', 'sans-serif']

BANDS = [
    (95,  'Tin + lead + bismuth, mixed', 'If leaded wire reaches the side one\njoints you get a joint that lets go here.', BAD,   'never'),
    (138, 'SIDE ONE IS HELD ON AT THIS LINE', 'Sn42/Bi58. Every part the machine\nplaced is holding at 138 C.',           WARN_, 'the limit'),
    (183, 'Sn63/Pb37 wire', 'Lowest common wire. Keep it off side one.',                                                  OK,    'workable'),
    (217, 'SAC305 lead-free wire', 'Nearly 80 C above side one.\nDo not reach for this spool.',                            GREY,  'avoid'),
]

fig, ax = plt.subplots(figsize=(14, 10), dpi=100)
fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
ax.set_xlim(0, 10); ax.set_ylim(72, 268); ax.axis('off')

ax.plot([1.15, 1.15], [76, 232], color=INK, lw=2.4, zorder=2)
for t in range(80, 241, 20):
    ax.plot([1.0, 1.15], [t, t], color=MUTED, lw=1.4, zorder=2)
    ax.text(0.88, t, '%d' % t, ha='right', va='center', color=MUTED,
            fontsize=15, family=FAM)
ax.text(0.88, 248, 'deg C', ha='right', va='center', color=MUTED,
        fontsize=14, family=FAM, style='italic')

for temp, title, body, col, tag in BANDS:
    ax.plot([1.15, 9.7], [temp, temp], color=col, lw=3.0,
            zorder=3, solid_capstyle='butt')
    # The pill straddles its own line and the prose clears it above and
    # below. An earlier layout stacked both above the line, and the second
    # line of body text ran straight through the rule it was describing.
    ax.add_patch(FancyBboxPatch(
        (1.45, temp - 5.25), 2.05, 10.5,
        boxstyle='round,pad=0.02,rounding_size=1.2',
        linewidth=0, facecolor=col, zorder=4))
    ax.text(2.475, temp + 1.1, '%d C' % temp, ha='center', va='center',
            color='white', fontsize=21, fontweight='bold', family=FAM, zorder=5)
    ax.text(2.475, temp - 2.9, tag.upper(), ha='center', va='center',
            color='white', fontsize=11.5, family=FAM, zorder=5)
    ax.text(3.75, temp + 3.2, title, ha='left', va='bottom', color=INK,
            fontsize=17.5, fontweight='bold', family=FAM, zorder=5)
    ax.text(3.75, temp - 3.0, body, ha='left', va='top', color=MUTED,
            fontsize=14, family=FAM, linespacing=1.4, zorder=5)

ax.text(0.55, 262, 'What you may solder side two with',
        ha='left', va='center', color=INK, fontsize=26,
        fontweight='bold', family=FAM)
ax.text(0.55, 252.5,
        'The board is 17.75 x 21 mm. Heat travels across it. Keep the iron on '
        'the joint and keep it brief.',
        ha='left', va='center', color=MUTED, fontsize=14.5, family=FAM)

out = os.path.join('renders', 'fig_solder_temps.png')
fig.savefig(out, facecolor=PAPER, bbox_inches='tight', pad_inches=0.35)
print('wrote', out)
