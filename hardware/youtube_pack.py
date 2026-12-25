"""Title, description and tags ready to paste into YouTube.

Lives in its own file because building it inside a shell heredoc kept
turning the backslash-n escapes into real newlines and breaking the string.
Written directly, it is just text.

THE RULE THAT MAKES CHAPTERS WORK
    YouTube only draws chapter markers on the scrubber when the description
    contains at least three timestamps, in order, and the FIRST one is
    exactly 0:00. Miss any of those and it silently shows no chapters at
    all - no error, nothing. So chapter one is forced to 0:00 even when the
    film opens on a title card a second before it.
"""

TITLE = 'NeoDen YY1 to ESP-FLY - the complete build, step by step'
ORG = 'Delia Distributing Inc.'

TAGS = ('NeoDen YY1, pick and place, SMT, PCB assembly, solder paste, '
        'reflow, ESP32, flight controller, drone, electronics '
        'manufacturing, SMD, stencil, tutorial, step by step')

SETTINGS = """UPLOAD SETTINGS

  Visibility    Unlisted   (anyone with the link, not searchable)
  Audience      NOT made for kids
  Category      Science & Technology

Chapters appear by themselves once the description is pasted in: the list
starts at 0:00 and runs in order, which is what YouTube requires. If you
edit the description later, keep 0:00 first or the chapters vanish.

BEFORE YOU UPLOAD
  This video shows serial 249's own calibration values and the drone's
  default wifi password. Fine for a customer or a partner. If it is going
  wider, cut those steps first and re-render.
"""


def youtube_pack(idx, title=TITLE):
    ch = idx.get('chapters', [])
    lines = []
    for i, c in enumerate(ch):
        t = 0 if i == 0 else int(c['start'])
        lines.append('%d:%02d %s' % (t // 60, t % 60, c['title']))

    steps = sum(1 for s in idx.get('scenes', []) if s.get('type') == 'step')
    mins = round(idx.get('master_duration', 0) / 60)

    body = []
    body.append('Step by step, start to finish: setting up a NeoDen YY1 '
                'pick and place machine and using it to build an ESP-FLY '
                'flight controller board, through to first flight.')
    body.append('')
    body.append('Made to be followed with your hands on the machine. Every '
                'step says what to do and how to know it worked, with time '
                'built in to actually do it.')
    body.append('')
    if steps:
        body.append('%d steps. %d minutes.' % (steps, mins))
    else:
        body.append('%d minutes.' % mins)
    body.append('')
    body.append('Every claim about the machine is cited on screen to the '
                'NeoDen YY1 User Manual V1.0. Where the manual and our own '
                'bench pack disagree on pick height, both numbers are given '
                'and the difference is explained.')
    body.append('')
    body.append('CHAPTERS')
    body.extend(lines)
    body.append('')
    body.append(ORG)

    out = []
    out.append('TITLE')
    out.append(title)
    out.append('')
    out.append('')
    out.append('DESCRIPTION')
    out.extend(body)
    out.append('')
    out.append('')
    out.append('TAGS')
    out.append(TAGS)
    out.append('')
    out.append('')
    out.append(SETTINGS)
    return '\n'.join(out)
