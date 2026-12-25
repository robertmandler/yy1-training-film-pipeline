"""Modern, instructable speech synthesis for the bench pack film.

Why this exists
---------------
The film was narrated with edge-tts (en-US-AndrewNeural). edge-tts has no
style control: you get the voice's default reading of a sentence and nothing
else. On technical prose that lands flat - every sentence declarative, numbers
read at the same weight as articles, no pause where a caution belongs. It
sounds like a phone tree.

Both providers here are INSTRUCTABLE. You pass a plain-language direction
alongside the text and the model performs it. That, not timbre, is the
difference between 1990s and current.

The thing that is lost, and how it comes back
---------------------------------------------
edge-tts emitted SentenceBoundary marks, and the whole subtitle pipeline is
built on them (build_film.cues_for reads <id>.mp3.marks.json). Neither OpenAI
nor Gemini returns timing. So timings are recovered by transcribing the
rendered audio back with word timestamps.

That is not a downgrade. edge-tts marks are PREDICTED offsets from the
synthesiser's own plan. A transcription measures the audio that actually
exists, so a cue cannot drift away from the voice it belongs to.

Providers
---------
openai   gpt-4o-mini-tts     instructions= is a free-text direction
gemini   gemini-3.8-flash-tts  direction goes in the prompt itself

Keys are read through WillardFrancis.AI/wf_keys.get_key under the standing
authorisation. They are never printed and never written to disk here.
"""
import base64
import hashlib
import io
import json
import os
import struct
import sys
import urllib.error
import urllib.request

HW = os.path.dirname(os.path.abspath(__file__))
WF = r"C:\Users\willa\Desktop\Claude Projects\WillardFrancis.AI"

# ---------------------------------------------------------------- direction
# One direction for the whole film, so sheet nine sounds like sheet one.
# Written as a brief to a human narrator, because that is what these models
# respond to - "calm" and "measured" do more work than any SSML tag.
DIRECTION = (
    "You are narrating an industrial bench-training film for a single "
    "technician who is standing at the machine with the board in front of "
    "them. Calm, competent, unhurried. The voice of someone who has done "
    "this a hundred times and is not impressed by it. "
    "A steady working pace - unhurried, but not slow. Brief pause at a full "
    "stop, long enough to look down at the work and back up, no longer. "
    "Land the numbers and the part names deliberately - they are the only "
    "thing that matters if the listener remembers nothing else. "
    "Where a sentence is a caution, drop slightly in pitch and slow down "
    "rather than getting louder. Never bright, never salesy, no upward "
    "lilt at the end of statements."
)

# Candidates worth auditioning, chosen for instructional delivery rather than
# character. The adjectives are the providers' own descriptions.
CANDIDATES = [
    ('openai', 'ash',        'measured, grounded, authoritative'),
    ('openai', 'onyx',       'deep, deliberate'),
    ('openai', 'sage',       'even, explanatory'),
    ('openai', 'verse',      'warm, human, varied'),
    ('openai', 'ballad',     'quiet, serious'),
    ('gemini', 'Charon',     'informative'),
    ('gemini', 'Iapetus',    'clear'),
    ('gemini', 'Alnilam',    'firm'),
    ('gemini', 'Rasalgethi', 'informative, articulate'),
]

OPENAI_TTS = 'gpt-4o-mini-tts'
SPEED = float(os.environ.get('FILM_SPEED', '1.0'))
GEMINI_TTS = 'gemini-3.8-flash-tts'
# Word timestamps are a whisper-1 feature and need response_format
# verbose_json. The newer gpt-4o-transcribe ignores timestamp_granularities
# without complaining - it returns a clean 200 and no `words` key at all,
# which looks exactly like a file it could not hear.
TRANSCRIBE = 'whisper-1'


def _key(which):
    if WF not in sys.path:
        sys.path.insert(0, WF)
    from wf_keys import get_key
    return get_key(which)


