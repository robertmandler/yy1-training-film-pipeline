"""Build INDEX.html for the comic training programme.

Run:  py make_comic_index.py

WHY THIS EXISTS. hardware/video/comic/ holds forty-odd mp4 files: every
cut ever rendered, because nothing is deleted - an earlier cut is kept
and superseded, never overwritten. That is the right rule for an
archive and a useless one for a learner, who needs to know WHICH
eleven files to watch and IN WHAT ORDER.

Durations are read from the files themselves with ffprobe, never typed
in here, so the index cannot drift away from what is on disk. A file
named below that is missing is reported, not silently skipped.

TWO CUTS OF PART FOUR, from 16 Dec 2026. Each lane film now exists
twice: the sequential cut, which decays as Robert's ledger says and is
right for watching part four straight through, and the STANDALONE cut,
which teaches every step in full for someone who opened that one film
on its own at a bench. They are alternatives, not extras - you watch
one or the other, never both - so the standalone set is listed under
its part but deliberately LEFT OUT of every total on the page. Adding
it in would claim the programme is an hour and a half longer than it
is.
"""
import os, subprocess, sys, html, datetime, json

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, 'video', 'comic')
OUT = os.path.join(VID, 'INDEX.html')

# (part label, title, [(file, caption)], note, alt)
#
# `alt` is (heading, [(file, caption)]) - films that REPLACE the ones
# above for a different way of watching, so they are listed, checked for
# existence, and never counted into a total. See the module docstring.
# Part four is three stages: the reels, then the nine strip lanes, then
# the check that counts all twelve. See the sequencing note in
# make_comic.py - the check only makes sense after the lanes are in.
LANES = [(53, '200 ohm'), (55, '0.01 uF'), (56, '100 ohm'),
         (57, 'SI2300 MOSFETs'), (58, 'MPU-6050, 12 mm lane'),
         (59, 'green LED'), (60, '150 ohm'), (61, 'red LED'),
         (62, 'white LED')]

PARTS = [
    ('Start here', 'The Manual of Films',
     [('contents_corrected_2026-12-24.mp4', 'What is in all ten parts and the appendix, and how to find your part')],
     'CORRECTED 24 DECEMBER 2026. A yellow bar across the top of a film '
     'means the plan changed after it was made: follow the bar, not the '
     'voice. Watch this one first. It is the table of contents: one panel per '
     'part, what each covers, when to open it, and the one safety warning '
     'that is true from the moment the board has firmware on it.', None),
    ('1',  'The machine, cold start',
     [('coldstart_corrected_2026-12-24.mp4', 'Eleven steps, from power on')], '', None),
    ('2',  'Calibration, in order',
     [('calibrate_barred_2026-12-24.mp4', 'Ten steps. The order is the lesson')], '', None),
    ('3',  'The board carrier',
     [('carrier_barred_2026-12-24.mp4', 'Six steps')], '', None),
    ('4',  'Loading the lanes',
     [('reels_corrected_2026-12-24.mp4', 'The numbering rule, then lanes 1, 2 and 3 - the three reels')]
     + [('lane%d_barred_2026-12-24.mp4' % n, 'Lane %d - %s' % (n, v)) for n, v in LANES]
     + [('traycheck_corrected_2026-12-24.mp4', 'All twelve feeders against the map. Watch this one LAST')],
     'Three reels and nine strip lanes, about half the whole programme. '
     'Lane 54 is not used any more: the diodes moved to reel feeder 3 on '
     '22 December 2026, and its old films, lane54_motion8.mp4 and '
     'lane54_solo.mp4, are kept but should not be followed. THE LIST ABOVE IS '
     'THE SITTING-DOWN CUT: watch the reels first, then the nine strip '
     'lanes in order, then the final check last. These films teach in full '
     'the first few times and in short form after that, so lane 53 '
     'explains every screen and by lane 60 the same steps are one line '
     'each - which is right if you watched 53 first and wrong if you did '
     'not. LOADING ONE LANE TODAY? Use the standalone cut below instead.',
     ('Standalone cuts - one lane at a bench',
      [('lane%d_solo_barred_2026-12-24.mp4' % n,
        'Lane %d - %s. Every step in full; assumes you have watched '
        'nothing' % (n, v)) for n, v in LANES])),
    ('5',  'Pick height',
     [('pickheight_barred_2026-12-24.mp4',
       'Six steps. Six lanes for the bottom side, then nine for the top')], '', None),
    ('6',  'Nozzles, and where each lives',
     [('nozzles_barred_2026-12-24.mp4', 'Six steps')], '', None),
    ('7',  'Paste and the board',
     [('pasteboard_barred_2026-12-24.mp4', 'Eight steps')], '', None),
    ('8',  'Run it',
     [('runit_barred_2026-12-24.mp4', 'Six steps')], '', None),
    ('9',  'Side two, by hand',
     [('sidetwo_barred_2026-12-24.mp4', 'Eight steps. The machine places these twenty parts now; watch this for the wire and the battery connector')],
     '', None),
    ('10', 'Make it fly',
     [('makeitfly_barred_2026-12-24.mp4', 'Seven steps. Read the safety part twice')],
     '', None),
    # Not in the running order, and deliberately not numbered: nothing
    # before it depends on it and nothing after it assumes it has been
    # watched. check_stated_minutes() skips any label that is not a
    # digit, so an appendix cannot make the contents film look wrong.
    ('Appendix', 'Missing a part',
     [('missingpart_corrected_2026-12-24.mp4',
       'A part was not picked, or landed crooked. How to place that '
       'one part without running the whole file again')],
     'Open this one when a board comes off the machine with a gap in '
     'it, or with a part sitting crooked, and you want to fix that one '
     'part rather than start the file again. The answer is the '
     'machine\'s own, from the NeoDen manual, page 13, section 3.2.4, '
     'item 5: in Preview mode you enter the designator and continue, '
     'and it mounts from that component.',
     None),
]


