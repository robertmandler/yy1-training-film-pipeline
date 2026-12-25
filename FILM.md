# ESP-FLY bench pack - the film

> **SUPERSEDED 2026-12-03** by `TUTORIAL_YY1_ESPFLY.md`, which covers the
> same film after it grew from 9 chapters to 17: eight machine chapters built
> from the factory manual now run ahead of the nine board sheets, narration
> moved to instructable TTS, and every machine claim carries a manual
> citation on the frame. Everything below remains true of the 9-sheet film
> and is kept for provenance.


An industrial instructional film of `BENCH_PACK.md`, one chapter per sheet.
Nine short mp4s you can pull up at the machine, plus one chaptered master.

Built 2026-12-03. Supersedes nothing: it sits alongside the YY1 course in
`TUTORIAL.md`, which teaches the machine. This teaches **this board on this
machine**.

> **Where the two disagree, the bench pack wins.** It is the document written
> for this job. Two corrections it forced on the course are listed at the
> bottom of this file.

---

## What it has that the course did not

| | |
|---|---|
| **Chapters** | Nine, named for the sheets, embedded as mp4 metadata. Jump to a sheet in any player. |
| **Tick lists** | The sheet's own checkboxes, **ticking off as the narration reaches them**. The film and the paper show the same boxes in the same order, but the film also shows you where you are. |
| **Action** | Real YY1 operating footage wherever something moves. |
| **Specifics** | Feeder numbers, nozzle assignments, part counts and temperatures out of the pack itself. |

---

## The toolchain, and the division of labour

The film is rendered with [Remotion](https://remotion.dev) - React components
rendered frame by frame to MP4. The earlier course was composited with PIL and
ffmpeg, which cannot animate.

**Python owns content and timing. Remotion owns the picture.**

```
hardware/make_benchpack.py   the nine sheets: narration text, step kinds, data
hardware/build_film.py       narrate -> measure -> stage assets -> spec -> render
film/src/specs.js            GENERATED. Do not edit by hand.
film/src/scenes/             Checklist, Shot, Table, Statement, Clip
film/public/{img,vid,audio}  staged assets, referenced by staticFile()
hardware/video/film/         output
```

Narration is rendered **first** and the picture built to its exact length. That
was the one thing the old pipeline got right and it carries over unchanged.

### Running it

```
py hardware/build_film.py                 every sheet, staged and rendered
py hardware/build_film.py s01             one sheet
py hardware/build_film.py --spec-only     stage and write the spec, no render
cd film && npx remotion studio src/index.jsx     scrub it live in a browser
```

`remotion studio` is worth knowing about: it opens the film in a timeline you
can scrub and edit live, which beats re-rendering two minutes of video to check
one callout.

### The trap

**Narration is cached by step id** in `film/public/audio`. Change a step's
words and you must delete its `.mp3` and `.mp3.marks.json`, or the build
silently renders the new picture against the old voice. This has bitten the
course build before.

---

## Scene types

- **checklist** - the sheet's tick boxes. Items carry an optional `warn` flag
  (red box, red text) and tick in narration order.
- **shot** - a real photograph or video frame. Callout boxes stroke themselves
  on rather than appearing; numbered badges settle; a side panel staggers in.
  Coordinates are normalised 0..1 against the **source** image, the same
  convention as `hardware/annotate.py`, so both renderers take the same numbers.
- **table** - rows stagger in so the narration can walk down them.
- **statement** - a formula, a rule, a warning. Nothing to photograph.
- **clip** - real footage, muted, cropped **top-aligned** because borrowed
  footage carries burnt-in captions along its bottom edge.

Subtitles are drawn by Remotion, not burnt in by ffmpeg, so they can be
restyled without re-encoding. Long sentence cues are split by character share
so none needs three lines and climbs out of the reserved 132-pixel band.

---

## Picture sources, in order of preference

1. **Robert's own photographs** of serial 249 - `hardware/media/photos/`
2. **Published NeoDen YY1 operating footage**, credited on the frame -
   `hardware/media/frames/`, cut clips staged to `film/public/vid/`
3. **Generated stills** for bench actions never photographed -
   `hardware/media/gen/`, made by `hardware/gen_image.py`

Generated frames carry an **ILLUSTRATION** chip in the title bar. They are used
only for generic hand actions at a bench. **Never for anything with a user
interface on it** - a generated touchscreen would invent menus that do not
exist on serial 249, and the operator would go looking for a button that is
not there.

### Borrowed screens, and the rule that makes them safe

Every value on a borrowed screen belongs to the machine that was filmed. The
filmed machine reads PCB Origin 70.73 / 77.20. Serial 249 reads 69.53 / 81.65.
So borrowed numbers are struck through in red and marked NOT YOURS, with the
serial-249 value beside them. That is the safety feature, not styling.

---

## Generated video

True generated video is **not available on the current key**. Veo returns 404
on every version - no entitlement, not a wrong model name. The project Gemini
key is free tier; Veo needs billing on the Google Cloud project behind it.

Image generation does work: `gemini-3-pro-image`, `nano-banana-pro-preview`.

Two things learned building this:

- **Image-to-image chaining holds a scene together.** Passing the previous
  frame back as a reference keeps bench, gloves, lighting and jig consistent
  across generations. Passing one of Robert's own photos as a reference made
  the generated feeder block match his real printed one, lane numbers and all.
- **Frame interpolation is a weak substitute for a video model.** Five
  keyframes plus ffmpeg `minterpolate` smears badly on anything but slow
  single-subject motion. `hardware/gen_video.py` does it, and it is honest
  about what it is for.

Photoreal live action would need one of OpenArt, Runway or Higgsfield added as
an MCP connector, which is a per-account setup step.

---

## Two corrections the pack forced on the course

1. **The machine places 18 parts, not 38.** Sheet 6 is explicit: the bottom
   side is **hand soldered**, 20 parts with an iron and tweezers, because both
   sides use the same 138 C alloy and reflowing side two re-melts side one with
   the board inverted. Fixed in `make_course.py` m01 and m10.
2. **Expected pick-height reading is 19.0 to 21.0 mm**, and the pack's own
   worked example is a 20.5 reading giving **-0.75**. Negative is normal here.
   *(Both halves of that sentence are retired, marked 24 Dec 2026: the answer is
   **-0.50**, the -0.75 being the 0.25 standoff dropped on 7 Dec 2026, and the sign
   is whatever 20.00 minus the reading gives. Left as the record of a past fix.)*
   An earlier worked example of 18.50 came off the filmed machine and is
   outside this range. Fixed in m07; module rebuilt and reissued.

> **SUPERSEDED 9 Dec 2026.** The 0.25 mm standoff described here was removed after NeoDen's service department confirmed on 7 Dec 2026 that the nozzle should touch the part, with no intended gap. The current rule is `pick = 20.00 − reading`. This paragraph is kept as a record of what was believed at the time.

