"""Machine chapters: setting up the NeoDen YY1 itself, before any ESP-FLY.

Scope
-----
`make_benchpack.py` teaches THIS BOARD on this machine. This module teaches
THE MACHINE, and it comes first: an operator who has never run a YY1 cannot
act on sheet one of the bench pack.

Source of authority
-------------------
The NeoDen YY1 User Manual V1.0, 37 pages, at
    C:\\Users\\willa\\YY1_Tools\\manual\\YY1_User_Manual.pdf
rendered to media/manual/p01..p37.png and with its figures extracted to
media/manual/fig/ by tools in this folder.

Every machine claim below carries a `cite` naming the manual section it came
from. The cite is not decoration: it is rendered onto the frame, it goes into
the search index for next week, and it is what lets a future operator check
the film against the book rather than trusting the film.

Where the pack and the manual disagree, BOTH are stated. There is no such
place today. There was one - the pack added a 0.25 mm standoff to every pick
height, on the strength of the manual's "just above the surface" wording -
and it is gone. NeoDen's service department answered that question directly
on 7 December 2026: the nozzle should touch the part, or press down a little,
and there is no intended gap. Where a claim rests on that answer rather than
on the manual, the cite says so.

A note on screen labels
-----------------------
The manual's prose and the manual's screenshots do not always agree. The
prose says "PEEL L/PEEL R", "VIBRATOR" and "FEEDER NEEDLE"; the screen says
PEELER L, STICK FEEDER and NEEDLE. The operator is looking at the glass, not
the prose, so the glass wins in narration.

Borrowed numbers
----------------
Every value on a manual screenshot belongs to the machine NeoDen filmed. The
manual's Manual Test page reads Logical Coordinate 180.00 / 320.00; serial
249 reads 69.53 / 81.65. Those are struck through in red, same rule as the
bench pack film.
"""
import os

HW = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HW, 'media', 'manual', 'fig')
PHOTO = os.path.join(HW, 'media', 'photos')
FRAME = os.path.join(HW, 'media', 'frames')

MANUAL = 'NeoDen YY1 User Manual V1.0'

# Real operating footage, stored with the project rather than in a scratchpad
# that a reboot empties. No author metadata was saved with the download, so
# the credit carries the video id, which is checkable, instead of a title
# that would be guessed.
VID = os.path.join(HW, 'media', 'vid', 'source')
UNBOX = os.path.join(VID, '84pPwwR5BEM.mp4')
FEEDSET = os.path.join(VID, '1Hiv1JubgkA.mp4')
SRC_UNBOX = 'frame: YouTube 84pPwwR5BEM, YY1 unpacking and setup'
SRC_FEED = 'frame: YouTube 1Hiv1JubgkA, YY1 feeder settings'
SRC_PH = 'frame: Mia Chen, "NeoDen YY1 Pick height Setting", YouTube'


def fig(name):
    return os.path.join(FIG, name)


def photo(name):
    return os.path.join(PHOTO, name)


