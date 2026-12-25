"""Bring DELIVERY_contents.md up to date with the re-cut contents film.

Run this straight after contents_v4 renders, while comic/src/specs.js
still holds the contents spec - the chapter times come from there, not
from a stopwatch, which is what the pack says about itself.

Supersedes in place with a dated banner rather than writing a new file:
the pack is a document, and documents in this project are superseded in
place. The films it points at keep their own old names.
"""
import io, json, os, re, subprocess, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
VID  = os.path.join(HERE, 'video', 'comic')
PACK = os.path.join(VID, 'DELIVERY_contents.md')
SPEC = os.path.join(HERE, '..', 'comic', 'src', 'specs.js')
FPS  = 30

WORDS = {17: 'seventeen', 18: 'eighteen', 19: 'nineteen', 20: 'twenty'}


def probe(path):
    if not os.path.exists(path):
        return None
    def q(k):
        return subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', k, '-of', 'csv=p=0', path],
            capture_output=True, text=True).stdout.strip().strip(',')
    return {
        'dur':  float(q('format=duration').split(',')[0]),
        'wh':   q('stream=width,height').replace(',', 'x'),
        'bytes': os.path.getsize(path),
    }


def contents_scenes():
    s = io.open(SPEC, encoding='utf-8').read()
    j = json.loads(s[s.index('['):s.rindex(';')])
    for v in j:
        if v['id'] == 'contents':
            return v['scenes']
    raise SystemExit('specs.js does not hold the contents film - run this '
                     'straight after rendering it, before the spec is restored')


def chapters(scenes):
    out, t = [], 0
    for sc in scenes:
        m, s = divmod(int(t / FPS), 60)
        out.append('%d:%02d %s' % (m, s, sc['title']))
        t += sc['durationInFrames']
    return out, t


def stale_1080p():
    """Which linked 1080p cuts predate the serif fix, and have 4K now?"""
    FIX = datetime.datetime(2026, 12, 16, 11, 29)
    rows = []
    sys.path.insert(0, HERE)
    import make_comic_index as IX
    for label, title, files, note, alt in IX.PARTS:
        for f in files:
            name = f[0] if isinstance(f, (tuple, list)) else f
            p = os.path.join(VID, name)
            if not os.path.exists(p):
                continue
            when = datetime.datetime.fromtimestamp(os.path.getmtime(p))
            if when < FIX:
                k4 = os.path.join(VID, name[:-4] + '_4k.mp4')
                rows.append((name, when, os.path.exists(k4)))
    return rows


