import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {W, H, SAFE, FPS, PAPER, PAPER_2, INK, INK_SOFT, RED, YELLOW,
        DISPLAY, DISPLAY_SERIF, AMBIGUOUS_CAP, FONT, MONO, TIER,
        slam, easeOut, boil, outlined,
        PANEL_SHADOW} from '../theme';
import {Motion, hasMotion, ScreenMark, ScreenLift} from './Motion';

// One micro-step of the comic bench course.
//
// The layout is a comic page, not a slide: ink furniture carries the
// structure, so there is no header bar and no permanent chrome. What the
// viewer must DO is the headline; why they are doing it is at most one
// line underneath. Robert: "you can focus less on the general discussion
// about why they are doing it and make it about specific tasks."
//
// MOTION. Everything here moves, because he asked for a motion video and
// because a comic that holds still is a slide with a border on it. Three
// layers of it, deliberately at different rates so the frame never pulses
// in unison:
//   * the halftone field drifts continuously, very slowly
//   * the panel and the burst SLAM in once, with overshoot
//   * every inked element boils on 3s - the 1-2px wobble of a hand-drawn
//     line, which is what sells "drawn" more than any amount of styling
//
// `tier` is load-bearing, not decoration. See make_comic.py: physical
// steps are taught in full twice, screen steps four times, and critical
// steps every single time, forever. The tier decides the hue, the chip,
// and whether the red banner is drawn at all.

const t = (frame, start, dur) =>
  Math.min(1, Math.max(0, (frame - start * FPS) / (dur * FPS)));

// --- a faint ray field that turns for the whole step -------------------
// The entry Burst punches once and dies at 1.45s. This sits behind
// everything at low opacity and never stops rotating, so the frame still
// has movement in it twenty seconds in.
const Rays = ({frame, cx, cy, n = 20, color = INK}) => {
  const sec = frame / FPS;
  const spin = sec * 3.4;            // degrees per second, slow
  const breathe = 1 + 0.06 * Math.sin(sec * 0.5);
  const lines = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const inner = 190 * breathe;
    const outer = inner + (170 + (i % 5) * 60) * breathe;
    lines.push(
      <line key={i}
        x1={cx + Math.cos(a) * inner} y1={cy + Math.sin(a) * inner}
        x2={cx + Math.cos(a) * outer} y2={cy + Math.sin(a) * outer}
        stroke={color} strokeWidth={i % 3 === 0 ? 6 : 2.5}
        strokeLinecap="round" />);
  }
  return (
    <svg width={W} height={H} style={{
      position: 'absolute', inset: 0, opacity: 0.085,
      transform: `rotate(${spin}deg)`, transformOrigin: `${cx}px ${cy}px`,
    }}>{lines}</svg>
  );
};

// --- radiating speed lines, drawn once on panel entry ------------------
const Burst = ({frame, cx, cy, n = 28, color = INK}) => {
  const p = easeOut(t(frame, 0.05, 0.55));
  const fade = 1 - easeOut(t(frame, 0.75, 0.7));
  if (fade <= 0.01) return null;
  const lines = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + (i % 3) * 0.04;
    const inner = 150 + (i % 5) * 26;
    const outer = inner + 180 * p + (i % 7) * 34;
    lines.push(
      <line key={i}
        x1={cx + Math.cos(a) * inner} y1={cy + Math.sin(a) * inner}
        x2={cx + Math.cos(a) * outer} y2={cy + Math.sin(a) * outer}
        stroke={color} strokeWidth={i % 4 === 0 ? 7 : 3}
        strokeLinecap="round" />);
  }
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0,
      opacity: 0.5 * fade}}>{lines}</svg>
  );
};

