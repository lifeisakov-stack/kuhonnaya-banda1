import React from 'react';
import { Composition } from 'remotion';
import { Video, totalFrames, FPS } from './Video';

export const Root: React.FC = () => (
  <Composition id="InternetGone" component={Video} durationInFrames={totalFrames} fps={FPS} width={1920} height={1080} />
);
