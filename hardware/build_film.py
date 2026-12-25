"""Bridge: bench pack content -> narration -> Remotion spec -> MP4.

The division of labour:
  * Python owns the CONTENT and the TIMING. It holds the sheet definitions,
    renders the narration with edge-tts, measures it, and stages every asset.
    The picture is built to the voice, never the other way round.
  * Remotion owns the PICTURE. It gets a spec with exact frame counts and
    draws animated checklists, callouts and tables that ffmpeg could not.

Narration is cached by step id in film/public/audio, but the cache stamp
beside each file records the narration TEXT as well as the voice, provider
and direction, and is compared whole. So changing a step's words, or the
voice, invalidates that step by itself - you do NOT have to delete its mp3.
(This paragraph used to say you did. It was left behind when 'text' was
added to the stamp; verified false 2026-12-09 by changing three steps and
watching only those three re-synthesise.)

    py build_film.py              stage + spec + render every sheet
    py build_film.py --spec-only  stage + spec, no render (fast)
    py build_film.py s01          one sheet
"""
import json
import io
import os
import shutil
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)

import make_benchpack as BP
import make_machine as MACH
import make_steps as STEPS
import make_course as MC
import tts_modern as TTS
import side_images as SIDE
from PIL import Image

# The tutorial runs machine-first: an operator who has never run a YY1 cannot
# act on sheet one of the bench pack. m01-m08 teach the machine from the
# factory manual, s01-s09 teach this board on it.
FILM_SET = 'steps' if os.environ.get('FILM_SET') == 'steps' else 'pack'
SHEETS = MACH.SHEETS + BP.SHEETS
if FILM_SET == 'steps':
    # the do-along procedure, built separately while its shape is
    # being agreed
    SHEETS = STEPS.SHEETS

# Narration. 'edge' is the original en-US-AndrewNeural path and is kept so a
# build still works with no network key; 'openai' is the instructable voice.
VOICE_PROVIDER = os.environ.get('FILM_TTS', 'edge')
VOICE_NAME = os.environ.get('FILM_VOICE', 'en-AU-NatashaNeural')

# Remotion draws from the DOM, so --scale=2 renders a genuinely sharper
# 3840x2160: type, callout strokes and chrome are redrawn at the larger size
# rather than upscaled. Source photographs gain too (Robert's are 2576 px
# wide); the manual's own screenshots are 1269 px and cannot gain, so they
# are as good at 4K as they are at 1080p and no better.
#
# WORK deliberately does NOT move with the output directory - narration is
# identical at any scale and re-synthesising 57 steps to change pixel count
# would be waste.
SCALE = float(os.environ.get('FILM_SCALE', '1'))
# (RENDER_OUT is per film set; see below.)
# Remotion renders frames in parallel headless Chrome instances. 4 is a
# polite default on a machine someone is using; this box has 20 logical
# cores, so an unattended run can take far more.
CONCURRENCY = os.environ.get('FILM_CONCURRENCY', '4')

FILM = os.path.join(os.path.dirname(HW), 'film')
PUB = os.path.join(FILM, 'public')
IMG, VID, AUD = (os.path.join(PUB, d) for d in ('img', 'vid', 'audio'))
OUT = os.path.join(HW, 'video', 'film')

# ONE FOLDER PER FILM, because this script builds TWO of them.
#
# FILM_SET picked the chapter list and nothing else, so both films wrote
# their chapters, their INDEX.json and their master into this one folder.
# The chapter ids do not collide (m/s for the pack, p for the do-along) but
# INDEX.json and the master filename did: whichever film built last owned
# both, so building one quietly replaced the other's master with a film of
# a different length and a different chapter list, and left an INDEX.json
# describing a film that was no longer at that path. Two builds running at
# once would have interleaved into one corrupt master.
#
# Each set now gets its own subfolder and its own master name. WORK stays
# shared on purpose: narration is cached by step id, the ids are distinct,
# and splitting it would re-synthesise every step of whichever film moved.
_SCALED = OUT if SCALE == 1 else os.path.join(HW, 'video', 'film_x%g' % SCALE)
RENDER_OUT = os.path.join(_SCALED, FILM_SET)   # keep the 1080p masters intact
MASTER_NAME = {'steps': 'NeoDen_YY1_to_ESP-FLY_tutorial.mp4',
               'pack': 'ESP-FLY_bench_pack.mp4'}[FILM_SET]
