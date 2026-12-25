import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {Chrome} from '../Chrome';
import {SidePane, TEXT_W} from '../SidePane';
import {W, H, CHROME_H, SAFE, INK, PAPER, ACCENT, WARN, GOOD, FONT, ease}
  from '../theme';

// 2026-12-10: flipped from the light PAPER ground to the dark INK house
// style. Robert: "i want for you to use photo realistic or photos no slides
// or drawings if you can help it". On a near-white ground with filled colour
// bars these scenes read as presentation slides dropped into a film whose
// every other frame is dark. The step cards were never the problem - they are
// INK already - so this is a palette inversion to match them, not a redesign.
// The GOOD/WARN chips stay: Step.jsx uses the same filled chips and those read
// as house style, not as slide furniture.

// For the moments with nothing to photograph: a formula, a rule, a warning.
export const Statement = ({kicker, title, cite, big, lines, tone = ACCENT,
                           img, imgW, imgH, source, illustration,
                           durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const bigs = big || [];
  const ls = lines || [];
  return (
    <div style={{position: 'absolute', inset: 0, background: INK}}>
    <div style={{position: 'absolute', left: 0, top: 0, bottom: 0,
                 width: img ? TEXT_W : W,
                 display: 'flex', flexDirection: 'column',
                 alignItems: 'center', justifyContent: 'center',
                 // CHROME_H, not BAR_H. This block is CENTRED in what is
                 // left, so reserving the v1 bar's 92px instead of the v2
                 // title card's real 272px pushed a tall statement up behind
                 // the card - on sheet 1 that hid the pick height formula
                 // itself. Unlike Checklist and Table there is no cheap way
                 // to know the rendered height here, so this one always
                 // reserves the real footprint: short statements simply sit
                 // a little lower than they used to.
                 paddingTop: CHROME_H, paddingBottom: SAFE,
                 paddingLeft: 70, paddingRight: 70,
                 boxSizing: 'border-box'}}>
      {bigs.map((b, i) => {
        const t0 = fps * (0.4 + i * 0.5);
        const p = ease(interpolate(frame, [t0, t0 + fps * 0.5], [0, 1],
          {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        return (
          <div key={i} style={{
            font: `bold ${img ? 52 : 76}px ${FONT}`, color: PAPER,
            marginBottom: 14, textAlign: 'center', maxWidth: '100%',
            opacity: p, transform: `translateY(${(1 - p) * 16}px)`,
            letterSpacing: -1,
          }}>{b}</div>
        );
      })}
      <div style={{height: bigs.length ? 26 : 0}} />
      {ls.map((l, i) => {
        const t0 = fps * (0.6 + bigs.length * 0.5 + i * 0.55);
        const p = ease(interpolate(frame, [t0, t0 + fps * 0.4], [0, 1],
          {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        const kind = l[0] === '!' ? 'warn' : l[0] === '+' ? 'good' : 'plain';
        const txt = kind === 'plain' ? l : l.slice(1).trim();
        const bg = kind === 'warn' ? WARN : kind === 'good' ? GOOD : null;
        return (
          <div key={i} style={{marginTop: 16, opacity: p, width: '100%',
                               textAlign: 'center',
                               transform: `translateY(${(1 - p) * 10}px)`}}>
            {/* inline-block, not inline. A highlighted line that wraps gets
                ONE box around the whole thing; as a plain inline span the
                browser draws a separate padded box per line fragment, and
                the second one hung off the left edge of the frame. */}
            <span style={{
              display: 'inline-block', maxWidth: '100%',
              font: `bold 38px ${FONT}`,
              color: bg ? '#fff' : PAPER,
              background: bg || 'transparent',
              padding: bg ? '12px 22px' : 0,
              borderRadius: bg ? 10 : 0,
              lineHeight: 1.25,
            }}>{txt}</span>
          </div>
        );
      })}
      </div>
      <SidePane img={img} imgW={imgW} imgH={imgH} source={source}
                fps={fps} />
      <Chrome kicker={kicker} title={title} cite={cite}
              durationInFrames={durationInFrames} fps={fps}
              illustration={illustration} />
    </div>
  );
};
