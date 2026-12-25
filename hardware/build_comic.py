# -*- coding: utf-8 -*-
"""THE BRIDGE for the comic bench course: ledger -> narrate -> spec -> render.

Film two. Deliberately a separate script writing into a separate Remotion
project, because film one's build cannot be shared safely:

  * build_film.py:71 hard-codes FILM = ESP-FLY/film with no override, and
    FILM_SET splits only the OUTPUT folder. Both films would therefore
    write the SAME src/specs.js and the SAME src/*.jsx.
  * build_film.py:490 refreshes film/public/audio/<step-id>.mp3 always and
    unconditionally, on purpose. Step ids there are POSITIONAL, so a second
    film using p01..pNN would silently overwrite the 139 narration files
    behind Robert's 47:36 cut.

The mp4 of that cut is already rendered and nothing here could touch it.
What sharing would destroy is its REPRODUCIBILITY - the spec and the
narration it was built from - and Robert has said he may come back to it.
So: comic/ is its own project, this is its own script, and nothing in
hardware/video/film/steps/ or ESP-FLY/film/ is read or written.

    py build_comic.py                 # every video in make_comic.VIDEOS
    py build_comic.py lane53          # just this one
    py build_comic.py --no-render     # spec only, no encode

Environment:
    COMIC_TTS=edge                    engine (default edge: free, native AU)
    COMIC_VOICE=en-AU-NatashaNeural   settled with Robert; do not change
    COMIC_SCALE=1                     render scale
    COMIC_CONCURRENCY=4
"""
import io
import json
import re
import os
import shutil
import subprocess
import sys
import time

HW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HW)
sys.path.insert(0, os.path.join(HW, '..'))

from PIL import Image

import make_comic as MK
import tts_modern as TTS
import make_course as MC

ROOT = os.path.dirname(HW)
COMIC = os.path.join(ROOT, 'comic')          # the Remotion project
PUB = os.path.join(COMIC, 'public')
IMG, AUD = os.path.join(PUB, 'img'), os.path.join(PUB, 'audio')
OUT = os.path.join(HW, 'video', 'comic')     # rendered mp4s
SUFFIX = ''                                  # see --suffix= below

# Instructions that comic/src/scenes/Motion.jsx DRAWS AND ANIMATES rather
# than photographs. Motion.jsx's own SCENES registry is the source of
# truth; this set exists only so the build can stop reporting these as
# art that is waiting on Gemini, because they are not waiting on anything.
# If the two ever disagree the cost is cosmetic: a name here and not there
# falls back to the photograph, a name there and not here is drawn but
# still nagged about. Keep them in step anyway.
ANIMATED = {'find_lane', 'read_label', 'check_pin', 'locate', 'film_back'}
WORK = os.path.join(OUT, 'work')             # narration cache

FPS = 30
PROVIDER = os.environ.get('COMIC_TTS', 'edge')
VOICE = os.environ.get('COMIC_VOICE', 'en-AU-NatashaNeural')
SCALE = float(os.environ.get('COMIC_SCALE', '1'))
CONCURRENCY = os.environ.get('COMIC_CONCURRENCY', '4')

# Pace. Settled with Robert on film one and carried over unchanged: this is
# a bench instruction, read by someone whose hands are busy.
TTS.TARGET_SPW = float(os.environ.get('COMIC_SPW', '0.360'))

