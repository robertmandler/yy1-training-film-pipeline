"""Cut the machine-reference panels from Robert's own photographs.

WHY THIS FILE EXISTS
--------------------
Written 12 Dec 2026. The first version of these four panels was cut by a
throwaway script in a scratchpad folder, which then vanished. The images
survived but became unreproducible - nobody could answer "why is the crop
there" or re-cut one after a fault was found. One WAS found the same day
(see RESERVED_FRACTION below), and fixing it meant reconstructing the
whole script from the output. That is the mistake this file prevents.

Sources are the 17 photographs Robert took of his own YY1 on 12 Dec 2026,
2016x1512, in YY1_Tools/machine_reference/YY1_Photos_2026-12-12. They
replaced crops of the manual's page-24 figure, which were soft at panel
size and were a picture of somebody else's machine.

Run:  py make_machine_panels.py
Then: py build_comic.py <lane>      (specs.js re-reads each panel's aspect)
"""

import os
from PIL import Image, ImageDraw, ImageFont

SRC = r'C:\Users\willa\YY1_Tools\machine_reference\YY1_Photos_2026-12-12'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   '..', 'comic', 'public', 'img', 'manual')
OUT = os.path.normpath(OUT)

# ---------------------------------------------------------------------
# THE BOTTOM OF EVERY PANEL BELONGS TO REMOTION. Do not draw in it.
#
# ComicStep.jsx draws the step's caption as a yellow band pinned to the
# panel with `position:absolute; left:0; bottom:0`. It is roughly 61px of
# a 1080-tall composition over a panel about 700px tall - call it 9% of
# the picture - and `contain` panels are sized to the image, so that 9%
# lands ON the photograph, not beside it.
#
# These panels originally baked a white caption band of their own into
# exactly that strip. The result was two captions stacked on one another:
# Remotion's yellow one on top, the baked white one buried underneath and
# leaking out to the right, because the yellow band is maxWidth:86% and
# the white one ran the full width. Worse, worktable.png's NOZZLE CHANGE
# STATION label sat just above its baked band and so was covered too -
# the leader line pointed up out of the yellow band at nothing.
#
# So: no baked caption. Remotion already writes one, from make_comic.py's
# `caption=` field - that is the single source of those words.
#
# And rather than fight the band for room, each panel now carries a MATTE
# strip of its own below the photograph for the band to sit on, so the
# picture itself is never covered at all. The matte is INK (#12100e),
# which is exactly what ComicStep.jsx paints behind a `contain` panel, so
# it does not read as a black bar added to the photo - it reads as the
# panel, and the caption sits on the panel the way a plate caption sits
# under a plate.
#
# This matters more than tidiness. The first attempt at a fix just moved
# the NOZZLE CHANGE STATION label up above the band - but the cream
# blocks it NAMES still sat under the band, so the panel pointed at
# something it had hidden. A teaching panel cannot do that. The matte
# fixes the whole class of fault instead of one label.
#
# 14% rather than the band's ~9% because `contain` panels also drift and
# zoom a little (kz reaches ~1.042), which walks content near the bottom
# edge further down still.
RESERVED_FRACTION = 0.14
INK = (0x12, 0x10, 0x0e)      # ComicStep.jsx's panel background
YELLOW = (0xff, 0xc7, 0x14)   # theme.js YELLOW


def font(px):
    return ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', px)


def cut(src_name, box, width, out_name, marks=()):
    """box is (l,t,r,b) as fractions of the source frame."""
    im = Image.open(os.path.join(SRC, src_name)).convert('RGB')
    W, H = im.size
    l, t, r, b = box
    im = im.crop((int(W * l), int(H * t), int(W * r), int(H * b)))
    h = int(round(im.height * (width / float(im.width))))
    photo = im.resize((width, h), Image.LANCZOS)

    # the photograph, then the matte the caption band will sit on
    total = int(round(h / (1.0 - RESERVED_FRACTION)))
    im = Image.new('RGB', (width, total), INK)
    im.paste(photo, (0, 0))

    d = ImageDraw.Draw(im)
    f = font(max(17, int(width / 58.0)))

    for text, xy, anchor in marks:
        bb = d.textbbox((0, 0), text, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x, y = xy
        pad = 7
        box_b = y + th + pad * 2
        ax, ay = anchor
        # Everything must land on the PHOTOGRAPH. A label drawn onto the
        # matte would sit under the caption band, which is the exact
        # fault the matte exists to prevent.
        for what, yy in (('label %r' % text, box_b),
                         ('anchor for %r' % text, ay)):
            if yy > h:
                raise SystemExit(
                    '%s: %s reaches y=%d, past the bottom of the photo '
                    '(y=%d). It would be drawn on the caption matte.'
                    % (out_name, what, yy, h))
        # leader first, so the label box lands on top of its own line
        d.line([(x + tw / 2 + pad, box_b), (ax, ay)], fill=YELLOW,
               width=4)
        d.line([(x + tw / 2 + pad, box_b), (ax, ay)], fill=INK,
               width=1)
        d.ellipse([ax - 9, ay - 9, ax + 9, ay + 9], fill=YELLOW,
                  outline=INK, width=3)
        d.rectangle([x, y, x + tw + pad * 2, box_b],
                    fill=YELLOW, outline=INK, width=3)
        d.text((x + pad - bb[0], y + pad - bb[1]), text, font=f,
               fill=INK)

    im.save(os.path.join(OUT, out_name))
    print('  %-20s %dx%d   from %s' % (out_name, im.width, im.height,
                                       src_name))


print('cutting machine panels into', OUT)

# IMG_6869 is the only photograph that shows the whole worktable, so it is
# the one that gets labelled. Labels are WORDS, not callout numbers, which
# is what Robert asked for: "it would be nice to see what 1 thru 8 are
# meaning as a written word on the page". Full frame, no crop.
#
# Only what is verifiably IN this frame is labelled. His blue strip trays
# are NOT installed here - they are on the bench in IMG_6878 - so this
# panel does not claim to show them, and strip_tray.png is cut elsewhere.
#
# NOZZLE CHANGE STATION is back beside the cream blocks it names. It was
# briefly moved up out of the caption band's way, before the matte made
# that unnecessary - and moving it had left it pointing down INTO the
# band at blocks the band was covering.
cut('IMG_6869.jpg', (0.0, 0.0, 1.0, 1.0), 1400, 'worktable.png', marks=[
    ('NOZZLES 1 AND 2',       (520, 352), (480, 500)),
    ('NOZZLE CHANGE STATION', (118, 958), (295, 927)),
    ('ORIGIN',                (560, 790), (552, 838)),
    ('NUMBERED FEEDER LANES', (820, 600), (1040, 690)),
])

# The blue strip trays, on the bench rather than in the machine.
cut('IMG_6878.jpg', (0.03, 0.04, 0.99, 0.58), 1200, 'strip_tray.png')

# The loaded tape feeder bank, lanes 1 to 52.
cut('IMG_6881.jpg', (0.04, 0.22, 0.96, 0.86), 1200, 'tape_feeder.png')

# The nozzle change station. The right edge is 0.99 and not less because
# an earlier cut clipped station 3 off the frame - the same fault Robert
# caught once before: "you have cut off the 2 and the 3".
cut('IMG_6884.jpg', (0.00, 0.44, 0.99, 1.00), 1200, 'nozzle_station.png')

print('done. now rebuild the lanes that use these panels.')
