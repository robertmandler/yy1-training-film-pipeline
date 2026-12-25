# -*- coding: utf-8 -*-
"""Sidecar caption files (.srt and .vtt) for the comic films.

WHY THIS EXISTS, WHEN THE CAPTIONS ARE ALREADY ON SCREEN

Every film burns its narration into the picture along the bottom bar, and
that is the right default for someone following along at a bench: it cannot
be switched off by accident and it needs no player support. But burnt-in
text is pixels. YouTube cannot index it, cannot translate it, cannot let a
viewer turn it off, and a screen reader cannot see it at all. A sidecar file
carries the same words as text, so the film becomes searchable, translatable
and accessible without changing a single frame.

The words come from the same `cues` array the renderer draws from, so the
file and the picture cannot disagree about what was said.

THE ONE THING THIS SCRIPT MUST NOT DO

Captions generated from a spec that is not the spec the film was rendered
from are worse than no captions: they look authoritative and drift silently,
and nobody checks a caption file against a film by hand. `specs.js` is
rewritten by every build, so "the spec on disk" and "the spec this film came
from" are only the same thing if nothing has been built since.

So this script refuses to guess. It measures the rendered film with ffprobe
and compares it against the timeline in the spec. If they disagree by more
than a frame, it writes nothing for that film and says so. A film that is
not on disk at all is skipped the same way. That check is the whole reason
to trust the output.

    py make_captions.py                 # every video in the current spec
    py make_captions.py contents        # just these
    py make_captions.py --suffix=_4k    # measure contents_4k.mp4 instead

Line wrapping: a caption is easiest to read at about forty characters a
line and at most two lines. Some narration sentences run to a hundred and
fifty characters over ten seconds, which is one unreadable block. Those are
split into several consecutive cues, with the time divided in proportion to
the characters in each piece, so the words still land with the voice.
"""

import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SPECS = os.path.join(ROOT, 'comic', 'src', 'specs.js')
OUT = os.path.join(HERE, 'video', 'comic')

MAX_LINE = 42          # characters per caption line
MAX_LINES = 2          # lines per caption
MAX_CHARS = MAX_LINE * MAX_LINES


def current_cuts():
    """Spec id -> the file the INDEX actually links.

    Imported from make_comic_index rather than listed again here. A film's
    live cut is `calibrate_v2.mp4`, not `calibrate.mp4`, and the superseded
    cut is still sitting beside it because nothing in this project is ever
    deleted. A captions script that guesses `<id>.mp4` therefore measures
    the wrong file, and writes a caption file whose name pairs it with the
    wrong film - which is the same mistake the index generator made when it
    kept linking `_motion7` after the `_motion8` re-cut.

    Worse than wrong, it can be wrong invisibly: where the two cuts happen
    to share a runtime, the duration guard passes and the only symptom is a
    file named after a film nobody watches any more.

    So the mapping has exactly one home, and this is not it.
    """
    sys.path.insert(0, HERE)
    import make_comic_index as idx
    files = []
    for _label, _title, fl, _note, _alt in idx.PARTS:
        files.extend(fn for fn, _cap in fl)
    return files


def cut_for(vid, files, suffix):
    """The file to measure and name the captions after."""
    if suffix:
        return vid + suffix + '.mp4'
    pat = re.compile(r'^%s(_|$)' % re.escape(vid))
    for fn in files:
        if pat.match(fn[:-4]):
            return fn
    return vid + '.mp4'


def load_specs():
    src = io.open(SPECS, encoding='utf-8').read()
    return json.loads(src[src.index('['):src.rindex(']') + 1])