# =====================================================================
# m01  The machine in front of you
# =====================================================================
M01 = {
    'id': 'm01',
    'title': 'Machine 1 - What you are looking at',
    'steps': [
        {
            'id': 'm01_01', 'kind': 'shot',
            'kicker': 'Machine 1', 'title': 'Two heads, one SD card',
            'img': fig('p06_x48.jpeg'),
            'source': MANUAL + ', fig. 2',
            'anns': [
                ('steps', ([
                    '2 placement heads, 2 nozzles each',
                    'plus 2 at the station = 4 types per run',
                    'Feeders 1-52 tape, 53-80 flex, 81-99 bulk',
                    'Programmed from the SD card',
                ],), {}),
            ],
            'cite': 'Manual 3.4, 4.5.2',
            'narration': (
                "Before any ESP-FLY, the machine. The YY1 is a desktop pick "
                "and place with two placement heads. The head carries two "
                "nozzles and the change station holds two more, so one "
                "uninterrupted run can use four different nozzle types. It "
                "is programmed from the SD card."),
        },
        {
            'id': 'm01_02', 'kind': 'shot',
            'kicker': 'Machine 1', 'title': 'The worktable, left to right',
            # NOT the embedded figure: that image carries CHINESE
            # captions baked in. The page render has the manual's own
            # English text drawn over the same photo, so crop that.
            'img': os.path.join(FIG, 'p24_worktable_en.png'),
            'source': MANUAL + ', fig. 4',
            'cite': 'Manual 4',
            # The callouts on this figure are labelled in CHINESE. The
            # panel is their English translation, in the manual's own
            # numbering, so nothing on screen is left unreadable.
            'anns': [
                ('steps', ([
                    '1 Camera     2 Strip feeder tray',
                    '3 Bulk feeder tray   4 Nozzle change station',
                    '5 Tape feeder     6 Trash tray',
                    '7 Positioning strip   8 Stick feeder',
                ],), {}),
            ],
            'narration': (
                "This is the worktable as the manual draws it. Eight things "
                "on it, and you will touch six of them on every run. Down "
                "the left and right sides, the tape feeders. Front left, the "
                "camera and the nozzle change station. In the middle, where "
                "the board goes, the positioning strip it registers against. "
                "And the trash tray, which takes any part the vacuum drops "
                "or the camera rejects."),
        },
        {
            'id': 'm01_03', 'kind': 'shot',
            'kicker': 'Machine 1', 'title': 'The eight parts, close up',
            # NOT p24_x113 - that xref is the PCB fixing-methods pair, which
            # carries Chinese captions and has nothing to do with the eight
            # parts. Picked by file size instead of by looking, and it
            # shipped. Cropped from the page render instead.
            'img': os.path.join(FIG, 'p24_eight_parts.png'),
            'source': MANUAL + ', fig. 4 detail',
            'cite': 'Manual 4',
            'narration': (
                "The same eight, close up, in the manual's own order. "
                "Camera. Strip feeder tray. Bulk feeder tray. Nozzle change "
                "station. Tape feeder. Trash tray. Positioning strip. Stick "
                "feeder. Learn these names now, because the manual and the "
                "screen both use them and they are not always the words you "
                "would pick yourself."),
        },
        {
            'id': 'm01_03b', 'kind': 'live',
            'kicker': 'Machine 1', 'title': 'The deck, running',
            'vid': UNBOX, 'start': 6.0, 'avail': 13.0,
            'source': SRC_UNBOX,
            'cite': 'Operating footage',
            'narration': (
                "And this is the same deck with a board actually on it. "
                "Feeders down the sides, board in the middle, and the space "
                "the gantry needs above all of it. Nothing may sit in that "
                "space. Not a reel, not a tool, not your hand."),
        },
        {
            'id': 'm01_04', 'kind': 'shot',
            'kicker': 'Machine 1', 'title': 'Your machine, serial 249',
            'img': photo('NeoDen_YY1_deck_prepower.jpg'),
            'source': 'Delia Distributing, serial 249',
            'cite': 'Photograph of the actual machine',
            'narration': (
                "And this is yours. Same machine, same layout, photographed "
                "on your bench before power up. Everywhere this film shows "
                "you a manual page, it is showing you the general case. "
                "Where it shows you this machine, the numbers are yours."),
        },
        {
            'id': 'm01_05', 'kind': 'check',
            'kicker': 'Machine 1', 'title': 'Before you press power',
            'items': [
                'No direct sunlight on the machine',
                'Deck clear, nothing under the gantry',
                'X and Y rails clean and dry, no fingerprints',
                'Nozzles clean, no paste on the tips',
                '!Acrylic cover down before any mount run',
            ],
            'note': 'Manual: cautions 1 to 5',
            'cite': 'Manual, Cautions',
            'narration': (
                "Five things before you press power, and they are the "
                "manual's own cautions rather than mine. No direct sunlight, "
                "because it blinds the camera and the camera is how this "
                "machine knows anything. Deck clear under the gantry. The X "
                "and Y rails clean and dry, because the manual is blunt "
                "about rust. Nozzles clean, no solder paste on the tips. And "
                "the acrylic cover down before any mount run."),
        },
        {
            'id': 'm01_06', 'kind': 'live',
            'kicker': 'Machine 1', 'title': 'Cover down, then power',
            'vid': UNBOX, 'start': 155.0, 'avail': 14.0,
            'source': SRC_UNBOX,
            'cite': 'Manual 4.8  |  Operating footage',
            'narration': (
                "The acrylic cover is magnetic, so it lifts straight off for "
                "bench work and drops back on without a catch or a screw. "
                "Put it down before any mount run. Then power on, and let "
                "the machine finish initializing before you touch anything. "
                "It is finding its own home position, and interrupting that "
                "is how you lose your origin."),
        },
    ],
}

