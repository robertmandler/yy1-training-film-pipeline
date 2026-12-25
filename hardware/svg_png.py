"""Rasterise the project's own figure SVGs to PNG, with no native libraries.

WHY THIS EXISTS (15 Dec 2026)
  renders/fig_pick_height.png carried arithmetic that NeoDen's service
  department corrected on 7 Dec 2026. The prose that repeated it was
  superseded with dated banners on 9 Dec; the DRAWING was not, because
  nobody could rasterise it on this machine, and a dated banner cannot be
  added to a PNG by editing a markdown file. The wrong figure then stayed
  in make_bench_video.py and make_tutorial.py for six days.

  So the inability to re-render a figure was not a tooling inconvenience.
  It was the reason a known-wrong number survived a correction. Every
  rasteriser this machine claims to have is unusable:

    ImageMagick     'convert' on PATH is the Windows filesystem utility
    CairoSVG        installed, but libcairo-2.dll is absent
    chrome-headless-shell  present via Remotion; --screenshot was removed
                           from that build, it speaks only CDP now
    Inkscape / rsvg / sharp / playwright    not installed

  This module covers exactly the element set the project's generators
  emit - text, line, rect, circle, and paths of straight and quadratic
  segments - and nothing else. It is deliberately small. If a generator
  starts emitting something new it will raise rather than quietly drop it,
  because silently losing an element is how a figure tells a half-truth.

  NOTE ON A TRAP: cairosvg IS importable here, but only without -I.
  Isolated mode drops the user site-packages directory, so `py -I -c
  "import cairosvg"` reports it missing on a machine that has it. That
  cost a detour; it is written down so it does not cost another.
"""
import io, os, re, sys, math
from PIL import Image, ImageDraw, ImageFont

_MPL = None
def _fontdir():
    global _MPL
    if _MPL is None:
        import matplotlib
        _MPL = os.path.join(os.path.dirname(matplotlib.__file__),
                            'mpl-data', 'fonts', 'ttf')
    return _MPL

_FC = {}
def _font(size, weight, style):
    bold = str(weight) in ('600', '700', '800', '900', 'bold')
    ital = style == 'italic'
    name = 'DejaVuSans%s.ttf' % (
        '-BoldOblique' if bold and ital else
        '-Bold' if bold else '-Oblique' if ital else '')
    key = (name, int(round(size)))
    if key not in _FC:
        _FC[key] = ImageFont.truetype(os.path.join(_fontdir(), name), key[1])
    return _FC[key]

def _attrs(tag):
    # NOTE the digits in the character class: x1/y1/x2/y2 are attribute
    # names too, and leaving them out silently yields a <line> with no
    # endpoints rather than an error at the point of the mistake.
    return dict(re.findall(r'([a-zA-Z0-9-]+)\s*=\s*"([^"]*)"', tag))

def _col(v, default=None):
    if not v or v == 'none':
        return default
    v = v.strip()
    if v.startswith('#'):
        h = v[1:]
        if len(h) == 3:
            h = ''.join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return v

def _unesc(t):
    for a, b in (('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>'),
                 ('&quot;', '"'), ('&#39;', "'")):
        t = t.replace(a, b)
    return t

def _flat_quad(p0, p1, p2, n=24):
    out = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out

def _path_pts(d):
    """M/L/l/Q/q/Z only - what the project's figures actually use."""
    toks = re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?', d)
    pts, cur, i = [], (0.0, 0.0), 0
    cmd = None
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1; continue
        n = lambda k: float(toks[k])
        if cmd in 'Mm':
            p = (n(i), n(i + 1)) if cmd == 'M' else (cur[0] + n(i), cur[1] + n(i + 1))
            pts.append([p]); cur = p; i += 2
            cmd = 'L' if cmd == 'M' else 'l'
        elif cmd in 'Ll':
            p = (n(i), n(i + 1)) if cmd == 'L' else (cur[0] + n(i), cur[1] + n(i + 1))
            pts[-1].append(p); cur = p; i += 2
        elif cmd in 'Qq':
            if cmd == 'Q':
                c, p = (n(i), n(i + 1)), (n(i + 2), n(i + 3))
            else:
                c = (cur[0] + n(i), cur[1] + n(i + 1))
                p = (cur[0] + n(i + 2), cur[1] + n(i + 3))
            pts[-1].extend(_flat_quad(cur, c, p)); cur = p; i += 4
        else:
            raise ValueError('svg_png: unsupported path command %r in %r' % (cmd, d[:60]))
    return pts

