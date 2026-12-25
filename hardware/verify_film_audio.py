# verify_film_audio.py - prove a rendered chapter carries the CURRENT narration.
#
# WHY THIS EXISTS (2026-12-09)
# ----------------------------
# Three separate times this project has shipped a stale artifact while every
# build step reported success:
#
#   1. TTS fell back to a cached clip when the provider failed.
#   2. write_index() measured chapter lengths from mp4s on disk, before the
#      render replaced them.
#   3. Staged narration was keyed on the POSITIONAL step id (p17) and only
#      copied `if not os.path.exists(dst)`. Inserting 21 steps renumbered
#      every step from 16 up, so 47 of 68 scenes played the previous cut's
#      sentences underneath the new pictures and the new subtitles.
#
# Fault 3 shipped a whole 33 minute film with the wrong voice. Nothing caught
# it because nothing FAILED: Remotion unmounts a <Sequence> at its last frame
# and silently truncates a child <Audio>, the subtitles came from the new text,
# and the scene lengths were measured from the new clips. Only a human watching
# it found it.
#
# The common shape is an id-keyed cache plus a conditional write. The build now
# refreshes staged audio unconditionally and asserts a >= 0.30 s margin against
# the file that actually plays, but both of those check the STAGING step. This
# checks the finished picture, which is the only artifact anybody watches.
#
# HOW IT WORKS
# ------------
# For each step it decodes the staged clip and the matching slice out of the
# rendered mp4 to mono PCM, then takes the best normalised cross-correlation
# over a generous lag window.
#
# Two things about that are load-bearing, both learned the hard way:
#
#   * Correlate at the BEST LAG, not at zero lag. Seeking into an mp4 with -ss
#     lands on a frame boundary, and the picture pads the head of a scene, so
#     the clip can sit a second or more off where INDEX.json says the scene
#     starts. On speech, a 25 ms offset alone drags an IDENTICAL clip down to
#     ~0.45 - squarely in the range a wrong clip also occupies. Measured at
#     zero lag this test reported 27 mismatches that did not exist. If the
#     reported lag equals the window edge, the window is too small and the
#     score is meaningless, so LAG_PAD is deliberately generous.
#
#   * The verdict is the GAP between the two populations, not a fixed
#     threshold. --control correlates deliberately wrong pairings to establish
#     the floor. Measured on the 9 Dec render: wrong pairings peaked at 0.102,
#     every true pairing scored at least 0.870. Any run where those two
#     clouds approach each other means the test has stopped discriminating,
#     and its PASS means nothing.
#
# USAGE
#   py verify_film_audio.py                 # every chapter in INDEX.json
#   py verify_film_audio.py p08 p09 p10     # just these
#   py verify_film_audio.py --control       # negative control only
#   py verify_film_audio.py --all           # both
#   py verify_film_audio.py --master        # the concatenated film, end to end
#   py verify_film_audio.py --no-freshness  # skip the stale-master check
#
# Every run starts with the freshness check: is the master actually made of
# the chapters next to it, and does the index describe the master's real
# length. That is a one second test and it catches a whole fault class the
# correlation below can only report as a confusing cascade. See freshness().
#
# Exit code 1 if any step fails, so it can gate packaging.
from __future__ import print_function

import io
import json
import os
import subprocess
import sys

import numpy as np

HW = os.path.dirname(os.path.abspath(__file__))
# Which of the two films this script is pointed at. build_film.py now gives
# each set its own folder and master name, because they used to share both
# and the last build silently replaced the other's master.
FILM_SET = 'steps' if os.environ.get('FILM_SET') == 'steps' else 'pack'
MASTER_NAME = {'steps': 'NeoDen_YY1_to_ESP-FLY_tutorial.mp4',
               'pack': 'ESP-FLY_bench_pack.mp4'}[FILM_SET]

FILM_SRC = os.path.join(os.path.dirname(HW), 'film')
AUD = os.path.join(FILM_SRC, 'public', 'audio')
OUT = os.path.join(HW, 'video', 'film', FILM_SET)
INDEX = os.path.join(OUT, 'INDEX.json')

FFMPEG = os.environ.get('FFMPEG', 'ffmpeg')
# ffprobe sits next to whatever ffmpeg we were handed and must be the same
# build, so derive it rather than trusting PATH.
#
# Replace in the BASENAME ONLY, 2026-12-10. The obvious one-liner,
# FFMPEG.replace('ffmpeg', 'ffprobe'), also rewrites the directory: the real
# WinGet path contains 'ffmpeg-8.1.2-full_build\bin\ffmpeg.exe', and
# replace-all turns the FOLDER into 'ffprobe-8.1.2-full_build' as well, which
# does not exist. It survived review because the other call site passes the
# bare name 'ffmpeg', where replace-all is harmless.
def _derive_ffprobe(ffmpeg):
    env = os.environ.get('FFPROBE')
    if env:
        return env
    head, tail = os.path.split(ffmpeg)
    if 'ffmpeg' not in tail:
        return 'ffprobe'
    return os.path.join(head, tail.replace('ffmpeg', 'ffprobe')) if head         else tail.replace('ffmpeg', 'ffprobe')


