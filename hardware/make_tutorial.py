"""The YY1 course: "Your YY1, box to first board".

Ten narrated modules that take the machine from a crate to three finished
ESP-FLY boards. Each module renders to its own mp4 so it can be watched at the
bench on a phone, and they also concatenate into one continuous film.

WHY THIS FILE IS THIN
make_bench_video.py already solved the hard parts and they are not worth
solving twice: edge-tts with retry/voice-fallback/SAPI backstop, narration
timed FIRST so the picture is stretched to the voice rather than the voice
squeezed into the picture, subtitles cut from the synthesiser's own sentence
offsets, and the one-OpenSCAD-process-per-frame workaround for the offscreen
GL context. That module is imported, not copied. What is added here is the
storyboard and four new visual kinds, because a ten-module course needs more
than a tray and a nozzle: value tables, numbered step panels, and the pick
height arithmetic set large enough to read across a bench.

EVERY NUMBER SPOKEN HERE IS FROM A DOCUMENT, NOT FROM MEMORY
  board 17.750 x 21.000 x 1.2      gerbers/...-edge_cuts.gbr, plotted
  38 placements, 18 top 20 bottom  gerbers/pick_and_place.csv
  password 2022, datum 20.00       COMPLETE_GUIDE.md Appendix A
  PCB origin 69.53 / 81.65         as-found, serial 249
  nozzle station 35.85 / 7.17      as-found, serial 249
  Sn42Bi58 138 C, peak 165-180     COMPLETE_GUIDE.md Part 10
  parts still to buy               REEL_INVENTORY.md, revised 2 Dec 2026

Run:
    py make_tutorial.py                 # every module, then the full course
    py make_tutorial.py m01 m02         # just those, for a quick turnaround
"""
# CORRECTED 15 Dec 2026: the 0.25 mm standoff is removed throughout.
# NeoDen service answered on 7 Dec 2026 that the nozzle is meant to
# reach the part, with no intended gap. Six prose documents were given
# dated supersede banners on 9 Dec; this script and the figure it uses
# were missed, so it went on teaching 'minus a further nought point two
# five' in speech and in print. Any render of this script made before
# today sets every feeder 0.25 mm too deep and should be rebuilt.
# (Direction corrected 24 Dec 2026: -0.75 instead of -0.50 travels 20.75, so it presses 0.25 mm too DEEP, not high.)
import importlib.util, io, json, os, subprocess, sys, textwrap

HW = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HW, 'video', 'tutorial')
WORK = os.path.join(OUT, 'work')
os.makedirs(WORK, exist_ok=True)

# ------------------------------------------------------- borrow the engine
# Loaded by path rather than by name: "make_bench_video" is not on sys.path
# when this is run from anywhere but its own directory, and a course that only
# builds from one working directory is a trap waiting for build day.
_spec = importlib.util.spec_from_file_location(
    'bench_engine', os.path.join(HW, 'make_bench_video.py'))
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
E.OUT, E.WORK = OUT, WORK          # keep the engine's scratch next to ours

W, H, FPS, BAR_H = E.W, E.H, E.FPS, E.BAR_H
INK, MUTED, PAPER, HILITE = E.INK, E.MUTED, E.PAPER, E.HILITE
FONT_B, FONT_R = E.FONT_B, E.FONT_R
FFMPEG = E.FFMPEG
run = E.run

ACCENT = '#1f5d7a'      # a cool second colour, for "this is a measured value"


# =====================================================================
#                           THE STORYBOARD
# =====================================================================
# Narration is written to be SPOKEN. Numbers are spelled the way a voice says
# them, because "17.75mm" is read aloud as "seventeen point seven five m m".