// --- the step-number flash, a jagged starburst -------------------------
const NumberFlash = ({frame, label, color}) => {
  const p = slam(t(frame, 0.0, 0.42));
  const b = boil(frame, 1.7, 1.6);
  // A four-point diamond, not a starburst: Robert's reference is the
  // numbered diamonds down the margin of "The Action Figure, Step by
  // Step" in Christopher Hart. Concave sides make it a sparkle rather
  // than a lozenge, which is what the book's actually are.
  // The waist, not the points, decides whether the label fits. r=34 made
  // a pretty four-point sparkle whose interior collapsed to nothing
  // between the spikes, and "13/17" hung straight out the sides. The book
  // gets away with sharp points because its diamonds hold ONE digit; mine
  // hold "n/total". So: fat diamond, soft points, label contained.
  const pts = [];
  const R = 124, r = 82;
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 - Math.PI / 2;
    const rad = i % 2 ? r : R;
    pts.push(`${120 + Math.cos(a) * rad},${120 + Math.sin(a) * rad}`);
  }
  return (
    <div style={{
      position: 'absolute', left: 74, top: 48, width: 240, height: 240,
      transform: `scale(${p}) rotate(${-8 + b.r * 3}deg)`
        + ` translate(${b.x}px, ${b.y}px)`,
      transformOrigin: '50% 50%',
    }}>
      <svg width={240} height={240} style={{position: 'absolute', inset: 0}}>
        <polygon points={pts.join(' ')} fill={color}
          stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      </svg>
      <div style={{
        position: 'absolute', inset: 0, display: 'flex',
        alignItems: 'center', justifyContent: 'center',
        font: `38px ${DISPLAY}`, letterSpacing: 0.5,
        transform: 'skewX(-7deg)', ...outlined(PAPER, INK, 2, 0),
      }}>{label}</div>
    </div>
  );
};

// --- the action, lettered ----------------------------------------------
// Set word by word so it arrives like lettering being laid in, rather
// than a text block fading up.
// Where the title ends, so the body can start below it instead of at a
// fixed 470px. "Every band the same way" wrapped to two lines and cleared
// the body by EIGHT pixels - it didn't collide by luck, not by design, and
// a three-line title would have run straight through the paragraph.
// 0.486 is measured, not guessed: "SAVE BEFORE YOU LEAVE" (21 chars) sets
// one line at 84px and "EVERY BAND THE SAME WAY" (23) sets two.
const TITLE_TOP = 300;
const titleLayout = (text) => {
  // shrink only far enough to keep it within two lines
  const size = Math.max(52, Math.min(84, Math.round(3704 / Math.max(1, text.length))));
  // 0.495, NOT 0.486, calibrated 15 Dec 2026 against eight titles whose
  // real line count was read off delivered renders.
  //
  // Body is placed at titleLayout().bottom + 26, so an UNDER-estimate of
  // the line count puts the body UNDER the title. That shipped in
  // calibrate.mp4: "Teach the machine where the nozzle station is" is 45
  // characters, wrapped to three lines, and the estimate said two - so
  // the third line of the title and the body text printed on top of each
  // other and neither could be read.
  //
  // 45 characters is where it breaks and 43 is not, which looks like an
  // off-by-a-hair until you notice the estimate is NON-MONOTONIC: at 45
  // the size drops 84 -> 82, which RAISES perLine, so a longer title was
  // predicted to need fewer lines. The valid window the eight
  // observations leave is (0.4878, 0.4983]; 0.486 sat just below it.
  //
  // Erring high is the safe direction - it pushes the body down, and
  // TierChip and Expect are pinned to the bottom, so nothing collides.
  const perLine = Math.max(1, 900 / (size * 0.495));
  const lines = Math.max(1, Math.ceil(text.length / perLine));
  return {size, lines, bottom: TITLE_TOP + lines * size * 0.96};
};

const Lettering = ({frame, text, color}) => {
  const {size} = titleLayout(text);
  const words = text.split(' ');
  return (
    <div style={{
      position: 'absolute', left: 78, top: TITLE_TOP, width: 900,
      font: `${size}px/0.96 ${DISPLAY}`, letterSpacing: 0.5,
      textTransform: 'uppercase', transform: 'skewX(-6deg)',
    }}>
      {words.map((w, i) => {
        const p = easeOut(t(frame, 0.18 + i * 0.055, 0.34));
        const b = boil(frame, i * 1.3, 0.9);
        return (
          <span key={i} style={{
            display: 'inline-block', marginRight: 18,
            opacity: p,
            transform: `translate(${(1 - p) * -34 + b.x}px, ${b.y}px)`
              + ` rotate(${b.r}deg)`,
            ...outlined(PAPER, INK, 4, 8),
          }}>{w}</span>
        );
      })}
    </div>
  );
};

