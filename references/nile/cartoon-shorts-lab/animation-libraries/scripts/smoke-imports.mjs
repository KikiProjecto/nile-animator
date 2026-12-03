import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const cases = [
  ['three', () => import('three')],
  ['@babylonjs/core', () => import('@babylonjs/core')],
  ['three-mesh-bvh', () => import('three-mesh-bvh')],
  ['@react-three/postprocessing', () => import('@react-three/postprocessing')],
  ['gl-react', () => import('gl-react')],
  ['motion', () => import('motion')],
  ['ola', () => import('ola')],
  ['shifty', () => import('shifty')],
  ['two.js', () => import('two.js')],
  ['gifenc', () => import('gifenc')],
  ['konva', () => import('konva')],
  ['proton-engine', () => import('proton-engine')],
  ['animejs', () => import('animejs')],
  ['tone', () => import('tone')],
  ['@ffmpeg/ffmpeg', () => import('@ffmpeg/ffmpeg')],
  ['@createjs/tweenjs browser entry', async () => require.resolve('@createjs/tweenjs')],
  ['LUME browser entry', async () => require.resolve('lume')],
  ['@ffmpeg/core entry', async () => require.resolve('@ffmpeg/core')],
  ['@motion-canvas/core entry', async () => require.resolve('@motion-canvas/core')],
  ['@motion-canvas/2d entry', async () => require.resolve('@motion-canvas/2d')],
];

const failed = [];
for (const [name, load] of cases) {
  try {
    await load();
    console.log(`PASS ${name}`);
  } catch (error) {
    failed.push(name);
    console.error(`FAIL ${name}: ${error.message}`);
  }
}
if (failed.length) process.exitCode = 1;
