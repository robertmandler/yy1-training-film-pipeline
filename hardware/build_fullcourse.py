# -*- coding: utf-8 -*-
"""Join the 23 comic films into one master, losslessly.

Written 19 Dec 2026. Robert asked for the whole course as a single
published film rather than the 7:43 index on its own.

Nothing here re-encodes. Every film comes out of the same Remotion
pipeline (h264, 1920x1080, 30 fps, aac 48 kHz stereo), so ffmpeg's
concat demuxer with -c copy rewrites the container only. The script
refuses to run if that assumption stops being true, because a silent
mismatch would desync audio for the rest of the film.
"""
import io, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, 'video', 'comic')

# (chapter title, film, caption sidecar).  A sidecar of None means the
# film's own .srt is named after an earlier cut with an identical
# timeline, which is safe: the fix changed pixels, never timing.
LANES = [(53, '200 ohm'), (54, 'diodes'), (55, '0.01 uF'), (56, '100 ohm'),
         (57, 'SI2300 MOSFETs'), (58, 'MPU-6050, 12 mm lane'),
         (59, 'green LED'), (60, '150 ohm'), (61, 'red LED'),
         (62, 'white LED')]

def running_order(sidetwo, missingpart, contents):
    o  = [('Start here: what this manual is', contents,        'contents_v4.srt'),
          ('Part 1: the machine, cold start', 'coldstart_v6.mp4','coldstart_v6.srt'),
          ('Part 2: calibration, in order',   'calibrate_v2.mp4','calibrate_v2.srt'),
          ('Part 3: the board carrier',       'carrier.mp4',     'carrier.srt'),
          ('Part 4: loading the lanes',       'reels_v2.mp4',    'reels_v2.srt')]
    o += [('Lane %d: %s' % (n, v), 'lane%d_motion8.mp4' % n,
           'lane%d_motion8.srt' % n) for n, v in LANES]
    o += [('Part 4: the final check',         'traycheck.mp4',    'traycheck.srt'),
          ('Part 5: pick height',             'pickheight_v2.mp4','pickheight_v2.srt'),
          ('Part 6: nozzles, and where each lives', 'nozzles_v3.mp4','nozzles_v3.srt'),
          ('Part 7: paste and the board',     'pasteboard_v2.mp4','pasteboard_v2.srt'),
          ('Part 8: run it',                  'runit.mp4',        'runit.srt'),
          ('Part 9: side two, by hand',       sidetwo,            'sidetwo_v4.srt'),
          ('Part 10: make it fly',            'makeitfly_v2.mp4', 'makeitfly_v2.srt'),
          ('Appendix: a part that did not land', missingpart,     'missingpart.srt')]
    return o

def probe(path, entries, stream=None):
    cmd = ['ffprobe', '-v', 'error']
    if stream:
        cmd += ['-select_streams', stream]
    cmd += ['-show_entries', entries, '-of', 'default=nw=1:nk=1', path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return [x for x in r.stdout.strip().splitlines() if x != '']

def hms(t, comma=False):
    ms = int(round((t - int(t)) * 1000))
    t = int(t)
    s = '%d:%02d:%02d' % (t // 3600, (t % 3600) // 60, t % 60)
    return s + (',%03d' % ms) if comma else s

def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms,   60000)
    s, ms = divmod(ms,    1000)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)

def parse_srt(path):
    """Return [(start, end, text)] in seconds."""
    raw = io.open(path, encoding='utf-8-sig').read().replace('\r\n', '\n')
    cues = []
    for block in raw.strip().split('\n\n'):
        lines = [l for l in block.split('\n') if l.strip() != '']
        if len(lines) < 2:
            continue
        tl = next((l for l in lines if '-->' in l), None)
        if tl is None:
            continue
        body = lines[lines.index(tl) + 1:]
        def sec(x):
            x = x.strip().replace('.', ',')
            hh, mm, rest = x.split(':')
            ss, mss = rest.split(',')
            return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(mss) / 1000.0
        a, b = tl.split('-->')
        cues.append((sec(a), sec(b), '\n'.join(body)))
    return cues