MODULES = [

# ------------------------------------------------------------------ 1 ------
dict(id='m01', title='Where you actually stand', steps=[
    dict(id='a', kind='card',
         title='Your YY1, box to first board',
         sub='Module 1  of  10   ·   Where you actually stand',
         narration=(
             "Your Y Y one, from the box to the first board. Module one. "
             "Before you touch the machine, you need an honest list of what "
             "is on the bench and what is not. "
             "Every number in this course comes off a document or a label. "
             "Nothing here is remembered."
         )),
    dict(id='b', kind='table', label='MODULE 1   The job',
         title='What you are building',
         rows=[('Board', 'ESP-FLY   17.750 x 21.000 x 1.2 mm'),
               ('Placements', '38 by machine   ·   18 top, 20 bottom'),
               ('By hand', 'J1, the JST battery header'),
               ('Quantity', '3 boards'),
               ('Machine', 'NeoDen YY1, serial 249')],
         hi=['Placements'],
         narration=(
             "The job. Three ESP-FLY boards, each seventeen point seven five "
             "by twenty one millimetres. "
             "Thirty eight parts go down by machine. Eighteen on the top side, "
             "twenty on the bottom. "
             "One part, J one, the battery header, is through hole. The "
             "machine does not place it and the job file leaves it out. You "
             "solder that one by hand."
         )),
    dict(id='c', kind='panel', label='MODULE 1   In the box',
         title='Confirmed from the labels',
         items=['Bare ESP-FLY PCBs, at least eight  —  you need three',
                'XIAO ESP32-S3  ·  two 3-packs  =  six modules',
                'CHANZON 0805 resistor kit  ·  60 values at 1 %, 20 each',
                '100 pcs  5-colour 0805 LED pack',
                '38 reels, read off the manufacturers’ own labels',
                'Coreless motors, props, jumper wire, cable ties'],
         narration=(
             "What is confirmed in the box. The bare boards themselves, at "
             "least eight of them, and you need three. "
             "Six X I A O E S P thirty two S three modules, which is double "
             "what the run takes. "
             "A sixty value resistor kit at one percent tolerance, twenty "
             "pieces of each. A hundred piece five colour L E D pack. "
             "And thirty eight reels, every one of them read off the "
             "manufacturer's own label rather than guessed from a photograph."
         )),
    dict(id='d', kind='table', label='MODULE 1   Still to buy',
         title='Three parts. Without them the board does nothing.',
         rows=[('SI2300  SOT-23', 'N-channel MOSFET  ·  4 per board  ·  12'),
               ('MPU-6050  QFN-24', 'the I M U  ·  1 per board  ·  3'),
               ('0.01 uF  0805', 'X7R  ·  2 per board  ·  6')],
         hi=['SI2300  SOT-23', 'MPU-6050  QFN-24', '0.01 uF  0805'],
         narration=(
             "Three parts are genuinely missing, and all three matter. "
             "The S I twenty three hundred MOSFETs, four per board, twelve in "
             "total. These are the motor drivers. Nothing in the box "
             "substitutes. The reels you have are a bipolar transistor, a "
             "P channel part in a smaller body, and a Schottky diode. "
             "The M P U sixty fifty, one per board. There is a breakout module "
             "in the box, but a module is not a bare chip and it will not go "
             "on a Q F N footprint. "
             "And two nought one microfarad capacitors per board. The "
             "capacitor kit you have is electrolytic cans, one microfarad and "
             "upward. It does not reach down to ten nanofarads."
         )),
]),

# ------------------------------------------------------------------ 2 ------
dict(id='m02', title='Print the tooling', steps=[
    dict(id='a', kind='card',
         title='Print the tooling',
         sub='Module 2  of  10   ·   Trays, filament, magnets',
         narration=(
             "Module two. Print the tooling. "
             "You are short strip lanes, not nozzles. The machine came with "
             "fewer plastic feeders than this job needs, and the parts that "
             "fill the gap arrive as short paper strips, not reels."
         )),
    dict(id='b', kind='panel', label='MODULE 2   Why trays at all',
         title='A strip is not a reel',
         items=['Kit parts ship as paper strips of 20, not on reels',
                'At 4 mm pitch, 20 parts is about 80 mm of tape',
                'The printed lane is 100 mm, so a strip fits whole',
                'Four 8 mm lanes per tray, on 13 mm pitch',
                'Magnets hold the strip flat so the pick height holds'],
         narration=(
             "A strip is not a reel. The resistor kit ships as paper strips of "
             "twenty parts. On eight millimetre tape at four millimetre pitch "
             "that is about eighty millimetres of tape. "
             "The printed lane is a hundred millimetres long, so a whole strip "
             "drops in without cutting. "
             "Each tray carries four lanes on thirteen millimetre pitch, and "
             "the magnets hold the tape flat. Flat matters, because a strip "
             "that rocks gives you a pick height that changes between the "
             "first part and the last."
         )),
    dict(id='c', kind='still',
         image=os.path.join(HW, 'renders', 'photoreal_pick.png'),
         label='MODULE 2   The printed tray',
         narration=(
             "This is the tray, rendered from the same source file the printer "
             "sliced. Four lanes, the tape seated on the lane floor, and the "
             "nozzle coming down on a part. "
             "Nothing in that picture is drawn by hand. The lane width, the "
             "seat depth and the tape pocket spacing are the real numbers."
         )),
    dict(id='d', kind='table', label='MODULE 2   P1S settings',
         title='The one that cost a whole plate',
         rows=[('Filament', 'PLA Basic, dried'),
               ('Plate type', 'Textured PEI  —  set it explicitly'),
               ('Bed', '55 C'),
               ('If left on Cool Plate', 'gcode bakes in 35 C and nothing sticks')],
         hi=['Plate type', 'If left on Cool Plate'],
         narration=(
             "One setting on the P one S is worth the whole module. "
             "Bambu's base process profiles default to Cool Plate, which "
             "writes a bed temperature of thirty five degrees into the gcode. "
             "P L A needs fifty five, and at thirty five it will not stick to "
             "a textured P E I plate. "
             "The printer will report the print as completed and the plate "
             "will be empty. That is not a failure you can see while it is "
             "happening. Set the plate type explicitly before you slice."
         )),
]),

# ------------------------------------------------------------------ 3 ------
dict(id='m03', title='Parts prep, at a table', steps=[
    dict(id='a', kind='card',
         title='Parts prep, at a table',
         sub='Module 3  of  10   ·   Not standing at the machine',
         narration=(
             "Module three. Parts preparation. "
             "Do all of this sitting at a table, before the machine is ever "
             "switched on. Sorting parts while standing over an open feeder "
             "bay is how strips end up in the wrong lane."
         )),
    dict(id='b', kind='panel', label='MODULE 3   Order of work',
         title='Five things, in this order',
         items=['Sort into twelve bags, one per feeder, labelled',
                'Decide which tray each feeder lives in',
                'Peel and cut strips only as each one goes in',
                'Write the job file to the SD card',
                'Put the SD card in the machine before powering up'],
         narration=(
             "Five things, in this order. "
             "Sort into twelve bags, one per feeder, and label every bag. "
             "Decide which tray each feeder lives in before you load anything. "
             "Peel and cut each strip only at the moment it goes into its "
             "lane. Peeled strips spill, and a spilled strip of nought eight "
             "nought five parts is gone. "
             "Write the job file to the S D card. "
             "And put the card in before you power the machine up."
         )),
    dict(id='c', kind='table', label='MODULE 3   The SD card',
         title='The only way in',
         rows=[('USB', 'no'), ('Ethernet', 'no'), ('Wi-Fi', 'no'),
               ('SD card', 'the only channel, every time')],
         hi=['SD card'],
         narration=(
             "The S D card is not a convenience. It is the only channel. "
             "There is no U S B port that takes a job, no ethernet, no "
             "wireless. If the file is not on the card, the machine cannot see "
             "it, and there is no second way to get it there. "
             "Write the card, verify the file is on it, then walk it over."
         )),
]),

# ------------------------------------------------------------------ 4 ------
dict(id='m04', title='Power on, and three numbers', steps=[
    dict(id='a', kind='card',
         title='Power on, and three numbers',
         sub='Module 4  of  10   ·   Write them down before you change anything',
         narration=(
             "Module four. Power on. "
             "Before you change a single setting, there are three numbers you "
             "write on paper. They are your way back if a calibration goes "
             "wrong."
         )),
    dict(id='b', kind='table', label='MODULE 4   As found, serial 249',
         title='Write these on paper now',
         rows=[('Parameters password', '2022'),
               ('Nozzle height datum', '20.00 mm'),
               ('PCB origin', 'X 69.53     Y 81.65'),
               ('Nozzle station', 'X 35.85     Y 7.17')],
         hi=['PCB origin', 'Nozzle station'],
         narration=(
             "The parameters menu is behind a password, and on your machine it "
             "is two zero two two. "
             "The nozzle height datum is twenty point zero zero millimetres. "
             "Every pick and place height on this machine is calculated from "
             "that one figure, so it is the number you protect. "
             "The P C B origin as found is X sixty nine point five three, "
             "Y eighty one point six five. The nozzle station is X thirty five "
             "point eight five, Y seven point one seven. "
             "Write all four down, on paper, before you touch anything."
         )),
    dict(id='c', kind='panel', label='MODULE 4   Leave alone',
         title='Do not touch these on day one',
         items=['Motor current and acceleration',
                'Camera exposure and gain, unless a part will not recognise',
                'Vision thresholds for part shapes you are not running',
                'Anything in a menu you cannot name the purpose of'],
         narration=(
             "Some things get left alone on day one. "
             "Motor current and acceleration. Camera exposure and gain, unless "
             "a part will genuinely not recognise. Vision thresholds for part "
             "shapes you are not even running. "
             "And the general rule. If you cannot say out loud what a setting "
             "does, you are not ready to change it."
         )),
]),

# ------------------------------------------------------------------ 5 ------
dict(id='m05', title='Calibration', steps=[
    dict(id='a', kind='card',
         title='Calibration',
         sub='Module 5  of  10   ·   Head, camera, nozzle station',
         narration=(
             "Module five. Calibration. "
             "Three things get calibrated before any feeder is touched. The "
             "head and needle, the up looking camera, and the nozzle station."
         )),
    dict(id='b', kind='panel', label='MODULE 5   In this order',
         title='Order is not optional',
         items=['1.  Head and needle  —  everything else references it',
                '2.  Up-looking camera  —  how the machine sees a held part',
                '3.  Nozzle station  —  where heads go to change nozzles',
                '4.  Pick height, per feeder  —  module 7',
                '5.  PCB origin  —  module 8'],
         narration=(
             "The order is not optional. "
             "Head and needle first, because every other position on the "
             "machine is measured relative to it. "
             "Then the up looking camera, which is how the machine checks what "
             "it is actually holding. "
             "Then the nozzle station, so a head can change nozzles without "
             "hunting. "
             "Pick height and the board origin come later, in modules seven "
             "and eight, and both depend on these three being right."
         )),
    dict(id='c', kind='anim', figure='pick',
         camera='34,10.5,6,62,0,28,60', frames=1,
         label='MODULE 5   Needle before anything',
         narration=(
             "When you set the needle, put the crosshair on the sprocket hole, "
             "not on the part. "
             "The sprocket hole is a fixed feature of the tape. The part is "
             "sitting loose in a pocket and can be a quarter of a millimetre "
             "off centre. Reference the hole."
         )),
]),

# ------------------------------------------------------------------ 6 ------
dict(id='m06', title='Nozzles', steps=[
    dict(id='a', kind='card',
         title='Nozzles',
         sub='Module 6  of  10   ·   Which tip picks which part',
         narration=(
             "Module six. Nozzles. "
             "The tip has to be small enough to seal on the part and large "
             "enough to hold it. Too big and it bridges onto the tape. Too "
             "small and it drops parts in flight."
         )),
    dict(id='b', kind='table', label='MODULE 6   The CP45 sizes',
         title='Outer and inner diameter, in millimetres',
         rows=[('CN030   0.6 / 0.3', '0201'),
               ('CN040   0.8 / 0.4', '0402'),
               ('CN065   1.0 / 0.7', 'small two-pad parts'),
               ('CN100   1.8 / 1.0', '0805  —  most of this board'),
               ('CN140   2.0 / 1.4', 'SOT-23  —  the MOSFETs'),
               ('CN220   3.6 / 2.2', 'QFN  —  the MPU-6050')],
         hi=['CN100   1.8 / 1.0', 'CN140   2.0 / 1.4', 'CN220   3.6 / 2.2'],
         narration=(
             "Six sizes in the C P forty five standard, and you need three of "
             "them for this board. "
             "C N one hundred, one point eight outside and one point oh "
             "inside, picks the nought eight nought five parts, which is most "
             "of the board. "
             "C N one forty handles the S O T twenty three MOSFETs. "
             "C N two twenty, three point six outside, picks the Q F N. That "
             "is the I M U, and it is the one part on the board you cannot "
             "afford to drop."
         )),
    dict(id='c', kind='panel', label='MODULE 6   On arrival',
         title='Check new nozzles before you trust them',
         items=['Hold the tip up to a light  —  the bore must be clear',
                'Run a pick test on a scrap part, not on a board part',
                'A nozzle that whistles is not sealing',
                'Put each one back in its own station slot, every time'],
         narration=(
             "When new nozzles arrive, check them before you trust them. "
             "Hold the tip to a light and look through the bore. Run a pick "
             "test on a scrap part rather than on something you need. "
             "If the nozzle whistles, it is not sealing, and it will drop "
             "parts at speed even though it holds them standing still. "
             "And put each one back in its own station slot every single time. "
             "The machine goes to a coordinate, not to a nozzle it recognises."
         )),
]),

# ------------------------------------------------------------------ 7 ------
dict(id='m07', title='Pick height, per feeder', steps=[
    dict(id='a', kind='card',
         title='Pick height, per feeder',
         sub='Module 7  of  10   ·   The one that decides the run',
         narration=(
             "Module seven. Pick height. "
             "This is the measurement that decides whether the run works, and "
             "it is measured separately for every single feeder."
         )),
    dict(id='b', kind='anim', figure='load_anim',
         camera='56,30,3,58,0,26,250', frames=48,
         label='MODULE 7   Load, then measure',
         narration=(
             "Load the strip first. Slide the cut tape into the lane until it "
             "meets the end stop, press it down, and check that it does not "
             "rock. "
             "Only then measure. Measuring a strip that moves gives you a "
             "number that was true once."
         )),
    dict(id='c', kind='formula', label='MODULE 7   The arithmetic',
         lines=['Pick height  =  20.00  −  reading',
                'Place height  =  20.00  −  reading  +  part thickness'],
         note='Keep the sign you get.   19.60  →  +0.40    20.50  →  −0.50',
         narration=(
             "Bring head one over the next part and lower it until the nozzle "
             "just touches. Read the Z display. "
             "Pick height equals twenty point zero zero, minus your reading. "
             "That is the whole sum. Nothing is taken off for clearance: "
             "NeoDen were asked directly, and the nozzle is meant to reach "
             "the part. "
             "Place height is the same, plus the thickness of the part. "
             "Under twenty gives a plus, over twenty gives a minus. Both are correct. "
             "A reading of twenty point five gives you minus nought point five zero. "
             "A minus looks wrong the first time, and the instinct is to zero the "
             "field. Zeroing it stops the nozzle short, and it picks up air. Trust the "
             "arithmetic."
         )),
    dict(id='d', kind='still',
         image=os.path.join(HW, 'renders', 'fig_pick_height_2026-12-24.png'),
         label='MODULE 7   Where the numbers live',
         narration=(
             "Here it is drawn to scale. The datum at the top, your reading "
             "below it, and the part sitting in the tape pocket. "
             "The top file picks from nine feeders, so that is nine separate "
             "measurements. Run the bottom file as well and it is twelve. "
             "The same tray "
             "does not mean the same number. A tenth of a millimetre of bow "
             "across a printed plate is a tenth of a millimetre of error."
         )),
    dict(id='e', kind='anim', figure='pick_anim',
         camera='34,10.5,9,62,0,28,84', frames=60,
         label='MODULE 7   What a good pick looks like',
         narration=(
             "Run the pick test. It only simulates. The nozzle moves but no "
             "part is taken, so it costs nothing to run it twice. "
             "This is the motion you are looking for. Down to contact, a short "
             "dwell while the vacuum takes hold, then straight up. "
             "All twelve feeders pass before you run anything for real."
         )),
]),

# ------------------------------------------------------------------ 8 ------
dict(id='m08', title='Teach the PCB origin', steps=[
    dict(id='a', kind='card',
         title='Teach the PCB origin',
         sub='Module 8  of  10   ·   Where the board actually is',
         narration=(
             "Module eight. Teach the board origin. "
             "The job file knows where every part goes relative to the board. "
             "It does not know where the board is sitting on your bed. That is "
             "what you teach it."
         )),
    dict(id='b', kind='table', label='MODULE 8   The board',
         title='Measured from the edge cuts, not estimated',
         rows=[('Outline', '17.750 x 21.000 mm'),
               ('Thickness', '1.2 mm'),
               ('Carrier', '2.5 mm, so the board sits 2.5 mm above the bed'),
               ('XIAO footprint', 'two columns of seven, 2.54 mm pitch'),
               ('Origin as found', 'X 69.53     Y 81.65')],
         hi=['Carrier', 'Origin as found'],
         narration=(
             "The board outline is seventeen point seven five by twenty one "
             "millimetres, and one point two thick. That is plotted straight "
             "from the edge cuts file, not estimated. "
             "It sits in a printed carrier two point five millimetres thick, "
             "so the board surface is two point five above the bed. That "
             "offset has to be in your place heights. "
             "The fourteen large holes down the two long edges, two columns of "
             "seven on a tenth of an inch pitch, are the X I A O footprint. "
             "They are the easiest feature to recognise when you are lining a "
             "board up under the camera."
         )),
    dict(id='c', kind='panel', label='MODULE 8   Teaching it',
         title='Two corners, then check a third point',
         items=['Jog the down-looking camera to the first fiducial or corner',
                'Set it. Jog to the second. Set it.',
                'Now jog to a pad you did not teach, and look',
                'If that pad is not centred, the teach is wrong, not the file'],
         narration=(
             "Teach it on two corners, then check a third point you did not "
             "teach. "
             "Jog the down looking camera to the first reference, set it, jog "
             "to the second, set it. Then jog to a pad somewhere else on the "
             "board and look at it. "
             "If that pad is not centred under the crosshair, the teach is "
             "wrong. The file is not wrong. Do it again rather than talking "
             "yourself into a quarter millimetre."
         )),
]),

# ------------------------------------------------------------------ 9 ------
dict(id='m09', title='Dry run, no paste', steps=[
    dict(id='a', kind='card',
         title='Dry run, no paste',
         sub='Module 9  of  10   ·   The cheapest mistake you will ever make',
         narration=(
             "Module nine. The dry run. "
             "Run the whole job on a bare board with no paste on it. Every "
             "mistake you find here costs you nothing but time."
         )),
    dict(id='b', kind='panel', label='MODULE 9   Reading a failure',
         title='What each symptom actually means',
         items=['Part not picked  →  pick height, or the strip is rocking',
                'Picked then dropped in flight  →  nozzle too small, or no seal',
                'Placed off to one side  →  needle position, not the origin',
                'Whole board offset the same way  →  origin, not the needle',
                'One feeder fails, eleven pass  →  that feeder, every time'],
         narration=(
             "Learn to read a failure, because the symptom tells you which "
             "number is wrong. "
             "A part that is never picked is a pick height problem, or a strip "
             "that is rocking in the lane. "
             "A part picked and then dropped on the way is a seal problem. "
             "Wrong nozzle, or a blocked bore. "
             "One part placed off to one side is the needle position. "
             "The whole board offset the same way is the origin. "
             "And if one feeder fails while the other eleven pass, the fault "
             "is in that feeder. It is always in that feeder."
         )),
    dict(id='c', kind='panel', label='MODULE 9   Before paste',
         title='Do not go further until all of this is true',
         items=['All 12 feeders pass a pick test',
                'A full top-side dry run places 18 of 18',
                'Nothing is placed more than a pad-width out',
                'You have written every pick height down'],
         narration=(
             "Do not go anywhere near paste until all of this is true. "
             "All twelve feeders pass a pick test. A full top side dry run "
             "places eighteen out of eighteen. Nothing lands more than a pad "
             "width out of position. "
             "And every pick height is written down, on paper, where you can "
             "get it back after a power cycle."
         )),
]),

# ------------------------------------------------------------------ 10 -----
dict(id='m10', title='Paste, place, reflow', steps=[
    dict(id='a', kind='card',
         title='Paste, place, reflow',
         sub='Module 10  of  10   ·   And the oven trap',
         narration=(
             "Module ten. Paste, place and reflow. "
             "And one trap in the oven that will destroy a board without "
             "looking like it did anything wrong."
         )),
    dict(id='b', kind='table', label='MODULE 10   The paste',
         title='Sn42Bi58  —  low temperature, and unforgiving',
         rows=[('Melts at', '138 C'),
               ('Peak', '165 to 180 C'),
               ('Above 138 C', 'under 60 seconds'),
               ('T-962A stock profiles', 'peak 210 to 240 C  —  far too hot')],
         hi=['Peak', 'T-962A stock profiles'],
         narration=(
             "The paste is tin forty two bismuth fifty eight. It melts at a "
             "hundred and thirty eight degrees, which is well below ordinary "
             "lead free solder. "
             "Peak between a hundred and sixty five and a hundred and eighty, "
             "and under sixty seconds above the melting point. "
             "Here is the trap. The T nine six two A oven's stock profiles "
             "peak between two hundred and ten and two hundred and forty "
             "degrees. Those profiles are written for ordinary paste and they "
             "will cook this one. "
             "For board one, use the hot plate, where you can see what is "
             "happening and pull it off."
         )),
    dict(id='c', kind='panel', label='MODULE 10   Order on the day',
         title='Top side first, all the way through',
         items=['Stencil and paste the top side',
                'Place the 18 top-side parts',
                'Reflow, inspect, and only then turn it over',
                'Paste, place 20, reflow the bottom',
                'Hand-solder J1 last'],
         narration=(
             "Take one side all the way through before you turn the board "
             "over. "
             "Stencil and paste the top. Place the eighteen top side parts. "
             "Reflow it, inspect it, and only then turn it over. "
             "Then paste, place the twenty bottom side parts, and reflow "
             "again. "
             "Hand solder J one last, after everything else has been through "
             "the heat."
         )),
    dict(id='d', kind='card',
         title='That is the course',
         sub='Ten modules   ·   Delia Distributing   ·   ESP-FLY',
         narration=(
             "That is the course. Ten modules, from an unopened crate to three "
             "finished boards. "
             "Work one module at a time and write your numbers down as you go. "
             "The machine is not difficult. It is only unforgiving about the "
             "order you do things in."
         )),
]),
]