FPS = 30
FFMPEG = MC.FFMPEG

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

# The marker bed_parts.py writes into the mp4 `comment` tag. Kept as a literal
# here on purpose: importing bed_parts would run its argv parsing.
BED_MARK = 'delia_bed'


def _has_bed(path):
    """True if `path` already carries bed_parts.py's marker.

    RAISES if the file exists but cannot be probed, and that is the whole
    point. The first version of this returned False on a probe failure and
    called it "the safe direction". It was not: FFPROBE was mis-derived, every
    call failed, every answer came back False, the guard below never fired and
    the master shipped with the bed mixed in twice. A check that cannot run
    must not return the answer that means "proceed". Only a genuinely absent
    file is False, because then there is nothing to double-bed.
    """
    if not os.path.exists(path):
        return False
    try:
        r = subprocess.run(
            [FFPROBE, '-v', 'error', '-show_entries', 'format_tags=comment',
             '-of', 'default=nw=1:nk=1', path],
            capture_output=True, text=True)
    except OSError as e:
        raise RuntimeError(
            'cannot probe %s for the bed marker: %s (FFPROBE=%s). Refusing to '
            'guess - fix FFPROBE or set it in the environment.'
            % (os.path.basename(path), e, FFPROBE))
    if r.returncode != 0:
        raise RuntimeError(
            'ffprobe failed on %s: %s' % (os.path.basename(path),
                                          (r.stderr or '').strip()[:200]))
    return BED_MARK in (r.stdout or '')

# narration + timing live with the rest of the bench pack build
BP.WORK = os.path.join(OUT, 'work')
MC.E.WORK = BP.WORK


def stage_image(path):
    """Copy an image into public/img and return (relpath, w, h).

    If an enhanced sibling exists (<name>_hi.png from enhance_figs.py) it is
    used instead. Six of the manual's figures are photographs of a screen
    and measured flat - contrast std in the low 30s against a healthy 60-85.
    Resolving it here means no content file has to know, and a figure that
    is later enhanced is picked up without edits.
    """
    hi = os.path.splitext(path)[0] + '_hi.png'
    if os.path.exists(hi):
        path = hi
    name = os.path.basename(path)
    dst = os.path.join(IMG, name)
    if not os.path.exists(dst) or os.path.getmtime(path) > os.path.getmtime(dst):
        shutil.copy2(path, dst)
    with Image.open(dst) as im:
        w, h = im.size
    return 'img/' + name, w, h


def stage_clip(src, start, secs, sid):
    """Cut the segment out once, so Remotion plays a short local file."""
    name = f'{sid}.mp4'
    dst = os.path.join(VID, name)
    if not os.path.exists(dst):
        subprocess.run([FFMPEG, '-y', '-v', 'error', '-ss', f'{start:.3f}',
                        '-i', src, '-t', f'{secs + 0.4:.3f}', '-an',
                        '-vf', f'fps={FPS}', '-c:v', 'libx264',
                        '-preset', 'medium', '-crf', '18', dst], check=True)
    return 'vid/' + name


def narrate(step):
    """Render this step's narration, by whichever engine is selected.

    There is deliberately NO fallback. See the comment below: a silent
    fallback is what let a whole build ship the previous build's audio.
    """
    try:
        return TTS.narrate(step, BP.WORK, VOICE_PROVIDER, VOICE_NAME)
    except Exception as e:
        # This used to fall through to MC.E.narrate(), which returns the
        # CACHED file if one exists. When OpenAI credits ran out, all 58
        # steps failed and the build quietly rendered new picture against
        # the previous build's audio, at the old pace, and reported success.
        # A build that silently ships stale narration is worse than one that
        # stops, so it stops.
        raise SystemExit(
            '\nnarration failed for %s with provider %r:\n  %s\n\n'
            'Nothing was written. Fix the provider, or re-run with:\n'
            '  FILM_TTS=edge     native locale voice, free\n'
            '  FILM_TTS=gemini   Gemini voices\n'
            '  FILM_TTS=openai   needs credit on the OpenAI key\n'
            % (step['id'], VOICE_PROVIDER, str(e)[:300]))


