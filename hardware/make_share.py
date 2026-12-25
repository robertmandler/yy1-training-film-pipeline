"""Build a share package: one folder you can hand to someone.

Robert, 2026-12-04: "make sure I can send this as an app or link to someone."

Two different problems, and only one of them is solvable on this machine:

  APP   - a folder with the video and a single HTML player beside it. Open
          index.html in any browser, click a chapter, it seeks there. No
          install, no server, no internet. Zip it and it travels.
  LINK  - needs a host. A 29 minute video cannot sit on Cloudflare Pages
          (25 MB per file), so a real link means YouTube/Vimeo unlisted,
          Cloudflare Stream, or R2. All of those need Robert's account, so
          this script does not pretend to do it.

The player reads the same INDEX.json the build already emits, so chapters
here and chapters in the mp4 cannot drift apart.

    py make_share.py            build SHARE/ from the 1080p master
    py make_share.py --small    also make a heavily compressed copy
"""
import io
import json
import os
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
# Which of the two films this script is pointed at. build_film.py now gives
# each set its own folder and master name, because they used to share both
# and the last build silently replaced the other's master.
FILM_SET = 'steps' if os.environ.get('FILM_SET') == 'steps' else 'pack'
MASTER_NAME = {'steps': 'NeoDen_YY1_to_ESP-FLY_tutorial.mp4',
               'pack': 'ESP-FLY_bench_pack.mp4'}[FILM_SET]

ROOT = os.path.dirname(HW)
FILM = os.path.join(HW, 'video', 'film', FILM_SET)
SHARE = os.path.join(ROOT, 'SHARE')
MASTER = os.path.join(FILM, MASTER_NAME)
INDEX = os.path.join(FILM, 'INDEX.json')
VIDEO_NAME = 'tutorial.mp4'

sys.path.insert(0, HW)
import make_course as MC

TITLE = 'NeoDen YY1 to ESP-FLY'
SUB = 'Machine setup and board production, end to end'
ORG = 'Delia Distributing Inc.'