# =====================================================================
# m02  The file and the card
# =====================================================================
M02 = {
    'id': 'm02',
    'title': 'Machine 2 - The file and the card',
    'steps': [
        {
            'id': 'm02_01', 'kind': 'card',
            'kicker': 'Machine 2', 'title': 'The rules the CSV must obey',
            'big': 'Origin: lower left',
            'lines': ['No negative coordinates',
                      'Angle between -180 and 180',
                      'Do not change the column format'],
            'tone': 1,
            'cite': 'Manual 2, items 2 and 9',
            'narration': (
                "The machine takes a CSV off the card, and it is fussy in "
                "three specific ways. Set the origin to the lower left "
                "corner before you export. For a bottom layer file it is the "
                "lower right instead. No negative coordinates anywhere, the "
                "machine will not take them. And angles run from minus one "
                "eighty to one eighty. You may delete rows you do not want, "
                "like through-hole parts, but you may not change the column "
                "format. Change the format and the machine rejects the file "
                "rather than mis-reading it, which is the good outcome."),
        },
        {
            'id': 'm02_01b', 'kind': 'live',
            'kicker': 'Machine 2', 'title': 'The slot, and the only way in',
            'vid': UNBOX, 'start': 185.0, 'avail': 12.0,
            'source': SRC_UNBOX,
            'cite': 'Operating footage',
            'narration': (
                "Here is the slot, on the right hand side under the screen, "
                "marked SD card. The power button sits just below it."),
        },
        {
            'id': 'm02_02', 'kind': 'shot',
            'kicker': 'Machine 2', 'title': 'Home, and the file list',
            'img': fig('p09_x58.jpeg'),
            'source': MANUAL + ', fig. YY1-01',
            'cite': 'Manual 3.1',
            'narration': (
                "This is home. Files on the card fill the left side. Three "
                "buttons on the right take you to Manual Test, Feeder "
                "Settings and Parameters, and you will live in those three. "
                "If the card is not seated, the file list is empty and the "
                "Add New button does nothing. That is the first thing to "
                "check when the screen looks wrong, and it is almost always "
                "the card."),
        },
        {
            'id': 'm02_03', 'kind': 'check',
            'kicker': 'Machine 2', 'title': 'Getting the ESP-FLY file on',
            'items': [
                'Export from EDA with origin at lower left',
                'Open the CSV and delete through-hole rows',
                'Copy to the SD card, card into the slot',
                'Confirm the file appears in the list on Home',
                '!If it errors on load, the format is wrong, not the machine',
            ],
            'cite': 'Manual 2',
            'narration': (
                "So the sequence for the ESP-FLY file. Export with the "
                "origin at the lower left. Open the CSV on the computer and "
                "take out the rows the machine cannot place. Copy it to the "
                "card, card into the slot, and check it appears on Home. If "
                "it throws an error on load, that is the format or an "
                "unsupported export, not a fault. The machine converts a "
                "correct file automatically and says nothing."),
        },
    ],
}