def _post(url, body, headers, timeout=240):
    req = urllib.request.Request(url, data=body, headers=headers,
                                 method='POST')
    try:
        return urllib.request.urlopen(req, timeout=timeout).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError('%s %s: %s' % (url.split('/')[2], e.code,
                                          e.read()[:400].decode('utf8',
                                                                'replace')))


def _wav(pcm, rate=24000, ch=1, width=2):
    """Gemini returns raw little-endian PCM with no container. Wrap it."""
    n = len(pcm)
    return (b'RIFF' + struct.pack('<I', 36 + n) + b'WAVEfmt ' +
            struct.pack('<IHHIIHH', 16, 1, ch, rate, rate * ch * width,
                        ch * width, width * 8) +
            b'data' + struct.pack('<I', n) + pcm)


# ------------------------------------------------------------------ synthesis
def say_openai(text, out, voice='ash', direction=DIRECTION):
    """gpt-4o-mini-tts. `instructions` is the whole point of this model."""
    payload = {'model': OPENAI_TTS, 'voice': voice, 'input': text,
               'instructions': direction, 'response_format': 'mp3'}
    if abs(SPEED - 1.0) > 1e-6:
        payload['speed'] = SPEED
    body = json.dumps(payload).encode('utf8')
    data = _post('https://api.openai.com/v1/audio/speech', body,
                 {'Authorization': 'Bearer ' + _key('openai'),
                  'Content-Type': 'application/json'})
    with open(out, 'wb') as fh:
        fh.write(data)
    return out


# Gemini takes its style IN BAND, so the direction has to be terse. Handed
# the full DIRECTION brief it reads the brief aloud - 62 seconds of audio for
# a 15 second line, returned as a clean 200. Short directive, glued to the
# text, is the documented shape and the only one that behaves.
# Accent has to be asked for explicitly: left alone the model reads in a
# neutral American voice whatever the voice name suggests.
GEMINI_DIRECTION = ('Read this in a light British accent, Southern English, '
                    'clear and understated, at a steady working pace, like a '
                    'calm bench instructor talking to one person')


def say_gemini(text, out, voice='Charon', direction=GEMINI_DIRECTION):
    """Gemini TTS takes the direction inline, then the text to speak.

    Returns 24 kHz mono PCM as base64 with no container, so it is written as
    a .wav regardless of the extension asked for.
    """
    if len(direction) > 220:        # a brief, not a directive - condense it
        direction = GEMINI_DIRECTION
    prompt = direction + ': ' + text
    body = json.dumps({
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'responseModalities': ['AUDIO'],
            'speechConfig': {'voiceConfig': {
                'prebuiltVoiceConfig': {'voiceName': voice}}},
        },
    }).encode('utf8')
    url = ('https://generativelanguage.googleapis.com/v1beta/models/%s'
           ':generateContent?key=%s' % (GEMINI_TTS, _key('gemini')))
    d = json.loads(_post(url, body, {'Content-Type': 'application/json'}))
    try:
        part = d['candidates'][0]['content']['parts'][0]
    except (KeyError, IndexError):
        raise RuntimeError('gemini returned no audio: %s' % json.dumps(d)[:300])
    pcm = base64.b64decode(part['inlineData']['data'])
    out = os.path.splitext(out)[0] + '.wav'
    with open(out, 'wb') as fh:
        fh.write(_wav(pcm))
    return out


def _retime(path, factor):
    """Change pace without changing pitch.

    OpenAI's speech endpoint takes a `speed` parameter; Gemini's does not,
    and asking the model to "read faster" is neither precise nor repeatable -
    it changes delivery as well as pace. ffmpeg's atempo filter resamples in
    the time domain and leaves pitch alone, so a voice sped up this way still
    sounds like the same person, just not dawdling. Clean well past 1.3x.
    """
    if abs(factor - 1.0) < 1e-6:
        return path
    import subprocess
    tmp = path + '.rt' + os.path.splitext(path)[1]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', path,
                    '-filter:a', 'atempo=%.4f' % factor,
                    tmp], check=True)
    os.replace(tmp, path)
    return path


