import React from 'react';
import {useCurrentFrame, interpolate, staticFile, Img} from 'remotion';
import {W, H, BAR_H, SAFE, CONTENT_H, ACCENT, FONT, ease} from './theme';

// Words on the left, the thing itself on the right.
//
// A checklist, a table or a rule used to fill the frame with type alone. That
// reads fine on paper and badly on a bench, where the operator is matching
// what the film says against what is actually in front of them. Every scene
// now carries both.
//
// The pane is CONTAINED, never cropped - the same rule the full-frame shots
// follow, and for the same reason: these are mostly screens and figures, and
// slicing a control off the edge is the failure this film exists to prevent.

export const PANE_X = 1128;          // left edge of the picture pane
export const PANE_W = W - PANE_X - 52;
export const TEXT_W = PANE_X - 40;   // width the words get when a pane shows

export const SidePane = ({img, imgW, imgH, source, fps = 30}) => {
  const frame = useCurrentFrame();
  if (!img) return null;

  const top = BAR_H + 34;
  const boxH = CONTENT_H - 68 - (source ? 34 : 0);
  const s = Math.min(PANE_W / imgW, boxH / imgH);
  const w = imgW * s, h = imgH * s;

  const p = ease(interpolate(frame, [fps * 0.2, fps * 0.9], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));

  return (
    <>
      <div style={{
        position: 'absolute',
        left: PANE_X + (PANE_W - w) / 2,
        top: top + (boxH - h) / 2,
        width: w, height: h,
        border: `3px solid ${ACCENT}`, borderRadius: 10,
        overflow: 'hidden', background: '#14171b',
        opacity: p, transform: `translateX(${(1 - p) * 22}px)`,
      }}>
        <Img src={staticFile(img)}
             style={{width: w, height: h, objectFit: 'contain'}} />
      </div>
      {source ? (
        <div style={{
          position: 'absolute', left: PANE_X, top: top + boxH + 8,
          width: PANE_W, textAlign: 'center',
          color: '#8d9398', font: `18px ${FONT}`, opacity: p,
        }}>{source}</div>
      ) : null}
    </>
  );
};