# --- art ---------------------------------------------------------------
# The drawn panels live in public/img/toon/ and are made by
# gen_comic_art.py. On 2026-12-11 that failed with HTTP 402 - the Gemini
# prepay credits are out - so each drawn panel has a STAND-IN from film
# one's photographic library until the billing is topped up.
#
# The stand-in is not silently equivalent: stand_in=True reaches the
# renderer, which puts the photo through a halftone-and-ink treatment so
# the page still reads as a comic, and build() prints exactly which panels
# are standing in. When the drawn file appears it is used automatically and
# the flag goes away - no code change, no risk of shipping stand-ins
# because somebody forgot they were there.
STAND_IN = {
    # REPLACED 12 Dec 2026. These used to be crops of the manual's own
    # page-24 figure - about 272px wide, soft when blown up to panel
    # size, and a picture of SOMEBODY ELSE'S machine. Robert then sent
    # 17 photographs of his own YY1 (IMG_6869-6885, 2016x1512), which
    # now live in YY1_Tools/machine_reference/YY1_Photos_2026-12-12.
    #
    # So the old trade-off is gone: these are sharp AND they are his.
    # The worktable panel is labelled in words, not callout numbers,
    # because he asked for exactly that. Only what is verifiably in
    # the frame is labelled - note that his blue strip trays are NOT
    # installed in IMG_6869, they are on the bench in 6878, so the
    # worktable panel does not claim to show them. That is why
    # strip_tray.png is cut from a different photograph.
    #
    # These four panels are CUT BY make_machine_panels.py, which is also
    # where the crop boxes, the word-labels and the reason for each live.
    # Cut them there and re-run it; do not edit the png by hand. The first
    # set was cut by a throwaway script that then vanished, which left
    # images nobody could reproduce or explain.
    #
    # Each one carries an INK matte along its bottom edge. ComicStep.jsx
    # pins the step caption to the panel's bottom, and on a `contain`
    # panel - which is what anything under manual/ gets, see `fit` below -
    # the panel is sized to the image, so that band lands ON the
    # photograph. The matte gives it somewhere else to sit.
    #
    # Drawn art still replaces these when it exists.
    'toon/lane53_find.png':   'manual/worktable.png',
    'toon/lane53_label.png':  'g_cut_strip.png',
    'toon/lane53_pin.png':    'g_load_lane.png',
    'toon/lane53_locate.png': 'manual/strip_tray.png',
    'toon/lane53_film.png':   'g_peel_tape.png',
}


def disp(t):
    """Written form of text written to be SPOKEN.

    The narration spells it "L E D" so the voice says ell-ee-dee instead of
    rhyming it with bed. That spelling is for the ear only: on the page it
    has to read LED. Audio is generated from the narration, not from this,
    so the two can differ on purpose - the voice keeps its spacing and the
    screen gets the word. Subtitles are deliberately left alone: they are
    word-timed against the spoken audio, and "L E D" is three words there
    where "LED" is one.
    """
    if not t:
        return t
    return (t.replace('L E D s', 'LEDs').replace('L E D', 'LED')
             .replace('P C B', 'PCB').replace('L C D', 'LCD'))


def art_for(rel):
    """(path, is_stand_in). Prefers the drawn panel, falls back loudly."""
    if rel and os.path.exists(os.path.join(IMG, rel.replace('/', os.sep))):
        return rel, False
    sub = STAND_IN.get(rel)
    if sub and os.path.exists(os.path.join(IMG, sub)):
        return sub, True
    if rel and not rel.startswith('toon/'):
        return rel, False          # a real photograph, as intended
    return None, False


def aspect_of(rel):
    """Width/height of a staged image, or None if there is no image."""
    if not rel:
        return None
    try:
        with Image.open(os.path.join(IMG, rel.replace('/', os.sep))) as im:
            return round(im.width / float(im.height), 4)
    except Exception:
        return None


def narrate(step):
    """No silent fallback, for the same reason film one has none.

    A cached-audio fallback is what once let a whole build render new
    pictures over the previous build's voice and report success.
    """
    try:
        return TTS.narrate(step, WORK, PROVIDER, VOICE)
    except Exception as e:
        raise SystemExit(
            '\nnarration failed for %s with provider %r:\n  %s\n\n'
            'Nothing was written. Re-run with COMIC_TTS=edge (free).\n'
            % (step['id'], PROVIDER, str(e)[:300]))


def cues_for(step, start):
    """Subtitle cues from whisper's measurement of the rendered audio."""
    for ext in ('.mp3', '.wav'):
        mf = os.path.join(WORK, step['id'] + ext + '.marks.json')
        if not os.path.exists(mf):
            continue
        out = []
        for m in json.loads(io.open(mf, encoding='utf-8').read()):
            if m.get('kind') == 'SentenceBoundary' and m.get('text'):
                out.append({'a': start + m['t'],
                            'b': start + m['t'] + m['d'],
                            't': m['text'].strip()})
        if out:
            return out
    # Fall back to even division across sentences rather than no subtitles.
    sents = [x.strip() for x in step['narration'].replace('. ', '.|')
             .split('|') if x.strip()]
    return [{'a': start, 'b': start, 't': s} for s in sents]