def say_edge(text, out, voice='en-AU-NatashaNeural', pitch='+0Hz'):
    """A native locale voice.

    Accent cannot be instructed. OpenAI's `instructions` field genuinely
    controls tone, pace and emotion, but the voices stay American however
    firmly you ask for something else - seven accent variants came back as
    seven near-identical files. A real accent needs a voice trained on that
    region, which is what this is.

    The trade is expressiveness: no style control here, so pace is set by
    normalising afterwards rather than by asking.
    """
    import asyncio
    import edge_tts

    async def _go():
        with open(out, 'wb') as fh:
            async for c in edge_tts.Communicate(text, voice,
                                                pitch=pitch).stream():
                if c['type'] == 'audio':
                    fh.write(c['data'])
    asyncio.run(_go())
    return out


ELEVEN_MODEL = os.environ.get('FILM_11_MODEL', 'eleven_multilingual_v2')


def eleven_voices():
    """List the voices on this account, so a voice can be chosen by name."""
    req = urllib.request.Request(
        'https://api.elevenlabs.io/v1/voices',
        headers={'xi-api-key': _key('elevenlabs')})
    d = json.loads(urllib.request.urlopen(req, timeout=60).read())
    return [(v['voice_id'], v['name'],
             (v.get('labels') or {}).get('accent', ''),
             (v.get('labels') or {}).get('description', ''))
            for v in d.get('voices', [])]


def say_eleven(text, out, voice, direction=None, stability=0.45,
               similarity=0.75, style=0.35):
    """ElevenLabs. The only engine that gives a real accent AND style control.

    edge-tts has native accents and no style control at all; OpenAI has
    style control and is American whatever you ask for. This has both, which
    is why it is worth a key.

    `voice` is a voice_id. Pace is still normalised afterwards, as with every
    other engine, so a chapter cannot drift faster than its neighbours.
    """
    body = json.dumps({
        'text': text,
        'model_id': ELEVEN_MODEL,
        'voice_settings': {
            'stability': stability,          # lower = more expressive
            'similarity_boost': similarity,
            'style': style,
            'use_speaker_boost': True,
        },
    }).encode('utf8')
    url = ('https://api.elevenlabs.io/v1/text-to-speech/%s'
           '?output_format=mp3_44100_128' % voice)
    data = _post(url, body, {'xi-api-key': _key('elevenlabs'),
                             'Content-Type': 'application/json'})
    with open(out, 'wb') as fh:
        fh.write(data)
    return out


def say(text, out, provider='openai', voice='ash', direction=DIRECTION):
    if provider == 'eleven':
        p = say_eleven(text, out, voice, direction)
        return _normalise(p, text)
    if provider == 'edge':
        p = say_edge(text, out, voice)
        return _normalise(p, text)
    if provider == 'gemini':
        p = say_gemini(text, out, voice, direction)
        # Gemini's pace is not repeatable: the same directive on the same
        # line came back at 23.3 s one call and 26.1 s the next. A fixed
        # multiplier therefore produces chapters at different speeds. So
        # normalise to a target SPEAKING RATE instead - measure what came
        # back, and apply exactly the factor needed to hit the target.
        return _normalise(p, text)
    return say_openai(text, out, voice, direction)


# Seconds per word, from the pace Robert approved: OpenAI `ash` at speed
# 1.10 read the 47-word audition line in 17.9 s. 17.9 / 47 = 0.381.
# 0.381 was 'a little too slow', 0.340 'a little fast'. Split them.
TARGET_SPW = float(os.environ.get('FILM_SPW', '0.360'))