def write_index(specs):
    """Emit the data the search page and the clickable contents will need.

    Cue timings cannot be cheaply re-derived from a finished mp4, so they are
    captured here while still in hand: every scene with its offset into its
    own chapter AND into the master, plus the manual section it cites.

    This file is the index. It is not the search engine.
    """
    master_at, rows, chapters = 0.0, [], []
    for sp in specs:
        p = os.path.join(RENDER_OUT, sp['id'] + '.mp4')
        chlen = MC.E.duration(p) if os.path.exists(p) else sum(
            sc['durationInFrames'] for sc in sp['scenes']) / float(FPS)
        chapters.append({'id': sp['id'], 'title': sp['title'],
                         'start': round(master_at, 3),
                         'duration': round(chlen, 3)})
        at = 0.0
        for sc in sp['scenes']:
            secs = sc['durationInFrames'] / float(FPS)
            rows.append({
                'chapter': sp['id'], 'chapter_title': sp['title'],
                'scene': sc.get('_sid'), 'type': sc['type'],
                'title': sc.get('title'), 'kicker': sc.get('kicker'),
                'cite': sc.get('cite'),
                'in_chapter': round(at, 3),
                'in_master': round(master_at + at, 3),
                'duration': round(secs, 3),
                'text': sc.get('_narration', ''),
                'detail': sc.get('_detail'),
                'expect': sc.get('_expect'),
                'warn': sc.get('_warn'),
            })
            at += secs
        master_at += chlen
    idx = {'built': __import__('datetime').date.today().isoformat(),
           'fps': FPS, 'master_duration': round(master_at, 3),
           'voice': '%s/%s' % (VOICE_PROVIDER, VOICE_NAME),
           'chapters': chapters, 'scenes': rows}
    out = os.path.join(RENDER_OUT, 'INDEX.json')
    io.open(out, 'w', encoding='utf-8').write(json.dumps(idx, indent=1))
    print('index: %d chapters, %d scenes -> %s'
          % (len(chapters), len(rows), out))
    return idx


def cues_for(step, start):
    """Subtitle cues, from whisper's measurement of the rendered audio.

    The marks file sits beside the audio, so its extension follows whichever
    engine produced it - .mp3 for OpenAI and edge, .wav for Gemini. Both are
    checked rather than assuming one.
    """
    out = []
    for ext in ('.mp3', '.wav'):
        mf = os.path.join(BP.WORK, step['id'] + ext + '.marks.json')
        if not os.path.exists(mf):
            continue
        marks = json.loads(io.open(mf, encoding='utf-8').read())
        for m in marks:
            if m.get('kind') == 'SentenceBoundary' and m.get('text'):
                out.append({'a': start + m['t'],
                            'b': start + m['t'] + m['d'],
                            't': m['text'].strip()})
        if out:
            break
    if not out:
        sents = [x.strip() for x in step['narration'].replace('. ', '.|')
                 .split('|') if x.strip()]
        return [], sents
    return out, None



def split_cues(cues, limit=86):
    """Break a long sentence into parts, timed by character share.

    A synthesiser gives one mark per SENTENCE, and a long sentence needs
    three lines at readable size, which climbs out of the reserved band and
    over the picture. Splitting on a space near the limit keeps every cue to
    two lines without losing the measured timing.
    """
    out = []
    for c in cues:
        t = c['t']
        if len(t) <= limit:
            out.append(c)
            continue
        parts, rest = [], t
        while len(rest) > limit:
            cut = rest.rfind(' ', 0, limit)
            if cut <= 0:
                cut = limit
            parts.append(rest[:cut].strip())
            rest = rest[cut:].strip()
        if rest:
            parts.append(rest)
        span = c['b'] - c['a']
        total = sum(len(p) for p in parts) or 1
        at = c['a']
        for p in parts:
            d = span * len(p) / total
            out.append({'a': at, 'b': at + d, 't': p})
            at += d
    return out


