"""Builds a narrated, stepped instructional video for the YY1 bench setup.

WHY NOT ONE OF THE OFF-THE-SHELF CLAUDE VIDEO SKILLS
Every one of them (Ben AI's toolkit, videocut, Video Edit, Video Editor) solves
the same problem: you filmed yourself talking, now cut the silence, add
subtitles, crop for vertical, apply motion graphics. They all START from camera
footage. We have no footage of the YY1 - we have geometry and measurements. So
the cutting and pacing half of those tools has nothing to act on.

What IS worth taking from them is the structure, and it is taken here:
  - a STORYBOARD declared before anything renders (steps, narration, visual)
  - narration generated FIRST, with the visual stretched to fit the voice,
    not the other way round
  - subtitles, because bench work happens in a noisy shop
  - one design system, applied to every card

PIPELINE
  1. edge-tts renders each step's narration to mp3   (en-US-AndrewNeural)
  2. ffprobe reports each clip's true duration
  3. each visual is built to exactly that duration
  4. ffmpeg concatenates, muxes the voice track, burns the subtitles

Run:  py make_bench_video.py [outdir]
"""
# CORRECTED 15 Dec 2026: the 0.25 mm standoff is removed throughout.
# NeoDen service answered on 7 Dec 2026 that the nozzle is meant to
# reach the part, with no intended gap. Six prose documents were given
# dated supersede banners on 9 Dec; this script and the figure it uses
# were missed, so it went on teaching 'minus a further nought point two
# five' in speech and in print. Any render of this script made before
# today sets every feeder 0.25 mm too deep and should be rebuilt.
# (Direction corrected 24 Dec 2026: -0.75 instead of -0.50 travels 20.75, so it presses 0.25 mm too DEEP, not high.)
import asyncio, io, json, os, subprocess, sys, textwrap

HW = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HW, 'video')
WORK = os.path.join(OUT, 'work')
os.makedirs(WORK, exist_ok=True)

FFMPEG = (r"C:\Users\willa\AppData\Local\Microsoft\WinGet\Packages"
          r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
          r"\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")
FFPROBE = FFMPEG.replace('ffmpeg.exe', 'ffprobe.exe')
OPENSCAD = r"C:\Program Files\OpenSCAD\openscad.exe"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

W, H, FPS = 1280, 720, 24
BAR_H = 72
VOICE = 'en-US-AndrewNeural'

# ---------------------------------------------------------- design system
INK, MUTED, PAPER = '#1b2430', '#5d6b7a', '#f7f6f2'
HILITE = '#d9541f'
FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"

# ---------------------------------------------------------------- storyboard
# Narration is written to be read aloud: short sentences, no parentheses, no
# symbols a voice cannot say. "20.00" reads fine; "20.00mm" does not.
STEPS = [
    dict(
        id='00_intro', kind='card',
        title='Setting up one feeder',
        sub='NeoDen YY1  ·  serial 249  ·  ESP-FLY',
        narration=(
            "Setting up one feeder on the NeoDen Y Y one. "
            "Four steps. Load the strip, set the needle, measure the pick "
            "height, then run the pick test. "
            "Everything you see here is drawn from the real dimensions of your "
            "own tray and tape."
        ),
    ),
    dict(
        id='01_load', kind='anim', figure='load_anim',
        camera='56,30,3,58,0,26,250', frames=48,
        label='STEP 1   Load the strip',
        narration=(
            "Step one. Slide the cut tape into the lane until it meets the end "
            "stop. "
            "Peel the cover film first, one strip at a time, right before it "
            "goes in. Peeled strips spill. "
            "Then press down and check it does not rock. A strip that rocks "
            "gives you a pick height that changes from the first part to the "
            "last."
        ),
    ),
    dict(
        id='02_needle', kind='anim', figure='pick',
        camera='34,10.5,6,62,0,28,60', frames=1,
        label='STEP 2   Needle position first',
        narration=(
            "Step two. In feeder settings, set the needle position before "
            "anything else. "
            "Put the crosshair on the sprocket hole, not on the part. "
            "Every other setting is measured relative to this one, so if it is "
            "wrong, they are all wrong."
        ),
    ),
    dict(
        id='03_height', kind='still',
        image=os.path.join(HW, 'renders', 'fig_pick_height_2026-12-24.png'),
        label='STEP 3   Measure the pick height',
        narration=(
            "Step three, and this is the one that decides whether the run "
            "works. "
            "In manual test, bring head one over the next part and lower it "
            "until the nozzle just touches. Read the Z display. "
            "Pick height equals twenty point zero zero, minus your reading. "
            "That is the whole sum. Nothing comes off for clearance: the "
            "nozzle is meant to reach the part. "
            "Under twenty gives a plus, over twenty gives a minus. Both are correct. "
            "A reading of twenty point five gives you minus nought point five zero. "
            "A minus looks wrong the first time, and the instinct is to zero the "
            "field. That stops the nozzle short, and it picks up air. Trust the arithmetic."
        ),
    ),
    dict(
        id='04_pick', kind='anim', figure='pick_anim',
        camera='34,10.5,9,62,0,28,84', frames=60,
        label='STEP 4   Pick test, then pick',
        narration=(
            "Step four. Run the pick test. It only simulates. The nozzle moves "
            "but no part is taken, so it costs you nothing to run it twice. "
            "All twelve feeders must pass before you run anything for real. "
            "When it does pick, this is the motion you are looking for. Down "
            "to contact, a short dwell while the vacuum takes hold, then "
            "straight up."
        ),
    ),
    dict(
        id='05_outro', kind='card',
        title='Twelve feeders, twelve measurements',
        sub='Write each one on Sheet 1 of the bench pack',
        narration=(
            "Twelve feeders means twelve separate measurements. "
            "The same tray does not mean the same number. A tenth of a "
            "millimetre of bow across a printed plate is a tenth of a "
            "millimetre of error. "
            "Write every one of them down."
        ),
    ),
]


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