def secs(path):
    """Duration in seconds, or None if ffprobe cannot read it."""
    try:
        out = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'csv=p=0', path],
            capture_output=True, text=True, timeout=30)
        return float(out.stdout.strip())
    except Exception:
        return None


def hms(s):
    s = int(round(s))
    return '%d:%02d:%02d' % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 \
        else '%d:%02d' % (s // 60, s % 60)


def measure(files, missing):
    """[(file, caption)] -> ([(file, caption, seconds_or_None)], total).

    A missing or unreadable file is recorded in `missing` and kept in the
    list with a duration of None, so it is shown on the page as missing
    rather than quietly vanishing from it.
    """
    items, total = [], 0.0
    for fn, cap in files:
        path = os.path.join(VID, fn)
        if not os.path.exists(path):
            missing.append(fn)
            items.append((fn, cap, None))
            continue
        d = secs(path)
        if d is None:
            missing.append(fn + ' (unreadable)')
        else:
            total += d
        items.append((fn, cap, d))
    return items, total


def check_stated_minutes():
    """Does the contents FILM still agree with the files on disk?

    The contents film speaks each part's length out loud, so unlike every
    other number on this page that one is baked into a rendered mp4 and
    cannot re-measure itself. make_comic.TOC_MIN is where those rounded
    minutes live; this compares them against what ffprobe says now.

    It is a WARNING, not a failure. A recut that moves a part by thirty
    seconds leaves the spoken figure still right to the nearest minute;
    only a drift past half a minute of the rounding boundary means the
    film is actually saying something false, and then the contents film
    needs re-rendering, which is a decision, not a build step.
    """
    try:
        sys.path.insert(0, HERE)
        from make_comic import TOC_MIN
    except Exception as e:
        return ['could not read TOC_MIN from make_comic.py (%s)' % e]
    drift = []
    for label, title, files, note, alt in PARTS:
        # The appendix is not numbered, so it is keyed by name rather than
        # skipped: the contents film speaks its length out loud like any
        # part's, and an unchecked spoken number is what this guards.
        if label == 'Appendix':
            if 'appendix' not in TOC_MIN:
                continue
            _items, total = measure(files, [])
            said, real = TOC_MIN['appendix'], total / 60.0
            if abs(said - real) > 0.5:
                drift.append('the appendix: the contents film says about '
                             '%d minute(s), the files measure %.1f'
                             % (said, real))
            continue
        if not label.isdigit():
            continue
        n = int(label)
        if n not in TOC_MIN:
            continue
        _items, total = measure(files, [])
        said, real = TOC_MIN[n], total / 60.0
        if abs(said - real) > 0.5:
            drift.append('part %d: the contents film says about %d minute(s), '
                         'the files measure %.1f' % (n, said, real))
    return drift


PLAY = os.path.join(VID, 'PLAY.html')


# The player page. Kept as one string so the generator stays readable; the
# only thing substituted into it is the film list, as JSON.
PLAYER_HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Films - NeoDen YY1 to ESP-FLY</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#15161a;color:#e9e6df;
  font:15px/1.45 "Segoe UI",system-ui,sans-serif;overflow:hidden}