def teach_label(st):
    """The small line under the tier chip. Says where in its teaching this
    step sits, so Robert can see the ledger working from the picture."""
    # `of` is None whenever a step never decays. That used to mean exactly
    # one thing - kind == 'critical' - so the branch above caught every
    # case. It no longer does: a step can now be PROMOTED to critical by
    # the lane it sits in (Direction is ordinary on lane 53's resistors and
    # critical on lane 54's diodes), which leaves an ordinary 'screen' step
    # carrying of=None. Key off the ceiling itself, not off the tier.
    # A contents panel is a signpost, not a step. It has no teaching to be
    # partway through, so it carries no line at all rather than a line
    # claiming it will be taught again.
    if st['kind'] == 'contents':
        return ''
    # A STANDALONE CUT. "taught in full 1 of 4" is a position in a running
    # order, and the viewer of a solo film is not in that running order -
    # they opened this one film because they are loading this one lane. So
    # the badge drops the count and says what the cut actually promises.
    if st.get('solo'):
        return 'taught in full - this film assumes nothing'
    if st['kind'] == 'critical' or st['of'] is None:
        return 'every time - never assumed learned'
    if st['full']:
        return 'taught in full  %d of %d' % (st['teaching'], st['of'])
    return 'already taught %d times' % st['of']