// --- the art panel ------------------------------------------------------
// `standIn` means this is one of film one's PHOTOGRAPHS standing in for a
// drawn panel that could not be generated (Gemini prepay credits ran out
// on 2026-12-11). It is pushed through a hard contrast-and-halftone
// treatment so it reads as inked rather than sitting on a newsprint page
// as an obvious photograph. It is a stand-in, not a substitute: the moment
// build_comic.py finds the drawn file, this flag stops being set.
// `fit` is 'cover' for artwork and 'contain' for a SCREEN.
//
// Caught 2026-12-11 by looking at a rendered frame: cover cropped the
// manual's feeder screenshot to the panel's 1.56 aspect and sliced off
// both edges - the FLEXIBLE FEEDER heading on the left and, worse, the
// AND SAVE home button on the right, which is the very control step 14
// tells the viewer to press. A picture that hides the button the words
// name is worse than no picture. Screens are letterboxed instead.
// `focus` is [cx, cy, zoom] in fractions of the IMAGE, naming the control
// this step is about. The panel pushes in on it over the first second and
// holds. Nine steps of a strip lane all live on one screenshot, so without
// this the viewer sees the same picture nine times and is never shown
// WHICH box the words mean. Measured off the manual figure, not guessed.
// The panel's push-in, drift and breathe, as NUMBERS rather than as a
// style string. Lifted out of Panel's style callback on 14 Dec 2026 so
// that an annotation drawn ON TOP of a screen can land on the same pixel
// the image is showing. Two copies of this arithmetic would drift apart
// the first time either was tuned, and a ring that drifts off the button
// it is circling is worse than no ring.
//
// The transform is `scale(z) translate(dx%, dy%)` about the element's
// centre, so a point p in element coordinates ends up at
//   c + z * ((p - c) + d)
// which is exactly what `project` below computes.
const pushIn = ({frame, durationInFrames, focus, fit, num}) => {
  const span = Math.max(1, (durationInFrames || 90) - 1);
  const u = Math.min(1, Math.max(0, frame / span));
  const sec = frame / FPS;
  const idx = parseInt(String(num || '1').split('/')[0], 10) || 1;
  const q = idx % 4;
  const doc = fit === 'contain';
  const amp = doc ? 0.30 : 1;
  const ax = (q === 0 ? 1 : q === 2 ? -1 : 0.45) * 3.4 * amp;
  const ay = (q === 1 ? 1 : q === 3 ? -1 : 0.4) * 2.8 * amp;
  const kx = ax * (u - 0.5) * 2 + Math.sin(sec * 0.9) * 0.45 * amp;
  const ky = ay * (u - 0.5) * 2 + Math.cos(sec * 0.75) * 0.38 * amp;
  const kz = doc ? 1.012 + 0.030 * u : 1.035 + 0.125 * u;
  const zf = focus ? 1 + (focus[2] - 1) * easeOut(u) : 1;
  const z = zf * kz;
  const half = 0.5 / z + 0.026;
  const cl = (v) => Math.min(Math.max(v, half), 1 - half);
  const fx = focus ? focus[0] : 0.5;
  const fy = focus ? focus[1] : 0.5;
  const dx = (0.5 - cl(fx)) * 100 + kx;
  const dy = (0.5 - cl(fy)) * 100 + ky;
  return {
    u, z, dx, dy,
    transform: `scale(${z}) translate(${dx}%, ${dy}%)`,
    // Where an image fraction lands inside a WxH element, after transform.
    project: (ix, iy, Wd, Ht) => [
      Wd / 2 + z * ((ix * Wd - Wd / 2) + (dx / 100) * Wd),
      Ht / 2 + z * ((iy * Ht - Ht / 2) + (dy / 100) * Ht),
    ],
  };
};

