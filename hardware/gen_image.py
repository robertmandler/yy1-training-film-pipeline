"""Generate a photoreal bench still with Gemini, for the course modules that
have nothing to photograph.

SCOPE, DELIBERATELY NARROW
Generated imagery is used ONLY for generic hand actions at a bench: cutting a
tape strip, loading a lane, squeegeeing paste, a board on a hot plate. It is
never used for anything with a user interface on it. A generated touchscreen
would invent menus that do not exist on serial 249, and the operator would go
looking for a button that is not there. Machine screens come from real footage,
machine hardware comes from Robert's own photographs. See TUTORIAL.md.

Every generated frame is watermarked ILLUSTRATION in the course chrome so it
can never be mistaken for a photograph of the real bench.

KEY HANDLING
Read only through the project's sanctioned accessor and never printed. The key
lives in the willardfrancis.ai secrets file; its use here was authorised
explicitly on 2026-12-03.

    py gen_image.py "<prompt>" out.png [--ref photo.jpg] [--ar 16:9]
"""
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.request

WF = r"C:\Users\willa\Desktop\Claude Projects\WillardFrancis.AI"
API = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"

# best first; each is tried in turn on failure
MODELS = ["gemini-3-pro-image", "nano-banana-pro-preview",
          "gemini-3.1-flash-image", "gemini-2.5-flash-image"]

# Prefixed to every prompt. Keeps the generated frames looking like the rest of
# the course instead of like stock photography.
STYLE = ("Photorealistic documentary photograph, electronics workbench, "
         "neutral daylight-balanced lighting, shallow depth of field, "
         "muted industrial colour, no text, no logos, no watermarks, "
         "no brand names, sharp focus on the hands and the work. ")


def _key():
    sys.path.insert(0, WF)
    from wf_keys import get_key
    k = get_key("gemini")
    if not k:
        raise SystemExit("no gemini key available")
    return k


def generate(prompt, out, refs=(), aspect="16:9", retries=3):
    key = _key()
    parts = [{"text": STYLE + prompt}]
    for r in refs:
        mime = mimetypes.guess_type(r)[0] or "image/jpeg"
        with open(r, "rb") as fh:
            parts.append({"inline_data": {
                "mime_type": mime,
                "data": base64.b64encode(fh.read()).decode()}})
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect},
        },
    }
    last = ""
    for model in MODELS:
        for attempt in range(retries):
            req = urllib.request.Request(
                API % model,
                data=json.dumps(body).encode(),
                headers={"x-goog-api-key": key,
                         "Content-Type": "application/json"})
            try:
                resp = json.loads(urllib.request.urlopen(req, timeout=180).read())
            except Exception as e:
                detail = ""
                if hasattr(e, "read"):
                    detail = e.read()[:300].decode("utf-8", "replace")
                last = f"{model}: {type(e).__name__} {str(e)[:120]} {detail}"
                time.sleep(2.0 + attempt * 3.0)
                continue
            for cand in resp.get("candidates", []):
                for p in cand.get("content", {}).get("parts", []):
                    blob = p.get("inlineData") or p.get("inline_data")
                    if blob and blob.get("data"):
                        os.makedirs(os.path.dirname(os.path.abspath(out)),
                                    exist_ok=True)
                        with open(out, "wb") as fh:
                            fh.write(base64.b64decode(blob["data"]))
                        print(f"  {os.path.basename(out)}  <- {model}")
                        return out
            last = f"{model}: no image part; finish={resp.get('candidates',[{}])[0].get('finishReason')}"
            break           # a clean response with no image: try the next model
    raise SystemExit("image generation failed -- " + last)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    refs, aspect = [], "16:9"
    while "--ref" in a:
        i = a.index("--ref"); refs.append(a[i + 1]); del a[i:i + 2]
    if "--ar" in a:
        i = a.index("--ar"); aspect = a[i + 1]; del a[i:i + 2]
    generate(a[0], a[1], refs, aspect)