def render(svg_text, out_png, width=None, ss=3):
    m = re.search(r'<svg[^>]*>', svg_text)
    sa = _attrs(m.group(0))
    vb = sa.get('viewBox', '').split()
    W = float(vb[2]) if len(vb) == 4 else float(sa['width'])
    H = float(vb[3]) if len(vb) == 4 else float(sa['height'])
    out_w = int(width or W)
    k = (out_w / W) * ss                      # supersample, then box down
    img = Image.new('RGB', (int(round(W * k)), int(round(H * k))), 'white')
    dr = ImageDraw.Draw(img)
    S = lambda v: v * k

    seen = set()
    for m2 in re.finditer(r'<(rect|line|circle|path)\b([^>]*?)/>', svg_text):
        kind, at = m2.group(1), _attrs(m2.group(2))
        seen.add(kind)
        f = _col(at.get('fill'))
        st = _col(at.get('stroke'))
        sw = max(1, int(round(S(float(at.get('stroke-width', 1))))))
        if kind == 'rect':
            x, y = S(float(at['x'])), S(float(at['y']))
            x2 = x + S(float(at['width'])); y2 = y + S(float(at['height']))
            rx = S(float(at.get('rx', 0) or 0))
            if rx > 0.5:
                dr.rounded_rectangle([x, y, x2, y2], radius=rx, fill=f,
                                     outline=st, width=sw if st else 0)
            else:
                dr.rectangle([x, y, x2, y2], fill=f, outline=st,
                             width=sw if st else 0)
        elif kind == 'line':
            p = [S(float(at['x1'])), S(float(at['y1'])),
                 S(float(at['x2'])), S(float(at['y2']))]
            dash = at.get('stroke-dasharray')
            if dash:
                on, off = ([float(v) for v in re.split(r'[\s,]+', dash.strip())] + [0])[:2]
                on, off = S(on), S(off) or S(on)
                x1, y1, x2, y2 = p
                L = math.hypot(x2 - x1, y2 - y1) or 1
                ux, uy, t = (x2 - x1) / L, (y2 - y1) / L, 0.0
                while t < L:
                    e = min(t + on, L)
                    dr.line([x1 + ux * t, y1 + uy * t, x1 + ux * e, y1 + uy * e],
                            fill=st, width=sw)
                    t = e + off
            else:
                dr.line(p, fill=st, width=sw)
        elif kind == 'circle':
            cx, cy, r = S(float(at['cx'])), S(float(at['cy'])), S(float(at['r']))
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f,
                       outline=st, width=sw if st else 0)
        elif kind == 'path':
            for sub in _path_pts(at['d']):
                pl = [(S(x), S(y)) for x, y in sub]
                if f:
                    dr.polygon(pl, fill=f)
                if st and len(pl) > 1:
                    dr.line(pl, fill=st, width=sw, joint='curve')

    for m2 in re.finditer(r'<text\b([^>]*)>(.*?)</text>', svg_text, re.S):
        at, body = _attrs(m2.group(1)), _unesc(m2.group(2))
        seen.add('text')
        fnt = _font(S(float(at.get('font-size', 20))),
                    at.get('font-weight', '400'), at.get('font-style', 'normal'))
        anc = {'start': 'ls', 'middle': 'ms', 'end': 'rs'}[at.get('text-anchor', 'start')]
        dr.text((S(float(at['x'])), S(float(at['y']))), body,
                font=fnt, fill=_col(at.get('fill'), (0, 0, 0)), anchor=anc)

    unknown = set(re.findall(r'<(\w+)', svg_text)) - seen - {'svg'}
    if unknown:
        raise ValueError('svg_png: no support for %s - add it rather than '
                         'shipping a figure with pieces missing' % sorted(unknown))

    if ss > 1:
        img = img.resize((out_w, int(round(H * out_w / W))), Image.LANCZOS)
    img.save(out_png)
    return img.size


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else None
    print('wrote %s %dx%d' % ((dst,) + render(io.open(src, encoding='utf-8').read(), dst, w)))