# =====================================================================
# m03  Manual Test
# =====================================================================
M03 = {
    'id': 'm03',
    'title': 'Machine 3 - Manual Test, the screen everything depends on',
    'steps': [
        {
            'id': 'm03_01', 'kind': 'shot',
            'kicker': 'Machine 3', 'title': 'Two numbers, different jobs',
            'img': fig('p14_x77.jpeg'),
            'source': MANUAL + ', fig. 3.3',
            'cite': 'Manual 3.3, item 8',
            'anns': [
                # Logical Coordinate, top right - the filmed machine's values
                # show serial 249's own value rather than scribbling
                # out the one in the figure
                ('mark', (0.585, 0.045, 0.395, 0.075, 1),
                 {'strike': 'Yours reads 69.53 / 81.65'}),
                # Head 1 Z reading
                ('mark', (0.465, 0.115, 0.105, 0.075, 2), {}),
                # jog pad
                ('mark', (0.605, 0.175, 0.330, 0.590, 3), {}),
            ],
            'narration': (
                "Manual Test is the most important screen on this machine, "
                "because two of the numbers you will need all day live here "
                "and nowhere else. Top right, Logical Coordinate. That is "
                "where the head actually is, and it is how you teach the "
                "board origin. Beside head one, a millimetre reading. That "
                "is how far the nozzle has dropped, and it is how you set "
                "pick height. They sit inches apart and they do completely "
                "different jobs. The coordinates shown here belong to the "
                "machine NeoDen photographed, not to yours."),
        },
        {
            'id': 'm03_02', 'kind': 'table',
            'kicker': 'Machine 3', 'title': 'What each button proves',
            'head': ['Button', 'Proves'],
            'rows': [
                ['AIR VALVE 1 / 2', 'Valves switch. Pump on first'],
                ['PEELER L / R', 'Peeling gadgets turn'],
                ['NEEDLE', 'Feeder needle drops and springs back'],
                ['VACUUM PUMP', 'Pump runs'],
                ['STICK FEEDER', 'Vibrator feeds'],
                ['UP / DOWN-LOOKING', 'Both cameras photograph'],
                ['HEAD 1 / 2', 'Nozzles rise, fall and rotate'],
            ],
            'note': 'Open the vacuum pump before testing the air valves',
            'cite': 'Manual 3.3, items 1 to 7',
            'narration': (
                "Every button on the left proves one module works. Air valve "
                "one and two, and the manual is specific that you open the "
                "vacuum pump before you test them or you learn nothing. "
                "Peeler left and right. Needle, which should drop and spring "
                "back cleanly. Vacuum pump. Stick feeder, which vibrates. "
                "Both cameras, which photograph to the screen. And head one "
                "and head two, up, down, clockwise and anticlockwise. Run "
                "this list after any move or any service and you will find a "
                "dead module in two minutes instead of halfway through a "
                "board."),
        },
    ],
}

