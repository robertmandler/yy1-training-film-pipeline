"""Draw instructional callouts onto a real photograph or video frame.

WHY THIS EXISTS
The first cut of the course drew everything as vector cards: clean, but it
showed a diagram of a machine instead of the machine. This module puts the
instruction on top of an actual picture of the actual YY1, so the thing being
pointed at is the thing the operator is looking at.

THE ONE TECHNIQUE THAT MATTERS: the magnifier insets crop from the SOURCE
image, not from the laid-out canvas. A 2576 x 1932 phone photo or a 3840 x 2160
video frame carries about three times the detail of the 1920 x 1080 canvas, so
a 3x inset of a touchscreen button is genuinely sharp rather than an upscale of
something already thrown away. Crop first, resize second, always.

Coordinates everywhere are normalised 0..1 against the SOURCE image, so they
survive a change of canvas size and can be read off a scaled-down preview.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
BAR_H = 92                 # title bar across the top
SAFE = 132                 # bottom strip reserved for burnt-in subtitles

INK = (22, 26, 30)
PAPER = (247, 246, 243)
ACCENT = (224, 94, 32)     # callout orange - reads on grey machines and PCBs
ACCENT2 = (31, 93, 122)    # secondary, for "context" boxes
GOOD = (36, 138, 76)
WARN = (198, 40, 40)
MUTED = (118, 124, 130)

FONTS = r"C:\Windows\Fonts"


def _font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def bold(s):   return _font('arialbd.ttf', s)
def plain(s):  return _font('arial.ttf', s)
def mono(s):   return _font('consolab.ttf', s)


def _text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def _rounded(d, box, r, fill=None, outline=None, width=3):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


class Frame:
    """One instructional still built on top of a real image."""

    def __init__(self, src, title='', source='', kicker='', trim=0.0,
                 illustration=False):
        full = Image.open(src).convert('RGB')
        # Borrowed footage carries the original video's burnt-in captions along
        # the bottom. Trim them off, but keep coordinates expressed against the
        # UNTRIMMED frame so measurements taken from the raw still stay valid.
        self.trim = trim
        if trim:
            full = full.crop((0, 0, full.width, int(full.height * (1 - trim))))
        self.src = full
        self.sw, self.sh = self.src.size
        self.title = title
        self.kicker = kicker
        self.source = source
        # A generated frame must never be mistakable for a photograph of this
        # bench. The chip is drawn in the title bar on every one of them.
        self.illustration = illustration
        self.ops = []

    # ---- geometry -------------------------------------------------------
    def _fit(self):
        """Fit the content area, preserving aspect.

        Landscape sources COVER the area: a little crop top and bottom is
        invisible and the frame fills edge to edge. A portrait source covered
        the same way would lose two thirds of its height, so anything narrower
        than the content box is CONTAINed instead and the spare width becomes
        somewhere to put the callout panel.
        """
        cw, ch = W, H - BAR_H - SAFE
        # Contain only genuine portrait. A 4:3 phone photo is landscape and
        # covers fine (it loses the top and bottom fifth, which on these bench
        # shots is ceiling and bench top); containing it just shrank the
        # subject and wasted two thirds of the width.
        fit = min if (self.sw / self.sh) < 1.05 else max
        scale = fit(cw / self.sw, ch / self.sh)
        nw, nh = int(self.sw * scale), int(self.sh * scale)
        ox = (cw - nw) // 2
        oy = BAR_H + (ch - nh) // 2
        return (ox, oy, nw, nh, scale)

    def _ny(self, y):
        """Full-frame normalised y -> trimmed-frame normalised y."""
        return y / (1 - self.trim) if self.trim else y

    def _pt(self, x, y):
        ox, oy, nw, nh, s = self._fit()
        return (ox + x * nw, oy + self._ny(y) * nh)

    def _rect(self, x, y, w, h):
        a = self._pt(x, y)
        b = self._pt(x + w, y + h)
        return [a[0], a[1], b[0], b[1]]

    # ---- annotation verbs ----------------------------------------------
    def box(self, x, y, w, h, label=None, color=ACCENT, dashed=False):
        self.ops.append(('box', dict(x=x, y=y, w=w, h=h, label=label,
                                     color=color, dashed=dashed)))
        return self

    def arrow(self, tx, ty, lx, ly, label=None, color=ACCENT):
        """Arrow head at (tx,ty); label anchored at (lx,ly)."""
        self.ops.append(('arrow', dict(tx=tx, ty=ty, lx=lx, ly=ly,
                                       label=label, color=color)))
        return self

    def inset(self, x, y, w, h, at='tr', zoom=3.0, label=None, color=ACCENT):
        """Magnified crop of the source region, parked in a corner."""
        self.ops.append(('inset', dict(x=x, y=y, w=w, h=h, at=at, zoom=zoom,
                                       label=label, color=color)))
        return self

    def note(self, text, at='bl', color=None, wide=False):
        self.ops.append(('note', dict(text=text, at=at, color=color,
                                      wide=wide)))
        return self

    def steps(self, items, at='l'):
        self.ops.append(('steps', dict(items=items, at=at)))
        return self

    # ---- render ---------------------------------------------------------
    def render(self, out):
        # dark, not paper: on a landscape source the fill is never seen, but a
        # portrait source letterboxes and bright side bars fight the chrome.
        canvas = Image.new('RGB', (W, H), (20, 23, 27))
        ox, oy, nw, nh, s = self._fit()
        canvas.paste(self.src.resize((nw, nh), Image.LANCZOS), (ox, oy))

        # gentle vignette at top/bottom so overlays always have contrast
        d = ImageDraw.Draw(canvas, 'RGBA')
        for i in range(70):
            a = int(90 * (1 - i / 70))
            d.line([(0, BAR_H + i), (W, BAR_H + i)], fill=(0, 0, 0, a))

        for kind, o in self.ops:
            getattr(self, '_draw_' + kind)(canvas, d, o)

        self._draw_chrome(canvas, d)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        canvas.save(out, quality=94)
        return out

    def _draw_chrome(self, canvas, d):
        d.rectangle([0, 0, W, BAR_H], fill=INK)
        d.rectangle([0, BAR_H - 5, W, BAR_H], fill=ACCENT)
        if self.kicker:
            f = bold(26)
            d.text((44, 18), self.kicker.upper(), font=f, fill=ACCENT)
            d.text((44, 50), self.title, font=bold(34), fill=PAPER)
        else:
            d.text((44, 28), self.title, font=bold(40), fill=PAPER)
        rx = W - 44
        if self.illustration:
            f = bold(22)
            t = 'ILLUSTRATION'
            w = _text_w(d, t, f) + 26
            _rounded(d, [rx - w, 24, rx, 66], 8, fill=(176, 122, 24))
            d.text((rx - w + 13, 32), t, font=f, fill=(255, 255, 255))
            rx -= w + 16
        if self.source:
            f = plain(20)
            d.text((rx - _text_w(d, self.source, f), 36),
                   self.source, font=f, fill=(150, 155, 160))
        # bottom strip stays empty: subtitles live there
        d.rectangle([0, H - SAFE, W, H], fill=INK)

    def _draw_box(self, canvas, d, o):
        r = self._rect(o['x'], o['y'], o['w'], o['h'])
        c = o['color']
        if o['dashed']:
            self._dash_rect(d, r, c)
        else:
            d.rectangle(r, outline=c, width=6)
            d.rectangle([r[0] - 3, r[1] - 3, r[2] + 3, r[3] + 3],
                        outline=(255, 255, 255, 120), width=2)
        if o['label']:
            self._tag(d, (r[0], r[1] - 12), o['label'], c, anchor='bl')

    def _dash_rect(self, d, r, c, seg=18):
        x0, y0, x1, y1 = r
        for x in range(int(x0), int(x1), seg * 2):
            d.line([(x, y0), (min(x + seg, x1), y0)], fill=c, width=6)
            d.line([(x, y1), (min(x + seg, x1), y1)], fill=c, width=6)
        for y in range(int(y0), int(y1), seg * 2):
            d.line([(x0, y), (x0, min(y + seg, y1))], fill=c, width=6)
            d.line([(x1, y), (x1, min(y + seg, y1))], fill=c, width=6)

    def _draw_arrow(self, canvas, d, o):
        t = self._pt(o['tx'], o['ty'])
        l = self._pt(o['lx'], o['ly'])
        c = o['color']
        d.line([l, t], fill=c, width=7)
        d.line([l, t], fill=(255, 255, 255), width=2)
        # head
        import math
        ang = math.atan2(t[1] - l[1], t[0] - l[0])
        for sgn in (1, -1):
            a = ang + sgn * 0.42
            d.line([t, (t[0] - 34 * math.cos(a), t[1] - 34 * math.sin(a))],
                   fill=c, width=7)
        d.ellipse([t[0] - 7, t[1] - 7, t[0] + 7, t[1] + 7], fill=c)
        if o['label']:
            side = 'bl' if l[0] < t[0] else 'br'
            self._tag(d, (l[0], l[1]), o['label'], c, anchor=side)

    def _draw_inset(self, canvas, d, o):
        # crop from the SOURCE, at source resolution - this is the whole point
        cx0 = int(o['x'] * self.sw)
        cy0 = int(self._ny(o['y']) * self.sh)
        cx1 = int((o['x'] + o['w']) * self.sw)
        cy1 = int(self._ny(o['y'] + o['h']) * self.sh)
        crop = self.src.crop((cx0, cy0, cx1, cy1))
        tw = int(crop.width * o['zoom'])
        th = int(crop.height * o['zoom'])
        cap = 560
        if tw > cap:
            th = int(th * cap / tw); tw = cap
        if th > 460:
            tw = int(tw * 460 / th); th = 460
        crop = crop.resize((tw, th), Image.LANCZOS)
        crop = crop.filter(ImageFilter.UnsharpMask(radius=2, percent=70))

        m = 44
        pos = {'tr': (W - m - tw, BAR_H + m),
               'tl': (m, BAR_H + m),
               'br': (W - m - tw, H - SAFE - m - th),
               'bl': (m, H - SAFE - m - th)}[o['at']]
        # connector from the source region to the inset
        src_r = self._rect(o['x'], o['y'], o['w'], o['h'])
        sc = ((src_r[0] + src_r[2]) / 2, (src_r[1] + src_r[3]) / 2)
        ic = (pos[0] + tw / 2, pos[1] + th / 2)
        d.line([sc, ic], fill=(*o['color'], 150), width=4)

        canvas.paste(crop, pos)
        box = [pos[0] - 4, pos[1] - 4, pos[0] + tw + 4, pos[1] + th + 4]
        d.rectangle(box, outline=o['color'], width=6)
        d.rectangle([box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3],
                    outline=(255, 255, 255), width=2)
        self._dash_rect(d, src_r, o['color'])
        lbl = o['label'] or f"{o['zoom']:g}x"
        # a tag above a top-parked inset climbs into the title bar; hang it
        # under the inset instead when there is no room above.
        if box[1] - 10 - 46 < BAR_H + 4:
            self._tag(d, (box[0], box[3] + 10), lbl, o['color'], anchor='tl')
        else:
            self._tag(d, (box[0], box[1] - 10), lbl, o['color'], anchor='bl')

    def _draw_note(self, canvas, d, o):
        import textwrap
        c = o['color'] or INK
        lines = textwrap.wrap(o['text'], 46 if o['wide'] else 34)
        f = bold(30)
        lh = 40
        w = max(_text_w(d, l, f) for l in lines) + 48
        h = lh * len(lines) + 34
        m = 44
        pos = {'bl': (m, H - SAFE - m - h),
               'br': (W - m - w, H - SAFE - m - h),
               'tl': (m, BAR_H + m),
               'tr': (W - m - w, BAR_H + m)}[o['at']]
        _rounded(d, [pos[0], pos[1], pos[0] + w, pos[1] + h], 14,
                 fill=(*PAPER, 243), outline=c, width=5)
        for i, l in enumerate(lines):
            d.text((pos[0] + 24, pos[1] + 17 + i * lh), l, font=f, fill=c)

    def _draw_steps(self, canvas, d, o):
        import textwrap
        f = bold(31)
        fn = bold(27)
        rows = []
        for i, it in enumerate(o['items'], 1):
            rows.append((i, textwrap.wrap(it, 34)))
        nl = sum(len(r[1]) for r in rows)
        h = nl * 40 + len(rows) * 20 + 30
        w = 660
        m = 44
        x = m if o['at'] == 'l' else W - m - w
        y = BAR_H + (H - BAR_H - SAFE - h) // 2
        _rounded(d, [x, y, x + w, y + h], 16, fill=(16, 20, 24, 232),
                 outline=ACCENT, width=4)
        cy = y + 22
        for n, lines in rows:
            d.ellipse([x + 22, cy + 2, x + 58, cy + 38], fill=ACCENT)
            nw_ = _text_w(d, str(n), fn)
            d.text((x + 40 - nw_ / 2, cy + 8), str(n), font=fn, fill=INK)
            for j, l in enumerate(lines):
                d.text((x + 74, cy + 4 + j * 40), l, font=f, fill=PAPER)
            cy += 40 * len(lines) + 20

    def _tag(self, d, xy, text, color, anchor='bl'):
        f = bold(28)
        w = _text_w(d, text, f) + 30
        h = 46
        x, y = xy
        if anchor.endswith('r'):
            x -= w
        if anchor.startswith('b'):
            y -= h
        _rounded(d, [x, y, x + w, y + h], 10, fill=color)
        d.text((x + 15, y + 8), text, font=f, fill=(255, 255, 255))

    # ---- the verb this course needed most --------------------------------
    def wrong(self, x, y, w, h, yours, caption='YOURS'):
        """Strike a value that belongs to somebody else's machine and print
        the operator's own beside it.

        Every borrowed screen in this course shows numbers from the machine
        that was filmed. Copying one of those into a YY1 drives a nozzle into
        a feeder. Marking them is not decoration, it is the safety feature.
        """
        self.ops.append(('wrong', dict(x=x, y=y, w=w, h=h, yours=yours,
                                       caption=caption)))
        return self

    def _draw_wrong(self, canvas, d, o):
        r = self._rect(o['x'], o['y'], o['w'], o['h'])
        d.rectangle(r, outline=WARN, width=6)
        d.line([(r[0] + 4, (r[1] + r[3]) / 2), (r[2] - 4, (r[1] + r[3]) / 2)],
               fill=WARN, width=7)
        self._tag(d, (r[0], r[1] - 10), 'NOT YOURS', WARN, anchor='bl')
        f = bold(34)
        txt = f"{o['caption']}: {o['yours']}"
        w = _text_w(d, txt, f) + 34
        x, y = r[2] + 22, (r[1] + r[3]) / 2 - 27
        if x + w > W - 30:
            x = r[0] - 22 - w
        _rounded(d, [x, y, x + w, y + 54], 10, fill=GOOD)
        d.text((x + 17, y + 10), txt, font=f, fill=(255, 255, 255))

    # ---- numbered marks + a key panel in the dead space -------------------
    def mark(self, x, y, w, h, n, color=WARN, strike=False, badge='tl'):
        """Box a region and badge it with a number. Pairs with .key()."""
        self.ops.append(('mark', dict(x=x, y=y, w=w, h=h, n=n, color=color,
                                      strike=strike, badge=badge)))
        return self

    def _draw_mark(self, canvas, d, o):
        r = self._rect(o['x'], o['y'], o['w'], o['h'])
        c = o['color']
        d.rectangle(r, outline=c, width=5)
        d.rectangle([r[0] - 3, r[1] - 3, r[2] + 3, r[3] + 3],
                    outline=(255, 255, 255), width=2)
        if o['strike']:
            d.line([(r[0] + 4, (r[1] + r[3]) / 2), (r[2] - 4, (r[1] + r[3]) / 2)],
                   fill=c, width=6)
        # badge hangs outside the chosen corner so it never covers the label
        R = 25
        if o['badge'] == 'l':          # centred on the left edge: for stacked
            bx, by = r[0] - 20, (r[1] + r[3]) / 2   # buttons, a corner badge
        elif o['badge'] == 'r':        # reads as belonging to the next one
            bx, by = r[2] + 20, (r[1] + r[3]) / 2
        else:
            bx = r[0] - 16 if o['badge'][1] == 'l' else r[2] + 16
            by = r[1] - 16 if o['badge'][0] == 't' else r[3] + 16
        d.ellipse([bx - R, by - R, bx + R, by + R], fill=c,
                  outline=(255, 255, 255), width=3)
        f = bold(31)
        t = str(o['n'])
        d.text((bx - _text_w(d, t, f) / 2, by - 20), t, font=f, fill=(255, 255, 255))