# Screen steps whose control may NOT be magnified into the callout card.
#
# THE RULE: magnify only what is true for EVERY lane.
#
# feeder_screen.jpeg is one photograph of one machine in one state. Its
# BUTTONS are the same on every machine - PICK TEST, the blue house,
# FLEXIBLE FEEDER, SLOW - so lifting those asserts nothing false. Its
# VALUES were whatever that operator had set that day, and lifting one
# asserts it at the viewer:
#
#   select_feeder  photo reads "53 / 80". True for lane 53 ONLY; the
#                  other nine lanes would magnify the wrong feeder
#                  number beside a narration saying "get it to 58".
#   rows           photo reads "2pcs". Wrong on lanes 54, 57, 58, 59
#                  and 61, whose counts are 4, 4, 1, 1 and 3.
#   pitch          photo reads "16.00mm", but the narration is "measure
#                  it if you do not know it, and type it in". There IS
#                  no correct pitch to show, and a magnified number
#                  invites copying one that is not theirs.
#   matrix_order   teaches which box is Rows and which is Columns - the
#                  LABELS are invariant but the VALUES beside them are
#                  not, and the card cannot show one without the other.
#
# Found 14 Dec 2026, and it is a fault the lift CREATED rather than
# revealed. The ring could circle a value box honestly: you saw it
# small, in context, as one reading among many. Blown up to 440 px with
# a tail pointing at it, the same pixels assert "this is your setting".
# Making something bigger changes what it claims.
#
# These steps keep the ring and the push-in, which is what they had
# before the lift existed. Nothing is lost; a false emphasis is avoided.
NO_LIFT = {'select_feeder', 'rows', 'pitch', 'matrix_order',
           # PART ONE, 15 Dec 2026. Added for a DIFFERENT reason
           # than the four above. Those four are withheld because
           # the magnified value is the manual's machine, not the
           # viewer's. These are withheld because the card simply
           # cannot hold them whole: at the minimum zoom of 2.5 it
           # shows 0.21 of image width and 0.20 of height, and
           #   peelers_needle spans 0.362 tall (three buttons)
           # Magnifying it would slice a label down the middle - the
           # fault found on the first contact sheet, where 'BLE FEED'
           # and 'CK POSITI' were cut mid-word.
           #
           # `cameras` WAS here and has been removed, 15 Dec, after
           # watching the second cut: with no card its labels sat
           # behind the caption band and nothing on screen was
           # readable. It now points at UP-LOOKING alone and takes a
           # card. Withholding the card made the step worse, not safer.
           'peelers_needle',
           # Nothing to magnify: the list is empty in this figure.
           'home_files',
           # The readout reads X 180.00mm Y 320.00mm - the MANUAL'S
           # coordinates, not the viewer's. Enlarging them would
           # assert numbers no operator will see, which is exactly
           # what the 2pcs / 53-of-80 / 16.00mm finding was about.
           'jog_coord',
           # PART 2, 15 Dec 2026. Same two rules as above.
           # Not-true-for-every-machine: every value on the
           # parameters page is the pictured machine's, and
           # params_record exists to say so - magnifying them
           # would be the film arguing with its own banner.
           'params_record', 'params_password',
           # APPENDIX, 17 Dec 2026. Same rule again: the component
           # counter in mount_screen.jpeg reads 1 / 1, which is the
           # manual's empty file. Robert's top file is one of eighteen,
           # and the step says so out loud. Magnifying the manual's
           # count into a card would make the film argue with its own
           # narration. The panel pushes in at 2.4, which already
           # renders the counter large and legible.
           'miss_type_it',
           # Will-not-fit: the camera-view boxes on the
           # up-looking screens measure 0.29 x 0.50 of the
           # picture and the card holds 0.21 x 0.20; the cyan
           # calibration buttons are 0.240 wide. Measured, not
           # estimated - see PART_PLAN.md.
           'cal_uplook', 'cal_rotate', 'cal_order',
           # Physical, not a control: ScreenLift magnifies a
           # screenshot, and the station is a block of plastic.
           'nozzle_station',
           # PART 3: physical steps whose subject is a gesture or a
           # whole object, not a labelled control that could be lifted
           # out of the frame. origin_push is the exception and does
           # lift - the ORIGIN label is small, fixed, and the same on
           # every machine.
           'carrier_one', 'carrier_heat', 'magnet_one', 'shove_test',
           'tape_before_heights',
           # PART 5: jog_touch has no small labelled control to lift;
           # height_sum's formula is 0.33 of the figure's width, far over
           # the card's 0.21 budget, so the panel does that reading;
           # height_each is a wide view of the feeder bank by design.
           'jog_touch', 'height_sum', 'height_each',
           # PART 6: whole-object panels. change_four is the exception
           # and DOES lift - the nozzle station diagram printed in the
           # corner of that screen is small, fixed, and the same on
           # every machine, and it shows what an empty slot looks like.
           'nozzle_table', 'nozzle_fit', 'station_empty', 'one_today',
           # change_four joined them 15 Dec: see the FOCUS note in
           # make_comic.py. two_heads is a wide view of the head by
           # design - the point is that there are two of them.
           'change_four', 'two_heads',
           # PART 7: every step but pcb_origin. The paste steps are
           # gestures - a hand, a blade, a foil coming away - and a
           # card magnifying a corner of a gesture shows nothing.
           'paste_warm', 'jig_why', 'stencil_one_sheet', 'squeegee_pass',
           'lift_straight', 'print_inspect', 'foil_clean',
           # pcb_origin joined them after watching the first cut. The
           # card is 0.2095 of the picture's width. The Logical
           # Coordinate line spans 0.45 to 0.79 of this frame, which is
           # 0.34 - wider than the card can ever hold. So the card
           # cropped "Y: 147.75mm" to "Y: 147", and placed that broken
           # copy directly over the panel's own, which at zoom 1.9
           # already reads the whole line cleanly.
           #
           # THE RULE THIS MAKES EXPLICIT: a lift card earns its place
           # only when the panel CANNOT show the thing. If what must be
           # read is wider than 0.2095 of the source image, the card
           # cannot contain it, and if the panel shows it anyway the
           # card is pure occlusion. Measure before adding one.
           'pcb_origin',
           # PART 8: all six. By part seven's measurement the card is
           # 0.2095 of the source width and only earns its place when
           # the panel CANNOT show the thing. Here the panel shows
           # everything, and on read_the_filename a card would magnify
           # the filmed machine's filename - the one thing that step
           # exists to tell you not to copy.
           'tape_rehearsal', 'read_the_filename', 'step_first_few',
           'let_it_run', 'lift_before_heat', 'hotplate_not_oven',
           # PART 9: all eight. Three are figures of text, which a card
           # cannot help; the other five are hands at a bench, where a
           # magnified corner of a gesture shows nothing.
           'why_by_hand', 'wire_choice', 'wire_never', 'not_the_carrier',
           'one_kind', 'check_eleven', 'inspect_all', 'j1_last',
           # PART 10: all seven. Every panel is hands and hardware at a
           # bench. Nothing on any of them is text to be read, so there
           # is nothing a magnified card could add.
           'frame_and_props', 'flash_it', 'armed_at_boot', 'props_off',
           'failsafe_gaps', 'two_kills', 'first_flight',
           # APPENDIX, 17 Dec 2026. Four steps, four images, and every
           # one of those images is already used by a step in this set
           # for exactly this reason:
           #   miss_designator  fig_board_map.png       as j1_last
           #   miss_when        st_inspect.png          as inspect_all
           #   miss_why         ph_01_nozzle_touch.jpg  as jog_touch
           #   miss_by_hand     st_handsolder.png       as not_the_carrier
           # Figures to read and hands at a bench. A card magnifying a
           # corner of either shows nothing.
           'miss_designator', 'miss_when', 'miss_why', 'miss_by_hand',
           # PART 4 COMPLETION: all four. A deck photo and three
           # hands-at-the-feeder shots; nothing to magnify.
           'lane_numbers', 'reel_one', 'reel_two', 'reel_three', 'tray_check'}