# ------------------------------------------------------------------ 1. voice
# edge-tts talks to a Microsoft endpoint that intermittently closes the socket
# before sending audio (close code 1006). It is transient, so: retry with
# backoff, then try other voices, then fall back to the offline SAPI voice so a
# network blip can never kill a build.
VOICE_FALLBACKS = ['en-US-AndrewNeural', 'en-US-ChristopherNeural',
                   'en-US-GuyNeural', 'en-US-AriaNeural']


async def _tts(text, path, voice):
    """Save the audio AND the word boundaries.

    edge-tts emits a WordBoundary event per word with an offset in 100 ns
    units. Spreading sentences evenly across a clip is guesswork - it gave
    "Four steps." three and a half seconds - so the real offsets are kept
    alongside the audio and the subtitles are cut from them."""
    import edge_tts
    marks = []
    with open(path, 'wb') as fh:
        async for chunk in edge_tts.Communicate(text, voice).stream():
            if chunk['type'] == 'audio':
                fh.write(chunk['data'])
            elif chunk['type'] in ('SentenceBoundary', 'WordBoundary'):
                # This voice emits SentenceBoundary, which is exactly the
                # granularity the subtitles need. Offsets are in 100 ns units.
                marks.append({'t': chunk['offset'] / 1e7,
                              'd': chunk['duration'] / 1e7,
                              'kind': chunk['type'],
                              'text': chunk['text']})
    io.open(path + '.marks.json', 'w', encoding='utf-8').write(
        json.dumps(marks))


def _sapi(text, wav):
    """Offline last resort: the Windows built-in voice. Noticeably worse, but
    it always works and never rate-limits.

    The narration goes via a UTF-8 file rather than being embedded in the
    command. Quoting prose through Python into PowerShell into a here-string
    is three layers of escaping and it bites every time."""
    txt = wav + '.txt'
    io.open(txt, 'w', encoding='utf-8').write(text)
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$t = [IO.File]::ReadAllText('{txt}', [Text.Encoding]::UTF8); "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.SelectVoice('Microsoft David Desktop'); "
        "$s.Rate = -1; "
        "$s.SetOutputToWaveFile('{wav}'); "
        "$s.Speak($t); "
        "$s.Dispose()"
    ).format(txt=txt.replace('\\', '/'), wav=wav.replace('\\', '/'))
    run(['powershell', '-NoProfile', '-Command', ps])
    return os.path.exists(wav) and os.path.getsize(wav) > 2000


def narrate(step):
    mp3 = os.path.join(WORK, step['id'] + '.mp3')
    if os.path.exists(mp3) and os.path.getsize(mp3) > 2000:
        return mp3
    import time
    for attempt in range(3):
        for voice in VOICE_FALLBACKS:
            try:
                asyncio.run(_tts(step['narration'], mp3, voice))
                if os.path.getsize(mp3) > 2000:
                    if voice != VOICE_FALLBACKS[0]:
                        # a different voice mid-film is worse than a retry
                        print('      %s failed; retrying preferred voice'
                              % VOICE_FALLBACKS[0])
                        os.remove(mp3)
                        time.sleep(3.0)
                        continue
                    return mp3
            except Exception as e:
                last = type(e).__name__
            time.sleep(1.0 + attempt * 2.0)
    wav = mp3.replace('.mp3', '.wav')
    print('      edge-tts unavailable (%s); falling back to offline SAPI' % last)
    if not _sapi(step['narration'], wav):
        raise SystemExit('no speech synthesis available')
    return wav


