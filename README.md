# YY1 training film pipeline

Code that builds narrated training films for running a NeoDen YY1 pick-and-place
machine, using one small board (the open-source ESP-FLY drone board) as the worked
example. Directed by Robert Mandler (Delia Distributing Inc). The code was written
with Claude; every scene, correction and re-cut was specified and reviewed by me.

![A frame from the 3D pick-height chapter: the nozzle stopped half a millimetre above the part](docs/pick-height.jpg)

*A frame from chapter 6 of the 3D remake, rendered in Blender by this pipeline.*

Public result: the full course, corrected edition, 2 h 01 min, 22 chapters -
https://www.youtube.com/watch?v=KUaB4gYI_gE

The 3D remake, 37 min, 13 chapters -
https://www.youtube.com/watch?v=Vi6TqRR3R9Y

The first edition (2 h 08 min, 23 segments) stays online:
https://www.youtube.com/watch?v=6Rn-jzPR6t4

## How it works

**Python owns content and timing. Remotion owns the picture. Blender owns the 3D.**

1. Narration text, step lists and data live in Python (`hardware/make_*.py`).
2. Narration is synthesised first (`hardware/tts_modern.py`) and measured.
3. A spec is generated and the picture is built to the exact length of the voice
   (`hardware/build_film.py`, `hardware/build_comic.py`).
4. Remotion (React) renders the frames (`film/src`, `comic/src`).
5. Blender scripts render the 3D chapters (`hardware/video/motion3d`).
6. Checks run after every render (see below). A film is not delivered until they pass.

`FILM.md` describes the first film's design in detail. `hardware/video/motion3d/PLAN.md`
is the working plan for the 13-chapter 3D remake.

## Layout

| Path | What it is |
|---|---|
| `hardware/make_*.py` | Course content: narration, steps, tables, per-film |
| `hardware/build_*.py` | Narrate, measure, stage assets, write spec, render |
| `hardware/tts_modern.py` | Text-to-speech with word timings |
| `hardware/gen_*.py`, `render_*.py`, `fig_*.py` | Figures, generated stills, renders |
| `hardware/verify_film_audio.py` | Checks the finished audio against the script |
| `hardware/video/motion3d/` | Blender scenes, labels, sound and checks for the 3D chapters |
| `film/`, `comic/` | Remotion projects (source only) |

## Checks

- `verify_film_audio.py` - the spoken track matches the written narration.
- `motion3d/check_*.py` - labels stay inside the frame, do not sit under captions,
  and scripts agree with the plan.
- Finished films are transcribed by machine from start to end and compared with the
  script. Statements about the machine are tied to the factory manual.
- Scenes that follow a superseded plan are marked on screen rather than silently left in.

## Not in this repository

- Rendered video, audio, photographs and generated images.
- Manufacturer footage used under credit in the films.
- The upstream ESP-FLY board files (they belong to their author).
- `node_modules` and the generated `specs.js` (run the build to recreate it).
- API keys. The scripts load them from a private module outside this folder.

## Notes

- Several scripts contain absolute Windows paths from the machine they were built on.
  Change them before running elsewhere.
- This is a working shop project, published as it is used, not a packaged tool.
- No license has been chosen yet. All rights reserved until one is added.
