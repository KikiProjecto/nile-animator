import React from 'react';
import { Composition } from 'remotion';
import { Explainer } from './Explainer';

const raw = Number(process.env.SHORT_VIDEO_DURATION ?? 45);
const seconds = Number.isFinite(raw) ? Math.min(55, Math.max(40, raw)) : 45;

export const RemotionRoot: React.FC = () => (
  <Composition
    id="OpenBotExplainer"
    component={Explainer}
    durationInFrames={Math.round(seconds * 30)}
    fps={30}
    width={1080}
    height={1920}
  />
);
