import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {Chrome} from '../Chrome';
import {SidePane, TEXT_W} from '../SidePane';
import {W, H, BAR_H, CHROME_H, SAFE, INK, PAPER, ACCENT, WARN, FONT, ease}
  from '../theme';

// 2026-12-10: flipped from the light PAPER ground to the dark INK house
// style. Robert: "i want for you to use photo realistic or photos no slides
// or drawings if you can help it". On a near-white ground with filled colour
// bars these scenes read as presentation slides dropped into a film whose
// every other frame is dark. The step cards were never the problem - they are
// INK already - so this is a palette inversion to match them, not a redesign.
// The GOOD/WARN chips stay: Step.jsx uses the same filled chips and those read
// as house style, not as slide furniture.

// Rows stagger in rather than all appearing at once, so the narration can
// walk the viewer down the table instead of racing it.
export const Table = ({kicker, title, cite, head, rows, note, tone = ACCENT,
                       img, imgW, imgH, source, illustration,
                       durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const n = rows.length + (head ? 1 : 0);
  // Same correction as Checklist: BAR_H under-reserves for the v2 title
  // card, which buried the HEAD row of the twelve-feeder table on sheet 1 -
  // the one frame that says which part goes in which lane. Fall back to the
  // real footprint only when the natural layout would collide.
  const fit = (reserve) => {
    const rh = Math.min(78, (H - reserve - SAFE - (note ? 120 : 60)) / n);
    return {rh, top: reserve + (H - reserve - SAFE - rh * n) / 2};
  };
  const L0 = fit(BAR_H);
  const L = L0.top < CHROME_H ? fit(CHROME_H) : L0;
  const rowH = L.rh;
  const top = L.top;
  const ncol = Math.max(...rows.map((r) => r.length));
  const colW = img ? TEXT_W : W;
  const colw = (colW - 200) / ncol;
  // scale type to the row height: a twelve-row feeder table needs smaller
  // text than a five-row one, and a wrapped cell overlaps the row below.
  // The column halves when a picture shares the frame, so a cell that fit
  // on one line at full width now takes two and runs into the row below.
  // Size the type to the COLUMN, not just the row height.
  const cellF = Math.max(19, Math.min(img ? 26 : 36, rowH - 24));
  const headF = Math.max(21, cellF - 2);
  const lead = fps * 0.7;
  const step = Math.max(fps * 0.22,
    (durationInFrames - lead - fps * 1.2) / Math.max(1, rows.length) * 0.55);

  return (
    <div style={{position: 'absolute', inset: 0, background: INK}}>
      {head ? (
        <>
          <div style={{position: 'absolute', left: 100, top, height: rowH,
                       display: 'flex', alignItems: 'center'}}>
            {head.map((c, i) => (
              <div key={i} style={{width: colw, color: tone,
                                   font: `bold ${headF}px ${FONT}`}}>{c}</div>
            ))}
          </div>
          <div style={{position: 'absolute', left: 100, width: colW - 200,
                       top: top + rowH - 6, height: 3,
                       background: 'rgba(255,255,255,0.14)'}} />
        </>
      ) : null}
      {rows.map((r, i) => {
        const t0 = lead + i * step;
        const p = ease(interpolate(frame, [t0, t0 + fps * 0.35], [0, 1],
          {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        const warn = String(r[0]).startsWith('!');
        return (
          <div key={i} style={{
            position: 'absolute', left: 100,
            top: top + rowH * (i + (head ? 1 : 0)), height: rowH,
            display: 'flex', alignItems: 'center',
            opacity: p, transform: `translateX(${(1 - p) * -14}px)`,
          }}>
            {r.map((c, j) => (
              <div key={j} style={{
                width: colw, color: warn ? WARN : PAPER,
                font: `bold ${cellF}px ${FONT}`, paddingRight: 14,
                lineHeight: 1.15,
              }}>{j === 0 ? String(c).replace(/^!/, '') : c}</div>
            ))}
          </div>
        );
      })}
      {note ? (
        <div style={{position: 'absolute', left: 0, width: colW,
                     bottom: SAFE + 22, textAlign: 'center'}}>
          <span style={{background: tone, color: '#fff',
                        font: `bold 30px ${FONT}`, padding: '14px 24px',
                        borderRadius: 10}}>{note}</span>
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
