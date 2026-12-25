import React from 'react';
import {Img, staticFile} from 'remotion';
import {FPS, PAPER, PAPER_2, INK, INK_SOFT, RED, YELLOW, DISPLAY, MONO,
        boil} from '../theme';

// Drawn motion for the PHYSICAL steps of a lane video.
//
// WHY THIS FILE EXISTS
// --------------------
// Written 14 Dec 2026. Robert watched the first four lane videos and said:
// "I actually wanted action motion videos. These are not really action
// motion videos. I want you to actually make a movie for me."
//
// He was right, and ComicStep.jsx's own comment block shows how the
// mistake was made. It says "everything here moves" and lists three kinds
// of movement - drifting halftone, slam-in with overshoot, ink boil on 3s.
// All three move the FRAME. None of them moves the SUBJECT. A photograph
// of a feeder lane that wobbles 2px at 10Hz is still a photograph of a
// feeder lane, and a man who has never touched this machine learns
// nothing from it about how the strip goes in.
//
// So: the thing being taught has to perform the action. The pin rises.
// The strip seats. The film peels. That is what is in here.
//
// WHAT IS NOT IN HERE, DELIBERATELY
// ---------------------------------
// Screens. Steps 6-17 of a lane video are the YY1's own interface and
// they keep their real photographs from the manual. Drawing a plausible
// user interface is how a training film teaches somebody to press a
// button that does not exist. Hands and hardware only.
//
// STILL TRUE, AND NARROWED 14 Dec 2026 - see ScreenLift at the bottom.
// The rule above is about INVENTING a control. It is not about moving
// one. Robert watched lane 53 and lane 54 back to back and said the
// visual did not change between them, and he was right: 12 of 19 scenes
// in every lane video are the SAME photograph of the same screen, which
// measured out at 60.5% of lane 54's running time - 351 seconds of one
// JPEG with a ring sliding about on it. That is the Ken Burns pan he
// rejected in the first place, surviving in the two thirds of the film
// nobody had looked at.
//
// ScreenLift fixes it WITHOUT drawing a single pixel of interface. It
// takes the real screenshot, magnifies the real control out of it, and
// flies it into a comic callout card. Every pixel in that card came off
// the manual's own photograph. Nothing is drawn but the card, the
// connector and the press.
//
// HOW THESE ARE BUILT
// -------------------
// Each scene is an SVG in the panel's own 840x540 space, driven by the
// frame number. They LOOP, because a step's narration runs 20-60 seconds
// while the action it describes takes about four. Each loop ends with a
// deliberate beat of stillness so the panel reads as a demonstration
// repeating, not a machine juddering.
//
// Nothing is drawn below CAPTION_SAFE. Remotion pins the step caption to
// the panel's bottom edge, and a teaching panel that covers the thing it
// points at is the exact fault that cost a day of re-renders on 12 Dec.

export const PW = 840, PH = 540;
const CAPTION_SAFE = 86;          // Remotion's caption band owns this strip
const STAGE = PH - CAPTION_SAFE;  // everything happens above here

// --- timing helpers ----------------------------------------------------
// `cycle` is the position within one loop, 0..1. `seg` remaps a slice of
// that loop to its own 0..1 so each beat of an action can be written in
// its own terms rather than in fractions of the whole.
const cycle = (frame, period) => ((frame / FPS) % period) / period;
const seg = (u, a, b) => Math.min(1, Math.max(0, (u - a) / (b - a)));
const ease = (t) => (t < 0.5 ? 4 * t * t * t
                             : 1 - Math.pow(-2 * t + 2, 3) / 2);
// Overshoot, for anything that drops into a detent and settles.
const settle = (t) => {
  if (t >= 1) return 1;
  return 1 - Math.pow(2, -9 * t) * Math.cos(t * 13);
};

// --- shared ink furniture ----------------------------------------------
const Ink = ({d, w = 5, fill = 'none', stroke = INK, ...r}) => (
  <path d={d} fill={fill} stroke={stroke} strokeWidth={w}
        strokeLinecap="round" strokeLinejoin="round" {...r} />
);

const Tick = ({x, y, s = 1, good = true}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <circle r={30} fill={good ? '#2f9e44' : RED} stroke={INK} strokeWidth={5} />
    {good
      ? <Ink d="M -14 1 L -4 12 L 15 -11" w={7} stroke={PAPER} />
      : <Ink d="M -11 -11 L 11 11 M 11 -11 L -11 11" w={7} stroke={PAPER} />}
  </g>
);

// A hand-lettered word, for labelling a part inside the drawing.
const Word = ({x, y, children, size = 25, anchor = 'middle', color = INK}) => (
  <text x={x} y={y} textAnchor={anchor}
        style={{font: `${size}px ${DISPLAY}`, letterSpacing: 0.6}}
        fill={color} stroke={PAPER} strokeWidth={6}
        paintOrder="stroke" >{children}</text>
);

