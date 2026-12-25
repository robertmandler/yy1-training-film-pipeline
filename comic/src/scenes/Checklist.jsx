import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {Chrome} from '../Chrome';
import {SidePane, TEXT_W} from '../SidePane';
import {W, H, BAR_H, CHROME_H, SAFE, INK, PAPER, ACCENT, WARN, GOOD, FONT,
        ease} from '../theme';

// 2026-12-10: flipped from the light PAPER ground to the dark INK house
// style. Robert: "i want for you to use photo realistic or photos no slides
// or drawings if you can help it". On a near-white ground with filled colour
// bars these scenes read as presentation slides dropped into a film whose
// every other frame is dark. The step cards were never the problem - they are
// INK already - so this is a palette inversion to match them, not a redesign.
// The GOOD/WARN chips stay: Step.jsx uses the same filled chips and those read
// as house style, not as slide furniture.

// The sheet's own tick boxes, checking off one at a time as the narration
// reaches them. This is the thing a static frame could never do: the film and
// the paper show the same list, but the film also shows you WHERE YOU ARE.
//
// `items` may carry a `at` (seconds) to tick at a specific narration moment.
// Without one, items are spread evenly across the scene.
export const Checklist = ({kicker, title, cite, items, note, tone = ACCENT,
                           img, imgW, imgH, source, illustration,
                           durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const n = items.length;
  // the words get a column when a picture shares the frame
  const colW = img ? TEXT_W : W;

  const tickFrame = (i) => {
    const it = items[i];
    if (it.at != null) return it.at * fps;
    // leave a beat at the start and end, spread the rest
    const lead = fps * 0.8;
    const span = durationInFrames - lead - fps * 0.6;
    return lead + (span * (i + 0.65)) / n;
  };

  // Centre the rows in what is left under the title card. Reserving BAR_H
  // is the old, wrong measurement (see theme.js): with 6 or 7 items it put
  // the first row - which on sheet 9 is "PROPS OFF for every first test" -
  // behind the card. Retry against the real footprint only when that
  // happens, so shorter lists keep the layout they already had.
  const fit = (reserve) => {
    const rh = Math.min(96, (H - reserve - SAFE - (note ? 120 : 60)) / n);
    return {rh, top: reserve + ((H - reserve - SAFE - rh * n) / 2)};
  };
  const L0 = fit(BAR_H);
  const L = L0.top < CHROME_H ? fit(CHROME_H) : L0;
  const rowH = L.rh;
  const top = L.top;
  const boxS = Math.min(46, rowH - 26);
  const fontS = Math.min(img ? 32 : 36, rowH - 34);

  return (
    <div style={{position: 'absolute', inset: 0, background: INK}}>
      {items.map((it, i) => {
        const t = tickFrame(i);
        const appear = ease(interpolate(frame, [t - fps * 0.5, t - fps * 0.1],
          [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        const tick = ease(interpolate(frame, [t, t + fps * 0.3], [0, 1],
          {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        const warn = !!it.warn;
        const col = warn ? WARN : PAPER;
        const done = tick > 0.5;
        return (
          <div key={i} style={{
            position: 'absolute', left: 78, top: top + i * rowH,
            width: colW - 156, height: rowH,
            display: 'flex', alignItems: 'center', gap: 26,
            opacity: 0.25 + 0.75 * appear,
            transform: `translateX(${(1 - appear) * -18}px)`,
          }}>
            <div style={{
              width: boxS, height: boxS, flex: `0 0 ${boxS}px`,
              border: `4px solid ${done ? (warn ? WARN : GOOD) : col}`,
              borderRadius: 6, position: 'relative',
              background: done ? (warn ? WARN : GOOD) : 'transparent',
              transition: 'none',
            }}>
              {/* the tick itself draws on, it does not pop in */}
              <svg width={boxS} height={boxS} viewBox="0 0 40 40"
                   style={{position: 'absolute', left: -4, top: -4}}>
                <polyline points="9,21 17,28 31,12" fill="none"
                  stroke="#fff" strokeWidth="5" strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray="40"
                  strokeDashoffset={40 - 40 * tick} />
              </svg>
            </div>
            <div style={{
              font: `bold ${fontS}px ${FONT}`, color: col, lineHeight: 1.22,
            }}>{it.text}</div>
          </div>
        );
      })}

      {note ? (
        <div style={{
          position: 'absolute', left: 0, width: colW, bottom: SAFE + 22,
          textAlign: 'center',
        }}>
          <span style={{
            background: tone, color: '#fff', font: `bold 30px ${FONT}`,
            padding: '14px 24px', borderRadius: 10,
            opacity: ease(interpolate(frame,
              [durationInFrames - fps * 2.2, durationInFrames - fps * 1.6],
              [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})),
          }}>{note}</span>
        </div>
      ) : null}

      <SidePane img={img} imgW={imgW} imgH={imgH} source={source}
                fps={fps} />
      <Chrome kicker={kicker} title={title} cite={cite}
              durationInFrames={durationInFrames} fps={fps}
              illustration={illustration} />
    </div>
  );
};
