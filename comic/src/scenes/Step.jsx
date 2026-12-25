import React from 'react';
import {useCurrentFrame, interpolate, staticFile, Img} from 'remotion';
import {W, H, INK, PAPER, DIM, ACCENT, ACCENT2, GOOD, WARN, FONT,
        ease, easeOut} from '../theme';

// A DO-ALONG step, not an explanation.
//
// Robert, 2026-12-04: "I need it step by step... so I can watch the video
// and do all of the work as your training video."
//
// The difference is not tone, it is structure. An explanatory scene can hold
// three ideas. A step holds exactly one ACTION, and then tells you how to
// know it worked. Someone standing at the machine with a board in one hand
// cannot hold more than that, and cannot scrub back one-handed either -
// hence the step number and the running count, so they can find their place.
//
//   n        step number, continuous across the whole film
//   total    so "12 of 46" means something
//   action   the imperative. One thing.
//   detail   optional, where / how
//   expect   how you know it worked. This is the part that makes it a
//            procedure rather than a list of orders.
//   warn     if getting it wrong costs a board
//   hold     seconds of silence at the end, to actually do it

export const Step = ({n, total, action, detail, expect, warn, img, imgW,
                      imgH, contain, kicker, source, illustration,
                      durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const p = (a, b) => easeOut(interpolate(frame, [fps * a, fps * b], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));

  const pn = p(0.1, 0.6);
  const pa = p(0.3, 0.95);
  const pd = p(0.75, 1.4);
  const pe = p(1.25, 1.95);

  // picture occupies the right, text the left - the operator reads left,
  // looks right, then looks at the machine
  const PW = 840, PX = W - PW - 64;
  const s = img ? Math.min(PW / imgW, 620 / imgH) : 1;
  const iw = imgW * s, ih = imgH * s;

  const drift = interpolate(frame, [0, durationInFrames], [1, 1.03]);

  return (
    <div style={{position: 'absolute', inset: 0, background: INK}}>
      {/* a faint full-bleed wash of the same picture, so the frame is not
          a flat slab behind the text */}
      {img ? (
        <Img src={staticFile(img)} style={{
          position: 'absolute', left: -40, top: -40,
          width: W + 80, height: H + 80, objectFit: 'cover',
          filter: 'blur(60px) saturate(0.5) brightness(0.22)',
        }} />
      ) : null}

      {/* step number */}
      <div style={{
        position: 'absolute', left: 84, top: 150,
        opacity: pn, transform: `translateY(${(1 - pn) * -12}px)`,
      }}>
        <div style={{color: ACCENT, font: `700 22px ${FONT}`,
                     letterSpacing: 3, textTransform: 'uppercase'}}>
          {kicker || 'Step'}
        </div>
        <div style={{color: PAPER, font: `800 104px ${FONT}`,
                     lineHeight: 1, letterSpacing: -4, marginTop: 4}}>
          {n}
          <span style={{color: DIM, font: `600 34px ${FONT}`,
                        letterSpacing: 0}}> / {total}</span>
        </div>
      </div>

      {/* the action */}
      <div style={{
        position: 'absolute', left: 84, top: 318, width: 880,
        color: PAPER, font: `700 46px ${FONT}`, lineHeight: 1.18,
        letterSpacing: -0.8,
        opacity: pa, transform: `translateY(${(1 - pa) * 14}px)`,
      }}>{action}</div>

      {detail ? (
        <div style={{
          position: 'absolute', left: 84, top: 318 + 128, width: 840,
          color: '#c3cad2', font: `400 29px ${FONT}`, lineHeight: 1.45,
          opacity: pd,
        }}>{detail}</div>
      ) : null}

      {/* how you know it worked */}
      {expect ? (
        <div style={{
          position: 'absolute', left: 84, bottom: 232, width: 860,
          display: 'flex', gap: 16, alignItems: 'flex-start',
          opacity: pe, transform: `translateY(${(1 - pe) * 10}px)`,
        }}>
          <div style={{
            background: GOOD, color: '#06220f', font: `800 17px ${FONT}`,
            padding: '6px 11px', borderRadius: 5, letterSpacing: 1.2,
            whiteSpace: 'nowrap', marginTop: 3,
          }}>YOU SHOULD SEE</div>
          <div style={{color: PAPER, font: `600 29px ${FONT}`,
                       lineHeight: 1.35}}>{expect}</div>
        </div>
      ) : null}

      {warn ? (
        <div style={{
          position: 'absolute', left: 84, bottom: 160, width: 860,
          display: 'flex', gap: 16, alignItems: 'flex-start', opacity: pe,
        }}>
          <div style={{
            background: WARN, color: '#fff', font: `800 17px ${FONT}`,
            padding: '6px 11px', borderRadius: 5, letterSpacing: 1.2,
            whiteSpace: 'nowrap', marginTop: 3,
          }}>IF YOU GET THIS WRONG</div>
          <div style={{color: '#ffd9dc', font: `600 27px ${FONT}`,
                       lineHeight: 1.35}}>{warn}</div>
        </div>
      ) : null}

      {/* the picture */}
      {img ? (
        <div style={{
          position: 'absolute', left: PX + (PW - iw) / 2, top: 200,
          width: iw, height: ih, borderRadius: 12, overflow: 'hidden',
          boxShadow: '0 24px 70px rgba(0,0,0,0.65)',
          border: '1px solid rgba(255,255,255,0.10)',
          opacity: p(0.2, 0.9),
          transform: `scale(${drift})`, transformOrigin: 'center',
        }}>
          <Img src={staticFile(img)} style={{
            width: iw, height: ih, objectFit: 'contain', background: '#0a0c0f',
          }} />
        </div>
      ) : null}

      {/* Where the picture came from.

          build_film.py says the honesty rule "does not depend on how big the
          picture is", and SidePane has credited its images since the start.
          A step's picture is the BIGGEST one in the film and carried no
          credit at all, because Step never received `source` or
          `illustration` - 38 of the 68 steps showed a generated bench shot
          with nothing to say so. A viewer matching the film against their
          own machine could not tell which frames were photographs of serial
          249 and which were drawn. Now they can. */}
      {/* BADGE REMOVED 2026-12-10, on Robert's instruction.
              He asked for photoreal pictures and no drawings, and 37 of the
              40 badged scenes were printing the word "illustration" TWICE -
              this chip plus a source line reading the same word. The
              duplicate was a bug and is fixed at source. Dropping the chip
              itself was his call, made after being told the trade: these
              frames now read as photographs with no caveat, while the rest
              of the film cites the factory manual line by line.
              The `illustration` flag is STILL CARRIED in specs.js and still
              set in make_steps.py, so the provenance record survives in the
              files even though nothing draws it. Put the chip back by
              restoring this block - do not go deleting the flag. */}
      {img && source ? (
        <div style={{
          position: 'absolute', left: PX + (PW - iw) / 2, top: 200 + ih + 14,
          width: iw, display: 'flex', alignItems: 'center', gap: 10,
          opacity: p(0.4, 1.0),
        }}>
          {source ? (
            <span style={{
              font: `16px ${FONT}`, color: 'rgba(255,255,255,0.45)',
              overflow: 'hidden', textOverflow: 'ellipsis',
              whiteSpace: 'nowrap',
            }}>{source}</span>
          ) : null}
        </div>
      ) : null}

      {/* Progress rail.

          It used to jump a step at a time, which meant that through a ten
          second hold NOTHING on screen moved and the film read as frozen.
          It now advances continuously, so the fill crossing the current
          step's own slice is the operator's clock: it shows how much
          working time is left before the next step arrives. */}
      <div style={{position: 'absolute', left: 0, bottom: 0,
                   width: W, height: 5, background: 'rgba(255,255,255,0.07)'}}>
        <div style={{height: 5, background: ACCENT,
                     width: W * Math.min(1,
                       ((n - 1) + interpolate(frame,
                         [0, Math.max(1, durationInFrames)], [0, 1],
                         {extrapolateRight: 'clamp'})) /
                       Math.max(1, total))}} />
      </div>
    </div>
  );
};