def main():
    sidetwo     = sys.argv[1] if len(sys.argv) > 1 else 'sidetwo_v5.mp4'
    missingpart = sys.argv[2] if len(sys.argv) > 2 else 'missingpart_v2.mp4'
    contents    = sys.argv[3] if len(sys.argv) > 3 else 'contents_v6.mp4'
    order = running_order(sidetwo, missingpart, contents)

    # ---- 1. every file present ---------------------------------------
    missing = [f for _, f, _ in order if not os.path.exists(os.path.join(OUT, f))]
    if missing:
        print('MISSING, nothing built:'); [print('   ', m) for m in missing]
        return 1

    # ---- 2. every stream identical -----------------------------------
    print('%-38s %-28s %10s' % ('film', 'video / audio', 'duration'))
    ref, segs, total = None, [], 0.0
    for title, f, _ in order:
        p = os.path.join(OUT, f)
        v = probe(p, 'stream=codec_name,width,height,r_frame_rate', 'v:0')
        a = probe(p, 'stream=codec_name,sample_rate,channels',      'a:0')
        d = float(probe(p, 'format=duration')[0])
        sig = tuple(v + a)
        if ref is None:
            ref = sig
        elif sig != ref:
            print('STREAM MISMATCH in %s' % f)
            print('   expected %s' % (ref,)); print('   got      %s' % (sig,))
            print('a -c copy join would desync. Nothing built.')
            return 2
        print('%-38s %-28s %9.2fs' % (f, '/'.join(v[:1] + a[:1]), d))
        segs.append((title, f, total, d)); total += d
    print('\nall %d segments share: %s' % (len(order), ', '.join(ref)))
    print('expected total: %.2f s  =  %s\n' % (total, hms(total)))

    # ---- 3. join ------------------------------------------------------
    lst = os.path.join(OUT, 'fullcourse_list.txt')
    with io.open(lst, 'w', encoding='utf-8') as fh:
        for _, f, _, _ in segs:
            fh.write("file '%s'\n" % f.replace("'", r"'\''"))
    dest = os.path.join(OUT, 'fullcourse_v1.mp4')
    print('joining -> %s' % dest)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0',
                        '-i', lst, '-c', 'copy', '-movflags', '+faststart',
                        '-y', dest])
    if r.returncode != 0:
        print('ffmpeg failed'); return 3

    got = float(probe(dest, 'format=duration')[0])
    gotv = probe(dest, 'stream=width,height,nb_frames', 'v:0')
    print('built: %s  %s  %.2f s (%s)' % (dest, 'x'.join(gotv[:2]), got, hms(got)))
    drift = got - total
    print('drift vs sum of parts: %+.3f s  %s'
          % (drift, 'OK' if abs(drift) < 1.0 else '*** CHECK THIS ***'))

    # ---- 4. one master caption file -----------------------------------
    out_srt, n = [], 0
    for title, f, start, d in segs:
        sc = dict((x[1], x[2]) for x in order)[f]
        sp = os.path.join(OUT, sc)
        if not os.path.exists(sp):
            print('no caption for %s, skipped' % f); continue
        for a, b, text in parse_srt(sp):
            n += 1
            out_srt.append('%d\n%s --> %s\n%s\n'
                           % (n, srt_time(a + start), srt_time(b + start), text))
    msrt = os.path.join(OUT, 'fullcourse_v1.srt')
    io.open(msrt, 'w', encoding='utf-8').write('\n'.join(out_srt))
    print('captions: %s  (%d cues)' % (msrt, n))

    # ---- 5. the chapter list, measured not typed ----------------------
    print('\n---- YouTube chapters ----')
    for title, f, start, d in segs:
        print('%s %s' % ('0:00' if start == 0 else hms(start), title))
    return 0

if __name__ == '__main__':
    sys.exit(main())