const Panel = ({frame, src, caption, standIn, fit = 'cover', focus,
                aspect, durationInFrames, num, anim, animLabel,
                act, animTarget, lift, mark}) => {
  // A PHYSICAL step may be drawn and animated instead of photographed.
  // See Motion.jsx: Robert watched the first four lane videos on
  // 14 Dec 2026 and said they were not motion videos, which was right -
  // the frame moved but the subject never did. An unknown name falls
  // through to the photograph rather than blanking the panel.
  const moving = Boolean(anim) && hasMotion(anim);
  const p = slam(t(frame, 0.1, 0.5));
  const b = boil(frame, 0.4, 1.1);
  const PW = 840;
  // Screens get a panel shaped like the screen, so nothing is cropped and
  // no dead space appears. Artwork keeps the house 840x540.
  // A drawn scene is authored at 840x540 and keeps that shape; only a
  // photograph has an aspect of its own to respect.
  const PH = (!moving && fit === 'contain' && aspect)
    ? Math.round(PW / aspect) : 540;

  // A FOCUS IS MEASURED ON THE PICTURE. THE RING IS DRAWN ON THE ELEMENT.
  //
  // Found 15 Dec 2026 while measuring the Part 2 screens, then confirmed
  // by looking at coldstart_v3: on the MANUAL TEST step the ring hangs
  // off the left edge of the button it is circling.
  //
  // Every FOCUS row is measured on the SCREENSHOT - PART_PLAN.md says so,
  // and that is the only sane thing to measure. But the <img> below is
  // 840x540 with objectFit:cover, so a 1.78-wide screenshot is cropped to
  // 1.556 and the element fraction is NOT the picture fraction. `project`
  // works in element fractions. The two were silently different by
  //   (ix - 0.5) * (1 - 1.556/aspect)
  // which is zero at the centre and 0.043 of the picture out at the
  // orange buttons on the right - a fifth of a button, visibly off.
  //
  // Convert here, where both the picture's aspect and the panel's shape
  // are known, rather than pre-distorting the measurements: a FOCUS row
  // should stay something you can re-measure off the screenshot and check.
  // On a `contain` panel PH is PW/aspect already, so both factors come out
  // 1 and this does nothing - which is why it is written as arithmetic
  // rather than as an `if (fit === 'cover')`.
  const pa = PW / PH;
  const cvx = (aspect && aspect > pa) ? aspect / pa : 1;
  const cvy = (aspect && aspect < pa) ? pa / aspect : 1;
  const focusEl = focus
    ? [0.5 + (focus[0] - 0.5) * cvx, 0.5 + (focus[1] - 0.5) * cvy, focus[2]]
    : null;
  const geo = pushIn({frame, durationInFrames, focus: focusEl, fit, num});
  return (
    <div style={{
      position: 'absolute', right: 86, top: 206, width: PW, height: PH,
      transform: `scale(${p}) rotate(${1.4 + b.r * 2}deg)`
        + ` translate(${b.x}px, ${b.y}px)`,
      transformOrigin: '50% 50%',
      border: `7px solid ${INK}`, boxShadow: PANEL_SHADOW,
      background: (!moving && fit === 'contain') ? INK : PAPER_2,
      overflow: 'hidden',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
    }}>
      {moving ? (
        <Motion name={anim} frame={frame} label={animLabel}
                target={animTarget} />
      ) : src ? (
        <Img src={staticFile(src)} style={{
          // The element is sized to the image's own aspect and centred by
          // the flex parent, so the element box and the visible content
          // box are the same rectangle. That is what makes `project`
          // correct. An earlier version used objectFit:contain and
          // transformed the element; contain letterboxes INSIDE the
          // element, so a percent translate moved the dead margin too and
          // dragged a black wedge into frame.
          width: '100%', height: '100%', objectFit: 'cover', display: 'block',
          transform: geo.transform, transformOrigin: '50% 50%',
          filter: standIn
            ? 'contrast(1.72) saturate(1.75) brightness(1.06)'
            : 'saturate(1.18) contrast(1.10)',
        }} />
      ) : null}
      {/* A SCREEN cannot be redrawn - inventing a control teaches the
          viewer to press a button that is not there - but attention can
          move across a real photograph. Where the step names a control,
          a pointer travels in and a ring closes on it. */}
      {/* ...but NOT on a drawing. 15 Dec 2026: part five's arithmetic
          panel is a figure whose entire content is numbers, and the
          mitten came to rest squarely on the 20.00 in the second worked
          row. Pointing a hand at a diagram is the same fault the 'act'
          note in build_comic.py describes - one template applied to
          every case without asking whether it is true of each. A figure
          has no control to point at, so NO_MARK names those steps and
          they get the push-in and the caption and nothing else. */}
      {!moving && focusEl && mark !== false ? (
        <ScreenMark geo={geo} focus={focusEl} frame={frame}
                    w={PW} h={PH} />
      ) : null}
      {/* ...and the control itself is lifted off the photograph and
          magnified, because a ring sliding around a static JPEG for six
          minutes of every lane video is the Ken Burns pan Robert
          rejected. The card carries the manual's own pixels; nothing of
          the interface is drawn. See ScreenLift in Motion.jsx. */}
      {!moving && focus && src && lift ? (
        <ScreenLift src={src} focus={focus} anchor={focusEl} aspect={aspect}
                    frame={frame} w={PW} h={PH} act={act}
                    durationInFrames={durationInFrames} />
      ) : null}
      {standIn ? (
        <>
          {/* Ben-Day dots multiplied over the photo: the single cheapest
              thing that makes a photograph read as printed comic art. */}
          <div style={{
            position: 'absolute', inset: 0,
            backgroundImage: `radial-gradient(${INK} 32%, transparent 58%)`,
            backgroundSize: '5px 5px',
            mixBlendMode: 'multiply', opacity: 0.42,
          }} />
          <div style={{
            position: 'absolute', inset: 0,
            background: `linear-gradient(118deg, ${YELLOW}26 0%,`
              + ` transparent 44%)`,
            mixBlendMode: 'hard-light',
          }} />
        </>
      ) : null}
      {caption ? (
        <div style={{
          position: 'absolute', left: 0, bottom: 0, maxWidth: '86%',
          background: YELLOW, borderTop: `5px solid ${INK}`,
          borderRight: `5px solid ${INK}`,
          padding: '10px 20px 12px',
          font: `600 27px/1.25 ${FONT}`, color: INK,
        }}>{caption}</div>
      ) : null}
    </div>
  );
};

