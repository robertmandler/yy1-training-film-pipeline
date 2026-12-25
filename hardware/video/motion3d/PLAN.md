# 3D training: plan

24 December 2026. Robert approved the look of the sample and said to do the whole training this way,
take the time needed, and improve it instead of copying everything from both old films.

Old films stay as they are: film one (47:45, 69 steps) and the comic course (2:08:37, public on YouTube).
Nothing new is posted without his OK.

## Done means
- Every action the voice names is seen happening. Checked by listing the actions per step and viewing a frame at each one.
- Every fact agrees with `BENCH_DAY_2026-12-23/YY1_STEP_BY_STEP.html` and `YY1_BOTTOM_1ST.csv`. Where an old film disagrees, those win.
- Real screens are real photos, never drawn. Corner note on 3D shots: "3D illustration, not to exact scale".
- Voice en-AU-NatashaNeural, same labels and captions as the sample.

## Chapters, in bench order (bottom side first)
| # | Chapter | From the guide | Status |
|---|---|---|---|
| 1 | Before power, switching on | Parts 1, 2 | **DONE** 24 Dec: `ch01_before_power_v1.mp4`, 1:40, sent |
| 2 | Write down the settings, test every button | Parts 3, 4 | **DONE** 24 Dec: `ch02_settings_and_buttons_v1.mp4`, 1:34, sent |
| 3 | Calibrate heads, needle and camera | Parts 5, 6 | **DONE** 24 Dec: `ch03_calibrate_v2.mp4`, 1:43, sent (v1 superseded: no get-ready step) |
| 4 | Fit the CN100 and CN140 | Part 7 | **DONE** 24 Dec: `ch04_fit_nozzles_v1.mp4`, 0:57, sent |
| 5 | Load a strip, and which way parts face | Part 8 | **DONE** 24 Dec: `ch05_fill_tray_v1.mp4`, 1:11, sent |
| 6 | Teach the strip, pick height, pick test, enter it | Parts 9 to 12 | **DONE 24 Dec, sent to Robert.** `ch06_pick_height_v1.mp4` (3:35) and `ch06_pick_height_v1_phone.mp4` |
| 7 | The three reels: feeders 1, 2, 3 | Part 13 | narration recorded, scenes and labels written and test pictures checked, render waits |
| 8 | Board in, origin, place height | Part 14 | narration recorded, scenes and labels written and test pictures checked, render waits |
| 9 | Preview, tape rehearsal, run | Part 15 | narration recorded, scenes and labels written and test pictures checked, render waits |
| 10 | Paste, and the real run | old part 7 | narration recorded, scenes and labels written, test pictures checked, render waits |
| 11 | Heat, then the second side | old parts 8, 9 | narration recorded, scenes and labels written, test pictures checked, render waits. Side two on the open-window plate has never been tried, and the narration says so |
| 12 | Inspect, fix a missing part, solder J1 | old part 9, appendix | narration recorded, scenes and labels written, test pictures checked, render waits |
| 13 | First power and first flight, props off | old part 10 | narration recorded, scenes and labels written, test pictures checked, render waits. The drone frame is a plain shape, not measured |

## Old-film lines that must NOT be carried over
- "Zeroing it drives the head into the tape", said about a negative number. Wrong way round. Travel = 20.00 minus the entry.
  Reading 20.5: enter -0.5. Entering 0 stops 0.5 mm SHORT and picks air. Zeroing only drives in when the reading is under 20.
- Two reels / twelve lanes / nine lanes. Bottom first uses six: 1, 2, 3 (reels), 57, 61, 62 (strips).
- Diodes in lane 54. The bottom-first file has them on feeder 3.
- "The part nearest the front" of a strip. Strips lie left to right, first part at the LEFT end.
- Magnet tape under the carrier, and "2.5 mm above the bed". The board sits high, on the ORIGIN ledge and a black positioning strip.
- Head 1 only. Head 2 carries the CN140 for Q1 to Q4.
- Side two by hand. Robert's 22 December decision is machine placed, bottom first.
- Rows = exact part count for the board. Rows is the number of parts in the strip.