# Screen steps where the operator genuinely presses or taps something.
# Everything NOT listed here is a look-and-read step and gets no press.
#
#   vibration_skip  the narration is "leave it alone, do not touch"
#   matrix_order    reads the Matrix row before changing anything
#
# rows, columns and pitch ARE presses: you tap the box before you type
# into it. If that ever stops being true, take them out of here.
# Steps whose panel is there to be READ, not pointed at.
#
# First written for drawings: a ring and a travelling hand say "this
# control, here", and a figure has no control, so on 15 Dec 2026 the
# hand landed on the 20.00 in height_sum's second worked row - a digit
# obscured on the one panel that is nothing but digits.
#
# Watching part six the same day showed the rule was drawn too narrow.
# change_four is a PHOTOGRAPH of a real screen, so it got a mark by
# default, and the mark came to rest squarely on the line the step
# exists to make you read - NeoDen's own "ensure that the suction
# nozzle station to be placed is empty to avoid collision". A
# photograph of a sentence is as unpointable as a drawing of one.
#
# So the test is not "is this a drawing". It is: IS THE THING UNDER THE
# RING SOMETHING TO READ, OR SOMETHING TO PRESS? Reading wants an
# unobstructed panel. Pressing wants a ring. Where a step needs both,
# the lift card does the magnifying and lands clear of the caption.
NO_MARK = {
    'height_sum',          # fig_pick_height_corrected.png, the arithmetic
    'change_four',         # the machine's own collision warning, in words
    # PART 7. Both are things to READ, by the rule above.
    'paste_warm',          # g_paste_thermal_pad.png, a figure of numbers
    'pcb_origin',          # the Logical Coordinate pair, to be copied
    # PART 8. A screen of job data, read not pressed.
    'read_the_filename',   # designator, comment, Mid X, Mid Y, feeder
    # PART 9. Three figures, all of them text and numbers to be read.
    'wire_choice',         # the upper half of the temperature ladder
    'wire_never',          # the lower half - 138 C, and the 95 C line
    'j1_last',             # the board map and its four-colour legend
    # APPENDIX. Same image, same reason as j1_last above:
    # fig_board_map.png is a thing to READ, and a ring lands on the
    # legend you are meant to be reading.
    'miss_designator',
    # Added 17 Dec after watching the first cut, which is the only way
    # this kind of fault is ever found. st_handsolder.png is a pair of
    # gloved hands and an iron; at (0.72, 0.55) the ring came to rest on
    # blurred background BETWEEN the hands, pointing at nothing, with a
    # pointing hand beside it implying there was something there. The
    # step's subject is a lane number, which is not in the photograph at
    # all. By the rule above it is neither something to read nor
    # something to press, and a ring that points at nothing is worse
    # than no ring. The focus row is kept: it still sets the push-in.
    'miss_by_hand',
}

SCREEN_PRESS = {
    # PART 5, 15 Dec 2026: all three are buttons the builder presses.
    'tape_needle_first', 'tape_pick_order', 'height_elsewhere',
    'goto_flexible', 'select_feeder', 'jog_head', 'pick_position',
    'direction', 'rows', 'columns', 'pitch', 'pick_test', 'save',
    # PART ONE. home_files is deliberately NOT here: the viewer reads
    # the file list, they do not press it. Pressing what you are only
    # meant to look at is how the animation came to tap a control the
    # narration said to leave alone.
    'open_manual_test', 'pump_valve', 'cameras', 'peelers_needle',
    'jog_coord',
    # PART 2: the four things you actually press. params_record
    # and cal_order are read, not pressed, and cal_uplook and
    # cal_rotate have no card to press in.
    'params_open', 'cal_headneedle', 'cal_marks', 'cal_noise',
    # APPENDIX, 17 Dec 2026. All three, by the rule stated above - the
    # narration of each tells you to touch the thing under the ring:
    #   miss_preview      "press Step"
    #   miss_type_it      enter the designator - the rows/columns/pitch
    #                     case, where you tap the box before you type
    #   miss_one_not_all  Save stores the correction you just made
    # miss_type_it is also NO_LIFT, which is not a contradiction:
    # jog_coord is in both, and the press plays on the panel.
    'miss_preview', 'miss_type_it', 'miss_one_not_all',
}


