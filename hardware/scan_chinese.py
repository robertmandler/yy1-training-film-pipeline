"""Find every Chinese character baked into a picture the film shows, and
translate it.

Why a script and not my eyes
----------------------------
The manual is a translated document and the translation is uneven: some
figures carry Chinese captions that the English prose beside them does not
reproduce, and one of them shipped in the film before anyone noticed. Eyeing
45 figures is exactly the kind of check that gets done carelessly the second
time, so it is automated and re-runnable.

The text is baked into the images, so the PDF text layer cannot find it.
This asks a vision model, image by image, for any Chinese it can see plus a
translation and a rough position.

Output is a JSON report; nothing is edited automatically. Translations go
onto the frame as deliberate callouts, decided per figure.

    py scan_chinese.py            scan every figure used by the film
    py scan_chinese.py --all      scan every extracted figure
"""
import base64
import io
import json
import os
import sys
import urllib.request

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)

import tts_modern as T          # reuse the key accessor and _post

MODEL = 'gemini-3-pro-image'
TEXT_MODEL = 'gemini-3.1-pro-preview'

PROMPT = (
    "Look at this page figure from a Chinese pick-and-place machine manual.\n"
    "List EVERY Chinese character string visible in the image.\n"
    "For each one give: the Chinese text, a natural English translation, and "
    "roughly where it sits (top-left, bottom-centre, etc).\n"
    "Ignore the machine's own English labels and ignore brand marks.\n"
    "Reply as strict JSON only, no prose, no code fence:\n"
    '{"has_chinese": true|false, "items":[{"zh":"...","en":"...",'
    '"where":"..."}]}'
)


def used_figures():
    """Only what the film actually shows - the rest is noise."""
    import make_machine as M
    import make_benchpack as BP
    import side_images as SIDE
    out, seen = [], set()
    for mod in (M, BP):
        for sh in mod.SHEETS:
            for st in sh['steps']:
                # side-pane pictures count: a figure is on screen whether it
                # fills the frame or sits beside the words. Missing these is
                # how Chinese survived a "clean" scan once already.
                SIDE.apply(st)
                p = st.get('img')
                if p and os.path.exists(p) and p not in seen:
                    seen.add(p)
                    out.append((st['id'], p))
    return out


def ask(path):
    raw = open(path, 'rb').read()
    ext = os.path.splitext(path)[1].lower().lstrip('.')
    mime = 'image/png' if ext == 'png' else 'image/jpeg'
    body = json.dumps({
        'contents': [{'parts': [
            {'inline_data': {'mime_type': mime,
                             'data': base64.b64encode(raw).decode()}},
            {'text': PROMPT},
        ]}],
    }).encode('utf8')
    url = ('https://generativelanguage.googleapis.com/v1beta/models/%s'
           ':generateContent?key=%s' % (TEXT_MODEL, T._key('gemini')))
    d = json.loads(T._post(url, body, {'Content-Type': 'application/json'}))
    txt = ''
    for part in d['candidates'][0]['content']['parts']:
        txt += part.get('text', '')
    txt = txt.strip()
    if txt.startswith('```'):
        txt = txt.split('\n', 1)[1].rsplit('```', 1)[0]
    try:
        return json.loads(txt)
    except Exception:
        return {'has_chinese': None, 'raw': txt[:400]}


def main(scan_all=False):
    if scan_all:
        d = os.path.join(HW, 'media', 'manual', 'fig')
        items = [(f, os.path.join(d, f)) for f in sorted(os.listdir(d))
                 if f.lower().endswith(('.png', '.jpeg', '.jpg'))]
    else:
        items = used_figures()

    report, hits = [], 0
    for sid, path in items:
        try:
            r = ask(path)
        except Exception as e:
            r = {'has_chinese': None, 'error': str(e)[:140]}
        r['scene'] = sid
        r['file'] = os.path.basename(path)
        report.append(r)
        n = len(r.get('items') or [])
        if r.get('has_chinese'):
            hits += 1
            print('  %-10s %-26s CHINESE x%d' % (sid, r['file'], n))
            for it in (r.get('items') or []):
                # the console is cp1252 and cannot print the Chinese; the
                # JSON report carries it, the console shows the translation
                en = it.get('en', '')
                en = ''.join(c if ord(c) < 128 else '.' for c in en)
                print('        %-14s %s' % (it.get('where', '')[:14], en[:72]))
        elif r.get('has_chinese') is None:
            print('  %-10s %-26s ?? %s' % (sid, r['file'],
                                           r.get('error', r.get('raw', ''))[:50]))
        else:
            print('  %-10s %-26s clean' % (sid, r['file']))

    out = os.path.join(HW, 'media', 'manual', 'CHINESE.json')
    io.open(out, 'w', encoding='utf-8').write(
        json.dumps(report, indent=1, ensure_ascii=False))
    print('\n%d of %d figures carry Chinese -> %s' % (hits, len(items), out))


if __name__ == '__main__':
    main('--all' in sys.argv)