## Working notes
- `kit.py` is the shared machine. Each chapter folder has `script.json` (words, guide steps, and the actions that must be seen), `voice.py`, and a `*.words.json` timing file per step.
- Chapters 1 to 5 cover guide steps 2 to 4 and 6 to 48. Steps 1 and 5 are a photo and a caliper reading for Robert's own bench day, left out on purpose.
- Lane 61 has red LEDs for both sides: TL1 and TL2 are bottom, R-LED is top. Do not say feeder 61 is finished after the bottom side.
- `machine.py` is the whole machine, `extras.py` the parts added for chapters 2 to 5. `reels.py` is the reel side (chapter 7; tape pictures made by `tapes.py`). `board.py` is the plate, black strip, blank board and its 20 parts, read from `YY1_BOTTOM_1ST.csv` (chapters 8 on). Still to model: stencil and squeegee, hot plate, connector J1, motors.
- To build a chapter: `still.sh chNN OUT STEP T..` for test pictures, `sheet.py OUT` to see them together, `render_ch.sh chNN STEP..` (safe to run again), then `finish_ch.py chNN make STEP..` and `finish_ch.py chNN join NAME.mp4`. Always send a phone copy too (under 30 MB).
- Never edit kit.py, machine.py, story.py, story_end.py or that chapter's scene.py during its render.
- MOSFET direction in tape (24 Dec): the single leg faces the round holes. Source: Vishay document 72720 and the Alpha & Omega SOT23 tape drawing. `kit.py` had it backwards. Too small to see in chapter 6 and chapter 1; right from chapter 2 on (`extras.py`). Robert's own strip still has to be looked at.
- `shop.py` is the workbench (stencil, paste, blade, hot plate, thermometer, window plate). `drone.py` is the soldering tools, J1, the little computer board and the drone. `boardface.py` draws the board's top face from the gerbers. Narration for 10 to 13 is in `scripts_10_13.py` with a source for every step.
- Board direction on the drone (24 Dec): headlights HL1 and HL2 are at the board's front edge, tail lights TL1 and TL2 and J1 at its back edge, so the USB socket and the battery plug face the drone's back. Read from the silkscreen.
- Do not use `r` as a name in a scene: it is the renderer. Nor S, E, F, W, D, K, Z, P.
- Render with `queue_ch.py chNN STEP..` instead of `render_ch.sh` (24 Dec). Robert's local AI model can fill the NVIDIA card (5.2 of 6 GB) and drop the render from 2 s to 25 s a frame. The queue sees that, moves to the Intel chip (about 10 s a frame, picture matches within 0.4 of a brightness level), and moves back when his model is quiet. It never touches his program.
- Added 24 Dec after a check by the Hologram01 folder session: chapter 11 now opens with `a_check` (look up the hot plate's rating, measure on top of a scrap board, stop if it cannot reach 240 C). No file records which hot plate Robert owns or how hot it goes. Chapter 11 `g_once` says the board may not sit flat on side two. Chapter 12 has `c_wire`: low melt solder for hand work, no SAC305 wire, no leaded wire (both sides are machine placed now). SAC305 PASTE for side one is right, SAC305 WIRE is wrong: keep the two apart. J1 fits either way round, open end faces out.
- `still.sh` uses the Intel chip, so test pictures no longer slow a render. `check_labels.py chNN` checks every label's timing.
- J1 settled from the board files (24 Dec, `check_j1.py`): open end faces out over the back edge. Three separate ways agree: CPL Rotation 180 (the column's meaning tested on Q1 to Q4, 4 of 4; read the wrong way, 0 of 4), the printed outline (6.36 mm toward the back, 1.46 toward the front, the same as KiCad's S2B-PH-K drawing), and the hole order. Polarity, traced through all four copper layers: seen from the top, the left leg is B- and the right leg is B+, each on the same side as its printed mark. Not yet checked with a meter on a real board.
- Leaded wire is banned on BOTH sides because lead, bismuth and tin together melt at 95.3 C (`hardware/fig_solder_temps.py`), not because of which side the machine placed.
- Robert's own hot plate, from his photo of 24 Dec: KEENWISE HP-E2020, digital display in a blue frame, SET, ENT, up, down, no knob. `shop.py` `hotplate()` now draws that, `readout()` drives the digits. `a_check` says "sold as going up to four hundred" (a third-party review, not the maker) and still makes him prove it on a scrap board. This replaces the line above that says no file records his plate. His oven is a VEVOR T-962A, 0 to 280 C.
- New step ch12 `g_minus`: prove plus and minus on J1 with the meter before any battery. Order is now a_good b_bad c_wire c_add d_braid e_j1 f_meter g_minus. The minus pad has square corners and the plus pad round ends on BOTH faces, so that cue cannot mirror. Partial cross-check of the polarity in `check_j1.py` (it uses the same copper trace, so it is not a second independent route; the meter step stays a requirement): the netlist names 14 GND points; all 14 sit on the minus leg's copper, 0 on the plus leg's.
- ch13 `c_plug` now shows the real board from the back with the little computer on top: plus is on the left. Red wire on the left.
- `final_ch.py chNN OUT.mp4 PICTURES` finishes a chapter in one go (labels, voice, join, length, black, silence, loudness, phone copy, first and last picture of each step) and proves its own black and silence tests with wrong controls. Run `check_labels.py` first. Pointer positions can be corrected without a new render: edit TRACK, then run the scene with `STEP track`.

- 24 Dec: run `python check_edges.py chNN` once a chapter has rendered (labels off the edge or under the caption). `finish_ch.py` now also keeps labels inside the picture. Rebuild chapters 1 and 2 labels when joining all 13: one label in each ran off the edge for a moment (3 and 15 frames). Chapter 6 was made with the older program and is not covered by the check.
- 24 Dec: run `PYTHONIOENCODING=utf-8 python hear.py chNN FILM.mp4` on every finished film. It turns the finished sound into words and compares them with the script; another chapter's script is the wrong control. Chapters 1 to 6: 95.8 to 97.7 % match against 2 to 22 % for a wrong script, and every difference was read (spelling, or one word misheard). Chapter 6 also shows about 124 words that are not in its script.json: that is the approved sample, step e_touch.
- 24 Dec: the words now live in `scripts_1_5.py`, `scripts_6.py` (new), `scripts_7_9.py` and `scripts_10_13.py`. Change the words there AND in chNN/script.json, then run `python check_scripts.py`: it compares source, script.json and recorded voice (99 steps, 0 faults, 2 of 2 wrong controls caught). Running a scripts file rewrites every script.json it covers. Step e_touch in chapter 6 keeps its words under `said`, because its voice is inside the approved sample. `hear.py` now also counts words spoken but in no script; before, those could not lower the score.

- 24 Dec: `python draft_all.py OUTFOLDER chNN` makes one small still near the end of every spoken sentence. Look at each beside its sentence (say.json) BEFORE the long render. Chapter 7 needed three steps rendered again (d_push, e_clip, i_test) because the film or the parts could not be seen.
- 24 Dec: how the peeler opens. NeoDen USA's YY1 article (support.neodenusa.com, article 29, steps 1 and 5) shows one rocking piece per lane: the toothed roller end rises, the back end dips, the film goes under the roller, press down until it clicks. This is the only legible source, so the film follows and cites it. The printed manual's photo of an open clamp (section 4.2, p25) is too small to show which end hinges, so it is NOT evidence against the web page (corrected 24 Dec after the Hologram01 folder session measured it). No photo on the laptop shows an open clamp at readable size, so ask Robert for one before he loads the first reel.

## Draft read of chapters 9 to 13, 24 Dec 2026 (174 sentences, all read beside their pictures)
Fixed: ch09 g_run and ch10 g_check magnifier (lens was off the parts, handle over them); ch09 f_first screen picture now up at "red stop button", STOP marked first; ch11 c_shine 240 and 217 printed over each other (shop.py gauge).
24 Dec 17:45: chapter 8 finished, checked and sent (`ch08_place_height_v1.mp4`, 1:49). `fix_green.py` has been run; one top-side still is still to be redrawn and looked at. Chapter 7 is redoing three steps, then chapter 9 renders by itself.

Done 24 Dec: `python fix_green.py` (G-LED on the top side drawn red, should be green), then redraw one top-side still.

24 Dec 18:55: chapter 7 finished, checked and sent (`ch07_load_reels_v1.mp4`, 2:35). 12 steps, 45 labels 0 problems, 942 label pictures 0 faults, voice match 99.3% (wrong script 22.5%), 48 pictures looked at beside their sentences. Chapters 1 to 8 are now all sent. Unproven: how the white peelers on serial 249 open. Chapter 9 is rendering (2,994 frames, started 18:44); then 10 to 13.
24 Dec 20:35: chapter 9 finished, checked and sent (`ch09_preview_and_tape_v1.mp4`, 2:05). 2,994 frames 0 bad, 39 labels 0 problems, 964 label pictures 0 faults after moving seven labels (three ran off the picture, one heading covered the stripe it named, one covered "Run 1"), voice match 93.8% (wrong script 17.6%), 36 pictures looked at beside the words. The edge check cannot see one label covering another or covering the part: look for that by eye.

24 Dec 22:35: chapter 10 finished, checked and sent (`ch10_paste_and_run_v2.mp4`, 2:13). 3,994 frames 0 bad, 43 labels 0 problems, 1,159 label pictures 0 faults, voice match 97.6% (wrong script 16.2%), 38 pictures of the whole film looked at. v1 was never sent: its heading covered two labels, and the edge check had passed it. `check_edges.py` now also tests every label against the heading and the other labels; it caught both on the old v1 labels, and one in chapter 8 already sent ("TL1 back left" covered for five seconds). Chapters 1, 2 and 8 are being joined again as v2 with those labels moved. Chapter 6 has its own older joiner that the test cannot read; 50 pictures looked at by eye instead, nothing covered.