// =======================================================================
// 1. FIND THE LANE  -  the camera travels the feeder bank and stops.
// =======================================================================
// The teaching point is that the lanes are NUMBERED and the numbers run
// in a known direction, so the viewer learns to count rather than to
// recognise a photograph. The travel is deliberately long: a man who has
// never seen the machine needs to watch the numbers climb to believe
// they climb.
// NO DEFAULT ON `target`. It used to read `target = 53`, and because
// nothing ever passed target, EVERY lane video drew lane 53's ladder -
// lane 58's film captioned "Your finger is on lane 58" over a picture
// counting to 53. The default is what hid it: the scene was right on
// the one lane anyone had watched and silently wrong on the other nine.
// Now a missing target draws nothing, which is loud, instead of drawing
// lane 53, which was quiet and wrong.
const FindLane = ({frame, target}) => {
  if (!target) return null;
  // THE BANK RECEDES. It does not run across the frame.
  //
  // Corrected 14 Dec 2026 from twelve photographs of Robert's own YY1.
  // The "<=ORIGIN" plate sits at the NEAR end of a bank and the engraved
  // numbers climb away from the operator into the machine: 01 02 03 ...
  // on the left bank, 30 31 32 ... on the right, both running front to
  // back. The first version panned sideways across a row of slots, which
  // was the wrong axis - it would have taught a man who has never used
  // this machine to sweep his eyes the wrong way while counting, and
  // counting lanes is the entire job of this step.
  //
  // The beat Robert singled out is kept exactly: travel, land, confirm.
  // Only the axis changed. Lanes now stream toward the viewer and out of
  // the bottom of the frame as the camera tracks back along the bank,
  // which reads as more movement than the pan did, not less.
  const u = cycle(frame, 9.5);
  const travel = ease(seg(u, 0.00, 0.60));
  const land   = settle(seg(u, 0.60, 0.80));
  const pulse  = 1 + 0.07 * Math.sin(seg(u, 0.80, 1) * Math.PI * 3);

  const SHOWN = 7;                 // lanes between the near edge and target
  const off = travel * SHOWN;      // how far the camera has tracked back

  // Depth 0 is at the viewer, 1 is the far end of the bank. Perspective:
  // things recede quickly at first and then crowd together, so the near
  // lanes are big and legible and the far ones stack up behind.
  const NEAR_Y = STAGE - 24, FAR_Y = 96;
  const project = (d) => {
    const k = 1 - Math.pow(1 - d, 2.1);          // depth compression
    return {
      y: NEAR_Y + (FAR_Y - NEAR_Y) * k,
      s: 1 - 0.68 * k,
      // the bank also drifts right as it recedes: a three-quarter view
      // down the rail rather than a flat elevation
      x: 392 + 212 * k,
    };
  };

  const lanes = [];
  for (let i = 0; i < SHOWN + 7; i++) {
    const n = target - SHOWN + i;
    const d = (i - off) / (SHOWN + 5);
    if (d < -0.06 || d > 1) continue;
    const {y, s: sc, x} = project(Math.max(0, d));
    const hit = n === target;
    const on = hit && land > 0.05;
    const halfW = 232 * sc;
    const h = 30 * sc;
    lanes.push(
      <g key={n} opacity={d < 0 ? 1 + d / 0.06 : 1}>
        {/* the lane slot itself, running across the bank */}
        <rect x={x - halfW} y={y - h / 2} width={halfW * 2} height={h}
              rx={5 * sc}
              fill={on ? YELLOW : PAPER_2}
              stroke={INK} strokeWidth={Math.max(2, (on ? 6 : 3.4) * sc)} />
        {/* the engraved number, on the inner edge where it really is */}
        <Word x={x + halfW + 30 * sc} y={y + 11 * sc}
              size={Math.max(13, (on ? 46 : 32) * sc)} anchor="start"
              color={on ? INK : INK_SOFT}>{n}</Word>
      </g>);
  }

  const tgt = project(Math.max(0, (SHOWN - off) / (SHOWN + 5)));
  // The legend lives in the clear strip down the LEFT of the frame.
  // The first cut laid it across the bank, where it covered the lane
  // slots and, once the travel landed, sat on top of lane 53 itself.
  // A legend that hides the lane it is explaining is no legend.
  return (
    <svg viewBox={`0 0 ${PW} ${PH}`} width={PW} height={PH}>
      <rect x={0} y={0} width={PW} height={PH} fill={PAPER_2} />
      {/* the work table the bank runs beside */}
      <path d={`M 150 ${STAGE + 10} L ${392 - 232} ${NEAR_Y}
                L ${392 + 212 - 232 * 0.32} ${FAR_Y} L 150 ${FAR_Y} Z`}
            fill={PAPER} stroke="none" opacity={0.55} />
      {lanes}

      {/* the marker drops onto the found lane */}
      {land > 0.02 ? (
        <g opacity={land}
           transform={`translate(${tgt.x}, ${tgt.y - 52 - (1 - land) * 40})`
                      + ` scale(${pulse})`}>
          <Ink d="M 0 30 L -22 0 L 22 0 Z" fill={RED} w={5} />
        </g>) : null}

      {/* which way the numbers climb - INTO the machine, away from you */}
      <g>
        <Word x={20} y={138} anchor="start" size={23}>NUMBERS</Word>
        <Word x={20} y={168} anchor="start" size={23}>CLIMB AWAY</Word>
        <Word x={20} y={198} anchor="start" size={23}>FROM YOU</Word>
        <Ink d={`M 44 ${STAGE - 92} L 44 240`} w={6} />
        <Ink d={`M 44 240 L 30 264 M 44 240 L 58 264`} w={6} />
        <Word x={20} y={STAGE - 54} anchor="start" size={23}
              color={INK_SOFT}>TOWARD</Word>
        <Word x={20} y={STAGE - 24} anchor="start" size={23}
              color={INK_SOFT}>LANE 01</Word>
      </g>
    </svg>
  );
};

