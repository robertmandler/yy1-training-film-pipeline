import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {W, H, INK, PAPER, ACCENT, FONT, ease} from '../theme';

// Two jobs, one component.
//
//   kind 'open'    the film's title card
//   kind 'chapter' a beat between chapters, so a viewer who jumps to a
//                  timestamp lands somewhere that says where they are
//   kind 'end'     a close, so it does not simply stop
//
// Chapter cards exist because the chapter name used to live only as small
// text in the title bar. On a 25 minute film with 17 chapters that is not
// enough: the boundaries were invisible and the cuts read as jumpy.

export const Title = ({kind = 'chapter', n, title, sub, lines = [],
                       durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const p = (a, b) => ease(interpolate(frame, [fps * a, fps * b], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));

  const rule = p(0.15, 0.75);
  const t1 = p(0.35, 0.95);
  const t2 = p(0.60, 1.20);

  const big = kind === 'open' ? 86 : 64;

  return (
    <div style={{position: 'absolute', inset: 0, background: INK,
                 display: 'flex', flexDirection: 'column',
                 alignItems: 'center', justifyContent: 'center'}}>
      {n != null ? (
        <div style={{
          color: ACCENT, font: `bold 30px ${FONT}`, letterSpacing: 3,
          textTransform: 'uppercase', marginBottom: 20, opacity: t1,
        }}>{n}</div>
      ) : null}

      <div style={{
        color: PAPER, font: `bold ${big}px ${FONT}`, letterSpacing: -1.5,
        textAlign: 'center', padding: '0 180px', lineHeight: 1.12,
        opacity: t1, transform: `translateY(${(1 - t1) * 14}px)`,
      }}>{title}</div>

      {/* the rule draws itself out from the centre */}
      <div style={{
        width: 420 * rule, height: 5, background: ACCENT,
        margin: '30px 0 26px', borderRadius: 3,
      }} />

      {sub ? (
        <div style={{
          color: '#b9bec3', font: `30px ${FONT}`, textAlign: 'center',
          padding: '0 240px', lineHeight: 1.45, opacity: t2,
        }}>{sub}</div>
      ) : null}

      {lines.length ? (
        <div style={{marginTop: 26, opacity: t2, textAlign: 'center'}}>
          {lines.map((l, i) => (
            <div key={i} style={{
              color: '#8d9398', font: `24px ${FONT}`, lineHeight: 1.7,
            }}>{l}</div>
          ))}
        </div>
      ) : null}
    </div>
  );
};
