"""Assemble the finished tutorial into ESP-FLY/DELIVERABLES.

Everything this project builds lives under hardware/video, which is the right
place for build output and the wrong place to go looking for a finished film.
This copies the things a person actually wants - the masters, the chapters,
the index, the docs - up to one obvious folder at the top of the project.

It COPIES. Nothing is moved and nothing is deleted, so the build tree stays
intact and re-runnable, and an earlier deliverable is replaced only by a
newer file of the same name.

    py publish.py            assemble whatever exists
    py publish.py --list     show what would be copied, copy nothing
"""
import io
import json
import os
import shutil
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HW)
# Which of the two films this script is pointed at. build_film.py now gives
# each set its own folder and master name, because they used to share both
# and the last build silently replaced the other's master.
FILM_SET = 'steps' if os.environ.get('FILM_SET') == 'steps' else 'pack'
MASTER_NAME = {'steps': 'NeoDen_YY1_to_ESP-FLY_tutorial.mp4',
               'pack': 'ESP-FLY_bench_pack.mp4'}[FILM_SET]

OUT1080 = os.path.join(HW, 'video', 'film', FILM_SET)
OUT4K = os.path.join(HW, 'video', 'film_x2', FILM_SET)
DELIV = os.path.join(ROOT, 'DELIVERABLES')

MASTER = MASTER_NAME
# This list used to be the PACK's chapters while MASTER named the do-along's
# file - the two films shared that filename, so whichever built last owned
# it and this script published one film's master beside the other's parts.
CHAPTERS = (['p%02d' % i for i in range(1, 11)] if FILM_SET == 'steps'
            else ['m%02d' % i for i in range(1, 9)] +
                 ['s%02d' % i for i in range(1, 10)])

FFPROBE = 'ffprobe'


def probe(path):
    """Resolution, duration and chapter count, read from the file itself.

    Read rather than assumed: a build log says what was intended, the file
    says what exists, and those have already diverged once on this project.
    """
    try:
        r = subprocess.run(
            [FFPROBE, '-v', 'error', '-show_entries',
             'stream=width,height:format=duration', '-show_chapters',
             '-of', 'json', path], capture_output=True, text=True, check=True)
        d = json.loads(r.stdout)
        st = next((s for s in d.get('streams', []) if s.get('width')), {})
        return {'w': st.get('width'), 'h': st.get('height'),
                'secs': float(d.get('format', {}).get('duration', 0)),
                'chapters': len(d.get('chapters', [])),
                'mb': os.path.getsize(path) / 1048576.0}
    except Exception as e:
        return {'error': type(e).__name__}


def plan():
    """(source, destination-relative) pairs for everything that exists."""
    items = []

    for src_dir, tag in ((OUT1080, '1080p'), (OUT4K, '4K')):
        m = os.path.join(src_dir, MASTER)
        if os.path.exists(m):
            items.append((m, '%s/NeoDen_YY1_to_ESP-FLY_tutorial_%s.mp4'
                          % (tag, tag)))
        for c in CHAPTERS:
            p = os.path.join(src_dir, c + '.mp4')
            if os.path.exists(p):
                items.append((p, '%s/chapters/%s.mp4' % (tag, c)))

    idx = os.path.join(OUT1080, 'INDEX.json')
    if os.path.exists(idx):
        items.append((idx, 'INDEX.json'))

    for doc in ('TUTORIAL_YY1_ESPFLY.md', 'BENCH_PACK.md', 'FILM.md'):
        p = os.path.join(ROOT, doc)
        if os.path.exists(p):
            items.append((p, 'docs/' + doc))

    aud = os.path.join(HW, 'video', 'audition', 'VOICE_AUDITION.mp3')
    if os.path.exists(aud):
        items.append((aud, 'docs/VOICE_AUDITION.mp3'))
    return items


def readme(items):
    lines = ['# ESP-FLY tutorial - finished deliverables', '',
             'Assembled by `hardware/publish.py`. These are COPIES; the build',
             'tree under `hardware/video` is untouched and still re-runnable.',
             '']
    for tag, d in (('1080p', os.path.join(DELIV, '1080p')),
                   ('4K', os.path.join(DELIV, '4K'))):
        m = os.path.join(d, 'NeoDen_YY1_to_ESP-FLY_tutorial_%s.mp4' % tag)
        if not os.path.exists(m):
            continue
        p = probe(m)
        if p.get('error'):
            continue
        lines += ['## %s' % tag, '',
                  '| | |', '|---|---|',
                  '| Resolution | %sx%s |' % (p['w'], p['h']),
                  '| Length | %d:%02d |' % (p['secs'] // 60, p['secs'] % 60),
                  '| Chapters | %d, embedded |' % p['chapters'],
                  '| Size | %.0f MB |' % p['mb'], '']
        n = len([1 for s, r in items if r.startswith(tag + '/chapters/')])
        lines += ['Individual chapters in `%s/chapters/` (%d files), for '
                  'pulling one up at the bench without seeking through the '
                  'master.' % (tag, n), '']

    lines += ['## INDEX.json', '',
              'Every scene with its seek target in seconds, both into its own',
              'chapter (`in_chapter`) and into the master (`in_master`), plus',
              'the narration verbatim and the manual section each machine',
              'claim cites. This is the data a search or a clickable table of',
              'contents needs; it is not itself either of those.', '',
              '## docs', '',
              '`TUTORIAL_YY1_ESPFLY.md` is the current reference.',
              '`FILM.md` describes the superseded 9-sheet film and is kept',
              'for provenance. `VOICE_AUDITION.mp3` is the ten-voice',
              'comparison reel.', '']
    return '\n'.join(lines) + '\n'


def main(dry=False):
    items = plan()
    if not items:
        print('nothing to publish yet'); return
    by = {}
    for src, rel in items:
        by.setdefault(rel.split('/')[0], []).append(rel)
    for k in sorted(by):
        print('%-8s %d file(s)' % (k, len(by[k])))
    if dry:
        for src, rel in items:
            print('   %s' % rel)
        return
    for src, rel in items:
        dst = os.path.join(DELIV, rel.replace('/', os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if (not os.path.exists(dst)
                or os.path.getmtime(src) > os.path.getmtime(dst)
                or os.path.getsize(src) != os.path.getsize(dst)):
            shutil.copy2(src, dst)
    io.open(os.path.join(DELIV, 'README.md'), 'w',
            encoding='utf-8').write(readme(items))
    total = sum(os.path.getsize(os.path.join(DELIV, r.replace('/', os.sep)))
                for _, r in items) / 1048576.0
    print('\n%d files, %.0f MB -> %s' % (len(items), total, DELIV))


if __name__ == '__main__':
    main(dry='--list' in sys.argv)
