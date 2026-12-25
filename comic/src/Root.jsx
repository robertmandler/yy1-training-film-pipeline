import React from 'react';
import {Composition} from 'remotion';
import {Sheet} from './Sheet';
import {SPECS} from './specs';
import {W, H, FPS} from './theme';

// One composition per sheet. Duration is the sum of its scenes, which the
// Python side computes from the narration audio, so the picture is always
// exactly as long as the voice.
export const RemotionRoot = () => (
  <>
    {SPECS.map((spec) => (
      <Composition
        key={spec.id}
        id={spec.id}
        component={Sheet}
        durationInFrames={spec.scenes.reduce(
          (a, s) => a + s.durationInFrames, 0)}
        fps={FPS}
        width={W}
        height={H}
        defaultProps={{spec}}
      />
    ))}
  </>
);