# =====================================================================
# m04  Parameters
# =====================================================================
M04 = {
    'id': 'm04',
    'title': 'Machine 4 - Parameters, and the password',
    'steps': [
        {
            'id': 'm04_01', 'kind': 'shot',
            'kicker': 'Machine 4', 'title': 'The page that can break the machine',
            'img': fig('p18_x90.jpeg'),
            'source': MANUAL + ', fig. 3.5.1',
            'cite': 'Manual 3.5, 3.5.1',
            'narration': (
                "Parameters is behind a password, and the password is just "
                "the machine's year version. A twenty twenty two machine "
                "takes two zero two two. It is not security, it is there to "
                "stop you opening this page by accident, and the manual says "
                "so. The warning at the top of the page is real though. A "
                "wrong value here does not throw an error, it quietly makes "
                "every board worse."),
        },
        {
            'id': 'm04_02', 'kind': 'table',
            'kicker': 'Machine 4', 'title': 'The seven values, and what they do',
            'head': ['Parameter', 'Meaning', 'Guide'],
            'rows': [
                ['Global speed', 'Overall mount speed', '70% default'],
                ['Needle speed', 'Feeder needle only', '90% is fine'],
                ['Camera threshold', 'White / black cutoff', 'Most important'],
                ['PCB origin', 'Lower left of board', 'From Manual Test'],
                ['Nozzle height datum', 'Base drop depth', 'From Manual Test'],
                ['Photograph delay', 'Settle before photo', 'Raise if blurred'],
                ['Pick / place delay', 'Wait before each', 'Raise for accuracy'],
            ],
            'note': 'Camera threshold is the one the manual calls most important',
            'cite': 'Manual 3.5.1, items 1 to 7',
            'narration': (
                "Seven values. Global speed, default seventy percent, and "
                "the manual warns that pushing it brings movement noise. "
                "Needle speed. The manual says keep it below ninety, but "
                "NeoDen have confirmed in writing that ninety itself is "
                "acceptable, and ninety is what your machine is already set "
                "to. Leave it. Camera threshold, "
                "which the manual calls one of the most important parameters "
                "on the machine, because it decides what counts as white "
                "when the image is made binary. PCB origin and nozzle height "
                "datum, both of which you read off Manual Test. And the two "
                "delays, photograph and pick and place, which you raise when "
                "accuracy matters more than speed."),
        },
        {
            # A number with no picture of where it lives teaches nothing you
            # can act on, so this sits on the real Parameters screen.
            'id': 'm04_03', 'kind': 'shot',
            'kicker': 'Machine 4', 'title': 'Serial 249, as found',
            'img': os.path.join(FRAME, 'ph_04_parameters.jpg'),
            'source': 'Delia Distributing, serial 249',
            'anns': [
                ('steps', ([
                    'PCB origin  69.53 / 81.65',
                    'Nozzle height datum  20.00',
                    'Nozzle station  35.85 / 7.17',
                    'Password  2022',
                ],), {}),
            ],
            'cite': 'Measured on serial 249',
            'narration': (
                "And these are yours, as found. Origin sixty nine point five "
                "three, eighty one point six five. Nozzle height datum "
                "twenty. Nozzle station thirty five point eight five, seven "
                "point one seven. Password two zero two two. Write them "
                "somewhere that is not this machine before you change a "
                "single value, because the one thing worse than a wrong "
                "parameter is a wrong parameter you cannot undo."),
        },
    ],
}

# =====================================================================
# m05  Calibration
# =====================================================================
M05 = {
    'id': 'm05',
    'title': 'Machine 5 - The five calibrations, in order',
    'steps': [
        {
            'id': 'm05_01', 'kind': 'check',
            'kicker': 'Machine 5', 'title': 'Order is not a preference',
            'items': [
                'Head and needle calibration',
                'Up-looking camera calibration',
                'Nozzle station position',
                'Pick height, per feeder',
                'Place height, over a bare board',
            ],
            'note': 'Each one assumes the one above it is already true',
            'cite': 'Manual 3.5.2, 3.5.3',
            'narration': (
                "Five calibrations and the order is not a preference. Head "
                "and needle first. Then the up-looking camera. Then the "
                "nozzle station. Then pick height, feeder by feeder. Then "
                "place height over a bare board. Each one assumes the one "
                "above it is already true, so doing them out of order means "
                "calibrating against something that is still wrong."),
        },
        {
            'id': 'm05_02', 'kind': 'shot',
            'kicker': 'Machine 5', 'title': 'Head and needle, on black paper',
            'img': fig('p19_x94.jpeg'),
            'source': MANUAL + ', fig. 3.5.2',
            'cite': 'Manual 3.5.2',
            'narration': (
                "Head and needle calibration runs from the Parameters page "
                "and it walks you through on screen. There is a small bag of "
                "black paper in the accessory box for this, and its only job "
                "is to take a visible mark. If you have lost it, the manual "
                "says any paper that leaves a trail will do. Follow the "
                "on-screen steps to the end. Stopping halfway leaves the "
                "machine part calibrated, which is worse than not starting."),
        },
        {
            'id': 'm05_03', 'kind': 'shot',
            'kicker': 'Machine 5', 'title': 'Up-looking camera',
            'img': fig('p21_x101.jpeg'),
            'source': MANUAL + ', fig. 3.5.3',
            'cite': 'Manual 3.5.3',
            'narration': (
                "The up-looking camera is what checks a part after it is "
                "picked and before it is placed, so its centre has to be "
                "true. This calibration finds that centre. Same pattern as "
                "the last one, guided on screen, step by step, to the end."),
        },
    ],
}