#wrap{display:flex;height:100%}
#list{width:360px;flex:0 0 360px;overflow-y:auto;background:#1c1e24;
  border-right:1px solid #2c2f38}
#list h1{font-size:1rem;padding:16px 16px 4px;color:#fff;letter-spacing:.02em}
#list .sub{padding:0 16px 12px;color:#8b93a3;font-size:.8rem}
.part{padding:11px 16px 3px;color:#ffc714;font-weight:700;font-size:.76rem;
  letter-spacing:.09em;text-transform:uppercase}
.part.alt{color:#5fd08a}
.film{display:flex;gap:9px;align-items:baseline;padding:7px 16px;
  cursor:pointer;border-left:3px solid transparent}
.film:hover{background:#252832}
.film.on{background:#2f3340;border-left-color:#ffc714}
.film .t{flex:1;font-size:.87rem}
.film .d{color:#79808f;font-size:.76rem;font-variant-numeric:tabular-nums}
.film .q{color:#5fd08a;font-size:.62rem;font-weight:700;letter-spacing:.06em}
#stage{flex:1;display:flex;flex-direction:column;background:#000;min-width:0}
video{flex:1;width:100%;height:100%;background:#000;min-height:0}
#bar{flex:0 0 auto;padding:9px 16px;background:#1c1e24;
  border-top:1px solid #2c2f38;display:flex;gap:16px;align-items:center}
#now{flex:1;font-size:.9rem;color:#e9e6df;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
#keys{color:#79808f;font-size:.76rem}
#empty{flex:1;display:flex;align-items:center;justify-content:center;
  color:#5a6170;font-size:1rem;text-align:center;padding:40px}
</style></head><body>
<div id="wrap">
  <nav id="list">
    <h1>Films</h1>
    <div class="sub">NeoDen YY1 &rarr; ESP-FLY. Click a film to play it.</div>
    <div id="nav"></div>
  </nav>
  <main id="stage">
    <div id="empty">Pick a film on the left.</div>
    <video id="v" controls preload="metadata" style="display:none"></video>
    <div id="bar"><div id="now">Nothing playing</div>
      <div id="keys">space play &middot; &larr; &rarr; 10s &middot; F full screen</div></div>
  </main>
</div>
<script>
var DATA = __DATA__;
var v = document.getElementById('v'), nav = document.getElementById('nav'),
    now = document.getElementById('now'), empty = document.getElementById('empty');
var cur = null;

function mmss(s){var m=Math.floor(s/60),x=Math.round(s%60);
  if(x===60){m++;x=0}return m+':'+(x<10?'0':'')+x}

DATA.forEach(function(g){
  var h=document.createElement('div');
  h.className='part'+(g.alt?' alt':'');
  h.textContent=(g.alt?'':'Part '+g.label+' — ')+g.title;
  nav.appendChild(h);
  g.films.forEach(function(f){
    var d=document.createElement('div');
    d.className='film'; d.dataset.file=f.f;
    var q=f.f.indexOf('_4k.mp4')>-1?'<span class="q">4K</span>':'';
    d.innerHTML='<span class="t">'+f.c.replace(/</g,'&lt;')+'</span>'+q+
                '<span class="d">'+mmss(f.d)+'</span>';
    d.onclick=function(){play(f,d)};
    nav.appendChild(d);
  });
});

function play(f,el){
  if(cur) cur.classList.remove('on');
  el.classList.add('on'); cur=el;
  empty.style.display='none'; v.style.display='';
  while(v.firstChild) v.removeChild(v.firstChild);

  // Resume where this film was left, but only if it was left in the middle.
  // Restoring a film that ran to the end would reopen it on the last frame.
  //
  // The listener goes on BEFORE the src. Setting src starts loading at once,
  // and for a file the browser already has cached, loadedmetadata can fire
  // before the next statement runs - so a handler attached after the src is
  // never called. That bug only shows on a FAST load, which is why it looked
  // fine the first time and failed on the replay. seek() is also called
  // directly in case metadata is somehow ready already.
  var k='pos:'+f.f, p=parseFloat(localStorage.getItem(k)||'0');
  function seek(){ if(p>5 && v.duration && p < v.duration-10) v.currentTime=p; }
  v.onloadedmetadata=seek;
  v.src=f.f;
  if(v.readyState>=1) seek();

  if(f.v){var t=document.createElement('track');
    t.kind='captions'; t.srclang='en'; t.label='English'; t.src=f.v;
    v.appendChild(t);}
  now.textContent=f.c;
  v.play().catch(function(){});
}

v.addEventListener('timeupdate',function(){
  if(cur) localStorage.setItem('pos:'+cur.dataset.file, v.currentTime);
});

document.addEventListener('keydown',function(e){
  if(e.target.tagName==='INPUT') return;
  if(e.key===' '){e.preventDefault(); v.paused?v.play():v.pause();}
  else if(e.key==='ArrowRight') v.currentTime+=10;
  else if(e.key==='ArrowLeft')  v.currentTime-=10;
  else if(e.key==='f'||e.key==='F'){
    if(document.fullscreenElement) document.exitFullscreen();
    else v.requestFullscreen();}
});
</script></body></html>
"""


def best_cut(fn):
    """The file to actually play: a 4K master if one has been rendered.

    The index deliberately lists the 1080p names, because those are the
    names everything else refers to and the two cuts share a timeline
    exactly. The player is free to prefer the better picture, and falls
    back the moment the 4K file is not there, so a half-finished 4K pass
    never leaves the player pointing at a file that does not exist.
    """
    alt = fn[:-4] + '_4k.mp4'
    return alt if os.path.exists(os.path.join(VID, alt)) else fn


def write_player(rows):
    """A full-screen player for the laptop, from the same list as the index.

    Written here rather than as its own file on purpose. A second copy of
    the film list is a second thing to forget: the index and the player
    would agree on the day they were written and drift from then on. They
    are generated from `rows` in one pass, so they cannot disagree about
    which films exist or what they are called.
    """
    items = []
    for label, title, part_items, part_total, note, alt_head, alt_items in rows:
        group = []
        for fn, cap, d in (part_items or ()):
            if d is None:
                continue                      # missing file: not playable
            group.append((best_cut(fn), cap, d, fn))
        if group:
            items.append((label, title, group, False))
        if alt_items:
            group = [(best_cut(fn), cap, d, fn)
                     for fn, cap, d in alt_items if d is not None]
            if group:
                items.append((label, alt_head, group, True))

    def captions(played, listed):
        """The caption file for a film, whichever cut is being played.

        Captions are named after the cut the index lists - `contents.vtt`,
        not `contents_4k.vtt` - because that is the film they were measured
        against. The two cuts of a film share a timeline exactly, so the
        same file fits both, and looking it up under the played name finds
        nothing and silently shows no captions at all. Try the listed name
        first, then the played one.
        """
        for stem in (listed[:-4], played[:-4]):
            if os.path.exists(os.path.join(VID, stem + '.vtt')):
                return stem + '.vtt'
        return None

    data = []
    for label, title, group, is_alt in items:
        data.append({'label': label, 'title': title, 'alt': is_alt,
                     'films': [{'f': f, 'c': c, 'd': d,
                                'v': captions(f, orig)}
                               for f, c, d, orig in group]})

    body = PLAYER_HTML.replace('__DATA__', json.dumps(data))
    with open(PLAY, 'w', encoding='utf-8') as f:
        f.write(body)
    n = sum(len(g['films']) for g in data)
    n4k = sum(1 for g in data for x in g['films'] if x['f'].endswith('_4k.mp4'))
    print('wrote %s  (%d films playable, %d of them 4K)' % (PLAY, n, n4k))


def main():
    rows, total, missing = [], 0.0, []
    for label, title, files, note, alt in PARTS:
        items, part_total = measure(files, missing)
        total += part_total
        alt_items, alt_head = None, None
        if alt:
            alt_head, alt_files = alt
            # Measured so a missing standalone cut is still reported, and
            # then thrown away: an alternate cut is not extra runtime.
            alt_items, _alt_total = measure(alt_files, missing)
        rows.append((label, title, items, part_total, note,
                     alt_head, alt_items))

    out = []
    out.append('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">')
    out.append('<title>ESP-FLY on the NeoDen YY1 - the training programme</title>')
    out.append('<style>'
               'body{font:16px/1.55 system-ui,sans-serif;max-width:60rem;'
               'margin:2rem auto;padding:0 1.25rem;color:#15181d;'
               'background:#faf7f2}'
               'h1{font-size:1.65rem;margin:0 0 .2rem}'
               '.sub{color:#5d646e;margin:0 0 1.6rem}'
               '.part{border-top:2px solid #15181d;padding:.9rem 0 .4rem}'
               '.ph{display:flex;align-items:baseline;gap:.7rem}'
               '.n{font-weight:700;font-size:1.15rem;min-width:2.6rem}'
               '.t{font-weight:700;font-size:1.15rem;flex:1}'
               '.d{color:#5d646e;font-variant-numeric:tabular-nums}'
               '.note{color:#7a4a12;background:#fdf3e0;border-left:3px solid '
               '#d9a441;padding:.45rem .7rem;margin:.55rem 0;font-size:.92rem}'
               'ul{list-style:none;padding:0;margin:.5rem 0 0}'
               'li{display:flex;gap:.7rem;align-items:baseline;padding:.2rem 0;'
               'border-bottom:1px solid #e8e2d8}'
               'li:last-child{border-bottom:none}'
               'a{color:#0b5bd3;text-decoration:none}a:hover{text-decoration:underline}'
               '.cap{color:#5d646e;flex:1;font-size:.92rem}'
               '.gone{color:#b00020;font-weight:700}'
               # The standalone cuts are an ALTERNATIVE, so they are set
               # apart and tinted rather than listed flush with the films
               # they replace - the page has to make "one or the other"
               # readable at a glance, not just say it in the note.
               '.alt{margin:.7rem 0 .2rem;padding:.55rem .8rem;'
               'background:#eef4ee;border-left:3px solid #2f9e44;'
               'border-radius:3px}'
               '.alth{font-weight:700;color:#1d5b2c;font-size:.95rem}'
               '.altn{color:#45604d;font-size:.86rem;margin:.45rem 0 0}'
               'footer{margin-top:2.2rem;border-top:2px solid #15181d;'
               'padding-top:.8rem;color:#5d646e;font-size:.9rem}'
               '</style></head><body>')
    out.append('<h1>ESP-FLY on the NeoDen YY1</h1>')
    n_alt = sum(len(r[6] or ()) for r in rows)
    out.append('<p class="sub">The comic training programme, in order. '
               'Ten parts and a contents film: %d films, %s total, '
               'plus %d standalone lane cuts. Built %s.</p>'
               % (sum(len(r[2]) for r in rows), hms(total), n_alt,
                  datetime.date.today().isoformat()))
    out.append('<p class="note"><strong>This folder also holds every earlier '
               'cut.</strong> Nothing is ever deleted here, so there are far '
               'more files on disk than films in this list. The files named '
               'below are the ones to watch; anything else is a superseded '
               'version kept for the record.</p>')

    for label, title, items, part_total, note, alt_head, alt_items in rows:
        out.append('<div class="part"><div class="ph">'
                   '<span class="n">%s</span><span class="t">%s</span>'
                   '<span class="d">%s</span></div>'
                   % (html.escape(label), html.escape(title), hms(part_total)))
        if note:
            out.append('<div class="note">%s</div>' % html.escape(note))
        out.append('<ul>')
        for fn, cap, d in items:
            if d is None:
                out.append('<li><span class="gone">MISSING: %s</span></li>'
                           % html.escape(fn))
            else:
                out.append('<li><a href="%s">%s</a>'
                           '<span class="cap">%s</span>'
                           '<span class="d">%s</span></li>'
                           % (html.escape(fn), html.escape(fn),
                              html.escape(cap), hms(d)))
        # Close the sequential list BEFORE the alternate block opens: the
        # standalone cuts are a sibling of that list, not an item in it.
        out.append('</ul>')
        if alt_items:
            out.append('<div class="alt"><div class="alth">%s</div><ul>'
                       % html.escape(alt_head))
            for fn, cap, d in alt_items:
                if d is None:
                    out.append('<li><span class="gone">MISSING: %s</span>'
                               '</li>' % html.escape(fn))
                else:
                    out.append('<li><a href="%s">%s</a>'
                               '<span class="cap">%s</span>'
                               '<span class="d">%s</span></li>'
                               % (html.escape(fn), html.escape(fn),
                                  html.escape(cap), hms(d)))
            out.append('</ul><p class="altn">These replace the nine lane films '
                       'above, they are not additional to them - so they '
                       'are not counted in any total on this page.</p>'
                       '</div>')
        out.append('</div>')

    out.append('<footer>Generated by hardware/make_comic_index.py. '
               'Durations are read from the files with ffprobe, not typed in, '
               'so this page cannot drift from what is on disk. '
               'Re-run it after any render.</footer></body></html>')

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))

    print('wrote %s' % OUT)
    write_player(rows)
    print('%d films, %s total, plus %d standalone lane cuts (not counted)'
          % (sum(len(r[2]) for r in rows), hms(total), n_alt))
    for d in check_stated_minutes():
        print('DRIFT: %s' % d)
        print('       The contents film SPEAKS that figure, so fixing it '
              'means re-rendering contents.mp4.')
    if missing:
        print('MISSING (%d): %s' % (len(missing), ', '.join(missing)))
        return 1
    print('every file in the index exists')
    return 0


if __name__ == '__main__':
    sys.exit(main())