def scene_for(step, secs, sid):
    """Translate a bench-pack step into a Remotion scene."""
    frames = max(1, int(round(secs * FPS)))
    base = dict(durationInFrames=frames,
                kicker=step.get('kicker', ''), title=step['title'],
                cite=step.get('cite'))
    # title and chapter cards carry no narration, so they carry no audio
    if step.get('_audio'):
        base['audio'] = 'audio/' + sid + os.path.splitext(step['_audio'])[1]
    # Words AND a picture, on every scene. A checklist or a table used to
    # fill the frame with type alone, which reads fine on paper and badly at
    # a bench where the operator is matching the film against the thing in
    # front of them. Any scene may now carry a side pane.
    if step.get('img') and step['kind'] in ('check', 'table', 'card'):
        rel, w, h = stage_image(step['img'])
        base.update(img=rel, imgW=w, imgH=h,
                    source=step.get('source', ''),
                    # a generated picture is chipped ILLUSTRATION wherever it
                    # appears, side pane included - the honesty rule does not
                    # depend on how big the picture is
                    illustration=bool(step.get('illustration')))

    k = step['kind']
    if k == 'step':
        d = dict(base, type='step', n=step['n'], total=step['total'],
                 action=step['action'], detail=step.get('detail'),
                 expect=step.get('expect'), warn=step.get('warn'))
        if step.get('img'):
            rel, w, h = stage_image(step['img'])
            # The credit travels with the picture here too. The comment above
            # says the honesty rule does not depend on how big the picture
            # is, and then only check/table/card got it; a step's picture is
            # the largest in the film and went uncredited for 38 of 68 steps.
            d.update(img=rel, imgW=w, imgH=h,
                     source=step.get('source', ''),
                     illustration=bool(step.get('illustration')))
        return d

    if k == 'title':
        return dict(base, type='title', kind=step.get('card', 'chapter'),
                    n=step.get('n'), sub=step.get('sub'),
                    lines=step.get('lines') or [])

    if k == 'check':
        items = []
        for it in step['items']:
            items.append({'text': it.lstrip('!'), 'warn': it.startswith('!')})
        return dict(base, type='checklist', items=items,
                    note=step.get('note'),
                    tone=step.get('tone') and '#c62828' or '#e05e20')
    if k == 'table':
        return dict(base, type='table', head=step.get('head'),
                    rows=step['rows'], note=step.get('note'),
                    tone='#c62828' if step.get('tone') else '#e05e20')
    if k == 'card':
        # Statement renders `big` line by line, so it must be a list. A bare
        # string arrives as a string and Remotion dies with
        # "bigs.map is not a function" - a render-time failure for what is
        # really a typo, so it is coerced here rather than trusted.
        big = step.get('big')
        if isinstance(big, str):
            big = [x for x in big.split(chr(10)) if x.strip()]
        return dict(base, type='statement', big=big,
                    lines=step.get('lines'),
                    tone='#c62828' if step.get('tone') else '#e05e20')
    if k == 'live':
        src = stage_clip(step['vid'], step['start'], secs, sid)
        return dict(base, type='clip', src=src, source=step.get('source', ''))
    # shot
    rel, w, h = stage_image(step['img'])
    anns, panel = [], None
    for verb, args, kw in step.get('anns', []):
        if verb == 'mark':
            x, y, bw, bh = args[:4]
            n = args[4] if len(args) > 4 else None
            # `strike` may be True (draw a line through) or a string, in
            # which case the real serial-249 value is shown instead. A line
            # through the number makes it unreadable, which is worse than
            # useless: the viewer cannot tell what they are being warned
            # about. Showing their own value beside it is the useful form.
            sv = kw.get('strike')
            strike = sv is True
            replace = sv if isinstance(sv, str) else None
            # a struck value belongs to the machine that was filmed, so it is
            # always red regardless of what colour the step asked for
            col = '#c62828' if strike else (
                _hex(kw['color']) if kw.get('color') else '#e05e20')
            if replace:
                col = '#c62828'
            anns.append({'x': x, 'y': y, 'w': bw, 'h': bh, 'n': n,
                         'strike': strike, 'label': replace, 'color': col})
        elif verb == 'inset':
            x, y, bw, bh = args[:4]
            anns.append({'x': x, 'y': y, 'w': bw, 'h': bh,
                         'label': kw.get('label'),
                         'color': _hex(kw.get('color', (224, 94, 32)))})
        elif verb == 'steps':
            panel = {'items': list(args[0]), 'at': 0.8}
        elif verb == 'note':
            panel = panel or {'items': [args[0]], 'at': 0.8}
    marked = [a for a in anns if a.get('strike') or
              (a.get('color') == '#c62828' and a.get('label'))]
    banner = ('Red = the machine in this figure, not yours'
              if marked else None)
    # Anything out of the manual is a figure or a screenshot, so it is
    # contained rather than cropped: cover would slice buttons off the top
    # and bottom edges. Robert's own photographs still cover, because
    # filling the frame reads better and nothing on them is a control.
    contain = step.get('contain')
    if contain is None:
        contain = os.sep + 'manual' + os.sep in os.path.abspath(step['img'])
    return dict(base, type='shot', img=rel, imgW=w, imgH=h,
                trim=step.get('trim', 0.0), contain=bool(contain),
                anns=anns, panel=panel,
                banner=banner,
                source=step.get('source', ''),
                illustration=bool(step.get('illustration')))


