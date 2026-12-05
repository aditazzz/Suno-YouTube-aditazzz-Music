import React from 'react';
import {Composition} from 'remotion';
import {AudioTwinCards} from './Cards';
import {AudioTwinWrapped, AudioTwinCover, AudioTwinThumbBase} from './CardsW';
// 30 fps, 218.8 s: the song. The studio's end card is appended after the render, not drawn here.
export const Root: React.FC = () => (<>
  <Composition id="AudioTwinCards" component={AudioTwinCards} durationInFrames={Math.round(218.8*30)} fps={30} width={1920} height={1080} />
  <Composition id="AudioTwinWrapped" component={AudioTwinWrapped} durationInFrames={Math.round(218.8*30)} fps={30} width={1080} height={1920} />
  <Composition id="AudioTwinCover" component={AudioTwinCover} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="AudioTwinThumbBase" component={AudioTwinThumbBase} durationInFrames={1} fps={30} width={1920} height={1080} />
</>);
