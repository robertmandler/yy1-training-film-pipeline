"""Point make_comic_index.py at a re-cut film, once that film exists.

Separate from the render on purpose. A re-cut is only the current cut
when it is actually on disk, so the caller renders first, checks the
files, and only then runs this. Every replacement is asserted to match
exactly once, so a second run fails loudly instead of doing nothing
quietly.

    py point_index.py sidetwo      sidetwo_v3.mp4  -> sidetwo_v4.mp4
    py point_index.py contents     contents_v2.mp4 -> contents_v3.mp4
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IDX  = os.path.join(HERE, 'make_comic_index.py')

JOBS = {
    'sidetwo':  [("'sidetwo_v3.mp4'", "'sidetwo_v4.mp4'")],
    # 19 Dec: the blurb edit above is already in make_comic_index.py from
    # the 18 Dec run, so only the filename moves this time.
    'contents': [("'contents_v3.mp4'", "'contents_v4.mp4'")],
    # 19 Dec: board_map lives in part ONE, not part nine. Its caption
    # carried the old top-side-only rule, so coldstart re-cuts too.
    'coldstart': [("'coldstart_v5.mp4'", "'coldstart_v6.mp4'")],
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in JOBS:
        raise SystemExit('usage: point_index.py %s' % '|'.join(sorted(JOBS)))
    job = sys.argv[1]
    s = io.open(IDX, encoding='utf-8').read()
    for old, new in JOBS[job]:
        n = s.count(old)
        if n != 1:
            raise SystemExit('REFUSING: expected exactly one %s in '
                             'make_comic_index.py, found %d. Nothing '
                             'written.' % (old, n))
        s = s.replace(old, new)
    io.open(IDX, 'w', encoding='utf-8', newline='').write(s)
    for old, new in JOBS[job]:
        print('  %s -> %s' % (old, new))
    print('index repointed for %s' % job)


if __name__ == '__main__':
    main()