def _hex(c):
    if isinstance(c, str):
        return c
    return '#%02x%02x%02x' % tuple(c[:3])


def build(sheet_ids=None, render=True):
    for d in (IMG, VID, AUD, OUT, RENDER_OUT, BP.WORK):
        os.makedirs(d, exist_ok=True)
    specs = []
    for sh in SHEETS:
        if sheet_ids and sh['id'] not in sheet_ids:
            continue
        print('\n==', sh['id'], sh['title'])
        scenes, cues, t = [], [], 0.0

        # Chapter boundaries used to be a small text change in the title bar
        # and nothing else, which on a 25 minute film reads as a jump cut.
        # These cards are inserted here rather than written into the content
        # modules: they are presentation, and they must never fall out of
        # step with the chapter list.
        cards = []
        if sh is SHEETS[0]:
            cards.append(dict(
                id=sh['id'] + '_open', kind='title', card='open',
                title='NeoDen YY1 to ESP-FLY',
                sub='Machine setup and board production, end to end',
                lines=['Delia Distributing Inc.',
                       '17 chapters  |  every machine claim cited to the '
                       'factory manual'],
                _secs=6.0))
        cards.append(dict(
            id=sh['id'] + '_card', kind='title', card='chapter',
            n=sh['title'].split(' - ')[0],
            title=sh['title'].split(' - ', 1)[-1],
            _secs=2.6))
        for c in cards:
            sc = scene_for(c, c['_secs'], c['id'])
            sc['_sid'] = c['id']
            sc['_narration'] = ''
            sc.pop('audio', None)
            scenes.append(sc)
            t += c['_secs']

        for step in sh['steps']:
            # words AND a picture on every scene
            SIDE.apply(step)
            audio = narrate(step)
            step['_audio'] = audio
            dst = os.path.join(AUD, step['id'] + os.path.splitext(audio)[1])
            # ALWAYS refresh. This used to be `if not os.path.exists(dst)`,
            # and that shipped a whole film with the wrong voice.
            #
            # The staged name is the STEP ID, and step ids are POSITIONAL
            # (`p17`). Insert twenty one steps and p17 is a different step
            # with different words - but the file called p17.mp3 already
            # existed, so it was never overwritten. The 68-step cut rendered
            # new pictures and new subtitles over 47 steps of the 6 Dec
            # narration. Nothing failed. Nothing warned. It just said the
            # wrong things. Copying is microseconds; never make it
            # conditional again.
            if (not os.path.exists(dst)
                    or os.path.getsize(dst) != os.path.getsize(audio)
                    or io.open(dst, 'rb').read() != io.open(audio,
                                                            'rb').read()):
                shutil.copy2(audio, dst)
            secs = MC.E.duration(audio) + 0.45 + float(step.get('hold', 0))
            sc = scene_for(step, secs, step['id'])
            sc['_sid'] = step['id']
            sc['_narration'] = step['narration']
            # Carried for the search page. The narration speaks numbers
            # as words ("fifty eight"), so a search for "CN140" or
            # "69.53" only ever hits if the written fields come too.
            for _k in ('detail', 'expect', 'warn'):
                sc['_' + _k] = step.get(_k)
            sc['audio'] = 'audio/' + os.path.basename(dst)
            # The scene is sized from the audio, so slack can only go
            # negative if the file that PLAYS is not the file that was
            # MEASURED. That is exactly the bug above, so it is asserted
            # rather than trusted: Remotion unmounts a Sequence at its last
            # frame and cuts the narration mid-word with no error at all.
            played = MC.E.duration(dst)
            slack = sc['durationInFrames'] / float(FPS) - played
            if slack < 0.30:
                nl = chr(10)
                raise SystemExit(
                    '%s%s: the staged audio is %.2f s but the scene is only '
                    '%.2f s.%sThe voice would be cut off mid-word.%s'
                    'Staged file:%s  %s%s'
                    % (nl, step['id'], played,
                       sc['durationInFrames'] / float(FPS),
                       nl, nl, nl, dst, nl))
            scenes.append(sc)
            c, fallback = cues_for(step, t)
            if c:
                cues += c
            elif fallback:
                # No timing marks. Word-level timestamps came from whisper,
                # which is the same OpenAI account as the voice, so when its
                # credits ran out both went at once.
                #
                # Spreading sentences EVENLY is what the old pipeline did and
                # it reads badly - "Four steps." held the screen as long as a
                # thirty-word sentence. Weighting by character count is a far
                # better estimate and costs nothing.
                total = sum(len(x) for x in fallback) or 1
                at = t
                for x in fallback:
                    d = secs * len(x) / total
                    cues.append({'a': at, 'b': at + d, 't': x})
                    at += d
            t += secs
            print('   %-9s %-10s %5.1fs' % (step['id'], sc['type'], secs))
        if sh is SHEETS[-1]:
            end = dict(id=sh['id'] + '_end', kind='title', card='end',
                       title='Built for serial 249',
                       sub='Delia Distributing Inc.',
                       lines=['Sources: NeoDen YY1 User Manual V1.0, '
                              'BENCH_PACK.md',
                              'Figures credited on each frame'],
                       _secs=5.0)
            sc = scene_for(end, end['_secs'], end['id'])
            sc['_sid'] = end['id']
            sc['_narration'] = ''
            sc.pop('audio', None)
            scenes.append(sc)
            t += end['_secs']

        cues = split_cues(cues)
        # never let a cue outlast the next
        for i in range(len(cues) - 1):
            cues[i]['b'] = min(cues[i]['b'], cues[i + 1]['a'] - 0.04)
        specs.append({'id': sh['id'], 'title': sh['title'],
                      'scenes': scenes, 'cues': cues})
        print('   total %.1fs' % t)

    js = ('// GENERATED by hardware/build_film.py - do not edit by hand.\n'
          'export const SPECS = ' + json.dumps(specs, indent=1) + ';\n')
    io.open(os.path.join(FILM, 'src', 'specs.js'), 'w',
            encoding='utf-8').write(js)
    print('\nspec written:', len(specs), 'sheet(s)')
    write_index(specs)

    if render:
        # FILM_RENDER_ONLY re-encodes just the named chapters.
        #
        # It filters the RENDER loop and nothing else, on purpose. The spec
        # and the index above are always built from every sheet, because
        # write_index(specs) writes exactly the chapters it is handed - so
        # filtering `specs` instead (or passing sheet ids on the argv, which
        # calls build(sheet_ids=...)) would quietly publish a SHORT index
        # describing only the chapters that happened to be rebuilt. master()
        # reads all ten off disk, so a partial re-encode still concatenates
        # the whole film. Added 2026-12-09 to fix three lines of narration
        # without re-encoding 33 minutes.
        only = [x for x in os.environ.get('FILM_RENDER_ONLY', '')
                .replace(',', ' ').split() if x]
        todo = [sp for sp in specs if not only or sp['id'] in only]
        if only:
            known = set(sp['id'] for sp in specs)
            unknown = [x for x in only if x not in known]
            if unknown:
                raise SystemExit('FILM_RENDER_ONLY: no such chapter: %s'
                                 % ', '.join(unknown))
            print('render-only:', ', '.join(sp['id'] for sp in todo),
                  '(%d of %d chapters; the rest are reused from disk)'
                  % (len(todo), len(specs)))
        for sp in todo:
            dst = os.path.join(RENDER_OUT, sp['id'] + '.mp4')
            print('rendering', sp['id'], '...')
            # Quality flags matter more here than on ordinary video.
            # Remotion hands the encoder JPEG frames by default, and this
            # film is mostly fine UI text and thin callout strokes, which is
            # exactly what JPEG softens. PNG frames go in lossless and crf 16
            # keeps them that way through h264.
            subprocess.run(['npx', 'remotion', 'render', 'src/index.jsx',
                            sp['id'], dst, '--concurrency=' + CONCURRENCY,
                            '--image-format=png', '--crf=16',
                            '--scale=%g' % SCALE,
                            '--log=error'],
                           cwd=FILM, check=True, shell=True)
            print('  ->', dst)
        master()
        # Index AGAIN, now the chapters on disk are the ones we just made.
        #
        # write_index measures a chapter from its mp4 when one exists and
        # only falls back to the spec when it does not, so the call above
        # measured the PREVIOUS render - the index shipped one build behind
        # for every chapter that already had a file. Caught 2026-12-08 when
        # a 10-chapter, 33-minute cut indexed itself as the 8-chapter,
        # 25-minute one it replaced. Cheap to redo, so redo it.
        write_index(specs)