def build(only=None, render=True, solo=None):
    problems = MK.audit()
    if problems:
        print('LEDGER AUDIT FAILED - nothing built:')
        for p in problems:
            print('  ' + p)
        raise SystemExit(1)

    for d in (OUT, WORK, AUD):
        if not os.path.isdir(d):
            os.makedirs(d)

    plan = MK.build(solo=solo)
    if only:
        known = set(v.id for v, _ in plan)
        unknown = [o for o in only if o not in known]
        if unknown:
            raise SystemExit('no such video: %s' % ', '.join(unknown))
        plan = [(v, s) for v, s in plan if v.id in only]

    specs, standing_in = [], []
    for v, steps in plan:
        print('\n%s  %s - %s' % (v.id, v.title, v.subtitle))
        scenes, cues, t = [], [], 0.0
        for n, st in enumerate(steps, 1):
            audio = narrate(st)
            dst = os.path.join(AUD, st['id'] + os.path.splitext(audio)[1])
            # ALWAYS refresh, exactly as film one learned to. Step ids here
            # are stable rather than positional, which removes the original
            # trap, but a conditional copy is still wrong: an edited step
            # keeps its id, so a stale file under that name would survive.
            if (not os.path.exists(dst)
                    or os.path.getsize(dst) != os.path.getsize(audio)
                    or io.open(dst, 'rb').read()
                    != io.open(audio, 'rb').read()):
                shutil.copy2(audio, dst)

            secs = MC.E.duration(audio) + 0.55
            img, stood = art_for(st['img'])
            drawn = (st['kind'] != 'screen'
                     and st['id'].split('.', 1)[1] in ANIMATED)
            if stood and not drawn:
                standing_in.append((st['id'], st['img']))
            scenes.append({
                'type': 'comicstep',
                'durationInFrames': int(round(secs * FPS)),
                'audio': 'audio/' + os.path.basename(dst),
                'num': '%d/%d' % (n, len(steps)),
                'title': disp(st['title']),
                'body': disp(st['body']),
                'img': ('img/' + img) if img else None,
                'caption': disp(st['caption']),
                'tier': st['kind'],
                'critical': disp(st['critical']),
                'expect': disp(st['expect']),
                'teachLabel': teach_label(st),
                # A screen must be readable edge to edge; artwork may be
                # cropped to fill. See Panel in ComicStep.jsx.
                'fit': ('contain' if (img or '').startswith('manual/')
                        else 'cover'),
                'focus': st.get('focus'),
                # The panel is drawn at the picture's OWN aspect, measured
                # here from the file. Letterboxing a 1.80 screenshot into a
                # fixed 1.556 panel left black bars; cropping it to fit cut
                # the FLEXIBLE FEEDER heading and the AND SAVE button off
                # the edges. Matching the panel to the picture is the only
                # option that neither hides a control nor shows dead space.
                'aspect': aspect_of(img),
                # A manual figure is NOT a placeholder, even when it
                # arrives through STAND_IN: it is the authoritative
                # picture of this machine. The halftone treatment marks
                # substitute art, and running it over a photograph the
                # viewer has to READ turns a reference into mush.
                # Drawn motion is not substitute art, so it must not get
                # the halftone treatment that marks a stand-in.
                'standIn': (stood and not drawn
                            and not (img or '').startswith('manual/')),
                # The instruction half of the stable id, e.g. 'film_back'.
                # Motion.jsx draws and animates the PHYSICAL ones; a name
                # it does not know falls back to the photograph. Screens
                # are never sent: a drawn user interface teaches the
                # viewer to press a button that does not exist.
                'anim': (st['id'].split('.', 1)[1]
                         if st['kind'] != 'screen' else None),
                # What this lane actually holds, for the magnifier in
                # Motion.jsx's read_label. It MUST come from the lane,
                # never from a default: the first draft hard-coded
                # '200 ohm' and would have magnified that onto lane 54's
                # diodes. A training film that enlarges the wrong value
                # is worse than one that shows none.
                'animLabel': disp(v.subtitle),
                # WHAT THE HAND ACTUALLY DOES on this screen step.
                #
                # Added 14 Dec 2026 after the first ScreenLift render.
                # The lift animation pressed the control on EVERY screen
                # step, including 'Leave Vibration alone - do not touch',
                # where the picture then contradicted the narration in
                # the same breath. Same fault as band_check telling a
                # MOSFET its leg marks a cathode: one template applied
                # to every case without asking whether it is true of
                # each.
                #
                # Default is 'read', the harmless one. A step has to be
                # named in SCREEN_PRESS to show a press, so a step added
                # later and forgotten shows no action rather than a
                # wrong one.
                'act': ('press' if st['id'].split('.', 1)[1]
                        in SCREEN_PRESS else 'read'),
                # False only for the drawings named in NO_MARK, so a step
                # added later gets the mark unless somebody says it is a
                # figure - the same shape as 'act' above, defaulting to
                # the choice that is wrong in fewer places.
                'mark': st['id'].split('.', 1)[1] not in NO_MARK,
                # WHICH LANE THE DRAWN SCENE IS DRAWING.
                #
                # Added 14 Dec 2026. Motion.jsx's FindLane is written
                # `({frame, target = 53})` and NOTHING had ever passed
                # target, so every lane video drew lane 53's ladder.
                # Lane 58's film captioned it "Your finger is on lane
                # 58" over a picture counting to 53. Caught by rendering
                # the frame and reading the numbers off it; the code
                # reads perfectly well and the bug is invisible in it.
                #
                # A DEFAULT IS HOW IT HID. `= 53` made the component
                # right on the one lane anyone had watched and quietly
                # wrong on the other nine. The default is gone now, in
                # Motion.jsx, so a lane that fails to pass its number
                # draws nothing instead of drawing the wrong lane.
                'animTarget': int(re.sub(r'[^0-9]', '', v.id) or 0),
                # May this step's control be magnified? See NO_LIFT.
                'lift': st['id'].split('.', 1)[1] not in NO_LIFT,
            })
            cues.extend(cues_for(st, t))
            t += secs
            print('   %d/%d %-22s %-9s %5.1fs  %s'
                  % (n, len(steps), st['id'].split('.', 1)[1],
                     st['kind'], secs,
                     'STAND-IN art' if stood else
                     ('value card' if st.get('field') else '')))
        for i in range(len(cues) - 1):
            cues[i]['b'] = min(cues[i]['b'], cues[i + 1]['a'] - 0.04)
        specs.append({'id': v.id, 'title': disp(v.title), 'subtitle': disp(v.subtitle),
                      'scenes': scenes, 'cues': cues})
        print('   total %.1fs' % t)

    js = ('// GENERATED by hardware/build_comic.py - do not edit by hand.\n'
          'export const SPECS = ' + json.dumps(specs, indent=1) + ';\n')
    io.open(os.path.join(COMIC, 'src', 'specs.js'), 'w',
            encoding='utf-8').write(js)
    print('\nspec written: %d video(s)' % len(specs))

    if standing_in:
        print('\n%d panel(s) using STAND-IN photography, not drawn art:'
              % len(standing_in))
        for sid, want in standing_in:
            print('   %-26s wanted %s' % (sid, want))
        print('   Gemini prepay credits are out (HTTP 402). Top up, then:')
        print('     py gen_comic_art.py        and rebuild.')

    if render:
        for sp in specs:
            dst = os.path.join(OUT, sp['id'] + SUFFIX + '.mp4')

            # Render to a SIDE file and move it into place afterwards.
            #
            # Robert watches these as they land, and a video open in a
            # player or sitting selected in Explorer is locked on Windows.
            # Remotion only discovers that at the final mux - so a locked
            # output threw away a ten-minute render of 15,754 frames and
            # reported it as a bare non-zero exit. Check first, write
            # beside it, and if the move is refused, KEEP the render and
            # say where it is rather than destroying the work.
            if os.path.exists(dst):
                try:
                    open(dst, 'r+b').close()
                except (IOError, OSError):
                    print('  NOTE: %s is open in another program.' %
                          os.path.basename(dst))
                    print('        Rendering beside it instead; close the '
                          'player to let it take its real name.')

            tmp = dst + '.new.mp4'
            print('\nrendering %s -> %s' % (sp['id'], dst))
            subprocess.run(
                ['npx', 'remotion', 'render', 'src/index.jsx', sp['id'],
                 tmp, '--concurrency=' + CONCURRENCY,
                 '--image-format=png', '--crf=16',
                 '--scale=%g' % SCALE, '--log=info'],
                cwd=COMIC, check=True, shell=True)
            try:
                os.replace(tmp, dst)
                print('  ->', dst)
            except OSError as e:
                print('  -> RENDER IS FINE but %s is locked (%s).'
                      % (os.path.basename(dst), e.__class__.__name__))
                print('     It is saved as: %s' % tmp)
                print('     Close the player, then rename it.')
    return specs