# =====================================================================
# m06  Nozzles
# =====================================================================
M06 = {
    'id': 'm06',
    'title': 'Machine 6 - Nozzles',
    'steps': [
        {
            'id': 'm06_01', 'kind': 'table',
            'kicker': 'Machine 6', 'title': 'Nozzle by smallest part it suits',
            'head': ['Model', 'Outer', 'Suits'],
            'rows': [
                ['CN030', '0.6 mm', '0201'],
                ['CN040', '0.8 mm', '0402, optimal'],
                ['CN065', '1.0 mm', '0402, 0603'],
                ['CN100', '1.8 mm', '0805, 1206, 1210, diodes'],
                ['CN140', '2.0 mm', '1206 to 2010, SOT23'],
                ['CN220', '3.6 mm', 'SOP ICs, SOT89, SOT223'],
                ['CN400', '5.0 mm', 'ICs 5 to 12 mm'],
                ['CN750', '9.0 mm', 'ICs over 12 mm'],
            ],
            'note': 'Manual table 1-2',
            'cite': 'Manual 4.5.1, tables 1-1 and 1-2',
            'narration': (
                "Nozzle choice is a table, not a judgement. CN zero three "
                "zero for oh two oh one. CN zero four zero for oh four oh "
                "two, which the manual calls optimal. CN zero six five "
                "covers oh four oh two and oh six oh three. CN one hundred "
                "for oh eight oh five, twelve oh six and diodes. CN one four "
                "zero up to twenty ten and SOT twenty three. CN two two zero "
                "for SOP packages. CN four hundred for ICs five to twelve "
                "millimetres, and CN seven fifty above that. Pick by the "
                "smallest part the nozzle has to lift, not the largest."),
        },
        {
            'id': 'm06_01b', 'kind': 'shot',
            'kicker': 'Machine 6', 'title': 'What those model numbers look like',
            'img': os.path.join(FIG, 'p28_nozzle_models.png'),
            'source': MANUAL + ', table 1-1',
            'cite': 'Manual 4.5.1, table 1-1',
            'narration': (
                "And here they are, so the model numbers mean something you "
                "can hold. Left to right, smallest to largest, CN zero three "
                "zero through CN seven fifty. The tip is what changes. The "
                "body and the spring are the same, which is why they all fit "
                "the same head and why it is easy to fit the wrong one "
                "without noticing."),
        },
        {
            'id': 'm06_02', 'kind': 'shot',
            'kicker': 'Machine 6', 'title': 'The change station, and the trap',
            'img': fig('p30_x182.jpeg'),
            'source': MANUAL + ', fig. 4.5.2',
            'cite': 'Manual 4.5.2, items 1 to 4',
            'anns': [
                ('note', ('Leave the destination slot EMPTY '
                          'or you break a nozzle',), {}),
            ],
            'narration': (
                "The change station sits front left and holds two nozzles, "
                "which with the two on the head is four types in one "
                "uninterrupted run. Setting it up, you tell the machine four "
                "things. Before which component to change. Which head. Where "
                "to put the nozzle it is taking off. And which one to pick "
                "up. The trap is the third of those. If the slot you are "
                "putting a nozzle into is not empty, the head drives a "
                "nozzle into a nozzle and you break both. And if you change "
                "more than once in a file, check every change, because the "
                "next nozzle goes into the slot the previous one just left."),
        },
    ],
}