BED_DB = float(os.environ.get('FILM_BED_DB', '-26'))


def lay_bed(body):
    """Mix the ambient bed under the whole film. FILM_BED=0 turns it off.

    Robert asked for this after hearing the holds: every step ends in
    several seconds of deliberate silence so he can do the work, and digital
    silence reads as a broken file rather than as room to work.

    Video is stream-copied; only the audio is re-encoded, so this costs about
    a minute on a 33 minute film rather than another render. The bed is a
    118 s seamless loop (`make_bed.py`), looped by ffmpeg, cut to the length
    of the film by `duration=first`, and faded at both ends so the film does
    not begin or end on a tone.

    `normalize=0` matters: amix normalises by input count by default, which
    would quietly drop the NARRATION by 6 dB to make room for a bed sitting
    26 dB down. The voice must come through untouched.
    """
    if os.environ.get('FILM_BED') == '0':
        print('bed: skipped (FILM_BED=0)')
        return body
    try:
        import make_bed as BED
    except Exception as e:
        print('bed: skipped, %s' % str(e)[:120])
        return body
    wav = os.path.join(BP.WORK, 'bed.wav')
    if not os.path.exists(wav):
        BED.build(wav)
    secs = MC.E.duration(body)
    out = os.path.join(BP.WORK, 'film_bodied.mp4')
    filt = ('[1:a]volume=%.1fdB,afade=t=in:st=0:d=4,'
            'afade=t=out:st=%.2f:d=5[b];'
            '[0:a][b]amix=inputs=2:duration=first:normalize=0[a]'
            % (BED_DB, max(0.0, secs - 5.0)))
    subprocess.run([FFMPEG, '-y', '-v', 'error',
                    '-i', body, '-stream_loop', '-1', '-i', wav,
                    '-filter_complex', filt,
                    '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', out], check=True)
    print('bed: mixed at %.1f dB under %.0f s of film' % (BED_DB, secs))
    return out