# ----------------------------------------------------------------- lock
# specs.js is the whole picture spec and there is exactly one of it. A
# second build started while one is rendering rewrites it underneath the
# first, and the first carries on rendering against a timeline that no
# longer describes the films it is writing. Nothing errors; the films are
# just quietly wrong. Until 16 Dec 2026 the only thing standing between
# this project and that outcome was somebody remembering. It stands here
# now, where it cannot be forgotten.
LOCK = os.path.join(COMIC, '.specs.lock')


def _alive(pid):
    """True if pid belongs to a running process.

    Deliberately NOT os.kill(pid, 0). On Windows, CPython implements
    os.kill by opening the process and calling TerminateProcess with the
    signal as the exit code - so os.kill(pid, 0) KILLS the process it was
    only meant to ask about, with exit status 0. Here that process would
    be the very render this lock exists to protect. OpenProcess plus
    WaitForSingleObject only asks.

    A process we may not open reads as not running. That is the safe way
    round for our use: the holder is always a python of the same user, so
    a denial means it is not our holder.
    """
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x00100000, False, int(pid))    # SYNCHRONIZE
        if not h:
            return False
        running = (k.WaitForSingleObject(h, 0) == 258)    # WAIT_TIMEOUT
        k.CloseHandle(h)
        return running
    try:
        os.kill(int(pid), 0)
    except OSError:
        return False
    return True


