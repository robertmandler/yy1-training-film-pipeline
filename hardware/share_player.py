"""The searchable player page: ask for a thing, land on that second.

Robert, 2026-12-03: "I need this to also be with a search engine at a later
time that a person can ask about something and they would be taken to that
time in the video." Then: "a live page where it had either an index or table
of contents that would take you to that part of the video." Then: "all of
that is for next week." This is that, built 2026-12-08.

It supersedes the ten-button chapter list inside make_share.py, which is kept
there with a banner rather than deleted. Ten buttons on a sixty-eight step
film is a table of contents, not an index: "where do I set the password" has
to land on step 10, not on Part 2.

WHAT MAKES THE SEARCH WORK
The narration speaks numbers as words - "step fifty eight", "lane fifty
three" - so searching the spoken text alone never finds "CN140" or "69.53".
Every scene therefore carries four written fields beside the narration:
title, detail, expect and warn. Those are where the part numbers, the
coordinates and the nozzle names actually live. Search runs over all of them
plus the narration, the kicker and the manual citation.

Index files built before 2026-12-08 have no detail/expect/warn, because
write_index did not emit them yet. Rather than force a ninety minute
re-render to get a search page, this joins back to make_steps.SHEETS on the
step id to recover them. Index first, sheet second.

TWO HOSTS, ONE PAGE
    local      <video src="tutorial.mp4">, opens from a USB stick, no
               network, no install. This is the one for the bench.
    youtube    the IFrame API against an unlisted video id, so the same
               index works as a link he can send to someone.

    py share_player.py                      write SHARE/index.html
    py share_player.py --youtube ABC123xyz  the link version, SHARE/live.html
"""
import io
import json
import os
import re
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
INDEX = os.path.join(FILM, 'INDEX.json')

TITLE = 'NeoDen YY1 to ESP-FLY'
SUB = 'Machine setup and board production, end to end'
ORG = 'Delia Distributing Inc.'


def _sheet_fields():
    """step id -> the written fields, for indexes built before 2026-12-08."""
    try:
        sys.path.insert(0, HW)
        import make_steps as ST
    except Exception:
        return {}
    out = {}
    for sh in ST.SHEETS:
        for st in sh['steps']:
            out[st['id']] = {k: st.get(k) for k in
                             ('detail', 'expect', 'warn', 'cite')}
    return out


def entries(idx):
    """Flatten the index into one searchable row per step.

    Title cards are dropped on purpose. A chapter card has no narration and
    nothing to find; its chapter already appears as a heading in the rail.
    """
    extra = _sheet_fields()
    chapters = {c['id']: c for c in idx['chapters']}
    order = [c['id'] for c in idx['chapters']]
    rows = []
    for sc in idx['scenes']:
        if sc.get('type') != 'step':
            continue
        sid = sc.get('scene') or ''
        m = re.match(r'^p(\d+)$', sid)
        ex = extra.get(sid, {})
        rows.append({
            'n': int(m.group(1)) if m else 0,
            'id': sid,
            't': sc['in_master'],
            'd': sc.get('duration', 0),
            'ch': order.index(sc['chapter']) if sc['chapter'] in order else 0,
            'chTitle': chapters.get(sc['chapter'], {}).get('title', ''),
            'title': sc.get('title') or '',
            'kicker': sc.get('kicker') or '',
            'cite': sc.get('cite') or ex.get('cite') or '',
            'detail': sc.get('detail') or ex.get('detail') or '',
            'expect': sc.get('expect') or ex.get('expect') or '',
            'warn': sc.get('warn') or ex.get('warn') or '',
            'text': sc.get('text') or '',
        })
    rows.sort(key=lambda r: r['t'])
    return rows