def probe(path):
    """Duration of a media file in seconds, or None if it is not readable."""
    if not os.path.exists(path):
        return None
    r = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def wrap(text, width=MAX_LINE):
    """Greedy wrap into lines of at most `width` characters."""
    words, lines, cur = text.split(), [], ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def split_cue(a, b, text):
    """One long cue -> several, timed in proportion to their length.

    Splitting on words rather than characters keeps every piece readable;
    dividing the span by the characters in each piece (not by piece count)
    keeps the words under the voice, because a long piece takes longer to
    say than a short one. Pieces are whole lines, so nothing is re-wrapped
    afterwards and a line never straddles two captions.
    """
    lines = wrap(text)
    if len(lines) <= MAX_LINES:
        return [(a, b, '\n'.join(lines))]

    groups = [lines[i:i + MAX_LINES] for i in range(0, len(lines), MAX_LINES)]
    sizes = [sum(len(x) for x in g) for g in groups]
    total = float(sum(sizes)) or 1.0

    out, t = [], a
    span = b - a
    for i, g in enumerate(groups):
        share = span * (sizes[i] / total)
        end = b if i == len(groups) - 1 else t + share
        out.append((t, end, '\n'.join(g)))
        t = end
    return out


def stamp(t, sep=','):
    if t < 0:
        t = 0.0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:          # rounding can carry; do not emit ,1000
        s += 1
        ms = 0
        if s == 60:
            s = 0
            m += 1
            if m == 60:
                m = 0
                h += 1
    return '%02d:%02d:%02d%s%03d' % (h, m, s, sep, ms)


def render_cues(cues):
    out = []
    for c in cues:
        out.extend(split_cue(float(c['a']), float(c['b']), c['t'].strip()))
    return out


def write_srt(path, cues):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        for i, (a, b, t) in enumerate(cues, 1):
            f.write(u'%d\n%s --> %s\n%s\n\n'
                    % (i, stamp(a), stamp(b), t))


def write_vtt(path, cues):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(u'WEBVTT\n\n')
        for a, b, t in cues:
            f.write(u'%s --> %s\n%s\n\n'
                    % (stamp(a, '.'), stamp(b, '.'), t))


def main(argv):
    suffix = ''
    ids = []
    for a in argv:
        if a.startswith('--suffix='):
            suffix = a.split('=', 1)[1]
        elif not a.startswith('--'):
            ids.append(a)

    specs = load_specs()
    live = current_cuts()
    if ids:
        specs = [v for v in specs if v['id'] in ids]
        missing = set(ids) - set(v['id'] for v in specs)
        for m in sorted(missing):
            print('  %-12s NOT IN THE CURRENT SPEC - skipped' % m)

    wrote = skipped = 0
    for v in specs:
        vid = v['id']
        cues = v.get('cues') or []
        if not cues:
            print('  %-12s no cues in spec - skipped' % vid)
            skipped += 1
            continue

        spec_s = sum(s['durationInFrames'] for s in v['scenes']) / 30.0
        name = cut_for(vid, live, suffix)
        film = os.path.join(OUT, name)
        got = probe(film)

        if got is None:
            print('  %-12s %s not on disk - skipped (nothing written)'
                  % (vid, os.path.basename(film)))
            skipped += 1
            continue
        if abs(got - spec_s) > 1.0 / 30.0:
            print('  %-12s *** SPEC AND FILM DISAGREE *** spec %.2fs, '
                  'film %.2fs - skipped (nothing written)'
                  % (vid, spec_s, got))
            skipped += 1
            continue

        flat = render_cues(cues)
        last = flat[-1][1]
        if last > got + 0.5:
            print('  %-12s *** CUES RUN PAST THE FILM *** last cue ends '
                  '%.2fs, film is %.2fs - skipped' % (vid, last, got))
            skipped += 1
            continue

        base = os.path.join(OUT, name[:-4])
        write_srt(base + '.srt', flat)
        write_vtt(base + '.vtt', flat)
        print('  %-12s %3d cues -> %3d captions   film %.2fs   %s.srt/.vtt'
              % (vid, len(cues), len(flat), got, os.path.basename(base)))
        wrote += 1

    print('\n%d written, %d skipped' % (wrote, skipped))
    return 0 if wrote and not skipped else (0 if wrote else 1)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
