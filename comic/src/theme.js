// Shared look for the YY1 -> ESP-FLY COMIC bench course.
//
// v1, 2026-12-11. A second film, not a restyle of the first one.
//
// Robert, after watching the 47:36 industrial cut:
//   "this is still a bench instruction and it must picture step by step...
//    it considers that the adult can do a lot of the tasks themselves
//    without micro steps... I need more content on precisely what the
//    viewer must do."
//   "i want a motion video"
//
// And the reference he sent: eighteen photographs of Christopher Hart,
// "How to Draw Comic Book Heroes and Villains". What is borrowed from it
// is not the subject matter - it is the grammar:
//
//   * chunky hand-lettered display headers, skewed and outlined
//   * a drop cap opening a block of body text
//   * heavy black ink over flat, saturated colour
//   * halftone and cross-hatch instead of soft gradients
//   * labels drawn ONTO the art with a leader line, not beside it
//   * radiating bursts for emphasis
//
// IMPORTANT, and the opposite of film one: the industrial film forbade
// generated imagery of anything with a user interface, and preferred
// photographs. Robert lifted that rule for this film explicitly - "for
// this future video we will not be limited or apply that rule". Drawn is
// the point here. Do not re-import film one's rule.

export const W = 1920;
export const H = 1080;
export const FPS = 30;

// Film one reserved a band for a lower third. A comic page has no chrome:
// the panel border IS the structure. SAFE is the bottom strip kept clear
// for subtitles, which are burnt nowhere and drawn by Sheet.jsx.
export const SAFE = 132;
export const BAR_H = 0;
export const CHROME_H = 0;
export const CONTENT_H = H - SAFE;

// --- palette: newsprint and saturated ink -------------------------------
// Hart's pages are printed on warm cream stock with heavy black line work
// and flat primaries. Dark grey would read as film one; cream reads as a
// comic and, usefully, is also what a bench worklight does to white paper.
export const PAPER = '#f6edda';   // newsprint cream
export const PAPER_2 = '#e8dcc2';  // the shadowed side of a page
export const INK = '#12100e';   // not pure black: printed ink never is
export const INK_SOFT = '#3a352e';

export const RED = '#e03131';   // the warning red of a comic cover
export const YELLOW = '#ffc714';
export const BLUE = '#1864ab';
export const CYAN = '#4dabf7';
export const GREEN = '#2f9e44';
export const ORANGE = '#f76707';
export const VIOLET = '#862e9c';

// Tier colours. These are load-bearing: the three teaching tiers must be
// distinguishable at a glance from across a bench, so they are hue-coded,
// not just labelled. See make_comic.py for what each tier means.
export const TIER = {
  physical: BLUE,     // hands. Taught in full twice.
  screen: VIOLET,   // the computer. Taught in full four times.
  critical: RED,      // never decays, and says so.
  // Not a teaching tier. The contents film describes the other films, so
  // its panels must not read as a fourth kind of instruction - green is
  // the one hue here that carries no warning and no teaching, and the
  // chip under it says "contents", not a step count.
  contents: GREEN,
};

// --- type ---------------------------------------------------------------
// There is no comic lettering face on a stock Windows 11, so the display
// face is Impact: a poster grotesque that is genuinely in the same family
// as comic display lettering, and present on every Windows machine. The
// hand-lettered quality comes from how it is SET - skewed, outlined, with
// a hard offset shadow - not from the glyphs.
//
// Body stays a clean sans. Comic Sans MS was literally drawn from comic
// lettering and was the obvious candidate, but a bench instruction is read
// under time pressure by someone holding a strip of resistors, and
// legibility beats period accuracy.
export const DISPLAY =
  'Impact,"Haettenschweiler","Arial Narrow Bold",sans-serif';
export const FONT =
  '"Segoe UI Variable Display","Segoe UI",Inter,' +
  '-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif';
export const MONO = 'Consolas,"Cascadia Mono","Courier New",monospace';

// The drop-cap face for letters Impact cannot distinguish.
//
// FOUND 16 Dec 2026 by rendering a frame and reading it, not by reading
// the code - which is clean. Impact's capital I is a plain rectangle
// with no serifs, so the body "It belongs to a vibration feeder" set
// with an Impact drop cap renders as a decorative bar followed by
// "t belongs to a vibration feeder". The letter is there; it just does
// not look like a letter. J is nearly as bad.
//
// Rewording the twelve bodies that begin with I or J was the wrong fix:
// the sentences are good, and the next person to write one starting with
// "It" would hit this again with nothing to warn them. The problem is a
// glyph, so the fix is a glyph. A serif capital I has crossbars top and
// bottom and cannot be read as a rule.
export const DISPLAY_SERIF =
  'Georgia,"Bookman Old Style",Cambria,"Times New Roman",serif';

// Which first letters get the serif cap. Capitals only: a body always
// opens with one, and the ledger audit already refuses a body that opens
// with a digit.
export const AMBIGUOUS_CAP = /^[IJ]$/;

// --- motion -------------------------------------------------------------
export const ease = (t) =>
  1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);

export const easeOut = (t) => {
  const x = Math.min(1, Math.max(0, t));
  return 1 - Math.pow(1 - x, 4);
};

// Comic motion overshoots. A panel that slams in and settles reads as
// drawn; a panel that eases politely to a stop reads as PowerPoint.
export const slam = (t) => {
  const x = Math.min(1, Math.max(0, t));
  const c = 1.70158 * 1.2;
  return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
};

// Ink boil: the 1-2px wobble of a hand-inked line between frames. Applied
// per element with a per-element phase so the whole page does not throb in
// unison, which reads as a glitch rather than as drawing.
export const boil = (frame, phase = 0, amp = 1.2) => {
  const f = Math.floor(frame / 3);   // 10 Hz at 30fps - traditional "on 3s"
  return {
    x: Math.sin(f * 2.399 + phase) * amp,
    y: Math.cos(f * 1.874 + phase * 1.7) * amp,
    r: Math.sin(f * 1.231 + phase * 0.6) * amp * 0.18,
  };
};

// --- ink furniture ------------------------------------------------------
// A comic panel border is not a CSS border: it is a brush line, heavier on
// two sides, with a hard drop shadow offset down-right.
export const PANEL_BORDER = `6px solid ${INK}`;
export const PANEL_SHADOW = `10px 10px 0 ${INK}`;

// Halftone, as a repeating radial gradient. Scale with `size`; the dot
// grid must not alias against the 1920x1080 pixel grid, hence the odd
// numbers.
export const halftone = (color, size = 7, alpha = 0.22) =>
  `radial-gradient(${color} ${alpha * 100}%, transparent 55%)`
  + ` 0 0 / ${size}px ${size}px`;

// Hard outlined display type, the way comic titles are lettered.
export const outlined = (fill, stroke = INK, w = 3, shadow = 7) => ({
  color: fill,
  WebkitTextStrokeWidth: `${w}px`,
  WebkitTextStrokeColor: stroke,
  paintOrder: 'stroke fill',
  textShadow: `${shadow}px ${shadow}px 0 ${stroke}`,
});
