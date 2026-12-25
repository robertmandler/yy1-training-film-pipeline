"""Choose the sharpest video frame near a target time.

WHY
Hand-held tutorial footage is mostly motion-blurred. Grabbing "the frame at
65 s" gets you whatever the camera was doing at 65 s, which is usually a
smear. Over any one-second window there is almost always at least one frame
where the operator's hand paused and the screen snapped into focus. This finds
it by measurement instead of by scrubbing.

HOW
Variance of the Laplacian: convolve with a 3x3 second-derivative kernel and
take the variance of the result. A sharp image has strong, varied edge energy;
a blurred one has the same content with the high frequencies smeared away, so
the variance collapses. It is the standard no-reference focus measure and needs
nothing beyond numpy.

The important refinement is `roi`: measure sharpness ONLY inside the region you
care about. A frame where the machine's casting is tack sharp and the
touchscreen is blurred scores well globally and is useless. Scoring just the
screen rectangle picks the frame where the text is readable.
"""
import os
import subprocess
import numpy as np
from PIL import Image

FFMPEG = (r"C:\Users\willa\AppData\Local\Microsoft\WinGet\Packages"
          r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
          r"\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")

_K = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32)


def _lap_var(img):
    a = np.asarray(img.convert('L'), dtype=np.float32)
    # explicit 3x3 convolution; cheap enough and avoids a scipy dependency
    out = np.zeros_like(a)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            k = _K[dy + 1, dx + 1]
            if k:
                out += k * np.roll(np.roll(a, dy, 0), dx, 1)
    return float(out[2:-2, 2:-2].var())


def sharpest(video, t, out, window=1.2, n=13, roi=None, verbose=True):
    """Extract n frames spanning t +/- window/2 and keep the sharpest.

    roi: (x0, y0, x1, y1) normalised 0..1 - score only this region.
    """
    tmp = out + '.cand'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    best, best_s = None, -1.0
    for i in range(n):
        ts = max(0.0, t - window / 2 + window * i / max(1, n - 1))
        p = f'{tmp}{i:02d}.png'
        subprocess.run([FFMPEG, '-y', '-v', 'error', '-ss', f'{ts:.3f}',
                        '-i', video, '-frames:v', '1', p],
                       check=True)
        if not os.path.exists(p):
            continue
        im = Image.open(p)
        probe = im
        if roi:
            w, h = im.size
            probe = im.crop((int(roi[0] * w), int(roi[1] * h),
                             int(roi[2] * w), int(roi[3] * h)))
        s = _lap_var(probe)
        if s > best_s:
            if best:
                os.remove(best)
            best, best_s = p, s
        else:
            os.remove(p)
    if best:
        if os.path.exists(out):
            os.remove(out)
        os.rename(best, out)
        if verbose:
            print(f'  {os.path.basename(out)}  sharpness={best_s:,.0f}')
    return out


if __name__ == '__main__':
    import sys
    sharpest(sys.argv[1], float(sys.argv[2]), sys.argv[3])