def take_lock(force=False):
    """Claim the right to write specs.js, or say who already holds it."""
    if os.path.exists(LOCK):
        try:
            held = io.open(LOCK, encoding='utf-8').read().strip()
        except OSError:
            held = ''
        pid = (held.split('|')[0] if held else '').strip()
        if pid.isdigit() and _alive(pid):
            if not force:
                raise SystemExit(
                    '\nANOTHER BUILD HOLDS specs.js - NOT STARTING.\n'
                    '    %s\n'
                    'Let it finish. Two builds at once corrupt both.\n'
                    'If you are certain that process is not a comic build,\n'
                    're-run with --force.\n' % held)
            # Say plainly what is happening. An override of a LIVE holder
            # is not a cleanup, and must never be logged as one.
            print('--force: OVERRIDING A LIVE HOLDER (%s)' % held)
        else:
            # The holder is gone, so what is on disk is a leftover from a
            # run that was killed, not a claim. Taking it over is correct;
            # leaving it would wedge the build until someone deleted a
            # file by hand.
            print('cleared a stale lock (%s)' % (held or 'empty'))
        os.remove(LOCK)
    io.open(LOCK, 'w', encoding='utf-8').write(
        '%d | started %s | build_comic.py %s'
        % (os.getpid(), time.strftime('%Y-%m-%d %H:%M:%S'),
           ' '.join(sys.argv[1:]) or '(all videos)'))


def drop_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


if __name__ == '__main__':
    # --suffix=_motion renders lane53_motion.mp4 and leaves lane53.mp4
    # alone. Robert asked for that on 14 Dec 2026: the first four cuts
    # are approved work and a new treatment must not overwrite them.
    for a in sys.argv[1:]:
        if a.startswith('--suffix='):
            SUFFIX = a.split('=', 1)[1]
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    # --solo cuts the named films standalone: every step taught in full,
    # for someone who opened this one film and has watched nothing else.
    # It applies to the films NAMED on the command line, so the sequential
    # cut is never silently replaced - you ask for a solo cut of lane 60 by
    # naming lane 60, and you give it its own file name with --suffix.
    solo = args if '--solo' in sys.argv else None
    if solo:
        unknown = [a for a in solo if a not in MK.SOLO_FILMS]
        if unknown:
            raise SystemExit(
                '--solo is only for the lane films (%s): not %s'
                % (', '.join(MK.SOLO_FILMS), ', '.join(unknown)))
        if not SUFFIX:
            raise SystemExit(
                '--solo needs a --suffix= as well, or it would overwrite the '
                'sequential cut of the same film')
    # Held for --no-render too: that writes specs.js as surely as a render
    # does, so restoring the spec mid-render is just as damaging.
    take_lock('--force' in sys.argv)
    try:
        build(only=args or None, render='--no-render' not in sys.argv,
              solo=solo)
    finally:
        drop_lock()