# =====================================================================
# m07  Feeders and pick height
# =====================================================================
M07 = {
    'id': 'm07',
    'title': 'Machine 7 - Feeders, and the pick height rule',
    'steps': [
        {
            # Feeder numbers mean nothing as digits on a card. Shown against
            # the real lanes they are numbers you can walk up and count.
            'id': 'm07_01', 'kind': 'shot',
            'kicker': 'Machine 7', 'title': 'The numbers are fixed',
            'img': photo('NeoDen_YY1_deck_feeders.jpg'),
            'source': 'Delia Distributing, serial 249',
            'anns': [
                ('steps', ([
                    '1 to 52    tape reel feeders, these lanes',
                    '53 to 80   flexible: vibration, tray, strip',
                    '81 to 99   bulk',
                    'ESP-FLY runs entirely in the first block',
                ],), {}),
            ],
            'cite': 'Manual 3.4.1, 3.4.2, 3.4.3',
            'narration': (
                "Feeder numbers are fixed by type and you cannot move them. "
                "One to fifty two are tape reel feeders. Fifty three to "
                "eighty are flexible, which covers the vibration feeder, IC "
                "trays and strip feeders. Eighty one to ninety nine are "
                "bulk. The ESP-FLY runs on tape, so every feeder you touch "
                "is in the first block."),
        },
        {
            'id': 'm07_02', 'kind': 'shot',
            'kicker': 'Machine 7', 'title': 'Set a tape feeder in this order',
            'img': fig('p15_x80.jpeg'),
            'source': MANUAL + ', fig. 3.4.1',
            'cite': 'Manual 3.4.1, item 1',
            'anns': [
                ('steps', ([
                    'Needle position first',
                    'Then Pick test',
                    'Then Pick position',
                ],), {}),
            ],
            'narration': (
                "Three steps to set a tape feeder and the manual is "
                "insistent about the order. Needle position first. Then pick "
                "test. Then pick position. The reason is that tapes differ "
                "in material and thickness, so the holes sit differently, "
                "and once the needle has actually advanced the tape the part "
                "is no longer where it was. Set the pick position before you "
                "have fed a part and you are aiming at where the part used "
                "to be. Pick test only simulates, by the way. The nozzle "
                "does not lift the part."),
        },
        {
            'id': 'm07_03', 'kind': 'shot',
            'kicker': 'Machine 7', 'title': 'Pick height: datum minus reading, no gap',
            'img': os.path.join(FRAME, 'ph_01_nozzle_touch.jpg'),
            'source': SRC_PH,
            'anns': [
                ('steps', ([
                    'Jog down until the nozzle touches the part',
                    'Read the drop distance',
                    '20.0 datum, 20.5 read  ->  -0.5',
                    'Pick test, then trim the value',
                ],), {}),
            ],
            'cite': 'Manual 4.4 item 3  |  NeoDen service, 7 Dec 2026',
            'narration': (
                "Pick height. The manual's wording on this is ambiguous and "
                "we asked NeoDen directly, so what follows is their answer, "
                "not a reading of the manual. Manual Test, nozzle down in "
                "small steps until it touches the top of the part. Their "
                "words: let it just touch, or press down a little. There is "
                "no gap. An earlier version of your pack took a quarter "
                "millimetre off as a standoff, and that has been removed, "
                "because it was pushing every nozzle too deep into the part. "
                "Then read the drop distance, and the rule is datum minus "
                "reading. Datum twenty, reading twenty point five, set minus "
                "nought point five. "
                "The minus sign is not a rule, it is just the subtraction. "
                "NeoDen's own example reads fourteen point six off a tray and "
                "sets plus five point four. Under twenty is plus. Over "
                "twenty, minus. "
                "And this is a starting value. Run a pick test. If the nozzle "
                "rides high over the part, lower it and test again. The same "
                "method sets place height."),
        },
    ],
}