// --- a value card, where no photograph of the real screen exists -------
// Drawn INSTEAD of a panel for screen steps. It is deliberately a card and
// not a mock-up of the YY1's interface: an invented screen teaches the
// viewer to look for a control in a place it does not exist, which is a
// correctness problem and not a styling one (see gen_comic_art.py).
// The honest fix is a photograph of the real feeder screen on serial 249.
const ValueCard = ({frame, label, value, caption}) => {
  const p = slam(t(frame, 0.1, 0.5));
  const b = boil(frame, 0.4, 1.1);
  return (
    <div style={{
      position: 'absolute', right: 86, top: 230, width: 840, height: 492,
      transform: `scale(${p}) rotate(${-1.1 + b.r * 2}deg)`
        + ` translate(${b.x}px, ${b.y}px)`,
      transformOrigin: '50% 50%',
      border: `7px solid ${INK}`, boxShadow: PANEL_SHADOW,
      background: PAPER,
      backgroundImage: `radial-gradient(${INK}1c 26%, transparent 56%)`,
      backgroundSize: '11px 11px',
      display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center',
    }}>
      <div style={{
        font: `40px ${DISPLAY}`, letterSpacing: 5, color: INK_SOFT,
        transform: 'skewX(-7deg)', marginBottom: 6,
      }}>SET THIS</div>
      <div style={{
        font: `150px/1 ${DISPLAY}`, letterSpacing: 2,
        transform: 'skewX(-7deg)', ...outlined(YELLOW, INK, 5, 9),
      }}>{label}</div>
      <div style={{
        marginTop: 20, background: INK, color: PAPER,
        padding: '10px 40px 14px', font: `74px/1 ${DISPLAY}`,
        letterSpacing: 2, transform: 'skewX(-7deg)',
      }}>{value}</div>
      {caption ? (
        <div style={{
          position: 'absolute', left: 0, bottom: 0, maxWidth: '88%',
          background: YELLOW, borderTop: `5px solid ${INK}`,
          borderRight: `5px solid ${INK}`, padding: '10px 20px 12px',
          font: `600 27px/1.25 ${FONT}`, color: INK,
        }}>{caption}</div>
      ) : null}
    </div>
  );
};