# =====================================================================
#                             VISUALS
# =====================================================================
BRAND = 'Delia Distributing  ·  NeoDen YY1, serial 249'
SAFE = 86          # bottom strip reserved for burnt-in subtitles


def _bar(d, text):
    """Label left, branding right, both INSIDE the top bar.

    The branding used to sit along the bottom edge, where the burnt-in
    subtitles land on top of it. Nothing may be drawn in the bottom SAFE
    pixels - that strip belongs to the subtitle track."""
    from PIL import ImageFont
    d.rectangle([(0, 0), (W, BAR_H)], fill=(27, 36, 48))
    d.text((40, 20), text, font=ImageFont.truetype(FONT_B, 30), fill='#f7f6f2')
    fb = ImageFont.truetype(FONT_R, 18)
    d.text((W - 40 - d.textlength(BRAND, font=fb), 28), BRAND, font=fb,
           fill='#8c99a6')


def draw_card(step, path):
    """Title card. Replaces the engine's, which also wrote along the bottom
    edge and so collided with the subtitles."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONT_B, 58)
    fr = ImageFont.truetype(FONT_R, 26)
    lines = textwrap.wrap(step['title'], 26)
    y = (H - SAFE) // 2 - 38 * len(lines) - 20
    for ln in lines:
        d.text((86, y), ln, font=fb, fill=INK)
        y += 70
    d.line([(86, y + 14), (W - 86, y + 14)], fill=HILITE, width=4)
    d.text((86, y + 38), step['sub'], font=fr, fill=MUTED)
    fs = ImageFont.truetype(FONT_R, 18)
    d.text((86, 44), BRAND, font=fs, fill=MUTED)
    im.save(path)


def draw_table(step, path):
    """Key/value rows. Values that matter get the highlight colour.

    Rows are laid out from a measured row height rather than a fixed one so a
    3-row and a 6-row table both sit centred in the same frame - a course where
    every card jumps vertically is tiring to watch."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    _bar(d, step['label'])
    ft = ImageFont.truetype(FONT_B, 36)
    fk = ImageFont.truetype(FONT_B, 25)
    fv = ImageFont.truetype(FONT_R, 25)
    d.text((56, BAR_H + 34), step['title'], font=ft, fill=INK)

    rows = step['rows']
    hi = set(step.get('hi', []))
    # Centre the block in what is left of the frame, so a 3-row table does not
    # hang off the top of the screen while a 6-row one fills it.
    area_top, area_bot = BAR_H + 104, H - SAFE
    rh = min(62, (area_bot - area_top) // max(1, len(rows)))
    top = area_top + ((area_bot - area_top) - rh * len(rows)) // 2
    for i, (k, v) in enumerate(rows):
        y = top + i * rh
        on = k in hi
        if on:
            d.rectangle([(44, y - 6), (W - 44, y + rh - 14)], fill='#efe6de')
            d.rectangle([(44, y - 6), (49, y + rh - 14)], fill=HILITE)
        d.text((64, y), k, font=fk, fill=INK)
        d.text((470, y), v, font=fv, fill=HILITE if on else MUTED)
    im.save(path)


def draw_panel(step, path):
    """A numbered or bulleted list. Long items wrap onto a second line at the
    same indent, so the left edge of the text never moves."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    _bar(d, step['label'])
    ft = ImageFont.truetype(FONT_B, 36)
    fi = ImageFont.truetype(FONT_R, 26)
    d.text((56, BAR_H + 34), step['title'], font=ft, fill=INK)
    d.line([(56, BAR_H + 90), (W - 56, BAR_H + 90)], fill=HILITE, width=3)

    # Wrap FIRST, then lay out, because spacing has to be bought per LINE and
    # not per item. Allocating one slot per bullet put a two-line bullet's
    # tail on top of the next bullet's dot.
    wrapped = [textwrap.wrap(it, 56) or [''] for it in step['items']]
    nlines = sum(len(w) for w in wrapped)
    top, bot = BAR_H + 118, H - SAFE
    lh = min(34, (bot - top - 16 * len(wrapped)) // max(1, nlines))
    gap = min(20, lh // 2)
    y = top + max(0, (bot - top - (nlines * lh + gap * len(wrapped))) // 2)
    for w in wrapped:
        d.ellipse([(60, y + lh // 2 - 5), (72, y + lh // 2 + 7)], fill=ACCENT)
        for j, ln in enumerate(w):
            d.text((96, y + j * lh), ln, font=fi,
                   fill=INK if j == 0 else MUTED)
        y += lh * len(w) + gap
    im.save(path)


def draw_formula(step, path):
    """The pick-height arithmetic, set large. This is the one thing in the
    course somebody will pause the video on, so it gets the whole frame."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    _bar(d, step['label'])
    lines = step['lines']
    sizes = [44, 32]
    y = (H - SAFE) // 2 - 70
    for i, ln in enumerate(lines):
        f = ImageFont.truetype(FONT_B, sizes[min(i, len(sizes) - 1)])
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=INK)
        y += sizes[min(i, len(sizes) - 1)] + 30
    note = step.get('note')
    if note:
        fn = ImageFont.truetype(FONT_R, 27)
        w = d.textlength(note, font=fn)
        d.rectangle([((W - w) / 2 - 26, y + 16), ((W + w) / 2 + 26, y + 70)],
                    fill='#efe6de')
        d.text(((W - w) / 2, y + 28), note, font=fn, fill=HILITE)
    im.save(path)


