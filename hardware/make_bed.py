"""The ambient bed: a floor under the film so the holds are not dead air.

Robert, 2026-12-09, after watching three minutes: *"I notice there is not
music that is low and it just makes the video very boring. I am not asking
for music but the video is lacking in that element."*

He is describing digital silence. Every step ends with two to ten seconds of
deliberate hold so he can actually do the work, and in those seconds the
audio track is not quiet, it is ABSENT. A viewer reads absolute silence as a
fault in the file, not as room to work.

WHY THIS IS SYNTHESISED AND NOT A STOCK TRACK
The film is going on YouTube and is meant to be sent to other people as proof
of capability. Library music carries a licence and a Content ID risk that
outlives whoever downloaded it. Every sample here is computed from scratch,
so Delia owns the recording outright and there is nothing to attribute, clear
or renew.

WHY IT IS A DRONE AND NOT A TUNE
It has to survive thirty three minutes under instruction without pulling
attention off the instruction. Anything with a melody or a beat is memorable
by design, which is the opposite of what is wanted: the operator is counting
lanes and reading coordinates. So there is no rhythm and no melody, only a
low A with its harmonics, breathing on slow cycles.

HOW IT LOOPS WITHOUT A SEAM
A 120 second loop. Every partial is an exact integer number of cycles in 120
seconds (55 Hz x 120 = 6600) and every amplitude cycle divides 120, so the
tonal layer meets itself exactly at the join. Noise cannot do that, so the
last two seconds are crossfaded onto the first two. The breathing periods
(20, 24, 30, 40, 60 s) share no useful common multiple below the loop, so it
does not audibly repeat before it wraps.

    py make_bed.py              write work/bed.wav
    py make_bed.py --preview    also a 40 s mp3 to listen to on its own
"""
import io
import os
import subprocess
import sys

import numpy as np

HW = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HW, 'video', 'film', 'work')
SR = 44100
LOOP = 120.0           # seconds; every partial closes exactly here
XF = 2.0               # crossfade at the join, for the noise layer

# Level the finished bed is normalised to before ffmpeg attenuates it.
# -3 dBFS peak here, then master() drops it by FILM_BED_DB.
PEAK = 0.7079


def _lfo(t, period, lo, hi, phase=0.0):
    """A slow amplitude cycle. `period` must divide LOOP or the join clicks."""
    assert abs(LOOP / period - round(LOOP / period)) < 1e-9, period
    x = 0.5 + 0.5 * np.sin(2 * np.pi * (t / period + phase))
    return lo + (hi - lo) * x


def _partial(t, hz, amp, period, phase=0.0, detune=0.0):
    """One sine, breathing. hz*LOOP must be a whole number of cycles."""
    cycles = hz * LOOP
    assert abs(cycles - round(cycles)) < 1e-6, (hz, cycles)
    return _lfo(t, period, amp * 0.25, amp, phase) * np.sin(
        2 * np.pi * hz * t + detune)


def _air(n, rng):
    """Very quiet filtered noise, so the bed has breath and not just tone.

    Filtered in the frequency domain rather than with a recursive one-pole.
    A per-sample IIR over five million samples in Python takes minutes; an
    rfft, a multiply and an irfft takes under a second and gives an exactly
    specified slope instead of an approximate one. No scipy needed.
    """
    x = rng.normal(0.0, 1.0, n)
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(n, 1.0 / SR)
    # 12 dB/oct above 220 Hz, and rolled off below 45 Hz so the noise layer
    # does not muddy the sub partials that carry the body of the bed.
    lo = 1.0 / (1.0 + (hz / 220.0) ** 2)
    hi = (hz / 45.0) ** 2 / (1.0 + (hz / 45.0) ** 2)
    y = np.fft.irfft(f * lo * hi, n)
    return y / (np.abs(y).max() or 1.0)


def _channel(t, rng, side):
    """One channel. L and R differ only in LFO phase, never in pitch.

    Detuning the two channels would widen it, and would also break the
    integer-cycle rule that makes the loop seamless. Phase offsets give
    movement for free and cost nothing at the join.
    """
    p = 0.0 if side == 0 else 0.5
    sig = np.zeros_like(t)
    #        Hz     amp    breath   phase
    for hz, amp, per, ph in (
            (55.0,  0.42,  60.0,  0.00 + p),   # sub, felt more than heard
            (110.0, 0.50,  40.0,  0.25 + p),   # the body on small speakers
            (165.0, 0.26,  30.0,  0.50 + p),   # fifth above
            (220.0, 0.17,  24.0,  0.75 + p),
            (330.0, 0.07,  20.0,  0.10 + p),   # just enough top to not thud
            (82.5,  0.20,  60.0,  0.60 + p)):  # the fifth, comes and goes
        sig += _partial(t, hz, amp, per, phase=ph)
    sig += _air(t.shape[0], rng) * _lfo(t, 15.0, 0.10, 0.5, 0.3 + p) * 0.9
    # one slow swell over the whole loop, so it is never static
    return sig * _lfo(t, LOOP, 0.62, 1.0, p)


def build(path=None, seconds=LOOP, seed=249):
    """Serial 249 is the seed. The bed is reproducible, byte for byte."""
    path = path or os.path.join(WORK, 'bed.wav')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = int(SR * seconds)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    chans = [_channel(t, np.random.default_rng(seed + k), k) for k in (0, 1)]

    # Crossfade the tail onto the head. The tonal layer already meets itself,
    # so this is only here for the noise, and it is short enough that the
    # tone is unaffected.
    k = int(SR * XF)
    ramp = np.linspace(0.0, 1.0, k)
    for c in chans:
        c[:k] = c[:k] * ramp + c[-k:] * (1.0 - ramp)
    chans = [c[:-k] for c in chans]

    buf = np.stack(chans, axis=1)
    buf -= buf.mean(axis=0)
    peak = float(np.abs(buf).max()) or 1.0
    buf = (buf / peak) * PEAK
    pcm = (buf * 32767.0).astype('<i2')

    import wave
    w = wave.open(path, 'wb')
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
    w.close()
    print('bed: %.1f s seamless loop -> %s (%.1f MB)'
          % (pcm.shape[0] / float(SR), path,
             os.path.getsize(path) / 1048576.0))
    return path


if __name__ == '__main__':
    p = build()
    if '--preview' in sys.argv:
        import make_course as MC
        mp3 = os.path.join(WORK, 'bed_preview.mp3')
        subprocess.run([MC.FFMPEG, '-y', '-v', 'error', '-i', p,
                        '-t', '40', '-b:a', '192k', mp3], check=True)
        print('preview ->', mp3)