def _normalise(path, text, lo=0.85, hi=1.12):
    """Retime a clip to the target speaking rate.

    Clamped, because a wild factor means the generation itself went wrong -
    a truncated or padded clip - and stretching it 3x would hide that rather
    than surface it.

    The clamp used to allow 2x. That was far too generous, and it showed:
    punctuation costs time a word count cannot see - a full stop buys a
    breath, a comma buys a beat. Across ninety words those pauses average
    out inside the words-per-second figure, but across five words they ARE
    most of the clip. So every short line got crushed to make room for
    silence the formula did not know about: three different five-word
    sentences all came out at exactly 1.78s, gabbled, while the long ones
    sounded fine. Count the pauses, and refuse to compress speech past the
    point where it stops sounding like a person talking.
    """
    words = max(1, len(text.split()))
    stops = text.count('.') + text.count('!') + text.count('?')
    beats = text.count(',') + text.count(';') + text.count(':')
    want = words * TARGET_SPW + stops * 0.33 + beats * 0.12
    have = _duration(path)
    if have <= 0.1:
        return path
    f = have / want
    f = max(lo, min(hi, f))
    return _retime(path, f)


def _duration(path):
    import subprocess
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    try:
        return float(json.loads(r.stdout)['format']['duration'])
    except Exception:
        return 0.0


# ------------------------------------------------------------------- timing
def marks(audio, text=None):
    """Recover sentence timings by transcribing the rendered audio.

    Writes <audio>.marks.json in exactly the shape build_film.cues_for
    expects: {'t','d','kind','text'} with kind == 'SentenceBoundary'.

    Word timestamps are grouped into sentences rather than taking the
    transcript's own segments, because a segment break follows the
    recogniser's pauses and we want breaks where the PUNCTUATION is - that is
    what the subtitle was written against.
    """
    name = os.path.basename(audio)
    ext = os.path.splitext(name)[1].lstrip('.') or 'mp3'
    body, bound = _multipart({
        'model': TRANSCRIBE,
        'response_format': 'verbose_json',
        'timestamp_granularities[]': 'word',
    }, 'file', name, open(audio, 'rb').read(),
        'audio/' + ('mpeg' if ext == 'mp3' else ext))
    raw = _post('https://api.openai.com/v1/audio/transcriptions', body,
                {'Authorization': 'Bearer ' + _key('openai'),
                 'Content-Type': 'multipart/form-data; boundary=' + bound})
    d = json.loads(raw)
    words = d.get('words') or []
    out = []
    if words and text:
        # Sentence TEXT comes from the script, sentence TIMING from the audio.
        #
        # whisper's word tokens carry no punctuation, so they cannot be used
        # to find sentence ends. They also normalise: this model turned
        # "page ten" into "page 10". Subtitles are burnt into the picture, so
        # a transcription artifact would be permanent. The script is the
        # authority on what was said; the audio is the authority on when.
        sents = _sentences(text)
        i = 0
        for s in sents:
            n = len(s.split())
            if i >= len(words):
                break
            chunk = words[i:i + n]
            if not chunk:
                break
            out.append({'t': chunk[0]['start'],
                        'd': chunk[-1]['end'] - chunk[0]['start'],
                        'kind': 'SentenceBoundary', 'text': s})
            i += n
        # any drift left over goes onto the last cue rather than being lost
        if out and words:
            end = words[-1]['end']
            if end > out[-1]['t']:
                out[-1]['d'] = end - out[-1]['t']
    elif words:
        out = [{'t': words[0]['start'],
                'd': words[-1]['end'] - words[0]['start'],
                'kind': 'SentenceBoundary', 'text': d.get('text', '').strip()}]
    io.open(audio + '.marks.json', 'w', encoding='utf-8').write(
        json.dumps(out))
    return out