DRAW = {'table': draw_table, 'panel': draw_panel,
        'formula': draw_formula, 'card': draw_card}


def clip(step, secs):
    """Build this step at exactly `secs` seconds.

    The three new kinds are single stills, so they go through one shared path:
    draw once, hold for the length of the narration. Cards, stills and
    animations are handed straight back to the engine, which already knows how
    to stretch frames and paint the label bar."""
    if step['kind'] in DRAW:
        from PIL import Image
        src = os.path.join(WORK, step['id'] + '_art.png')
        DRAW[step['kind']](step, src)
        pad = os.path.join(WORK, step['id'] + '_pad')
        os.makedirs(pad, exist_ok=True)
        total = max(1, int(round(secs * FPS)))
        im = Image.open(src).convert('RGB')
        for k in range(total):
            dst = os.path.join(pad, 'p%05d.png' % k)
            if not os.path.exists(dst):
                im.save(dst)
        mp4 = os.path.join(WORK, step['id'] + '.mp4')
        run([FFMPEG, '-y', '-framerate', str(FPS), '-i',
             os.path.join(pad, 'p%05d.png'), '-vf', 'format=yuv420p',
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', mp4])
        return mp4
    return E.clip(step, secs)


# =====================================================================
#                             ASSEMBLY
# =====================================================================
def concat(paths, out, copy=True):
    lst = out + '.txt'
    io.open(lst, 'w', encoding='utf-8').write(
        '\n'.join("file '%s'" % p.replace('\\', '/') for p in paths))
    cmd = [FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', lst]
    cmd += ['-c', 'copy'] if copy else ['-c:v', 'libx264', '-crf', '19']
    run(cmd + [out])
    return out


def build_module(mod):
    steps = mod['steps']
    for st in steps:
        st['id'] = '%s_%s' % (mod['id'], st['id'])

    print('  narration')
    audio, durs = [], []
    for st in steps:
        a = E.narrate(st)
        d = E.duration(a) + 0.55
        audio.append(a); durs.append(d)
        print('    %-10s %5.1f s' % (st['id'], d))

    print('  visuals')
    clips = [clip(st, d) for st, d in zip(steps, durs)]

    silent = concat(clips, os.path.join(WORK, mod['id'] + '_silent.mp4'))

    parts = []
    for i, (a, d) in enumerate(zip(audio, durs)):
        p = os.path.join(WORK, '%s_a%02d.wav' % (mod['id'], i))
        run([FFMPEG, '-y', '-i', a, '-af', 'apad=whole_dur=%.3f' % d,
             '-ar', '48000', '-ac', '2', p])
        parts.append(p)
    voice = concat(parts, os.path.join(WORK, mod['id'] + '_voice.wav'))

    timeline, t = [], 0.0
    for st, d in zip(steps, durs):
        timeline.append((st, t, d)); t += d
    sub = os.path.join(WORK, mod['id'] + '.srt')
    E.srt(timeline, sub)

    final = os.path.join(OUT, '%s_%s.mp4' % (
        mod['id'], mod['title'].lower().replace(',', '')
        .replace(' ', '_').replace('.', '')))
    sub_ff = sub.replace('\\', '/').replace(':', '\\:')
    r = run([FFMPEG, '-y', '-i', silent, '-i', voice,
             '-vf', ("subtitles='%s':force_style='FontName=Segoe UI,"
                     "FontSize=11,PrimaryColour=&H00FFFFFF,"
                     "BackColour=&H14000000,BorderStyle=4,Outline=0,"
                     "Shadow=0,MarginV=22,Alignment=2'" % sub_ff),
             '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
             '-c:a', 'aac', '-b:a', '160k', '-shortest',
             '-movflags', '+faststart', final])
    if not os.path.exists(final):
        print(r.stderr[-1500:])
        raise SystemExit('module %s failed' % mod['id'])
    print('  -> %s   %.0f s' % (os.path.basename(final), t))
    return final, t


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')]
    mods = [m for m in MODULES if not want or m['id'] in want]
    built, total = [], 0.0
    for m in mods:
        print('\n== %s  %s' % (m['id'], m['title']))
        f, t = build_module(m)
        built.append(f); total += t
    if len(built) > 1:
        course = os.path.join(OUT, 'YY1_course_full.mp4')
        concat(built, course)
        print('\nfull course -> %s   %.0f min' % (course, total / 60))
    print('\n%d module(s), %.1f min of narration' % (len(built), total / 60))
    return 0


if __name__ == '__main__':
    sys.exit(main())