# =====================================================================
# m08  Maintenance
# =====================================================================
M08 = {
    'id': 'm08',
    'title': 'Machine 8 - Keeping it running',
    'steps': [
        {
            'id': 'm08_01', 'kind': 'card',
            'kicker': 'Machine 8', 'title': 'Eyes, ears, hands',
            'big': 'Watch. Listen. Fix.',
            'lines': ['Eyes: peeler stopped, tape torn, placement drifting',
                      'Ears: a new noise from head, feeder or scissors',
                      'Hands: stop and fix it, do not finish the board'],
            'cite': 'Manual 5.4',
            'narration': (
                "The manual's maintenance section asks for three kinds of "
                "attention and they are worth repeating exactly. Eyes. Watch "
                "for the peeler stopping, tape tearing, placement drifting "
                "off. Ears. Listen for a sound that was not there yesterday, "
                "from the head, from a missing component, from the feeder or "
                "the scissors. Hands. When you notice something, stop and "
                "deal with it. Finishing the board first is how one bad "
                "placement becomes forty."),
        },
        {
            'id': 'm08_01b', 'kind': 'shot',
            'kicker': 'Machine 8', 'title': 'Where the 2.5 newton ring lives',
            'img': os.path.join(FIG, 'p35_damping.png'),
            'source': MANUAL + ', fig. 5.1, 5.2',
            'cite': 'Manual 5.1, 5.2',
            'narration': (
                "Two screws out and the damping wheel comes away in "
                "sequence. The ring inside it is what sets peeling torque. "
                "Standard is two point five newtons. A one point five ring "
                "reduces it, two rings together increase it, and the manual "
                "is clear that you only do this for unusual tape."),
        },
        {
            'id': 'm08_02', 'kind': 'table',
            'kicker': 'Machine 8', 'title': 'The three adjustments you may need',
            'head': ['Symptom', 'Adjustment'],
            'rows': [
                ['Tape not peeling cleanly', 'Peeling torque, damping ring'],
                ['Thick parts jamming', 'Loosen the feeder sheet metal'],
                ['Tape lifting in the lane', 'Bend sheet metal for more pressure'],
                ['Belt loose on X or Y', 'Fixing seat, or shorten the belt'],
                ['!Friction gone entirely', 'Damping piece worn out, replace it'],
            ],
            'note': 'Default damping ring is 2.5 N. 1.5 N reduces it, two rings raise it',
            'cite': 'Manual 5.1, 5.2, 5.3',
            'narration': (
                "And three adjustments you may actually need. Peeling "
                "torque, set by a damping ring in the damping wheel. The "
                "standard ring is two point five newtons. Swap to a one "
                "point five to reduce it, or fit two rings to increase it, "
                "and the manual says this is only for unusual tapes. The "
                "sheet metal over the lane, which you loosen for thick parts "
                "and bend for more grip on thin ones. And belt tension on X "
                "and Y, which has automatic preload springs and normally "
                "needs nothing. If friction has gone entirely, that is not "
                "an adjustment, that is a worn damping piece, and it gets "
                "replaced."),
        },
    ],
}

SHEETS = [M01, M02, M03, M04, M05, M06, M07, M08]


def audit():
    """Every machine step must cite the manual. Catches a claim added later
    without a source, which is the failure this whole module exists to
    prevent."""
    bad = []
    for sh in SHEETS:
        for st in sh['steps']:
            if not st.get('cite'):
                bad.append(st['id'])
    return bad


if __name__ == '__main__':
    miss = audit()
    n = sum(len(s['steps']) for s in SHEETS)
    print('%d machine chapters, %d steps' % (len(SHEETS), n))
    for sh in SHEETS:
        print('  %s  %-52s %d' % (sh['id'], sh['title'], len(sh['steps'])))
    print('uncited steps:', miss or 'none')
    for sh in SHEETS:
        for st in sh['steps']:
            p = st.get('img')
            if p and not os.path.exists(p):
                print('  MISSING ASSET', st['id'], p)
