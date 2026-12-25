// Shared look for the YY1 -> ESP-FLY tutorial.
//
// v2, 2026-12-04. Robert, twice: "ok for the 1990's", "you look sad and
// kinda dumb from what is out there online". He was right. v1 was a
// narrated slide deck: a permanent header bar, a flat cream background and
// nothing moving for 25 minutes.
//
// What changed, and why:
//   * DARK. Technical video online is dark. Cream reads as PowerPoint.
//   * NO PERMANENT CHROME. The title is a lower third that arrives, holds,
//     and leaves. A header bar pinned for 25 minutes is the single most
//     dated thing in the old cut.
//   * FULL BLEED. Pictures fill the frame and text sits on a scrim over
//     them, instead of being boxed into a panel with a border.
//   * MOTION. Everything drifts, pushes or parallaxes. Static frames with
//     things popping in is what reads as old.

export const W = 1920;
export const H = 1080;
export const FPS = 30;

// v1 names kept so nothing breaks while scenes migrate. BAR_H is now the
// space a lower third occupies while visible, not a permanent band.
export const BAR_H = 92;
// ...except BAR_H was never re-measured after the v2 Chrome rewrite. The v2
// lower third is drawn from y=62 (its scrim starts 34px above its top:96)
// down to y=272, so a layout that reserves BAR_H reserves 92px for something
// 272px tall. Short lists happened to clear it; a 7-row checklist or a
// 12-row table did not, and drew their first rows - including the feeder
// table's own HEAD row - underneath the title card.
// CHROME_H is that real footprint - the bottom edge of the scrim, which sits
// below the deepest line of the title block. Layouts fall back to it only
// when the natural layout would collide, so every scene that already cleared
// the title renders exactly as before. Rows centre their own content inside
// rowH, so starting at the scrim's edge still leaves air above the text.
export const CHROME_H = 272;
export const SAFE = 132;
export const CONTENT_H = H - BAR_H - SAFE;

// --- v2 palette: near-black with a cool cast, not flat grey ---
export const INK = '#0d1014';
export const INK_2 = '#161b21';
export const PAPER = '#f2f4f6';
export const DIM = '#9aa3ad';
export const ACCENT = '#ff6b35';   // hotter than v1's brick orange
export const ACCENT2 = '#4cc9f0';  // cool counterpoint for context
export const GOOD = '#2ecc71';
export const WARN = '#ff3b47';
export const MUTED = '#6b7681';

// A real type stack instead of Arial. Segoe UI Variable ships on Windows 11
// and is a genuinely modern grotesque; the rest are fallbacks.
export const FONT =
  '"Segoe UI Variable Display","Segoe UI",Inter,' +
  '-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif';

export const ease = (t) =>
  1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);

// Overshoot-free settle with a little more life than `ease` for type.
export const easeOut = (t) => {
  const x = Math.min(1, Math.max(0, t));
  return 1 - Math.pow(1 - x, 4);
};

// Scrim behind text that sits over a photograph. Strong enough to read,
// weak enough that the picture is still the subject.
export const SCRIM =
  'linear-gradient(90deg, rgba(8,10,13,0.94) 0%, rgba(8,10,13,0.86) 38%,' +
  ' rgba(8,10,13,0.35) 68%, rgba(8,10,13,0.08) 100%)';

export const SCRIM_BOTTOM =
  'linear-gradient(0deg, rgba(8,10,13,0.92) 0%, rgba(8,10,13,0.55) 45%,' +
  ' rgba(8,10,13,0) 100%)';