// =======================================================================
// 2. READ THE LABEL  -  a lens crosses the strip and the marking resolves.
// =======================================================================
// This step is CRITICAL in the ledger, which means it is taught in full
// every single time, forever. The animation earns that by showing the
// act of verification rather than the answer: the lens arrives, the
// marking is illegible until it does, and only then does the value appear.
// The lens magnifies what THIS lane holds, passed in from the lane table
// in make_comic.py. There is deliberately no default: a missing label
// draws an empty lens, which is honest, where a stale default would
// enlarge 200 ohm over a strip of diodes.
const wrapLabel = (s) => {
  const w = String(s || '').split(' ');
  if (w.length < 3) return [w.join(' ')];
  const mid = Math.ceil(w.length / 2);
  return [w.slice(0, mid).join(' '), w.slice(mid).join(' ')];
};

const ReadLabel = ({frame, label}) => {
  const u = cycle(frame, 8);
  const travel = ease(seg(u, 0.04, 0.34));
  const held   = seg(u, 0.34, 0.94) > 0 && seg(u, 0.34, 0.94) < 1;
  // The reveal used to begin at 0.48, which left the lens a blank white
  // disc for a third of every cycle - dead screen time in the middle of
  // the one step the ledger calls critical. It now resolves as the lens
  // arrives.
  const reveal = ease(seg(u, 0.34, 0.46));
  const lx = 170 + travel * 320;
  const ly = 234;
  const b = boil(frame, 0.9, 1.0);
  const MAG = 2.4;

  // The strip is drawn TWICE: once at life size, and once more inside the
  // lens at MAG. A lens that paints a white disc over the thing it is
  // held against is not a magnifier, it is a sticker - and for the first
  // third of every cycle it showed nothing at all. Drawing the real strip
  // through a clip is both honest and never empty.
  const Strip = () => (
    <g>
      <rect x={28} y={150} width={PW - 56} height={168} rx={7}
            fill={PAPER} stroke={INK} strokeWidth={5} />
      {Array.from({length: 16}, (_, i) => (
        <rect key={i} x={52 + i * 48} y={166} width={22} height={22} rx={3}
              fill={PAPER_2} stroke={INK} strokeWidth={3} />))}
      {Array.from({length: 8}, (_, i) => (
        <g key={i}>
          <rect x={48 + i * 96} y={208} width={74} height={82} rx={5}
                fill={PAPER_2} stroke={INK_SOFT} strokeWidth={3} />
          <rect x={66 + i * 96} y={230} width={38} height={38} rx={2}
                fill={INK} />
        </g>))}
      {/* the marking as it really is: too small to read, which is the
          whole reason this step exists */}
      <text x={lx} y={ly + 76} textAnchor="middle"
            style={{font: `13px ${MONO}`}} fill={INK_SOFT}>{label}</text>
    </g>
  );

  return (
    <svg viewBox={`0 0 ${PW} ${PH}`} width={PW} height={PH}>
      <defs>
        <clipPath id="lens">
          <circle cx={lx + b.x} cy={ly + b.y} r={126} />
        </clipPath>
      </defs>
      <rect x={0} y={0} width={PW} height={PH} fill={PAPER_2} />
      <Strip />

      {/* what the lens magnifies: the strip itself, scaled about the lens */}
      <g clipPath="url(#lens)">
        <rect x={0} y={0} width={PW} height={PH} fill={PAPER} />
        <g transform={`translate(${lx + b.x},${ly + b.y}) scale(${MAG})`
                      + ` translate(${-(lx + b.x)},${-(ly + b.y)})`}>
          <Strip />
        </g>
        {wrapLabel(label).map((ln, i, arr) => (
          <text key={i} x={lx + b.x} textAnchor="middle" opacity={reveal}
                y={ly + b.y + 92 - (arr.length - 1) * 22 + i * 44}
                style={{font: `${arr.length > 1 ? 34 : 48}px ${DISPLAY}`}}
                fill={INK} stroke={PAPER} strokeWidth={7}
                paintOrder="stroke">{ln}</text>))}
      </g>

      {/* the lens body, over the magnified content */}
      <g transform={`translate(${lx + b.x}, ${ly + b.y})`}>
        <circle r={126} fill="none" stroke={INK} strokeWidth={9} />
        <circle r={118} fill="none" stroke={PAPER} strokeWidth={3}
                opacity={0.75} />
        <Ink d="M 90 90 L 168 168" w={17} />
      </g>
      {held && reveal > 0.9 ? <Tick x={PW - 82} y={96} s={1.15} /> : null}
      <Word x={PW / 2} y={STAGE - 14} size={26} color={INK_SOFT}>
        READ IT. DO NOT ASSUME IT.
      </Word>
    </svg>
  );
};

