# bed_parts.py - put the ambient bed under the individual chapter files.
#
# WHY THIS IS SEPARATE FROM build_film.py
# ---------------------------------------
# `lay_bed()` in build_film.py runs once, on the concatenated master. That
# left the ten per-chapter files bare, which is a real hole: the chapters are
# a delivery format, not a build intermediate. Somebody who only needs
# "Loading the lanes" opens p04 on its own, and before this they got exactly
# the dead silence in the holds that Robert objected to in the first place.
#
# It does not re-render. Video is stream-copied and only the audio is
# re-encoded, so a chapter costs seconds rather than minutes.
#
# A CHAPTER IS NOT A SLICE OF THE MASTER. Each one gets its own fade in and
# fade out, because each is watched as a self-contained thing. Cutting the
# master's bed into ten pieces would have each chapter start and stop on a
# tone mid-breath.
#
# Idempotence is the trap here, and it is the same trap that shipped the wrong
# audio three times: run this twice and you mix the bed in twice, 6 dB hotter,
# with no error and nothing in the output to show it happened. So the output
# carries a metadata marker and anything already marked is skipped. Pass
# --force only when you have changed BED_DB and mean it.
#
# USAGE
#   py bed_parts.py --dest ../DELIVERABLES/DO-ALONG/parts   # DO THIS ONE
#   py bed_parts.py --force             # re-bed even if already marked
#   py bed_parts.py --in-place          # bed the build inputs; see main()
#
# There is no bare `py bed_parts.py` any more. It used to bed the chapter
# files in video/film, which are build_film.py's master inputs, and on
# 2026-12-10 that shipped a double-bedded master. --in-place still does it
# for anyone who means it.
from __future__ import print_function

import glob
import os
import shutil
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
# Which of the two films this script is pointed at. build_film.py now gives
# each set its own folder and master name, because they used to share both
# and the last build silently replaced the other's master.
FILM_SET = 'steps' if os.environ.get('FILM_SET') == 'steps' else 'pack'
MASTER_NAME = {'steps': 'NeoDen_YY1_to_ESP-FLY_tutorial.mp4',
               'pack': 'ESP-FLY_bench_pack.mp4'}[FILM_SET]

OUT = os.path.join(HW, 'video', 'film', FILM_SET)
WORK = os.path.join(HW, 'work')
BED_WAV = os.path.join(WORK, 'bed.wav')
FFMPEG = os.environ.get('FFMPEG', 'ffmpeg')
FFPROBE = os.environ.get('FFPROBE', 'ffprobe')

BED_DB = float(os.environ.get('FILM_BED_DB', '-26'))
# The marker goes in `comment`, NOT in a key of its own. The mp4 muxer
# accepts only a fixed set of tags and SILENTLY DROPS anything else, with a
# zero exit code: the first version of this file wrote `-metadata
# delia_bed=...` and ffprobe showed no trace of it afterwards, so the guard
# was disarmed and would have double-bedded on the next in-place run. Exactly
# the silent-success shape this whole file is defending against.
MARK = 'delia_bed'          # looked for inside the comment tag
FADE_IN = 2.5               # shorter than the master's 4 s: a chapter is
FADE_OUT = 3.0              # short, so a long fade eats the first step.


def duration(path):
    out = subprocess.run(
        [FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'default=nw=1:nk=1', path],
        stdout=subprocess.PIPE).stdout.decode('ascii', 'ignore').strip()
    return float(out)


def comment_of(path):
    out = subprocess.run(
        [FFPROBE, '-v', 'error', '-show_entries', 'format_tags=comment',
         '-of', 'default=nw=1:nk=1', path],
        stdout=subprocess.PIPE).stdout.decode('utf-8', 'ignore').strip()
    return out


def already_bedded(path):
    return MARK in comment_of(path)


def bed_one(src, dst, force=False):
    if not force and already_bedded(src):
        print('  %-9s already bedded, skipped' % os.path.basename(src))
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copy2(src, dst)
        return False
    secs = duration(src)
    tmp = dst + '.tmp.mp4'
    note = comment_of(src)
    note = '%s | %s=%.1fdB' % (note, MARK, BED_DB) if note         else '%s=%.1fdB' % (MARK, BED_DB)
    filt = ('[1:a]volume=%.1fdB,afade=t=in:st=0:d=%.1f,'
            'afade=t=out:st=%.2f:d=%.1f[b];'
            '[0:a][b]amix=inputs=2:duration=first:normalize=0[a]'
            % (BED_DB, FADE_IN, max(0.0, secs - FADE_OUT), FADE_OUT))
    subprocess.run([FFMPEG, '-y', '-v', 'error',
                    '-i', src, '-stream_loop', '-1', '-i', BED_WAV,
                    '-filter_complex', filt,
                    '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-metadata', 'comment=' + note,
                    '-movflags', '+faststart', tmp], check=True)
    if os.path.exists(dst):
        os.remove(dst)
    os.rename(tmp, dst)
    print('  %-9s %6.0f s  bed at %.1f dB' % (os.path.basename(dst), secs,
                                              BED_DB))
    return True


def main(argv):
    force = '--force' in argv
    dest = None
    if '--dest' in argv:
        dest = os.path.abspath(argv[argv.index('--dest') + 1])
        if not os.path.isdir(dest):
            os.makedirs(dest)
    """
    NO DEST MEANS IN PLACE, AND IN PLACE IS THE BUILD INPUTS. 2026-12-10.

    `OUT` here is the same folder build_film.py renders chapters into and then
    concatenates for the master. Bedding in place therefore poisons the master
    build: the body already has a bed and lay_bed() adds a second one. That
    happened, on 2026-12-10, from running the usage line this file's own
    docstring advertised first. It cost a full re-render.

    build_film.master() now refuses to concatenate marked chapters, so the bad
    master can no longer be produced. This is the other half: writing over the
    build inputs is now opt-in, because the delivery copies are what actually
    wanted bedding and `--dest` was always the intended route.
    """
    if dest is None and '--in-place' not in argv:
        msg = [
            'bed_parts: refusing to bed the chapters in place.',
            '  %s' % OUT,
            '  is where build_film.py renders chapters AND reads them back'
            ' to build the master,',
            '  so bedding here makes the next master double-bedded.',
            '  Bed the delivery copies instead:',
            '    py bed_parts.py --dest ../DELIVERABLES/DO-ALONG/parts',
            '  Pass --in-place only if you will not rebuild the master.',
        ]
        raise SystemExit(chr(10).join(msg))
    if not os.path.exists(BED_WAV):
        import make_bed as BED
        print('building the bed ...')
        BED.build(BED_WAV)
    parts = sorted(glob.glob(os.path.join(OUT, 'p[0-9][0-9].mp4')))
    if not parts:
        raise SystemExit('no chapter files in %s' % OUT)
    print('bedding %d chapter(s)%s' % (len(parts),
                                       ' -> ' + dest if dest else ''))
    n = 0
    for src in parts:
        dst = os.path.join(dest, os.path.basename(src)) if dest else src
        if bed_one(src, dst, force):
            n += 1
    print('%d of %d chapter(s) changed' % (n, len(parts)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
