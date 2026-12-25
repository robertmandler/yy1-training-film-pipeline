import React from 'react';
import {OffthreadVideo, staticFile} from 'remotion';
import {Chrome} from '../Chrome';
import {W, CONTENT_H, BAR_H} from '../theme';

// Real footage, muted, fitted into the content area with the chrome on top.
// Cropped top-aligned: borrowed footage carries burnt-in captions along the
// bottom edge and a centred crop leaves them peeking above our subtitle band.
export const Clip = ({kicker, title, source, illustration, cite, src,
                      startFrom, durationInFrames, fps = 30}) => (
  <div style={{position: 'absolute', inset: 0, background: '#14171b',
               overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: BAR_H, width: W,
                 height: CONTENT_H, overflow: 'hidden'}}>
      <OffthreadVideo src={staticFile(src)} startFrom={startFrom || 0}
        muted style={{width: W, position: 'absolute', left: 0, top: 0}} />
    </div>
    <Chrome kicker={kicker} title={title} source={source} cite={cite}
            illustration={illustration}
            durationInFrames={durationInFrames} fps={fps} />
  </div>
);