// =======================================================================
// 3. PIN, OR NO PIN?  -  the same tray, twice, so the difference is seen.
// =======================================================================
// Robert's instruction: "we are teaching someone who has never worked
// with this machine." Somebody in that position cannot tell an upright
// pin from no pin in a photograph, because they have never seen either.
// So the panel shows both, side by side, and the pin actually rises.
const PinCheck = ({frame}) => {
  const u = cycle(frame, 6);
  const rise = settle(seg(u, 0.12, 0.45));
  // Laid out UPWARD from the stage floor, not downward from the top. The
  // first version put the word 86px below the tray and the caption band
  // ate it - the same fault the panel mattes were cut to retire on
  // 12 Dec. Anything that must be read is placed relative to STAGE.
  const wordY = STAGE - 16;
  const tickY = wordY - 62;
  const base  = tickY - 92;

  const Tray = ({x, pin, label, good}) => (
    <g transform={`translate(${x},0)`}>
      <rect x={-168} y={base} width={336} height={64} rx={7}
            fill={PAPER} stroke={INK} strokeWidth={5} />
      {pin ? (
        <g>
          <rect x={-12} y={base - 124 * rise} width={24} height={124 * rise + 10}
                rx={4} fill={YELLOW} stroke={INK} strokeWidth={5} />
          <circle cx={0} cy={base - 124 * rise} r={15}
                  fill={YELLOW} stroke={INK} strokeWidth={5} />
        </g>
      ) : (
        <ellipse cx={0} cy={base + 4} rx={23} ry={9}
                 fill={INK_SOFT} stroke={INK} strokeWidth={4} />
      )}
      <Tick x={0} y={tickY} s={1.15} good={good} />
      <Word x={0} y={wordY} size={32}>{label}</Word>
    </g>
  );

  return (
    <svg viewBox={`0 0 ${PW} ${PH}`} width={PW} height={PH}>
      <rect x={0} y={0} width={PW} height={PH} fill={PAPER_2} />
      <Word x={PW / 2} y={78} size={38}>LOOK BEFORE YOU LOAD</Word>
      <Ink d={`M ${PW / 2} 100 L ${PW / 2} ${STAGE - 4}`} w={3}
           stroke={INK_SOFT} strokeDasharray="10 12" />
      <Tray x={212} pin label="PIN UP" good />
      <Tray x={628} pin={false} label="NO PIN" good={false} />
    </svg>
  );
};