// --- body copy, with the drop cap Hart opens every block with ----------
const Body = ({frame, text, color, top}) => {
  const p = easeOut(t(frame, 0.5, 0.5));
  if (!text) return null;
  const first = text.trim().charAt(0);
  const rest = text.trim().slice(1);
  // See DISPLAY_SERIF in theme.js: Impact draws I and J as bare strokes,
  // so those caps are set in a serif face instead. Slightly smaller,
  // because Georgia's caps run taller than Impact's at the same size.
  const serifCap = AMBIGUOUS_CAP.test(first);
  return (
    <div style={{
      position: 'absolute', left: 82, top: top || 470, width: 880,
      opacity: p, transform: `translateY(${(1 - p) * 16}px)`,
    }}>
      <span style={{
        float: 'left', color,
        font: serifCap ? `700 68px/0.92 ${DISPLAY_SERIF}`
                       : `78px/0.78 ${DISPLAY}`,
        // Tighter for the serif cap: it is the first letter of a
        // WORD, so too much air reads as "I t belongs".
        marginRight: serifCap ? 7 : 12, marginTop: serifCap ? 2 : 6,
        WebkitTextStrokeWidth: '2px', WebkitTextStrokeColor: INK,
        paintOrder: 'stroke fill',
      }}>{first}</span>
      <span style={{
        font: `500 33px/1.42 ${FONT}`, color: INK_SOFT,
      }}>{rest}</span>
    </div>
  );
};

// --- tier chip: how many more times this gets taught in full -----------
const TierChip = ({frame, tier, teachLabel}) => {
  const p = easeOut(t(frame, 0.62, 0.4));
  const color = TIER[tier] || TIER.physical;
  return (
    <div style={{
      position: 'absolute', left: 82, bottom: SAFE + 150,
      display: 'flex', alignItems: 'center', gap: 14,
      opacity: p, transform: `translateX(${(1 - p) * -20}px)`,
    }}>
      <span style={{
        background: color, color: PAPER, border: `4px solid ${INK}`,
        padding: '5px 15px 7px', font: `26px ${DISPLAY}`,
        letterSpacing: 1.6, textTransform: 'uppercase',
        transform: 'skewX(-8deg)', boxShadow: `5px 5px 0 ${INK}`,
      }}>{tier}</span>
      {teachLabel ? (
        <span style={{font: `600 23px ${MONO}`, color: INK_SOFT}}>
          {teachLabel}
        </span>
      ) : null}
    </div>
  );
};

// --- what you should be looking at when it worked ----------------------
const Expect = ({frame, text}) => {
  const p = easeOut(t(frame, 0.7, 0.45));
  if (!text) return null;
  return (
    <div style={{
      position: 'absolute', left: 82, bottom: SAFE + 56,
      maxWidth: 1000, opacity: p,
      display: 'flex', alignItems: 'flex-start', gap: 13,
    }}>
      <span style={{
        background: '#2f9e44', color: PAPER, border: `3px solid ${INK}`,
        padding: '3px 11px 5px', font: `22px ${DISPLAY}`,
        letterSpacing: 1.3, transform: 'skewX(-8deg)', whiteSpace: 'nowrap',
      }}>YOU SHOULD SEE</span>
      <span style={{font: `600 28px/1.3 ${FONT}`, color: INK}}>{text}</span>
    </div>
  );
};

