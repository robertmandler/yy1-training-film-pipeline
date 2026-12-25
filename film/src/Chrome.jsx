import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {W, H, INK, PAPER, DIM, ACCENT, FONT, SCRIM_BOTTOM, easeOut}
  from './theme';

// v2: a LOWER THIRD, not a permanent bar.
//
// v1 pinned a dark header across the top of the frame for the whole 25
// minutes. That one decision is most of why the old cut looked like a 2005
// training deck: real video names a thing when it appears and then gets out
// of the way, so the picture can be the picture.
//
// So the title now slides in, holds while the narration introduces the
// scene, and leaves. The citation rides with it. Nothing is pinned.

const IN_AT = 0.25;      // seconds
const HOLD = 4.2;        // long enough to read twice, short enough to leave
const OUT_OVER = 0.5;

export const Chrome = ({kicker, title, source, illustration, cite,
                        fps = 30, durationInFrames}) => {
  const frame = useCurrentFrame();
  const t = frame / fps;

  const inP = easeOut(interpolate(t, [IN_AT, IN_AT + 0.55], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  // a short scene should never lose its own title.
  // durationInFrames is optional: Checklist, Statement, Table and Clip all
  // rendered Chrome without it, so this read NaN and interpolate() threw
  // "inputRange must contain only finite numbers" on the first frame that
  // drew a title - every chapter of the bench-pack film. Those four now
  // pass it; this guard means a fifth caller degrades to a held title
  // instead of killing the render.
  const secs = Number.isFinite(durationInFrames) && fps
    ? durationInFrames / fps : HOLD + 1.2;
  const leaveAt = Math.max(HOLD, secs - 1.2);
  const outP = interpolate(t, [leaveAt, leaveAt + OUT_OVER], [1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const o = Math.min(inP, outP);
  if (o <= 0.001) return null;

  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, top: 96,
      opacity: o,
      transform: `translateX(${(1 - inP) * -26}px)`,
      pointerEvents: 'none',
    }}>
      {/* its own soft backdrop, so the title reads over a bright figure
          without darkening the whole frame */}
      <div style={{
        position: 'absolute', left: 0, top: -34, width: 1150, height: 210,
        background: 'linear-gradient(90deg, rgba(8,10,13,0.88) 0%,'
                  + ' rgba(8,10,13,0.70) 55%, rgba(8,10,13,0) 100%)',
        pointerEvents: 'none',
      }} />
      <div style={{display: 'flex', alignItems: 'stretch',
                   position: 'relative'}}>
        {/* the accent bar grows down rather than simply appearing */}
        <div style={{
          width: 7, background: ACCENT, borderRadius: 4,
          marginRight: 22, marginLeft: 76,
          transform: `scaleY(${inP})`, transformOrigin: 'top',
        }} />
        <div>
          {kicker ? (
            <div style={{
              color: ACCENT, font: `700 23px ${FONT}`, letterSpacing: 2.4,
              textTransform: 'uppercase', marginBottom: 7,
            }}>{kicker}</div>
          ) : null}
          <div style={{
            color: PAPER, font: `700 50px ${FONT}`, letterSpacing: -1,
            lineHeight: 1.08, maxWidth: 1180,
            textShadow: '0 3px 18px rgba(0,0,0,0.75)',
          }}>{title}</div>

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
          {(source || cite) ? (
            <div style={{
              display: 'flex', alignItems: 'center', gap: 14, marginTop: 13,
            }}>
              {cite ? (
                <span style={{
                  color: DIM, font: `17px ${FONT}`,
                  border: '1px solid rgba(255,255,255,0.18)',
                  borderRadius: 5, padding: '4px 9px',
                }}>{cite}</span>
              ) : null}
              {source ? (
                <span style={{color: MUTEDish, font: `17px ${FONT}`}}>
                  {source}
                </span>
              ) : null}
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
};

const MUTEDish = '#79838d';

// Subtitles sit over this, so the foot of the frame gets a soft scrim
// instead of v1's hard black band.
export const BottomScrim = () => (
  <div style={{
    position: 'absolute', left: 0, right: 0, bottom: 0, height: 260,
    background: SCRIM_BOTTOM, pointerEvents: 'none',
  }} />
);