def master():
    """Concatenate the sheets and embed one chapter marker per sheet.

    Only runs when every sheet exists, so a one-sheet rebuild cannot quietly
    overwrite the full film with a single chapter.
    """
    allf = [(sh['title'], os.path.join(RENDER_OUT, sh['id'] + '.mp4'))
            for sh in SHEETS]
    missing = [os.path.basename(p) for _, p in allf if not os.path.exists(p)]
    if missing:
        print('master skipped, not yet rendered:', ', '.join(missing))
        return None

    # DOUBLE BED GUARD, added 2026-12-10.
    #
    # `bed_parts.py` lays the ambient bed straight into the per-chapter files,
    # because a chapter is a delivery format and on its own it was dead silent
    # in the holds. Its default destination is this very folder - the same ten
    # files this function concatenates. So if bed_parts has run since the last
    # master build, the concatenated body ALREADY carries a bed, and lay_bed()
    # below would mix a second one under it: every hold 6 dB hot, a valid mp4,
    # a zero exit code and nothing in the output to say it happened.
    #
    # That is this project's standing failure mode (a derived artifact whose
    # state is never checked against its inputs), so refuse rather than warn.
    # Warning is not enough: the operator who sees it is usually not the one
    # who reads the log.
    #
    # The fix when this fires is to re-render the chapters, NOT to strip the
    # bed. A chapter's bed is faded in and out for standalone viewing, so
    # ten of them concatenated would pulse at each join even after the second
    # bed was removed. Bed the DELIVERY copies instead:
    #     py bed_parts.py --dest ../DELIVERABLES/DO-ALONG/parts
    bedded = [os.path.basename(p) for _, p in allf if _has_bed(p)]
    if bedded:
        print('master REFUSED: these chapters already carry the ambient bed,')
        print('  so concatenating them would bed the film twice:')
        print('   ', ', '.join(bedded))
        print('  Re-render the chapters (FILM_SET=%s py build_film.py), then'
              % FILM_SET)
        print('  bed the delivery copies only, with bed_parts.py --dest.')
        return None

    lst = os.path.join(BP.WORK, 'film_full.txt')
    io.open(lst, 'w', encoding='utf-8').write(chr(10).join(
        "file '%s'" % os.path.abspath(p).replace(chr(92), '/')
        for _, p in allf))
    body = os.path.join(BP.WORK, 'film_body.mp4')
    subprocess.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-c', 'copy', body], check=True)
    body = lay_bed(body)

    marks, acc = [], 0.0
    for title, p in allf:
        marks.append((title, acc))
        acc += MC.E.duration(p)

    meta = os.path.join(BP.WORK, 'chapters.txt')
    out = [';FFMETADATA1', 'title=ESP-FLY bench pack']
    for i, (title, start) in enumerate(marks):
        end = marks[i + 1][1] if i + 1 < len(marks) else acc
        out += ['[CHAPTER]', 'TIMEBASE=1/1000',
                'START=%d' % int(start * 1000), 'END=%d' % int(end * 1000),
                'title=%s' % title]
    io.open(meta, 'w', encoding='utf-8').write(chr(10).join(out))

    # Named for what each film covers. The do-along keeps the tutorial
    # name it already shipped under; the pack keeps its own.
    full = os.path.join(RENDER_OUT, MASTER_NAME)
    subprocess.run([FFMPEG, '-y', '-v', 'error', '-i', body, '-i', meta,
                    '-map_metadata', '1', '-c', 'copy', full], check=True)
    print()
    print('MASTER  %.1f s  %d chapters  ->  %s'
          % (acc, len(marks), os.path.basename(full)))
    for title, st in marks:
        print('   %02d:%02d  %s' % (int(st // 60), int(st % 60), title))
    return full


if __name__ == '__main__':
    args = sys.argv[1:]
    render = '--spec-only' not in args
    ids = [a for a in args
           if (a.startswith('s') or a.startswith('m'))
           and not a.startswith('--')] or None
    if '--master' in args:
        master()
    else:
        build(ids, render)