FFPROBE = _derive_ffprobe(FFMPEG)
SR = 8000          # plenty for speech correlation, and fast
WIN = 8.0          # seconds of each clip to compare
LAG_PAD = 4.0      # +/- seconds of lag to search. See note above.
DRIFT = 1.0        # seconds of concat slop tolerated between the master
                   # and the sum of its chapters. Measured drift across
                   # ten chapters is ~43 ms; the shortest chapter is over
                   # two minutes, so 1 s separates rounding from a stale
                   # or missing chapter with a wide margin either side.
FLOOR = 0.60       # a true pairing has never scored below 0.87; a wrong one
                   # has never scored above 0.11. Sit the line in the void.


def pcm(path, start=None, dur=None):
    cmd = [FFMPEG, '-v', 'error']
    if start is not None:
        cmd += ['-ss', '%.3f' % start]
    cmd += ['-i', path]
    if dur is not None:
        cmd += ['-t', '%.3f' % dur]
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    p = subprocess.run(cmd, stdout=subprocess.PIPE)
    if p.returncode != 0:
        return np.zeros(0)
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64)


def score(a, b, max_lag=int(SR * LAG_PAD)):
    """Best normalised correlation of a against b, and the lag in samples."""
    n = min(len(a), len(b))
    if n < SR:                      # under a second of audio: nothing to say
        return 0.0, 0
    a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    na, nb = np.sqrt((a * a).sum()), np.sqrt((b * b).sum())
    if na == 0 or nb == 0:
        return 0.0, 0
    m = 1
    while m < 2 * n:
        m *= 2
    cc = np.fft.irfft(np.fft.rfft(a, m) * np.conj(np.fft.rfft(b, m)), m)
    max_lag = min(max_lag, m // 2 - 1)
    cc = np.concatenate((cc[-max_lag:], cc[:max_lag + 1]))
    i = int(np.argmax(np.abs(cc)))
    return float(cc[i] / (na * nb)), i - max_lag


def load():
    if not os.path.exists(INDEX):
        raise SystemExit('no index yet: %s' % INDEX)
    d = json.load(io.open(INDEX, encoding='utf-8'))
    return [s for s in d['scenes'] if s.get('type') == 'step']


def secs(path):
    out = subprocess.run(
        [FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'default=nw=1:nk=1', path],
        stdout=subprocess.PIPE).stdout.decode('ascii', 'ignore').strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def freshness():
    """Is the master actually made of the chapters sitting next to it?

    This is the cheap structural half of the test and it runs first, because
    the audio correlation below cannot name this fault clearly. A stale master
    shifts every scene after the first changed chapter, so correlation reports
    a cascade of WRONG AUDIO and LAG AT WINDOW EDGE on chapters whose audio is
    perfectly fine - a true alarm with a misleading cause.

    Caught 2026-12-10, the FIFTH instance of this project's recurring bug and
    the first in the master itself. A render replaced p01, p02 and p03 at
    14:47, 14:57 and 15:15. master() never ran again - the build was cut short
    after the render loop - so the master on disk was still the 13:07 concat
    of the PREVIOUS p01-p03. It was 2428.7 s against 2520.0 s of chapters:
    91 s short, playable, correct-looking, and wrong from 05:49 onward.
    INDEX.json then published the 42:00 timestamps because write_index sums
    the chapters, which were right. Nothing failed. Nothing was logged.

    master() guards against chapters that are MISSING and not against chapters
    that are NEWER, which is why this needs checking from outside the build.
    """
    d = json.load(io.open(INDEX, encoding='utf-8'))
    chapters = d.get('chapters') or []
    full = os.path.join(OUT, MASTER_NAME)
    problems = []

    print('FRESHNESS  index %s  ->  %s' % (d.get('built'), MASTER_NAME))

    if not os.path.exists(full):
        print('   no master at %s' % full)
        return ['no master on disk']

    m_mtime, m_secs = os.path.getmtime(full), secs(full)
    total, newer = 0.0, []
    for c in chapters:
        p = os.path.join(OUT, c['id'] + '.mp4')
        if not os.path.exists(p):
            problems.append('chapter missing: %s' % c['id'])
            continue
        total += secs(p)
        if os.path.getmtime(p) > m_mtime:
            newer.append(c['id'])

    print('   master %.1f s (%d:%02d)   chapters %.1f s (%d:%02d)   delta %+.1f s'
          % (m_secs, m_secs // 60, m_secs % 60,
             total, total // 60, total % 60, m_secs - total))

    if newer:
        problems.append('STALE MASTER: %s rendered after the master was built'
                        % ', '.join(newer))
    if abs(m_secs - total) > DRIFT:
        problems.append('MASTER LENGTH WRONG: %.1f s on disk vs %.1f s of '
                        'chapters, off by %.1f s' % (m_secs, total,
                                                     m_secs - total))
    # Fourth arm, and the one that earns its keep: narration re-synthesised
    # AFTER the chapter that plays it was rendered. That chapter then shows
    # the new subtitles over the previous cut's sentences.
    #
    # Caught 2026-12-10 on p01, p06, p09 and p10: 24 of 69 steps, 35% of the
    # film. The correlation below did find it, but only after decoding all 69
    # steps, and it reported WRONG AUDIO without saying why. This is an mtime
    # comparison - milliseconds - and it names the cause.
    #
    # Every scene with a clip, not just steps: the wire-up scenes carry
    # narration too, and p09_wire.mp3 was one of the files re-synthesised.
    behind = []
    for sc in d.get('scenes') or []:
        clip = os.path.join(AUD, sc.get('scene', '') + '.mp3')
        mp4 = os.path.join(OUT, sc.get('chapter', '') + '.mp4')
        if not (os.path.exists(clip) and os.path.exists(mp4)):
            continue
        if os.path.getmtime(clip) > os.path.getmtime(mp4):
            behind.append((sc['chapter'], sc['scene']))
    if behind:
        chs = sorted(set(c for c, _ in behind))
        problems.append(
            'NARRATION NEWER THAN THE RENDER in %s: %d scene(s) were '
            're-voiced after the chapter was rendered, so those chapters play '
            'the previous cut under the current subtitles. Re-render with '
            'FILM_RENDER_ONLY="%s"'
            % (', '.join(chs), len(behind), ' '.join(chs)))

    # Fifth arm, and the only complete one: a chapter older than the script
    # that defines it.
    #
    # Arm four catches chapters whose NARRATION changed. It cannot see a script
    # change that left the voice alone - a new card, a scene switched from
    # 'card' to 'shot', a retitled beat, a reordered part. Those alter the
    # picture and nothing else, so no audio test will ever flag them.
    #
    # On 2026-12-10 arm four found four stale chapters and this arm found ten.
    # make_steps.py was edited at 15:36:25 and every chapter on disk predated
    # it. Four had re-voiced narration; the other six had picture-only changes,
    # including a new opening scene and a Part 10 renumbering.
    #
    # Blunt on purpose: it flags a chapter after ANY edit to the script, even a
    # comment. A false "re-render this" costs minutes. The alternative, which is
    # what happened, is publishing a film whose pictures are a cut behind.
    src = os.path.join(HW, 'make_steps.py' if FILM_SET == 'steps'
                       else 'make_benchpack.py')
    if os.path.exists(src):
        st = os.path.getmtime(src)
        behind_src = [c['id'] for c in chapters
                      if os.path.exists(os.path.join(OUT, c['id'] + '.mp4'))
                      and os.path.getmtime(os.path.join(OUT, c['id'] + '.mp4'))
                      < st]
        if behind_src:
            problems.append(
                '%d of %d CHAPTERS PREDATE %s: %s. The script changed after '
                'they were rendered, so their pictures are a cut behind even '
                'where the narration matches. Re-render with '
                'FILM_RENDER_ONLY="%s"'
                % (len(behind_src), len(chapters), os.path.basename(src),
                   ', '.join(behind_src), ' '.join(behind_src)))

    claim = d.get('master_duration')
    if isinstance(claim, (int, float)) and abs(claim - m_secs) > DRIFT:
        problems.append('INDEX DISAGREES WITH THE MASTER: it publishes '
                        '%.1f s of timestamps against a %.1f s film, so every '
                        'cue after the first change is off by up to %.0f s'
                        % (claim, m_secs, abs(claim - m_secs)))

    for x in problems:
        print('   <-- ' + x)
    if not problems:
        print('   master is current: built from these ten chapters, '
              'length agrees with the index')
    return problems


def compare(s, master=None):
    """Score one step. Returns (corr, lag_ms, note).

    With `master` set, checks the step against the CONCATENATED FILM at its
    in_master offset instead of against its own chapter. That is the only
    check that covers the concat and the ambient bed mix, which are two more
    chances to put the right voice in the wrong place. The bed sits 26 dB
    down, so it costs a little correlation and nothing like the 0.7 gap
    between a right and a wrong clip.
    """
    clip = os.path.join(AUD, s['scene'] + '.mp3')
    if master:
        s = dict(s, in_chapter=s['in_master'])
        mp4 = master
    else:
        mp4 = os.path.join(OUT, s['chapter'] + '.mp4')
    if not os.path.exists(clip):
        return 0.0, 0, 'no staged clip'
    if not os.path.exists(mp4):
        return 0.0, 0, 'not rendered'
    a = pcm(clip, dur=WIN)
    b = pcm(mp4, start=max(0.0, s['in_chapter'] - LAG_PAD / 2.0),
            dur=min(s['duration'] + LAG_PAD, 30.0))
    c, lag = score(a, b)
    return c, lag * 1000.0 / SR, ''


def run(chapters=None, master=None):
    steps = load()
    if chapters:
        steps = [s for s in steps if s['chapter'] in chapters]
        if not steps:
            raise SystemExit('no steps in chapters: %s' % ', '.join(chapters))
    print('%-5s %-5s %7s %8s  %s'
          % ('chap', 'scene', 'corr', 'lag_ms', 'first words'))
    bad, lo = [], 1.0
    # The slice starts LAG_PAD/2 before the scene, so a correct step peaks at
    # about -LAG_PAD/2 seconds. The SEARCH edge is +/- LAG_PAD. A peak sitting
    # on that edge is argmax reporting the boundary, not a measurement.
    edge = LAG_PAD * 1000.0
    want = -LAG_PAD * 1000.0 / 2.0
    for s in steps:
        c, lag, note = compare(s, master)
        lo = min(lo, c)
        flag = ''
        if note:
            flag = '   <-- ' + note.upper()
        elif c < FLOOR:
            flag = '   <-- WRONG AUDIO'
        elif abs(abs(lag) - edge) < 2.0:
            flag = '   <-- LAG AT WINDOW EDGE, raise LAG_PAD'
        elif abs(lag - want) > 1500.0:
            # Scored well but in the wrong PLACE: the voice is the right one
            # but it is not where the index says the scene starts, so the
            # subtitles and the picture are out of step with it.
            flag = '   <-- OFF POSITION by %.0f ms' % (lag - want)
        if flag:
            bad.append((s['chapter'], s['scene'], round(c, 3), note or 'score'))
        print('%-5s %-5s %7.3f %8.0f  %s%s'
              % (s['chapter'], s['scene'], c, lag, s['text'][:40], flag))
    print()
    print('%d step(s) checked, lowest %.3f, %d bad' % (len(steps), lo, len(bad)))
    for x in bad:
        print('   ', x)
    return bad


def control():
    """Correlate deliberately wrong pairings, to show the test discriminates."""
    steps = {s['scene']: s for s in load()}
    ids = [k for k in sorted(steps, key=lambda k: steps[k]['in_master'])]
    pairs = [(ids[i], ids[i + 1]) for i in range(0, min(len(ids) - 1, 24), 3)]
    print('NEGATIVE CONTROL - each clip against the NEXT step\'s slice')
    print('%-22s %7s' % ('clip vs slice', 'corr'))
    vals = []
    for a_id, b_id in pairs:
        b = steps[b_id]
        a = pcm(os.path.join(AUD, a_id + '.mp3'), dur=WIN)
        bb = pcm(os.path.join(OUT, b['chapter'] + '.mp4'),
                 start=max(0.0, b['in_chapter'] - LAG_PAD / 2.0),
                 dur=min(b['duration'] + LAG_PAD, 30.0))
        c, _ = score(a, bb)
        vals.append(abs(c))
        print('%-22s %7.3f' % ('%s vs %s' % (a_id, b_id), c))
    print()
    print('wrong pairings peak at %.3f (floor is %.2f)'
          % (max(vals) if vals else 0.0, FLOOR))
    return max(vals) if vals else 0.0


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    flags = set(a for a in argv if a.startswith('--'))
    bad, peak = [], None
    stale = [] if '--no-freshness' in flags else freshness()
    print()
    if '--control' in flags or '--all' in flags:
        peak = control()
        print()
    if '--control' not in flags or '--all' in flags:
        m = None
        if '--master' in flags:
            m = os.path.join(OUT, MASTER_NAME)
            if not os.path.exists(m):
                raise SystemExit('no master yet: %s' % m)
            print('checking the CONCATENATED MASTER: %s' % m)
        bad = run(args or None, m)
    if peak is not None and peak >= FLOOR:
        print()
        print('THE TEST IS NOT DISCRIMINATING: a wrong pairing scored %.3f, '
              'at or above the %.2f floor. A pass here means nothing.'
              % (peak, FLOOR))
        return 1
    if stale:
        print()
        print('THE MASTER IS NOT THE FILM THE INDEX DESCRIBES. Rebuild it with')
        print('  FILM_SET=%s py build_film.py --master' % FILM_SET)
        print('then run this again. Do not package or publish until it passes.')
        return 1
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