// --- the critical banner, which never decays ---------------------------
// Drawn only for tier === 'critical'. It pulses, because the whole point
// of the tier is that it must not become wallpaper on its tenth showing.
const CriticalBanner = ({frame, text}) => {
  const p = slam(t(frame, 0.3, 0.45));
  const pulse = 0.5 + 0.5 * Math.sin(frame / FPS * 3.4);
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, bottom: SAFE - 18,
      transform: `scaleY(${p})`, transformOrigin: '50% 100%',
    }}>
      <div style={{
        background: RED, borderTop: `6px solid ${INK}`,
        borderBottom: `6px solid ${INK}`,
        padding: '12px 82px 15px',
        display: 'flex', alignItems: 'center', gap: 20,
        boxShadow: `0 0 ${26 + pulse * 34}px rgba(224,49,49,${0.35
          + pulse * 0.4})`,
      }}>
        <span style={{
          font: `34px ${DISPLAY}`, letterSpacing: 2,
          transform: 'skewX(-8deg)', ...outlined(YELLOW, INK, 2, 0),
          whiteSpace: 'nowrap',
        }}>GET THIS EXACTLY RIGHT</span>
        {/* The note is written per lane and splices in that lane's own
            mark ("band"), which is stored lower case because the title and
            caption want it that way. The banner is shouted, so it is
            uppercased HERE rather than in the data - otherwise every new
            lane's mark has to remember to shout for itself. */}
        <span style={{font: `700 29px/1.25 ${FONT}`, color: PAPER,
                      textTransform: 'uppercase'}}>
          {text}
        </span>
      </div>
    </div>
  );
};

export const ComicStep = ({num, title, body, img, caption, tier = 'physical',
                           critical, expect, teachLabel, standIn, fit, focus,
                           aspect, durationInFrames, anim,
                           animLabel, act, animTarget, lift, mark}) => {
  const frame = useCurrentFrame();
  const color = TIER[tier] || TIER.physical;
  // The halftone field drifts for the whole scene. Slow enough that it
  // reads as paper grain rather than as a moving background.
  const drift = frame * 0.14;
  return (
    <AbsoluteFill style={{background: PAPER, overflow: 'hidden'}}>
      <AbsoluteFill style={{
        backgroundImage:
          `radial-gradient(${INK}22 24%, transparent 56%)`,
        backgroundSize: '9px 9px',
        backgroundPosition: `${drift}px ${drift * 0.6}px`,
        opacity: 0.55,
      }} />
      {/* a wash of the tier colour, so the page reads its tier at a glance */}
      <AbsoluteFill style={{
        background:
          `radial-gradient(120% 90% at 78% 34%, ${color}1f 0%,`
          + ` transparent 62%)`,
      }} />
      <Rays  frame={frame} cx={W - 86 - 420} cy={206 + 270} color={color} />
      <Burst frame={frame} cx={W - 86 - 420} cy={206 + 270} color={color} />
      <Panel frame={frame} src={img} caption={caption}
             standIn={standIn} fit={fit} focus={focus}
             aspect={aspect} durationInFrames={durationInFrames} num={num}
             anim={anim} animLabel={animLabel} act={act}
             animTarget={animTarget} lift={lift} mark={mark} />
      <NumberFlash frame={frame} label={num} color={color} />
      <Lettering frame={frame} text={title} color={color} />
      <Body frame={frame} text={body} color={color}
            top={Math.max(470, titleLayout(title).bottom + 26)} />
      <TierChip frame={frame} tier={tier} teachLabel={teachLabel} />
      {critical ? null : <Expect frame={frame} text={expect} />}
      {critical ? <CriticalBanner frame={frame} text={critical} /> : null}
    </AbsoluteFill>
  );
};