def duration(path):
    r = run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'json', path])
    return float(json.loads(r.stdout)['format']['duration'])


# ------------------------------------------------------------------ 2. cards
def card(step, path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONT_B, 62)
    fr = ImageFont.truetype(FONT_R, 28)
    fs = ImageFont.truetype(FONT_R, 22)
    lines = textwrap.wrap(step['title'], 24)
    y = H // 2 - 40 * len(lines) - 30
    for ln in lines:
        d.text((90, y), ln, font=fb, fill=INK)
        y += 74
    d.line([(90, y + 16), (W - 90, y + 16)], fill=HILITE, width=4)
    d.text((90, y + 40), step['sub'], font=fr, fill=MUTED)
    d.text((90, H - 56), 'Delia Distributing  ·  ESP-FLY build', font=fs,
           fill=MUTED)
    im.save(path)


def label_bar(im, text):
    """The step label, same position on every clip."""
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([(0, 0), (W, BAR_H)], fill=(27, 36, 48, 225))
    d.text((40, 20), text, font=ImageFont.truetype(FONT_B, 32),
           fill='#f7f6f2')
    return im


# -------------------------------------------------------------- 3. visuals
def render_anim(step):
    """One OpenSCAD process per frame: the offscreen GL context can only be
    created once per process, so --animate dies after frame one."""
    d = os.path.join(WORK, step['id'] + '_frames')
    os.makedirs(d, exist_ok=True)
    n = step['frames']
    for i in range(n):
        f = os.path.join(d, 'f%04d.png' % i)
        if os.path.exists(f):
            continue
        t = 0.0 if n == 1 else i / (n - 1.0)
        run([OPENSCAD, '-o', f, '--imgsize=%d,%d' % (W, H),
             '--camera=' + step['camera'], '--projection=p',
             '-D', 'figure="%s"' % step['figure'], '-D', 'T=%.5f' % t,
             os.path.join(HW, 'bench_scene.scad')])
    return d