def encode(src, dst, crf, scale=None):
    """Re-encode for size. Chapters are carried through with -map_chapters."""
    vf = ['-vf', 'scale=%s' % scale] if scale else []
    subprocess.run([MC.FFMPEG, '-y', '-v', 'error', '-i', src,
                    '-map_chapters', '0'] + vf +
                   ['-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    '-c:a', 'aac', '-b:a', '128k', dst], check=True)
    return os.path.getsize(dst) / 1048576.0


def player_html(chapters, video=VIDEO_NAME):
    """SUPERSEDED 2026-12-08 - see share_player.py.

    This built ten chapter buttons. On a 68 step film that is a table of
    contents, not the index Robert asked for: "where do I set the
    password" has to land on step 10, not on Part 2. share_player.py
    indexes every step and searches the written fields as well as the
    narration. Kept here, unused, because the old cut still plays with it.
    """
    rows = []
    for i, c in enumerate(chapters, 1):
        t = c['start']
        rows.append(
            '<button class="ch" data-t="%.3f">'
            '<span class="n">%02d</span>'
            '<span class="t">%s</span>'
            '<span class="at">%d:%02d</span></button>'
            % (t, i, c['title'].replace('&', '&amp;').replace('<', '&lt;'),
               int(t // 60), int(t % 60)))
    return TEMPLATE.replace('{{ROWS}}', '\n'.join(rows)) \
                   .replace('{{VIDEO}}', video) \
                   .replace('{{TITLE}}', TITLE) \
                   .replace('{{SUB}}', SUB) \
                   .replace('{{ORG}}', ORG) \
                   .replace('{{N}}', str(len(chapters)))


# Single file, no frameworks, no network. It has to open from a USB stick on
# a machine that has never heard of this project.
TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title>
<style>
 :root{--ink:#14171b;--paper:#f4f2ee;--accent:#e05e20;--mut:#8d9398}
 *{box-sizing:border-box}
 body{margin:0;background:var(--ink);color:var(--paper);
      font:16px/1.5 "Segoe UI",system-ui,-apple-system,Arial,sans-serif}
 header{padding:22px 26px 16px;border-bottom:4px solid var(--accent)}
 h1{margin:0;font-size:26px;letter-spacing:-.2px}
 .sub{color:var(--mut);font-size:15px;margin-top:4px}
 .org{color:var(--accent);font-size:12px;letter-spacing:1.4px;
      text-transform:uppercase;font-weight:700}
 .wrap{display:flex;gap:22px;padding:22px 26px 40px;align-items:flex-start;
       flex-wrap:wrap}
 .stage{flex:1 1 640px;min-width:320px}
 video{width:100%;background:#000;border-radius:10px;display:block}
 .side{flex:0 0 360px;max-height:70vh;overflow:auto}
 .side h2{font-size:13px;letter-spacing:1.4px;text-transform:uppercase;
          color:var(--mut);margin:0 0 10px}
 .ch{display:flex;gap:12px;align-items:baseline;width:100%;text-align:left;
     background:transparent;border:0;border-bottom:1px solid #262b31;
     color:var(--paper);padding:11px 8px;cursor:pointer;font:inherit}
 .ch:hover{background:#1c2127}
 .ch.on{background:#1c2127;box-shadow:inset 3px 0 0 var(--accent)}
 .n{color:var(--accent);font-weight:700;font-size:13px;min-width:22px}
 .t{flex:1}
 .at{color:var(--mut);font-size:13px;font-variant-numeric:tabular-nums}
 footer{padding:0 26px 30px;color:var(--mut);font-size:13px}
 @media(max-width:900px){.side{flex:1 1 100%;max-height:none}}
</style></head><body>
<header>
  <div class="org">{{ORG}}</div>
  <h1>{{TITLE}}</h1>
  <div class="sub">{{SUB}} &middot; {{N}} chapters</div>
</header>
<div class="wrap">
  <div class="stage">
    <video id="v" controls preload="metadata" playsinline>
      <source src="{{VIDEO}}" type="video/mp4">
    </video>
  </div>
  <div class="side">
    <h2>Chapters</h2>
    {{ROWS}}
  </div>
</div>
<footer>Open this file in any browser. No install and no internet needed &mdash;
keep <code>{{VIDEO}}</code> in the same folder.</footer>
<script>
 var v = document.getElementById('v');
 var bs = [].slice.call(document.querySelectorAll('.ch'));
 bs.forEach(function(b){
   b.addEventListener('click', function(){
     v.currentTime = parseFloat(b.dataset.t);
     v.play();
   });
 });
 // highlight whichever chapter is playing
 v.addEventListener('timeupdate', function(){
   var t = v.currentTime, cur = null;
   bs.forEach(function(b){
     if (parseFloat(b.dataset.t) <= t + 0.25) cur = b;
   });
   bs.forEach(function(b){ b.classList.toggle('on', b === cur); });
 });
</script>
</body></html>
"""


from youtube_pack import youtube_pack   # noqa: E402


def main(small=False):
    if not os.path.exists(MASTER):
        print('master not built yet:', MASTER)
        return
    os.makedirs(SHARE, exist_ok=True)
    idx = json.loads(io.open(INDEX, encoding='utf-8').read())
    chapters = idx['chapters']

    dst = os.path.join(SHARE, VIDEO_NAME)
    print('encoding share copy (1080p, faststart)...')
    mb = encode(MASTER, dst, 23)
    print('  %s  %.0f MB' % (VIDEO_NAME, mb))

    if small:
        d2 = os.path.join(SHARE, 'tutorial_720p.mp4')
        mb2 = encode(MASTER, d2, 27, '1280:720')
        print('  tutorial_720p.mp4  %.0f MB' % mb2)

    # The searchable index, not the ten-button list. player_html above
    # is kept but no longer wired in.
    import share_player as SP
    io.open(os.path.join(SHARE, 'index.html'), 'w',
            encoding='utf-8').write(SP.build(idx, video=VIDEO_NAME))

    io.open(os.path.join(SHARE, 'YOUTUBE - paste this.txt'), 'w',
            encoding='utf-8').write(youtube_pack(idx))

    io.open(os.path.join(SHARE, 'READ ME FIRST.txt'), 'w',
            encoding='utf-8').write(
        '%s\n%s\n\n'
        'Open index.html in any web browser.\n'
        'Click a chapter on the right to jump to it.\n\n'
        'Keep index.html and %s together in the same folder.\n'
        'Nothing to install. No internet needed.\n\n'
        '%d chapters, %d minutes.\n'
        % (TITLE, ORG, VIDEO_NAME,
           len(chapters), round(idx['master_duration'] / 60)))

    tot = sum(os.path.getsize(os.path.join(SHARE, f))
              for f in os.listdir(SHARE)) / 1048576.0
    print('\n%s  (%.0f MB total)' % (SHARE, tot))
    print('Zip that folder and it travels as one piece.')


if __name__ == '__main__':
    main('--small' in sys.argv)
