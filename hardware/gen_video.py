"""Generate moving footage from generated stills, without a video model.

WHY THIS EXISTS
Veo is not reachable on the project key (404 on every version: no entitlement,
not a wrong name). Billing on the Google project would unlock it. Until then
this produces genuine generated motion by a different route.

HOW IT WORKS
1. Generate keyframe 1 of an action from a text prompt.
2. Generate keyframe 2 by handing the model keyframe 1 as a reference image
   and asking for the SAME scene a moment later. Same hands, same camera, same
   light; only the thing that is supposed to move has moved.
3. Repeat. Each frame is conditioned on the one before, so the scene holds
   together instead of drifting into a different bench every frame.
4. Motion-compensated interpolation (ffmpeg minterpolate, mci + aobmc) invents
   the frames in between, turning 6 keyframes into smooth 25 fps motion.

WHAT IT IS GOOD FOR
Slow, deliberate, single-subject actions: a nozzle descending, a squeegee
crossing a stencil, a hand lowering a strip into a lane. That is exactly what
a bench film needs. It is not good for fast or complex motion, where the
interpolator has nothing sensible to invent and smears.

Every clip produced here is marked ILLUSTRATION in the course chrome.
"""
import os
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
from gen_image import generate, MODELS           # noqa: F401

FFMPEG = (r"C:\Users\willa\AppData\Local\Microsoft\WinGet\Packages"
          r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
          r"\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")

CONTINUITY = (
    "This is the next moment of the scene in the reference image. Keep the "
    "exact same camera position, framing, lens, lighting, background, bench "
    "surface, hands and clothing. Nothing is re-staged and nothing else "
    "changes. The only difference is the motion described here: ")


def sequence(stem, setup, stages, outdir, anchor=None):
    """Generate one keyframe per stage, each chained to the previous."""
    os.makedirs(outdir, exist_ok=True)
    frames, prev = [], None
    for i, stage in enumerate(stages):
        dst = os.path.join(outdir, f'{stem}_k{i:02d}.png')
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            print('   have', os.path.basename(dst))
            frames.append(dst); prev = dst; continue
        if prev is None:
            prompt = setup + ' ' + stage
            refs = [anchor] if anchor else []
        else:
            prompt = CONTINUITY + stage
            refs = [prev] + ([anchor] if anchor else [])
        generate(prompt, dst, refs, aspect='16:9')
        frames.append(dst)
        prev = dst
    return frames


def interpolate(frames, out, seconds=None, fps=25):
    """Motion-compensated interpolation between the keyframes."""
    n = len(frames)
    seconds = seconds or max(2.0, n * 0.55)
    kf_rate = n / seconds                       # keyframes per second
    # concat resolves each entry against the LIST FILE's own directory, not the
    # working directory, so these have to be absolute or the paths compound.
    lst = out + '.txt'
    paths = [os.path.abspath(f).replace('\\', '/') for f in frames]
    with open(lst, 'w', encoding='utf-8') as fh:
        for p in paths:
            fh.write("file '%s'\n" % p)
            fh.write('duration %.4f\n' % (1.0 / kf_rate))
        fh.write("file '%s'\n" % paths[-1])
    vf = (f'minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:'
          f'vsbmc=1:scd=none,scale=1920:1080:force_original_aspect_ratio=increase,'
          f'crop=1920:1080,format=yuv420p')
    subprocess.run([FFMPEG, '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-vf', vf, '-r', str(fps),
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', out],
                   check=True)
    return out


def make(stem, setup, stages, outdir, out, seconds=None, anchor=None):
    print(' ', stem)
    frames = sequence(stem, setup, stages, outdir, anchor)
    interpolate(frames, out, seconds)
    print('   ->', os.path.basename(out))
    return out
