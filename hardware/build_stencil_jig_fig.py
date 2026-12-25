# build_stencil_jig_fig.py - render stencil_jig.scad for the film.
#
# This image existed with no script behind it: make_steps.py referenced
# stencil_jig_preview.png and nothing in the repo said how it was made, so the
# camera and the colours could not be reproduced. Written 2026-12-10 when the
# preview had to be re-rendered dark.
#
# COLOURSCHEME IS THE WHOLE POINT. OpenSCAD's default Cornfield puts the part
# on a cream ground, and a cream rectangle dropped into a dark 1080p frame
# reads as a slide pasted into the film - which is exactly what Robert
# objected to: "no slides or drawings if you can help it". Tomorrow Night's
# ground is near the film's INK (#0d1014) and its highlight is in the same
# orange family as the house ACCENT, so the render sits IN the frame instead
# of on top of it. Starnight also has a dark ground but highlights in cyan,
# which fights the palette.
#
# This is still a drawing, not a photograph. It is the best available until
# the jig is printed and can be photographed on the bench.
import os
import subprocess
import sys

HW = os.path.dirname(os.path.abspath(__file__))
OPENSCAD = r"C:\Program Files\OpenSCAD\openscad.exe"
SRC = os.path.join(HW, 'stencil_jig.scad')
OUT = os.path.join(HW, 'stencil_jig_preview.png')

# gimbal x,y,z then rot x,y,z then distance. Shallow enough to read the
# 1.2 mm pocket as a step, not a printed outline.
CAMERA = '0,0,0,55,0,25,260'
SIZE = '1400,1000'
SCHEME = 'Tomorrow Night'


def main():
    if not os.path.exists(OPENSCAD):
        raise SystemExit('openscad not found at %s' % OPENSCAD)
    cmd = [OPENSCAD, '-o', OUT, '--colorscheme', SCHEME,
           '--imgsize=' + SIZE, '--projection=p',
           '--camera=' + CAMERA, SRC]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if p.returncode != 0:
        sys.stdout.write(p.stdout.decode('utf-8', 'ignore'))
        raise SystemExit('openscad failed (%d)' % p.returncode)
    print('wrote %s  (%s, %s)' % (os.path.basename(OUT), SCHEME, SIZE))


if __name__ == '__main__':
    main()