def clip(step, secs):
    """Build this step's video at exactly `secs` seconds."""
    from PIL import Image
    mp4 = os.path.join(WORK, step['id'] + '.mp4')
    pad = os.path.join(WORK, step['id'] + '_pad')
    os.makedirs(pad, exist_ok=True)
    total = max(1, int(round(secs * FPS)))

    if step['kind'] == 'card':
        src = os.path.join(WORK, step['id'] + '_card.png')
        card(step, src)
        srcs = [src]
    elif step['kind'] == 'still':
        # Fit the drawing into the area BELOW the label bar rather than
        # resizing to the full frame and painting the bar over it: the first
        # build hid the diagram's own title behind the bar.
        art = Image.open(step['image']).convert('RGB')
        area_h = H - BAR_H
        sc = min(W / art.width, area_h / art.height)
        art = art.resize((int(art.width * sc), int(art.height * sc)),
                         Image.LANCZOS)
        im = Image.new('RGB', (W, H), PAPER)
        im.paste(art, ((W - art.width) // 2,
                       BAR_H + (area_h - art.height) // 2))
        im = label_bar(im, step['label'])
        src = os.path.join(WORK, step['id'] + '_still.png')
        im.save(src)
        srcs = [src]
    else:
        d = render_anim(step)
        srcs = sorted(os.path.join(d, f) for f in os.listdir(d)
                      if f.endswith('.png'))

    # stretch or hold the source frames across the narration's length
    for k in range(total):
        dst = os.path.join(pad, 'p%05d.png' % k)
        if os.path.exists(dst):
            continue
        if len(srcs) == 1:
            idx = 0
        else:
            # play once over the first 70% then hold on the last frame
            u = min(1.0, (k / total) / 0.70)
            idx = min(len(srcs) - 1, int(u * (len(srcs) - 1)))
        im = Image.open(srcs[idx]).convert('RGB')
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        if step['kind'] == 'anim':
            im = label_bar(im, step['label'])
        im.save(dst)

    run([FFMPEG, '-y', '-framerate', str(FPS), '-i',
         os.path.join(pad, 'p%05d.png'),
         '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', '19', mp4])
    return mp4


# ------------------------------------------------------------- 4. subtitles
def _ts(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60,
                                    ms // 1000 % 60, ms % 1000)


def srt(timeline, path):
    """One cue per sentence, timed from the synthesiser's own word offsets."""
    cues = []
    for step, start, dur in timeline:
        mf = os.path.join(WORK, step['id'] + '.mp3.marks.json')
        marks = []
        if os.path.exists(mf):
            marks = [m for m in json.loads(io.open(mf, encoding='utf-8').read())
                     if m.get('kind') == 'SentenceBoundary' and m.get('text')]
        if marks:
            # the synthesiser's own sentence timings: exact, no guessing
            for m in marks:
                cues.append((start + m['t'], start + m['t'] + m['d'],
                             m['text'].strip()))
            continue
        # Fallback only when there are genuinely no marks. An EMPTY marks file
        # used to be treated as "use the marks", which silently produced an
        # empty subtitle track.
        sents = [x.strip() for x in step['narration'].replace('. ', '.|')
                 .split('|') if x.strip()]
        per = dur / max(1, len(sents))
        for j, sent in enumerate(sents):
            cues.append((start + j * per, start + (j + 1) * per, sent))
    # never let one cue outlast the next
    out = []
    for i, (a, b, txt) in enumerate(cues):
        if i + 1 < len(cues):
            b = min(b, cues[i + 1][0] - 0.04)
        if b <= a:
            b = a + 0.5
        block = [str(len(out) + 1),
                 '%s --> %s' % (_ts(a), _ts(b)),
                 textwrap.fill(txt, 54),
                 '']
        out.append(chr(10).join(block))
    io.open(path, 'w', encoding='utf-8').write(chr(10).join(out))


# ------------------------------------------------------------------- build
def main():
    print('1. narration')
    audio, durs = [], []
    for st in STEPS:
        mp3 = narrate(st)
        d = duration(mp3) + 0.6          # a beat of silence after each step
        audio.append(mp3); durs.append(d)
        print('   %-12s %5.1f s  %s' % (st['id'], d, VOICE))

    print('2. visuals')
    clips = []
    for st, d in zip(STEPS, durs):
        clips.append(clip(st, d))
        print('   %-12s built' % st['id'])

    print('3. assemble')
    lst = os.path.join(WORK, 'clips.txt')
    io.open(lst, 'w', encoding='utf-8').write(
        '\n'.join("file '%s'" % c.replace('\\', '/') for c in clips))
    silent = os.path.join(WORK, 'silent.mp4')
    run([FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
         silent])

    alst = os.path.join(WORK, 'audio.txt')
    io.open(alst, 'w', encoding='utf-8').write(
        '\n'.join("file '%s'" % a.replace('\\', '/') for a in audio))
    # pad each narration out to its clip length so voice stays in sync
    parts = []
    for i, (a, d) in enumerate(zip(audio, durs)):
        p = os.path.join(WORK, 'a%02d.wav' % i)
        run([FFMPEG, '-y', '-i', a, '-af',
             'apad=whole_dur=%.3f' % d, '-ar', '48000', '-ac', '2', p])
        parts.append(p)
    plst = os.path.join(WORK, 'aparts.txt')
    io.open(plst, 'w', encoding='utf-8').write(
        '\n'.join("file '%s'" % p.replace('\\', '/') for p in parts))
    voice = os.path.join(WORK, 'voice.wav')
    run([FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', plst, '-c', 'copy',
         voice])

    timeline, t = [], 0.0
    for st, d in zip(STEPS, durs):
        timeline.append((st, t, d)); t += d
    sub = os.path.join(WORK, 'subs.srt')
    srt(timeline, sub)

    final = os.path.join(OUT, 'yy1_feeder_setup.mp4')
    sub_ff = sub.replace('\\', '/').replace(':', '\\:')
    r = run([FFMPEG, '-y', '-i', silent, '-i', voice,
             '-vf', ("subtitles='%s':force_style='FontName=Segoe UI,"
                     "FontSize=11,PrimaryColour=&H00FFFFFF,"
                     "BackColour=&H14000000,BorderStyle=4,Outline=0,"
                     "Shadow=0,MarginV=6,Alignment=2'" % sub_ff),
             '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
             '-c:a', 'aac', '-b:a', '160k', '-shortest',
             '-movflags', '+faststart', final])
    if not os.path.exists(final):
        print(r.stderr[-1800:])
        return 1
    print('4. done ->', final, '%.1f s total' % t)
    return 0


if __name__ == '__main__':
    sys.exit(main())
