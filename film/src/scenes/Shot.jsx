import React from 'react';
import {useCurrentFrame, interpolate, staticFile, Img} from 'remotion';
import {Chrome, BottomScrim} from '../Chrome';
import {W, H, INK, PAPER, DIM, ACCENT, WARN, FONT, SCRIM, ease, easeOut}
  from '../theme';

// v2: FULL BLEED.
//
// v1 fitted every picture inside a letterboxed content area between a header
// bar and a subtitle band, with a border around it. That is a slide, not a
// shot. Here the picture fills the frame and everything else sits on top of
// it, which is how technical video online actually looks.
//
// A UI figure still must not be cropped - hiding a control is the failure
// this film exists to prevent - so those are fitted to the frame with the
// background filled by a blurred, darkened copy of themselves instead of
// black bars. The frame stays full, nothing is lost.

const fit = (iw, ih, contain) => {
  const f = (contain || (iw / ih) < 1.05) ? Math.min : Math.max;
  const s = f(W / iw, H / ih);
  const nw = iw * s, nh = ih * s;
  return {x: (W - nw) / 2, y: (H - nh) / 2, w: nw, h: nh};
};

const Box = ({box, a, color, label, n, strike, frame, fps, at}) => {
  const t0 = at * fps;
  const p = ease(interpolate(frame, [t0, t0 + fps * 0.5], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  if (p <= 0) return null;
  const x = a.x + box.x * a.w, y = a.y + box.y * a.h;
  const w = box.w * a.w, h = box.h * a.h;
  const per = 2 * (w + h);
  return (
    <>
      <svg style={{position: 'absolute', left: x - 7, top: y - 7,
                   overflow: 'visible'}} width={w + 14} height={h + 14}>
        <rect x="7" y="7" width={w} height={h} rx="5" fill="none"
              stroke={color} strokeWidth="4.5"
              strokeDasharray={per} strokeDashoffset={per * (1 - p)} />
        {strike ? (
          <line x1="11" y1={7 + h / 2} x2={3 + w * p} y2={7 + h / 2}
                stroke={color} strokeWidth="5" strokeLinecap="round" />
        ) : null}
      </svg>
      {n != null ? (
        <div style={{
          position: 'absolute', left: x - 27, top: y + h / 2 - 27,
          width: 54, height: 54, borderRadius: 27, background: color,
          color: '#fff', font: `700 30px ${FONT}`,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          boxShadow: '0 4px 16px rgba(0,0,0,0.5)',
          opacity: p, transform: `scale(${0.65 + 0.35 * p})`,
        }}>{n}</div>
      ) : null}
      {label ? (
        <div style={{
          position: 'absolute', left: x, top: y - 52, background: color,
          color: '#fff', font: `700 24px ${FONT}`, padding: '7px 13px',
          borderRadius: 6, opacity: p,
          boxShadow: '0 4px 16px rgba(0,0,0,0.45)',
        }}>{label}</div>
      ) : null}
    </>
  );
};

export const Shot = ({kicker, title, source, illustration, cite, img,
                      imgW, imgH, trim = 0, contain = false, anns = [],
                      panel, banner, durationInFrames, fps = 30}) => {
  const frame = useCurrentFrame();
  const ih = imgH * (1 - trim);
  const a = fit(imgW, ih, contain);

  // A slow push across the whole scene. v1 had 1.5%; at that size it reads
  // as a still that happens to drift. 4% over the scene reads as a camera.
  const d = interpolate(frame, [0, durationInFrames], [0, 1]);
  const scale = 1 + 0.04 * d;
  const shiftY = -6 * d;

  const letterboxed = contain && (a.w < W - 2 || a.h < H - 2);

  return (
    <div style={{position: 'absolute', inset: 0, background: INK,
                 overflow: 'hidden'}}>
      {/* a blurred copy fills the frame instead of black bars */}
      {letterboxed ? (
        <Img src={staticFile(img)} style={{
          position: 'absolute', left: -60, top: -60,
          width: W + 120, height: H + 120, objectFit: 'cover',
          filter: 'blur(42px) saturate(0.6) brightness(0.32)',
        }} />
      ) : null}

      <div style={{
        position: 'absolute', left: a.x, top: a.y, width: a.w, height: a.h,
        transform: `scale(${scale}) translateY(${shiftY}px)`,
        transformOrigin: 'center',
      }}>
        <Img src={staticFile(img)} style={{
          position: 'absolute', left: 0, top: 0,
          width: a.w, height: a.w * (imgH / imgW),
          clipPath: `inset(0 0 ${trim * 100}% 0)`,
        }} />
      </div>

      {/* A scrim ONLY when a text panel sits over the picture. Applied to
          a UI figure it buries the controls, which is the exact failure
          this film exists to prevent - every button has to stay readable. */}
      {panel ? (
        <div style={{position: 'absolute', inset: 0, background: SCRIM,
                     pointerEvents: 'none'}} />
      ) : null}

      {anns.map((an, i) => (
        <Box key={i} box={an} a={a} color={an.color || ACCENT}
             label={an.label} n={an.n} strike={an.strike}
             frame={frame} fps={fps}
             at={an.at != null ? an.at : 1.0 + i * 0.5} />
      ))}

      {panel ? (
        <div style={{position: 'absolute', left: 84, top: 330, width: 720}}>
          {panel.items.map((it, i) => {
            const t0 = (panel.at != null ? panel.at : 1.4) * fps
                       + i * fps * 0.42;
            const p = easeOut(interpolate(frame, [t0, t0 + fps * 0.45],
              [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
            return (
              <div key={i} style={{
                display: 'flex', gap: 17, alignItems: 'flex-start',
                marginBottom: 21, opacity: p,
                transform: `translateY(${(1 - p) * 14}px)`,
              }}>
                <div style={{
                  width: 9, height: 9, borderRadius: 5, background: ACCENT,
                  marginTop: 13, flex: '0 0 9px',
                }} />
                <div style={{color: PAPER, font: `600 31px ${FONT}`,
                             lineHeight: 1.3,
                             textShadow: '0 2px 10px rgba(0,0,0,0.7)'}}>
                  {it}
                </div>
              </div>
            );
          })}
        </div>
      ) : null}

      {banner ? (
        <div style={{
          position: 'absolute', left: 84, bottom: 196,
          background: WARN, color: '#fff', font: `700 24px ${FONT}`,
          padding: '10px 16px', borderRadius: 7, maxWidth: 780,
          boxShadow: '0 6px 22px rgba(0,0,0,0.5)',
          opacity: easeOut(interpolate(frame, [fps * 0.5, fps * 1.1], [0, 1],
            {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})),
        }}>{banner}</div>
      ) : null}

      <BottomScrim />
      <Chrome kicker={kicker} title={title} source={source} cite={cite}
              illustration={illustration} fps={fps}
              durationInFrames={durationInFrames} />
    </div>
  );
};
