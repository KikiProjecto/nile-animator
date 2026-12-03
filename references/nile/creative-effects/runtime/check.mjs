import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
import {readdir} from 'node:fs/promises';
import rough from 'roughjs';
import {animate} from 'animejs';
import {gsap} from 'gsap';
import Zdog from 'zdog';
import * as THREE from 'three';
import {ParticleSystem, BatchedRenderer, ConstantValue, ConstantColor, PointEmitter, RenderMode} from 'three.quarks';
import {createFrame, createFx, composite} from '../sources/patch-gg--pixelfx/src/core/index.js';
import * as campfire from '../sources/patch-gg--pixelfx/src/fx/fire/campfire.js';

const require = createRequire(import.meta.url);
const results = {};
const shape = rough.generator().rectangle(10, 10, 80, 50, {seed: 73, fill: '#c2410c'});
assert.deepEqual(shape, rough.generator().rectangle(10, 10, 80, 50, {seed: 73, fill: '#c2410c'}));
assert.ok(shape.sets.length > 0);
results.roughjs = 'seeded drawing operations repeat exactly';

const target = {x: 0};
const animation = animate(target, {x: [0, 100], duration: 1000, ease: 'linear', autoplay: false});
animation.seek(500);
assert.ok(Math.abs(target.x - 50) < 0.01);
animation.seek(0);
assert.equal(target.x, 0);
animation.cancel();
results.animejs = 'paused seek to midpoint and back';

const moving = {x: 0};
const timeline = gsap.timeline({paused: true}).to(moving, {x: 100, duration: 1, ease: 'none'});
timeline.seek(0.5);
assert.equal(moving.x, 50);
timeline.seek(0);
assert.equal(moving.x, 0);
timeline.kill();
gsap.ticker.sleep();
results.gsap = 'paused timeline forward and reverse seeks';

const anchor = new Zdog.Anchor();
new Zdog.Shape({addTo: anchor, path: [{x: -20}, {x: 20}], stroke: 8});
anchor.updateGraph();
assert.equal(anchor.children.length, 1);
results.zdog = 'illustration scene graph updated; raster capture separate';

const renderer = new BatchedRenderer();
const system = new ParticleSystem({duration: 2, looping: false,
  startLife: new ConstantValue(2), startSpeed: new ConstantValue(1),
  startSize: new ConstantValue(0.1), startColor: new ConstantColor(new THREE.Vector4(1, 1, 1, 1)),
  maxParticle: 100, emissionOverTime: new ConstantValue(30), shape: new PointEmitter(),
  material: new THREE.MeshBasicMaterial(), renderMode: RenderMode.BillBoard});
const scene = new THREE.Scene();
scene.add(renderer, system.emitter);
renderer.addSystem(system);
scene.updateMatrixWorld(true);
for (let frame = 0; frame < 30; frame++) renderer.update(1 / 60);
assert.ok(system.particleNum > 0);
results['three.quarks'] = {particles_after_30_fixed_steps: system.particleNum,
  limit: 'CPU simulation only; GPU, reset and seeded replay need project proof'};
system.dispose();

const effectFolder = new URL('../sources/patch-gg--pixelfx/src/fx/', import.meta.url);
let effects = 0;
for (const category of await readdir(effectFolder, {withFileTypes: true})) {
  if (!category.isDirectory()) continue;
  const folder = new URL(category.name + '/', effectFolder);
  for (const filename of await readdir(folder)) {
    if (!filename.endsWith('.js') || filename.startsWith('_')) continue;
    const module = await import(new URL(filename, folder));
    assert.ok(module.meta?.name, `Missing effect metadata: ${category.name}/${filename}`);
    effects++;
  }
}
function pixelsAt(seconds) {
  const frame = createFrame(128, 128);
  const effect = createFx(campfire, {x: 64, y: 112, seed: 73});
  for (let step = 0; step < Math.round(seconds * 30); step++) effect.update(1 / 30);
  effect.draw(frame, 'back');
  effect.draw(frame, 'front');
  const pixels = new Uint8ClampedArray(128 * 128 * 4);
  composite(frame, pixels, [24, 24, 24]);
  return createHash('sha256').update(pixels).digest('hex');
}
const first = pixelsAt(0.2), middle = pixelsAt(0.6);
assert.notEqual(first, middle);
assert.equal(pixelsAt(0.2), first);
results.pixelfx = {imported_effects: effects, seeded_replay: true, motion: true};

for (const name of ['p5', 'lottie-web']) {
  results[name] = {entrypoint: require.resolve(name), limit: 'DOM execution checked separately'};
}
console.log(JSON.stringify({ok: true, checks: results}, null, 2));