def _sentences(text):
    """Split on sentence end, keeping the terminator.

    Deliberately simple: this narration is written to be spoken, so it has no
    abbreviations or decimals that would trip a naive split. "20.50" appears
    in the pack but always as a reading the voice says as a number, written
    out in the narration rather than punctuated.
    """
    out, buf = [], ''
    for ch in text:
        buf += ch
        if ch in '.!?':
            out.append(buf.strip())
            buf = ''
    if buf.strip():
        out.append(buf.strip())
    return [s for s in out if s]


def _multipart(fields, fname, filename, filedata, ctype):
    """Hand-rolled so this module needs nothing but the standard library.

    Repeated keys matter here: timestamp_granularities[] is sent as its own
    part, not folded into a list, or the API ignores it and returns no word
    timings at all.
    """
    bound = 'b' + os.urandom(12).hex()
    sep = ('--' + bound).encode()
    buf = io.BytesIO()
    for k, v in fields.items():
        buf.write(sep + b'\r\n')
        buf.write(('Content-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                   % (k, v)).encode('utf8'))
    buf.write(sep + b'\r\n')
    buf.write(('Content-Disposition: form-data; name="%s"; filename="%s"\r\n'
               'Content-Type: %s\r\n\r\n' % (fname, filename, ctype))
              .encode('utf8'))
    buf.write(filedata + b'\r\n')
    buf.write(sep + b'--\r\n')
    return buf.getvalue(), bound


# ----------------------------------------------------------------- audition
def narrate(step, work, provider='openai', voice='ash'):
    """Drop-in replacement for make_bench_video.narrate.

    Same contract: return a path to audio for this step, having written
    <path>.marks.json beside it. Cached by step id, so an unchanged rebuild
    does not re-synthesise.

    The addition is the cache stamp written beside the audio: provider,
    voice, the narration TEXT, a hash of the whole direction, and the speed.
    It is compared as a whole object, so changing ANY of them - including
    rewording the step - invalidates that one step automatically. Callers do
    not have to delete audio by hand to pick up an edit.
    """
    sid = step['id']
    ext = '.wav' if provider == 'gemini' else '.mp3'
    out = os.path.join(work, sid + ext)
    stampf = os.path.join(work, sid + '.voice.json')
    stamp = {'provider': provider, 'voice': voice,
             'text': step['narration'],
             # hash the WHOLE direction: storing a prefix meant a
             # change past char 80 left the cache valid and the old
             # audio in place, silently.
             'direction': hashlib.sha1(
                 DIRECTION.encode('utf8')).hexdigest()[:12],
             'speed': SPEED}
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        try:
            if json.loads(io.open(stampf, encoding='utf-8').read()) == stamp:
                return out
        except Exception:
            pass
    got = say(step['narration'], out, provider, voice)
    marks(got, step['narration'])
    io.open(stampf, 'w', encoding='utf-8').write(json.dumps(stamp))
    return got


AUDITION = ("The method is on page ten of the course and it is the same for "
            "every feeder. Manual Test, head one over the next part in the "
            "lane, then down in small steps until the nozzle just touches. "
            "Not pressing in. Just touching. Then read the display.")


def audition(outdir, text=AUDITION, only=None):
    os.makedirs(outdir, exist_ok=True)
    made = []
    for i, (prov, voice, desc) in enumerate(CANDIDATES, 1):
        if only and voice.lower() not in only:
            continue
        dst = os.path.join(outdir, '%02d_%s_%s.mp3' % (i, prov, voice))
        try:
            got = say(text, dst, prov, voice)
            kb = os.path.getsize(got) / 1024.0
            print('  %-8s %-11s %-32s %6.0f KB' % (prov, voice, desc, kb))
            made.append(got)
        except Exception as e:
            print('  %-8s %-11s FAILED  %s' % (prov, voice, str(e)[:120]))
    return made


if __name__ == '__main__':
    args = [a.lower() for a in sys.argv[1:]]
    out = os.path.join(HW, 'video', 'audition')
    audition(out, only=set(args) or None)
    print('\n->', out)