def main():
    v2 = probe(os.path.join(VID, 'contents_v4.mp4'))
    k4 = probe(os.path.join(VID, 'contents_v4_4k.mp4'))
    if not v2:
        raise SystemExit('contents_v4.mp4 is not on disk - nothing updated')
    scenes = contents_scenes()
    chaps, frames = chapters(scenes)
    n = len(chaps)
    mins, secs = divmod(int(round(v2['dur'])), 60)

    if k4:
        same = abs(k4['dur'] - v2['dur']) < (1.0 / FPS)
        k4tail = (' - %s, %s MB. %s'
                  % (k4['wh'], '{:,}'.format(round(k4['bytes'] / 1e6)),
                     'Verified: the same %.6f s as the 1080p cut, so the two '
                     'are\none film at two resolutions and one caption file '
                     'fits both.' % v2['dur'] if same else
                     'WARNING: it runs %.3f s against the 1080p cut\'s %.3f s, '
                     'so they are\nNOT the same timeline and the captions '
                     'cannot fit both.' % (k4['dur'], v2['dur'])))
    else:
        k4tail = ' - NOT PRESENT: the 4K render did not finish'

    s = io.open(PACK, encoding='utf-8').read()
    orig = s

    # 1. the pack now describes the re-cut
    s = s.replace('# contents.mp4 - delivery pack',
                  '# contents_v4.mp4 - delivery pack', 1)

    # 2. the header block, down to the first blank line after Captions
    head = (
        '**The film:** *The Manual of Films* - What is in here, and how to find it\n'
        '**Runtime:** %d:%02d (%.2f s, %s frames at %d fps)\n'
        '**Master for delivery:** `video/comic/contents_v4_4k.mp4`%s\n'
        '**1080p cut (kept):** `video/comic/contents_v4.mp4` - %s, same timeline exactly\n'
        '**Captions:** `video/comic/contents_v4.srt` and `.vtt`, generated\n'
        'from the same cue list the picture is drawn from\n'
    ) % (mins, secs, v2['dur'], '{:,}'.format(frames), FPS,
         k4tail, v2['wh'])
    m = re.search(r'\*\*The film:\*\*.*?drawn from\n', s, re.S)
    assert m, 'could not find the header block'
    s = s[:m.start()] + head + s[m.end():]

    # 3. the chapter count, spoken in the prose above the block
    s = re.sub(r'All \w+ below satisfy that',
               'All %s below satisfy that' % WORDS.get(n, str(n)), s, count=1)

    # 4. the description paragraph: the appendix exists and the two-hour
    #    figure belongs to the ten parts, not to the folder
    s = s.replace(
        'Ten parts, in the order you would actually build in: from a machine that is\n'
        'switched off to an aircraft that flies. A little under two hours end to end,\n'
        'but it is not meant to be watched end to end - this film is here so you can\n'
        'find the one part you need and open only that.',
        'Ten parts, in the order you would actually build in: from a machine that is\n'
        'switched off to an aircraft that flies, a little under two hours for the ten.\n'
        'There is also an appendix at the back, outside the numbering, for the board\n'
        'that comes off the machine with a gap in it. It is not meant to be watched\n'
        'end to end - this film is here so you can find the one part you need and\n'
        'open only that.', 1)

    # 5. the chapters themselves
    m = re.search(r'\n0:00 .*?\n```', s, re.S)
    assert m, 'could not find the chapter block'
    s = s[:m.start()] + '\n' + '\n'.join(chaps) + '\n```' + s[m.end():]

    # 6. what is and is not ready, read off the disk rather than recalled
    rows = stale_1080p()
    if rows:
        body = ['Every linked cut below was rendered **before** the serif drop-cap fix',
                'of 16 Dec 11:29, so each draws a bare rectangle where a capital I',
                'belongs. `INDEX.html` links the 1080p cut, so that page still reaches',
                'the affected picture even where a clean 4K master now exists beside',
                'it. `PLAY.html` prefers the 4K cut and is therefore clean.', '']
        body.append('| 1080p cut the index links | rendered | clean 4K master? |')
        body.append('|---|---|---|')
        for name, when, has4k in rows:
            body.append('| `%s` | %s | %s |'
                        % (name, when.strftime('%d %b %H:%M'),
                           'yes' if has4k else 'no'))
        body += ['', 'To clear it completely these need re-rendering at 1080p as well,',
                 'which is a decision rather than a build step.']
    else:
        body = ['Nothing outstanding: every cut the index links was rendered after',
                'the serif drop-cap fix of 16 Dec 11:29.']
    m = re.search(r'## What is NOT yet ready.*', s, re.S)
    assert m, 'could not find the readiness section'
    s = s[:m.start()] + '## What is NOT yet ready, in the rest of the collection\n\n' \
        + '\n'.join(body) + '\n'

    # 7. say plainly that this file was rewritten, and when
    banner = ('> **Superseded %s.** This pack described `contents.mp4`, the\n'
              '> seventeen-panel cut. It now describes `contents_v4.mp4`, which adds\n'
              '> a panel for the appendix film. `contents.mp4` and `contents_4k.mp4`\n'
              '> are still on disk under their own names and have not been touched.\n\n'
              % datetime.date.today().strftime('%d %b %Y'))
    s = re.sub(r'^(# .*?\n)', r'\1\n' + banner.replace('\\', '\\\\'), s, count=1)

    if s == orig:
        raise SystemExit('nothing changed - that is itself wrong, stopping')
    # newline='' so Windows does not translate \n to \r\n: the pack is
    # LF, and silently rewriting every line hides the change that matters.
    io.open(PACK, 'w', encoding='utf-8', newline='').write(s)
    print('DELIVERY_contents.md updated: %d chapters, %d:%02d, %s frames'
          % (n, mins, secs, '{:,}'.format(frames)))
    for name, when, has4k in rows:
        print('   still pre-fix at 1080p: %-20s (4K clean: %s)' % (name, has4k))


if __name__ == '__main__':
    main()