// =======================================================================
// 4. LOCATE THE STRIP  -  a sprocket hole descends onto the pin.
// =======================================================================
// The action the words describe is "sprocket hole over the pin", which
// is two movements, not one: the strip slides along until a hole is above
// the pin, and THEN it drops. Showing them as one movement is what a
// photograph does, and it is why the photograph did not teach it.
const StripSeat = ({frame}) => {
  // WHICH END THE STRIP GOES IN.
  //
  // Settled 14 Dec 2026 from Robert's photographs of lanes 33-39 and
  // 14-18, checked independently before anything here was redrawn. See
  // MACHINE_GEOMETRY.md. A strip is threaded in from the OPERATOR'S side,
  // at the end where the lane number is engraved and where the moulding
  // carries a tapered lead-in, and it runs INWARD to the belt, which is
  // the only end the pick head can reach over.
  //
  // What makes that a conclusion rather than a hunch: the middle of every
  // lane is roofed by a solid printed bridge, so a strip cannot be laid
  // in from above along its length - it has to be threaded from an open
  // end, and only the outer end is funnelled.
  //
  // The bridge is deliberately NOT drawn. No photograph shows where it
  // sits relative to the locating pin, and drawing a roof over the pin
  // this step is about would be inventing a relationship to make a
  // picture tidy. Entry end, pick end and funnel are known; that is what
  // is shown.
  const u = cycle(frame, 7.5);
  const slide = ease(seg(u, 0.05, 0.42));
  const drop  = settle(seg(u, 0.48, 0.70));
  const lift  = ease(seg(u, 0.90, 1.00));

  // Laid out from fixed rows so nothing can wander under the caption
  // band. The first cut of this version put "PICKED HERE" at base+226,
  // which was 530px down a 540px panel - off the bottom of the frame.
  const LANE_T = 206, LANE_H = 132;        // the channel
  const STRIP_T = LANE_T + 10, STRIP_H = 112;
  const LABEL_Y = 424;                     // both end labels, clear of STAGE
  const pinX = 470;
  const MOUTH = 156;                       // where the funnel narrows
  const BELT = 772;

  const HOLE = 150, SEAT = 2;
  const sxEnd   = pinX - (100 + SEAT * HOLE);
  const sxStart = sxEnd - 430;
  const sx = sxStart + slide * (sxEnd - sxStart);
  // The strip rides ABOVE the channel until it drops into it. Before, it
  // simply floated over the lane for the whole shot and never looked
  // seated in anything.
  const sy = STRIP_T - 86 + drop * 86 - lift * 92;
  const seated = drop > 0.6;

  return (
    <svg viewBox={`0 0 ${PW} ${PH}`} width={PW} height={PH}>
      <rect x={0} y={0} width={PW} height={PH} fill={PAPER_2} />

      {/* THE LANE, drawn first so the strip sits inside it. The mouth
          flares toward the operator: that tapered lead-in is the moulded
          feature that says which end a strip is threaded from. */}
      <path d={`M 18 ${LANE_T - 36} L ${MOUTH} ${LANE_T}
                L ${BELT - 14} ${LANE_T} L ${BELT - 14} ${LANE_T + LANE_H}
                L ${MOUTH} ${LANE_T + LANE_H} L 18 ${LANE_T + LANE_H + 36} Z`}
            fill={INK_SOFT} stroke={INK} strokeWidth={5}
            strokeLinejoin="round" />
      <path d={`M 52 ${LANE_T - 6} L ${MOUTH + 14} ${LANE_T + 12}
                L ${BELT - 30} ${LANE_T + 12}
                L ${BELT - 30} ${LANE_T + LANE_H - 12}
                L ${MOUTH + 14} ${LANE_T + LANE_H - 12}
                L 52 ${LANE_T + LANE_H + 6} Z`}
            fill={PAPER_2} stroke={INK} strokeWidth={3}
            strokeLinejoin="round" />

      {/* the belt at the inner end: the only end the head reaches over */}
      <rect x={BELT} y={LANE_T - 54} width={46} height={LANE_H + 108} rx={6}
            fill={PAPER} stroke={INK} strokeWidth={5} />
      {Array.from({length: 9}, (_, i) => (
        <Ink key={i} d={`M ${BELT + 6} ${LANE_T - 38 + i * 26}
                         L ${BELT + 40} ${LANE_T - 38 + i * 26}`} w={4} />))}

      {/* the pin, standing in the channel */}
      <rect x={pinX - 12} y={LANE_T - 72} width={24} height={110} rx={5}
            fill={YELLOW} stroke={INK} strokeWidth={5} />
      <circle cx={pinX} cy={LANE_T - 72} r={15}
              fill={YELLOW} stroke={INK} strokeWidth={5} />
      <Word x={pinX} y={LANE_T - 98} size={24} color={INK_SOFT}>PIN</Word>

      {/* the strip */}
      <g transform={`translate(${sx},${sy})`}>
        <rect x={0} y={0} width={660} height={STRIP_H} rx={7}
              fill={PAPER} stroke={INK} strokeWidth={5} />
        {Array.from({length: 4}, (_, i) => {
          const hx = 100 + i * HOLE;
          const on = i === SEAT && seated;
          return (
            <g key={i}>
              <circle cx={hx} cy={32} r={20}
                      fill={on ? YELLOW : PAPER_2}
                      stroke={INK} strokeWidth={on ? 7 : 5} />
              <rect x={hx - 34} y={64} width={68} height={38} rx={5}
                    fill={PAPER_2} stroke={INK_SOFT} strokeWidth={3} />
              <rect x={hx - 19} y={72} width={38} height={22} rx={2}
                    fill={INK} />
            </g>);
        })}
      </g>

      {/* the two ends, named */}
      <Ink d={`M 150 ${LABEL_Y - 42} L 48 ${LABEL_Y - 42}`} w={6} />
      <Ink d={`M 48 ${LABEL_Y - 42} L 68 ${LABEL_Y - 54}
               M 48 ${LABEL_Y - 42} L 68 ${LABEL_Y - 30}`} w={6} />
      <Word x={30} y={LABEL_Y} anchor="start" size={25}>IN FROM YOUR SIDE</Word>
      <Word x={PW - 26} y={LABEL_Y} anchor="end" size={25}>PICKED HERE</Word>

      {slide < 0.98 ? (
        <g opacity={0.9}>
          <Ink d={`M 214 ${LANE_T - 118} L 350 ${LANE_T - 118}`} w={6} />
          <Ink d={`M 350 ${LANE_T - 118} L 332 ${LANE_T - 129}
                   M 350 ${LANE_T - 118} L 332 ${LANE_T - 107}`} w={6} />
          <Word x={282} y={LANE_T - 136} size={21}
                color={INK_SOFT}>1. SLIDE</Word>
        </g>) : null}
      {slide > 0.98 && drop < 0.95 ? (
        <g opacity={0.9}>
          <Ink d={`M ${pinX + 118} ${LANE_T - 150} L ${pinX + 118}
                   ${LANE_T - 96}`} w={6} stroke={RED} />
          <Ink d={`M ${pinX + 118} ${LANE_T - 96} L ${pinX + 107}
                   ${LANE_T - 114} M ${pinX + 118} ${LANE_T - 96}
                   L ${pinX + 129} ${LANE_T - 114}`} w={6} stroke={RED} />
          <Word x={pinX + 196} y={LANE_T - 128} size={21}
                color={RED}>2. DROP</Word>
        </g>) : null}
      {seated && lift < 0.05 ? <Tick x={66} y={92} s={1.0} /> : null}
    </svg>
  );
};

