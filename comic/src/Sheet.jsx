import React from 'react';
import {AbsoluteFill, Sequence, Audio, staticFile, useCurrentFrame,
        interpolate} from 'remotion';
import {Checklist} from './scenes/Checklist';
import {Shot} from './scenes/Shot';
import {Table} from './scenes/Table';
import {Statement} from './scenes/Statement';
import {Clip} from './scenes/Clip';
import {Title} from './scenes/Title';
import {Step} from './scenes/Step';
import {ComicStep} from './scenes/ComicStep';
import {W, H, SAFE, FONT, FPS, PAPER, INK, DISPLAY} from './theme';

const SCENES = {checklist: Checklist, shot: Shot, table: Table,
                statement: Statement, clip: Clip, title: Title, step: Step,
                comicstep: ComicStep};

// Subtitles are drawn, not burnt in by ffmpeg, so they can be restyled
// without re-encoding and never fight the reserved bottom band.
const Subtitles = ({cues}) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const cue = cues.find((c) => t >= c.a && t < c.b);
  if (!cue) return null;
  const fade = Math.min(1, (t - cue.a) / 0.12);
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, bottom: 18, height: SAFE - 26,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      padding: '0 120px', textAlign: 'center', opacity: fade,
    }}>
      {/* A comic caption box: cream stock, heavy ink rule, hard shadow.
          White-on-black belonged to film one's dark grade and would read
          as a foreign object on a newsprint page. */}
      <span style={{
        background: PAPER, color: INK, border: `4px solid ${INK}`,
        boxShadow: `7px 7px 0 ${INK}`,
        padding: '7px 26px 10px',
        font: `700 36px/1.2 ${FONT}`,
      }}>{cue.t}</span>
    </div>
  );
};

// Every scene is padded with a short silent tail (see build_film), so a
// scene can fade out through that pad and the next fade up without ever
// cutting across a word. Hard cuts between 58 scenes read as jumpy; a beat
// of darkness between them reads as a deliberate edit.
// 2026-12-09: lengthened. Robert asked for the transition most people
// expect, a fade out and a fade in, rather than what read to him as a long
// silence. The dip is now about nine tenths of a second end to end, which
// is a deliberate edit rather than a blink, and the ambient bed (see
// build_film.lay_bed) runs underneath it so the cut is never silent.
const OUT_F = Math.round(FPS * 0.52);
const IN_F = Math.round(FPS * 0.36);

const Fade = ({durationInFrames, children}) => {
  const f = useCurrentFrame();
  const up = interpolate(f, [0, IN_F], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const down = interpolate(f, [durationInFrames - OUT_F, durationInFrames],
    [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: Math.min(up, down)}}>
      {children}
    </AbsoluteFill>
  );
};


export const Sheet = ({spec}) => {
  let at = 0;
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {spec.scenes.map((sc, i) => {
        const from = at;
        at += sc.durationInFrames;
        const Comp = SCENES[sc.type];
        if (!Comp) return null;
        return (
          <Sequence key={i} from={from} durationInFrames={sc.durationInFrames}>
            {/* the picture fades; the narration does not, so a word is
                never clipped by a transition */}
            <Fade durationInFrames={sc.durationInFrames}>
              <Comp {...sc} fps={FPS} />
            </Fade>
            {sc.audio ? <Audio src={staticFile(sc.audio)} /> : null}
          </Sequence>
        );
      })}
      <Subtitles cues={spec.cues || []} />
    </AbsoluteFill>
  );
};
