"""Lift the flat manual figures without inventing anything.

Six of the seventeen manual figures the films use measured flat - contrast
standard deviation in the low 30s against a healthy 60-85. They are all
photographs of a screen, taken under room light, so the blacks are grey and
the whites are grey.

WHAT THIS DOES AND DOES NOT DO
    does      stretch the levels that are already there, lift local
              contrast, sharpen slightly
    does NOT  upscale, invent detail, or run a generative model

That distinction matters on a UI figure. An AI upscaler asked to sharpen a
blurry button will happily render a crisp button with the WRONG LABEL, and
an operator then hunts for a control that does not exist. Stretching levels
cannot do that: every pixel it outputs is derived from a pixel that was
already there.

Originals are never overwritten. Output is <name>_hi.png beside the source,
and the build is repointed at it.

    py enhance_figs.py            enhance everything measured flat
    py enhance_figs.py --all      every manual figure in use
"""
import io
import json
import os
import sys

from PIL import Image, ImageOps, ImageEnhance, ImageFilter

HW = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HW, 'media', 'manual', 'fig')
FLAT_STD = 42.0


def _std(im):
    g = im.convert('L')
    px = list(g.getdata())
    n = len(px)
    m = sum(px) / n
    return (sum((p - m) ** 2 for p in px) / n) ** 0.5, m


def enhance(path, out=None):
    """Levels stretch + local contrast + a touch of sharpening."""
    im = Image.open(path).convert('RGB')
    before, _ = _std(im)

    # 1. clip the dead ends of the histogram. 0.5% each side is enough on a
    #    photographed screen and will not crush anything that matters.
    im = ImageOps.autocontrast(im, cutoff=(0.5, 0.5), preserve_tone=True)

    # 2. a modest global contrast lift on top
    im = ImageEnhance.Contrast(im).enhance(1.22)

    # 3. unsharp mask: small radius, so it sharpens edges of text and
    #    buttons rather than amplifying sensor noise in flat areas
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=85,
                                           threshold=4))

    # 4. a little saturation back, since autocontrast can flatten it
    im = ImageEnhance.Color(im).enhance(1.08)

    after, _ = _std(im)
    out = out or os.path.splitext(path)[0] + '_hi.png'
    im.save(out)
    return out, before, after


def main(do_all=False):
    flatf = os.path.join(HW, 'media', 'manual', '_flat.json')
    if do_all or not os.path.exists(flatf):
        targets = [os.path.join(FIG, f) for f in sorted(os.listdir(FIG))
                   if f.lower().endswith(('.jpeg', '.jpg', '.png'))
                   and not f.endswith('_hi.png')]
    else:
        targets = json.loads(io.open(flatf, encoding='utf-8').read())

    print('%-26s %7s %7s %s' % ('figure', 'before', 'after', ''))
    done = []
    for p in targets:
        if not os.path.exists(p):
            continue
        out, b, a = enhance(p)
        flag = 'FIXED' if a >= FLAT_STD else ('better' if a > b else 'no gain')
        print('%-26s %7.1f %7.1f %s' % (os.path.basename(p)[:26], b, a, flag))
        done.append([p, out])
    io.open(os.path.join(HW, 'media', 'manual', '_enhanced.json'), 'w',
            encoding='utf-8').write(json.dumps(done))
    print('\n%d enhanced. Originals untouched.' % len(done))
    return done


if __name__ == '__main__':
    main('--all' in sys.argv)