// =======================================================================
// 5. TEAR THE FILM BACK  -  right way and wrong way, at the same time.
// =======================================================================
// The caption is "Pull low and flat - never up", and a still picture can
// show one of those two things but not the difference between them. Side
// by side, moving, it is obvious in a second and a half: pulled flat the
// parts stay in their pockets; pulled up the pockets tip and the parts
// come out with the film.
const PeelFilm = ({frame}) => {
  const u = cycle(frame, 7);
  const pull = ease(seg(u, 0.10, 0.62));
  const base = 318;

  // Parts that jump out of their pockets on the WRONG side.
  const fly = seg(u, 0.30, 0.95);

  const Half = ({x, right}) => {
    // The film lifts to about 15 degrees when done properly and to about
    // 95 when done wrong. The angle IS the lesson.
    const ang = right ? 14 : 82;
    const L = (right ? 252 : 206) * pull;
    const ex = x + 150 - Math.cos(ang * Math.PI / 180) * L;
    const ey = base - Math.sin(ang * Math.PI / 180) * L;
    return (
      <g>
        {/* the carrier tape and its pockets */}
        <rect x={x - 176} y={base} width={372} height={96} rx={7}
              fill={PAPER} stroke={INK} strokeWidth={5} />
        {Array.from({length: 3}, (_, i) => {
          const px = x - 120 + i * 120;
          const gone = !right && fly > 0.1 && i < 2;
          return (
            <g key={i}>
              <rect x={px - 38} y={base + 16} width={76} height={62} rx={5}
                    fill={PAPER_2} stroke={INK_SOFT} strokeWidth={3} />
              {gone ? null : (
                <rect x={px - 22} y={base + 32} width={44} height={30} rx={2}
                      fill={INK} />)}
              {/* A part that has left its pocket. Translate THEN rotate,
                  in that order, inside its own group: the first version
                  offset x/y on the rect and ALSO rotated about a fixed
                  point, so the part swung around the tape instead of
                  flying off it. */}
              {gone ? (
                <g transform={`translate(${px + fly * (i ? 74 : -66)},
                               ${base + 26 - fly * (190 + i * 46)})
                               rotate(${fly * (i ? 150 : -170)})`}
                   opacity={1 - fly * 0.45}>
                  <rect x={-22} y={-15} width={44} height={30} rx={2}
                        fill={INK} />
                </g>) : null}
            </g>);
        })}
        {/* the cover film, peeling */}
        <Ink d={`M ${x - 150} ${base - 4} L ${x + 150 - L * 0.1} ${base - 4}
                 L ${ex} ${ey}`} w={6} stroke={right ? '#2f9e44' : RED} />
        {/* the hand's direction of pull */}
        <Ink d={`M ${ex} ${ey} L ${ex - (right ? 86 : 4)}
                 ${ey - (right ? 10 : 80)}`} w={7}
             stroke={right ? '#2f9e44' : RED} strokeDasharray="12 10" />
        <Tick x={x} y={base - 226} s={1.05} good={right} />
        {/* base + 162 put this under the caption band once the scene
            was scaled up on 14 Dec. Anything that must be READ is
            placed against STAGE, never against the drawing. */}
        <Word x={x} y={STAGE - 14} size={31}>
          {right ? 'LOW AND FLAT' : 'NEVER UP'}
        </Word>
      </g>);
  };

  return (
    <svg viewBox={`0 0 ${PW} ${PH}`} width={PW} height={PH}>
      <rect x={0} y={0} width={PW} height={PH} fill={PAPER_2} />
      <Ink d={`M ${PW / 2} 60 L ${PW / 2} ${STAGE - 10}`} w={3}
           stroke={INK_SOFT} strokeDasharray="10 12" />
      <Half x={215} right />
      <Half x={625} right={false} />
    </svg>
  );
};


// =======================================================================
// SCREEN ANNOTATION  -  movement on a photograph, inventing nothing.
// =======================================================================
// Robert, 14 Dec 2026, having watched lane53_motion: "you can use more
// movement within the video box ... continue to make more sketches in
// that video move." Twelve of a lane video's seventeen steps are the
// YY1's own interface, and those may NOT be redrawn - a plausible
// invented control teaches somebody to press a button that is not there.
//
// So the photograph is untouched and the ATTENTION moves instead: a
// pointer travels in from the nearest edge and a ring closes onto the
// control the words name. It is the same beat Robert singled out in step
// one - travel, land, confirm - applied to a picture rather than a
// drawing.
//
// The ring is never filled and the pointer stops at its rim, because an
// annotation that covers the control it identifies is the same fault as
// a caption drawn over a label.
export const ScreenMark = ({geo, focus, frame, w, h}) => {
  if (!focus || !geo) return null;
  const [cx, cy] = geo.project(focus[0], focus[1], w, h);
  // Off the panel entirely? Draw nothing rather than an arrow to nowhere.
  if (cx < -120 || cx > w + 120 || cy < -120 || cy > h + 120) return null;

  const u = cycle(frame, 4.6);
  const come = ease(seg(u, 0.02, 0.34));     // pointer travels in
  const close = ease(seg(u, 0.16, 0.46));    // ring closes
  const gone = ease(seg(u, 0.84, 1.00));     // both leave
  const live = 1 - gone;
  if (live <= 0.02) return null;

  const R = 112 - 46 * close;
  const pulse = 1 + 0.05 * Math.sin((frame / FPS) * 4.4);
  // Come in from whichever side has the most room, so the pointer never
  // crosses the control on its way to it.
  const fromRight = cx < w * 0.55;
  const dirX = fromRight ? 1 : -1;
  const restX = cx + dirX * (R * pulse + 26);
  // Approach from ABOVE when the control sits low, or the mitten
  // reaches down into the caption band and is cut in half by it.
  const low = cy > h * 0.62;
  const restY = cy + (low ? -96 : 34);
  const startX = restX + dirX * 190;
  const startY = restY + (low ? -130 : 120);
  const px = startX + (restX - startX) * come;
  const py = startY + (restY - startY) * come;

  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}
         style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {/* the ring, with a white under-stroke so it reads on a dark screen */}
      <circle cx={cx} cy={cy} r={R * pulse} fill="none"
              stroke={PAPER} strokeWidth={13} opacity={0.65 * live} />
      <circle cx={cx} cy={cy} r={R * pulse} fill="none"
              stroke={RED} strokeWidth={7} opacity={live}
              strokeDasharray={`${16 + 26 * close} 13`} />
      {/* the pointer: a mitten, not a cursor - this is a comic, and a
          mouse cursor would imply a mouse, which the YY1 has not got */}
      <g transform={`translate(${px},${py}) rotate(${dirX > 0 ? -28 : 28})`}
         opacity={live}>
        <path d="M 0 0 L -13 34 L -3 74 L 27 74 L 36 36 L 29 2
                 C 27 -8 15 -9 13 1 L 11 14 L 9 -18
                 C 8 -28 -4 -28 -5 -18 L -3 12 Z"
              transform={`scale(${dirX > 0 ? -1 : 1},1)`}
              fill={PAPER} stroke={INK} strokeWidth={6}
              strokeLinejoin="round" />
      </g>
    </svg>
  );
};