def build(idx, video='tutorial.mp4', youtube=None):
    rows = entries(idx)
    chapters = [{'title': c['title'], 'start': c['start'],
                 'duration': c['duration']} for c in idx['chapters']]
    data = {
        'title': TITLE, 'sub': SUB, 'org': ORG,
        'video': video, 'youtube': youtube or '',
        'built': idx.get('built', ''),
        'duration': idx.get('master_duration', 0),
        'chapters': chapters, 'steps': rows,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    # </script> inside narration would end the tag early. None of it does
    # today, but the narration is edited constantly and this costs nothing.
    blob = blob.replace('</', '<\\/')
    return PAGE.replace('{{DATA}}', blob).replace('{{TITLE}}', TITLE)


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title>
<style>
 :root{--ink:#0d1014;--pan:#161b21;--line:#242b33;--paper:#f2f0ec;
       --accent:#ff6b35;--mut:#8b939c;--ok:#36c08a}
 *{box-sizing:border-box}
 html,body{height:100%}
 body{margin:0;background:var(--ink);color:var(--paper);
   font:16px/1.55 "Segoe UI Variable Text","Segoe UI",system-ui,Arial,sans-serif;
   -webkit-font-smoothing:antialiased}
 header{padding:18px 24px 14px;border-bottom:1px solid var(--line);
   display:flex;align-items:flex-end;gap:18px;flex-wrap:wrap}
 .org{color:var(--accent);font-size:11px;letter-spacing:1.6px;
   text-transform:uppercase;font-weight:700}
 h1{margin:2px 0 0;font-size:23px;letter-spacing:-.3px;font-weight:650}
 .sub{color:var(--mut);font-size:14px}
 .meta{margin-left:auto;color:var(--mut);font-size:13px;
   font-variant-numeric:tabular-nums}
 .wrap{display:flex;gap:20px;padding:20px 24px 36px;align-items:flex-start;
   flex-wrap:wrap}
 .stage{flex:1 1 620px;min-width:320px;position:sticky;top:20px}
 video,#yt{width:100%;aspect-ratio:16/9;background:#000;border-radius:12px;
   display:block;border:0}
 .now{margin-top:12px;min-height:58px}
 .now .k{color:var(--accent);font-size:11px;letter-spacing:1.5px;
   text-transform:uppercase;font-weight:700}
 .now .h{font-size:19px;font-weight:650;margin-top:3px}
 .now .d{color:var(--mut);font-size:14px;margin-top:2px}
 .side{flex:0 0 420px;min-width:300px;display:flex;flex-direction:column;
   max-height:calc(100vh - 120px)}
 .q{position:relative}
 .q input{width:100%;padding:12px 38px 12px 38px;border-radius:10px;
   border:1px solid var(--line);background:var(--pan);color:var(--paper);
   font:inherit;font-size:15px;outline:none}
 .q input:focus{border-color:var(--accent)}
 .q .mag{position:absolute;left:13px;top:11px;color:var(--mut)}
 .q .esc{position:absolute;right:10px;top:9px;color:var(--mut);
   border:1px solid var(--line);border-radius:6px;padding:1px 6px;
   font-size:11px;background:transparent;cursor:pointer}
 .count{color:var(--mut);font-size:12.5px;padding:9px 2px 3px;
   letter-spacing:.3px}
 .rail{overflow:auto;flex:1;scrollbar-width:thin}
 .ch{color:var(--mut);font-size:11px;letter-spacing:1.5px;font-weight:700;
   text-transform:uppercase;padding:16px 6px 7px;position:sticky;top:0;
   background:var(--ink);border-bottom:1px solid var(--line)}
 .row{display:flex;gap:11px;align-items:baseline;width:100%;text-align:left;
   background:transparent;border:0;border-bottom:1px solid #1b2128;
   color:var(--paper);padding:10px 8px;cursor:pointer;font:inherit}
 .row:hover{background:var(--pan)}
 .row.on{background:var(--pan);box-shadow:inset 3px 0 0 var(--accent)}
 .row .n{color:var(--accent);font-weight:700;font-size:12.5px;min-width:26px;
   font-variant-numeric:tabular-nums}
 .row .b{flex:1;min-width:0}
 .row .ti{font-size:15px;line-height:1.35}
 .row .sn{color:var(--mut);font-size:13px;margin-top:3px;
   overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;
   -webkit-box-orient:vertical}
 .row .at{color:var(--mut);font-size:12.5px;
   font-variant-numeric:tabular-nums}
 mark{background:rgba(255,107,53,.28);color:var(--paper);border-radius:3px;
   padding:0 1px}
 .none{color:var(--mut);padding:26px 8px;font-size:14.5px}
 .none b{color:var(--paper)}
 footer{padding:0 24px 28px;color:var(--mut);font-size:12.5px}
 kbd{border:1px solid var(--line);border-radius:5px;padding:1px 5px;
   font:inherit;font-size:11.5px;background:var(--pan)}
 @media(max-width:980px){.stage{position:static}.side{flex:1 1 100%;
   max-height:none}}
</style></head><body>
<header>
  <div>
    <div class="org"></div>
    <h1></h1>
    <div class="sub"></div>
  </div>
  <div class="meta"></div>
</header>
<div class="wrap">
  <div class="stage">
    <div id="host"></div>
    <div class="now">
      <div class="k"></div><div class="h"></div><div class="d"></div>
    </div>
  </div>
  <div class="side">
    <div class="q">
      <span class="mag">&#9906;</span>
      <input id="q" type="search" autocomplete="off" spellcheck="false"
             placeholder="Search every step - try nozzle, 69.53, magnet, CN140">
      <button class="esc" id="clr" hidden>clear</button>
    </div>
    <div class="count" id="count"></div>
    <div class="rail" id="rail"></div>
  </div>
</div>
<footer>
  <kbd>/</kbd> to search &middot; click any step to jump there &middot;
  the address bar updates, so a link lands on that second.
</footer>
<script id="D" type="application/json">{{DATA}}</script>
<script>
(function(){
"use strict";
var D = JSON.parse(document.getElementById('D').textContent);
var $ = function(s){ return document.querySelector(s); };

document.querySelector('.org').textContent = D.org;
document.querySelector('h1').textContent = D.title;
document.querySelector('.sub').textContent = D.sub;
document.querySelector('.meta').textContent =
  D.steps.length + ' steps · ' + D.chapters.length + ' chapters · '
  + Math.round(D.duration/60) + ' min' + (D.built ? ' · ' + D.built : '');

/* ---- the player, local file or youtube, behind one seek() ---------- */
var seek, getT = function(){ return 0; }, ytp = null;
var host = document.getElementById('host');

if (D.youtube) {
  host.innerHTML = '<div id="yt"></div>';
  var tag = document.createElement('script');
  tag.src = 'https://www.youtube.com/iframe_api';
  document.head.appendChild(tag);
  window.onYouTubeIframeAPIReady = function(){
    ytp = new YT.Player('yt', {
      videoId: D.youtube,
      playerVars: {rel:0, modestbranding:1, playsinline:1},
      events: {onReady: function(){ if (pending !== null) { seek(pending);
                                                           pending = null; } }}
    });
  };
  var pending = null;
  seek = function(t){
    if (ytp && ytp.seekTo) { ytp.seekTo(t, true); ytp.playVideo(); }
    else { pending = t; }
  };
  getT = function(){
    return (ytp && ytp.getCurrentTime) ? ytp.getCurrentTime() : 0;
  };
} else {
  host.innerHTML = '<video id="v" controls preload="metadata" playsinline>'
    + '<source src="' + D.video + '" type="video/mp4"></video>';
  var v = document.getElementById('v');
  seek = function(t){ v.currentTime = t; v.play(); };
  getT = function(){ return v.currentTime; };
  v.addEventListener('timeupdate', paint);
}

/* ---- search -------------------------------------------------------- */
/* One haystack per step, built once. The narration says numbers as words,
   so the written fields are what make "CN140" and "69.53" findable. */
D.steps.forEach(function(s){
  s._hay = (s.title+' '+s.detail+' '+s.expect+' '+s.warn+' '+s.kicker+' '
            +s.cite+' '+s.text+' step '+s.n+' '+s.chTitle).toLowerCase();
  s._snip = s.detail || s.expect || s.text;
});

function esc(x){ return x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

function mark(txt, terms){
  var out = txt.replace(/[&<>]/g, function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];
  });
  terms.forEach(function(t){
    if (!t) return;
    out = out.replace(new RegExp('(' + esc(t) + ')', 'ig'), '<mark>$1</mark>');
  });
  return out;
}

/* Show the window of a long narration where the match actually is, not its
   first eighty characters. A hit at second 1400 of the spoken text is
   useless if the snippet starts at the beginning. */
function snippet(s, terms){
  var base = s._snip || '';
  if (terms.length) {
    var hay = (s.detail+' '+s.expect+' '+s.warn+' '+s.text);
    var lo = hay.toLowerCase(), at = -1;
    for (var i=0;i<terms.length;i++){
      var k = lo.indexOf(terms[i]);
      if (k >= 0 && (at < 0 || k < at)) at = k;
    }
    if (at >= 0) {
      var from = Math.max(0, at - 60);
      base = (from ? '…' : '') + hay.slice(from, from + 190);
    }
  }
  return mark(base, terms);
}

function clock(t){
  var m = Math.floor(t/60), s = Math.floor(t%60);
  return m + ':' + (s < 10 ? '0' : '') + s;
}

var rail = document.getElementById('rail');
var countEl = document.getElementById('count');
var qEl = document.getElementById('q');
var clr = document.getElementById('clr');
var buttons = [];

function render(q){
  var terms = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  var hits = D.steps.filter(function(s){
    return terms.every(function(t){ return s._hay.indexOf(t) >= 0; });
  });
  buttons = [];
  rail.innerHTML = '';
  clr.hidden = !terms.length;

  if (!hits.length) {
    countEl.textContent = '';
    rail.innerHTML = '<div class="none">Nothing matches <b>'
      + mark(q, []) + '</b>.<br>Try a part number (CN140, MPU-6050), '
      + 'a coordinate (69.53), or a word from the bench sheet '
      + '(magnet, origin, peeler, standoff).</div>';
    return;
  }
  countEl.textContent = terms.length
    ? hits.length + ' of ' + D.steps.length + ' steps match'
    : D.steps.length + ' steps';

  var lastCh = -1;
  hits.forEach(function(s){
    if (s.ch !== lastCh) {
      lastCh = s.ch;
      var h = document.createElement('div');
      h.className = 'ch';
      h.textContent = s.chTitle;
      rail.appendChild(h);
    }
    var b = document.createElement('button');
    b.className = 'row';
    b.dataset.t = s.t;
    b.innerHTML = '<span class="n">' + s.n + '</span>'
      + '<span class="b"><span class="ti">' + mark(s.title, terms) + '</span>'
      + '<span class="sn">' + snippet(s, terms) + '</span></span>'
      + '<span class="at">' + clock(s.t) + '</span>';
    b.addEventListener('click', function(){
      seek(s.t);
      history.replaceState(null, '', '#t=' + Math.round(s.t));
      show(s);
    });
    rail.appendChild(b);
    buttons.push({b: b, s: s});
  });
  paint();
}

function show(s){
  document.querySelector('.now .k').textContent =
    s ? ('Step ' + s.n + ' of ' + D.steps.length
         + (s.cite ? '  ·  ' + s.cite : '')) : '';
  document.querySelector('.now .h').textContent = s ? s.title : '';
  document.querySelector('.now .d').textContent = s ? (s.detail || '') : '';
}

function paint(){
  var t = getT(), cur = null;
  for (var i = 0; i < D.steps.length; i++) {
    if (D.steps[i].t <= t + 0.25) cur = D.steps[i];
  }
  buttons.forEach(function(x){
    x.b.classList.toggle('on', cur && x.s.id === cur.id);
  });
  if (cur && cur.id !== paint._last) { paint._last = cur.id; show(cur); }
}
if (D.youtube) { setInterval(paint, 500); }

qEl.addEventListener('input', function(){ render(qEl.value); });
clr.addEventListener('click', function(){
  qEl.value = ''; render(''); qEl.focus();
});
document.addEventListener('keydown', function(e){
  if (e.key === '/' && document.activeElement !== qEl) {
    e.preventDefault(); qEl.focus(); qEl.select();
  } else if (e.key === 'Escape' && document.activeElement === qEl) {
    qEl.value = ''; render(''); qEl.blur();
  }
});

render('');
var h = /t=(\d+(?:\.\d+)?)/.exec(location.hash);
if (h) { seek(parseFloat(h[1])); }
})();
</script>
</body></html>
"""


def main():
    yt = None
    if '--youtube' in sys.argv:
        yt = sys.argv[sys.argv.index('--youtube') + 1]
    idx = json.loads(io.open(INDEX, encoding='utf-8').read())
    share = os.path.join(ROOT, 'SHARE')
    os.makedirs(share, exist_ok=True)
    name = 'live.html' if yt else 'index.html'
    out = os.path.join(share, name)
    html = build(idx, youtube=yt)
    io.open(out, 'w', encoding='utf-8').write(html)
    rows = entries(idx)
    miss = [r['n'] for r in rows if not r['detail'] and not r['expect']]
    print('%s  (%.0f KB)' % (out, os.path.getsize(out) / 1024.0))
    print('  %d steps indexed, %d chapters' % (rows and len(rows) or 0,
                                               len(idx['chapters'])))
    if miss:
        print('  WARNING: %d steps have no written fields: %s'
              % (len(miss), miss[:12]))
    else:
        print('  every step carries title + detail/expect for search')


if __name__ == '__main__':
    main()
