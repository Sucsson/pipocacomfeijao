import React from 'react';
import {Composition} from 'remotion';
import {Bilheteria} from './Bilheteria';
export const Root: React.FC = () => (
  <Composition id="Bilheteria" component={Bilheteria} durationInFrames={180} fps={30} width={1080} height={1920}/>
);