// --- ScreenLift: the real control, lifted off the real screenshot ------
//
// WHY A MAGNIFIED CROP AND NOT A REDRAW. A redraw would be the obvious
// way to make a screen move and it is forbidden for good reason (above).
// A magnification is not a redraw: the pixels are the manual's, so the
// film cannot show a button the machine has not got.
//
// IT ALSO FIXES A SECOND FAULT NOBODY HAD NAMED. feeder_screen.jpeg is
// 1269 px wide and some of these controls are 60 px across. Pushed in at
// 2.6x inside an 840 px panel, the button the narrator is naming is
// still too small to read. The push-in was being asked to do two jobs -
// make it move and make it legible - and was doing neither. The card is
// legibility; the flight is motion.
//
// The loop is 7.6 s against ScreenMark's 4.6 s, deliberately coprime, so
// the two never settle into lockstep over a 40-second step.
export const ScreenLift = ({src, focus, anchor, aspect, frame, w, h,
                           act = 'read', durationInFrames}) => {
  if (!src || !focus) return null;
  // TWO COORDINATE SPACES, ON PURPOSE.
  //
  // `focus` is measured on the PICTURE, and the crop below reads the
  // picture, so the crop uses it unchanged. `anchor` is the same point
  // converted to the PANEL's element space by ComicStep - that is where
  // the ring is drawn, and the callout tail has to start there or it
  // points at empty paper. Before 15 Dec 2026 there was one value doing
  // both jobs and it was wrong for one of them.
  const [fx, fy, fz] = focus;
  const [ax, ay] = anchor || focus;

  // THE PERIOD HAS TO FIT THE SCENE. Caught 14 Dec 2026 on the first
  // multi-lane measurement. A fixed 7.6 s loop is right for lane 53,
  // whose screen steps run 19-34 s because it teaches each one in full.
  // It is WRONG for lane 58, whose steps run 2-7 s because they are
  // reminders - there the card would rise, the scene would cut, and the
  // press would never happen at all. Short scenes get one complete
  // lift-press-return instead of a fragment of a longer one.
  const span = (durationInFrames || 0) / FPS;
  const period = span > 0 && span < 7.6 ? Math.max(2.4, span) : 7.6;
  const u = cycle(frame, period);
  const rise  = ease(seg(u, 0.04, 0.26));   // card flies out of the ring
  const press = seg(u, 0.46, 0.53);          // the tap lands
  const after = ease(seg(u, 0.53, 0.70));    // tap ring expands away
  const fall  = ease(seg(u, 0.84, 1.00));    // card returns
  const live  = rise * (1 - fall);
  if (live <= 0.01) return null;

  const CW = 440, CH = 232;
  const pressing = act === 'press';
  // THE STAGE HERE IS NOT THE MODULE'S STAGE. Caught 14 Dec 2026 by
  // measuring instead of sampling. The drawn scenes above are authored
  // at the house 840x540 and keep it, so the module-level STAGE is
  // right for them. A SCREEN panel is reshaped to the screenshot's own
  // aspect - feeder_screen.jpeg is 1269x704, so the panel is 840x466,
  // 74 px shorter - and its caption band therefore starts at y=380,
  // not y=454. Clamping to the module STAGE let the card's bottom edge
  // reach y=440: sixty pixels INTO the caption, on 70 of the 120
  // lifted scenes. Only the 50 scenes whose control sits high in the
  // frame were unaffected, and both frames I first rendered happened
  // to be two of those. Every vertical limit below is measured against
  // the panel actually being drawn into.
  const stage = h - CAPTION_SAFE;
  // The control's position in PANEL space at rest (no push-in applied -
  // the card is an independent view of the same photograph).
  const cx = ax * w, cy = ay * h;
  // Sit the card on whichever side the control is NOT, so it never
  // covers the thing it is magnifying.
  const right = ax < 0.55;
  // 40, not 26: at 26 the card's drop-shadow and its 1.6 deg
  // tilt carried its corner past the panel border and it
  // rendered clipped.
  const cardX = right ? w - CW - 40 : 40;
  const cardY = Math.min(Math.max(cy - CH / 2, 14), stage - CH - 14);
  // Fly from the control to the resting place.
  const px = cx - CW / 2 + (cardX - (cx - CW / 2)) * rise;
  const py = cy - CH / 2 + (cardY - (cy - CH / 2)) * rise;
  const sc = 0.12 + 0.88 * rise;
  const jolt = pressing && press > 0 && press < 1
    ? 5 * Math.sin(press * Math.PI) : 0;

  // THE ZOOM IS SET BY THE WIDEST CONTROL, NOT THE SMALLEST.
  //
  // Measured 14 Dec 2026 by cropping the real screenshot at all twelve
  // focus points and looking at the result. At the first setting
  // (CW 336, Z = max(2.4,fz)*2.3) the card showed only 74-92 source px
  // and cut the controls up: "BLE FEED" for FLEXIBLE FEEDER, "CK
  // POSITI" for PICK POSITION, and - worst - it centred the feeder
  // counter on the SLASH, so the step that says "get it to 53" magnified
  // the one character carrying no information.
  //
  // The legend on the FLEXIBLE FEEDER button is ~170 source px wide and
  // is the widest thing any step names, so it sets the floor: the card
  // must show ~200 px for it to fit with a margin. These numbers do
  // that, and every one of the twelve was re-cropped and looked at
  // afterwards rather than calculated and assumed.
  //
  // HONEST ABOUT WHAT THIS BUYS. Sized to actually contain the controls,
  // the card is only ~1.3x the panel's own scale, not the large
  // magnification the first setting implied. What it really gives is
  // the control ISOLATED and WHOLE, with its label, away from the rest
  // of the screen - plus the motion. A bigger zoom that cuts the word
  // in half is worth less than a smaller one that shows all of it.
  const Z = Math.max(2.0, fz) * 1.25;
  // SIZE THE CROP TO THE PICTURE'S OWN SHAPE, NOT THE PANEL'S.
  //
  // This <img> has no objectFit, so width and height stretch it outright.
  // At w*Z by h*Z a 1.787-wide screenshot was squeezed to the panel's
  // 1.556 - every letter in the card 13% narrower than on the machine.
  // Visible in coldstart_v3: the card's MANUAL TEST is condensed beside
  // the panel's own. Deriving the height from the aspect also makes the
  // card's vertical reach honest - it was 0.172 of the picture while
  // PART_PLAN.md said 0.20, and now it is 0.20.
  const imgW = w * Z, imgH = imgW / (aspect || (w / h));
  const offX = CW / 2 - fx * imgW, offY = CH / 2 - fy * imgH;

  return (
    <>
      {/* connector: a comic callout tail back to the ring */}
      <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}
           style={{position: 'absolute', inset: 0, pointerEvents: 'none',
                   opacity: live}}>
        <path d={`M ${cx} ${cy} L ${px + (right ? 6 : CW - 6)} ${py + 14}`}
              stroke={INK} strokeWidth={4} fill="none" opacity={0.75} />
        <path d={`M ${cx} ${cy} L ${px + (right ? 6 : CW - 6)}`
                 + ` ${py + CH - 14}`}
              stroke={INK} strokeWidth={4} fill="none" opacity={0.75} />
      </svg>
      {/* the card: real pixels, magnified, clipped */}
      <div style={{
        position: 'absolute', left: px, top: py + jolt,
        width: CW, height: CH,
        transform: `scale(${sc}) rotate(${right ? 1.6 : -1.6}deg)`,
        transformOrigin: '50% 50%',
        border: `6px solid ${INK}`, background: INK,
        boxShadow: `10px 12px 0 ${INK}`,
        overflow: 'hidden', pointerEvents: 'none',
      }}>
        <Img src={staticFile(src)} style={{
          position: 'absolute', left: offX, top: offY,
          width: imgW, height: imgH, maxWidth: 'none',
          display: 'block', filter: 'saturate(1.18) contrast(1.10)',
        }} />
        {/* the press: a tap ring opening from the control itself */}
        {pressing && after > 0 && after < 1 ? (
          <svg width={CW} height={CH} viewBox={`0 0 ${CW} ${CH}`}
               style={{position: 'absolute', inset: 0}}>
            <circle cx={CW / 2} cy={CH / 2} r={16 + 92 * after}
                    fill="none" stroke={PAPER} strokeWidth={9}
                    opacity={0.9 * (1 - after)} />
            <circle cx={CW / 2} cy={CH / 2} r={16 + 92 * after}
                    fill="none" stroke={RED} strokeWidth={5}
                    opacity={1 - after} />
          </svg>
        ) : null}
        {/* the flash of contact */}
        {pressing && press > 0 && press < 1 ? (
          <div style={{
            position: 'absolute', inset: 0, background: YELLOW,
            mixBlendMode: 'hard-light',
            opacity: 0.55 * Math.sin(press * Math.PI),
          }} />
        ) : null}
      </div>
    </>
  );
};

// --- the registry ------------------------------------------------------
// build_comic.py writes `anim` onto a scene by its stable instruction id.
// A name that is not here renders nothing and Panel falls back to the
// photograph, so an unknown name degrades to the old behaviour instead of
// blanking the panel.
const SCENES = {
  find_lane:  FindLane,
  read_label: ReadLabel,
  check_pin:  PinCheck,
  locate:     StripSeat,
  film_back:  PeelFilm,
};

export const hasMotion = (name) => Boolean(SCENES[name]);

export const Motion = ({name, frame, ...rest}) => {
  const S = SCENES[name];
  if (!S) return null;
  return <S frame={frame} {...rest} />;
};
