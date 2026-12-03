import lottie from 'lottie-web';
import * as THREE from 'three';
import {ParticleSystem, BatchedRenderer, ConstantValue, ConstantColor, PointEmitter, RenderMode} from 'three.quarks';

function check(condition, message) {
  if (!condition) throw new Error(message);
}

window.runChecks = async () => {
  const checks = {};
  let sample = 0;
  const sketch = await new Promise(resolve => {
    new window.p5(p => {
      p.setup = () => {p.createCanvas(240, 160); p.noLoop();};
      p.draw = () => {
        p.background('#eee8da'); p.fill('#b64e2c'); p.noStroke(); p.circle(40 + sample * 140, 80, 48);
        resolve(p);
      };
    }, document.querySelector('#p5'));
  });
  await sketch.redraw();
  const p5First = sketch.canvas.toDataURL();
  sample = 1;
  await sketch.redraw();
  check(sketch.canvas.toDataURL() !== p5First, 'p5 picture did not move');
  sample = 0;
  await sketch.redraw();
  check(sketch.canvas.toDataURL() === p5First, 'p5 reverse seek differs');
  checks.p5 = 'original canvas drawing, motion and exact reverse seek';

  const animation = lottie.loadAnimation({container: document.querySelector('#lottie'), renderer: 'svg',
    loop: false, autoplay: false, animationData: {v: '5.13.0', fr: 30, ip: 0, op: 60,
      w: 240, h: 160, nm: 'Original Nile technical circle', ddd: 0, assets: [], layers: [{
        ddd: 0, ind: 1, ty: 4, nm: 'Circle', sr: 1, ip: 0, op: 60, st: 0, bm: 0,
        ks: {o: {a: 0, k: 100}, r: {a: 0, k: 0}, a: {a: 0, k: [0, 0, 0]},
          s: {a: 0, k: [100, 100, 100]}, p: {a: 1, k: [
            {t: 0, s: [40, 80, 0], e: [180, 80, 0], i: {x: 1, y: 1}, o: {x: 0, y: 0}},
            {t: 59, s: [180, 80, 0]}]}},
        shapes: [{ty: 'el', p: {a: 0, k: [0, 0]}, s: {a: 0, k: [48, 48]}, nm: 'Ellipse'},
          {ty: 'fl', c: {a: 0, k: [0.1, 0.4, 0.35, 1]}, o: {a: 0, k: 100}, r: 1, nm: 'Fill'}]}]}});
  if (!animation.isLoaded) await new Promise(resolve => animation.addEventListener('DOMLoaded', resolve));
  animation.goToAndStop(0, true);
  const firstSvg = document.querySelector('#lottie').innerHTML;
  animation.goToAndStop(30, true);
  check(document.querySelector('#lottie').innerHTML !== firstSvg, 'Lottie picture did not move');
  animation.goToAndStop(0, true);
  check(document.querySelector('#lottie').innerHTML === firstSvg, 'Lottie reverse seek differs');
  checks.lottie = 'original SVG shape animation and exact reverse seek';

  const fx = window.SakugaFX;
  fx.paused = true;
  fx.burst(630, 200, {r: 40});
  fx.advance(1 / 30);
  check(document.querySelector('canvas.sakuga-fx')?.width > 0, 'Sakuga canvas missing');
  checks.sakuga = 'source core loaded, paused clock and one manual burst step';

  const canvas = document.querySelector('#quarks');
  const renderer = new THREE.WebGLRenderer({canvas, preserveDrawingBuffer: true});
  renderer.setSize(240, 160);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#181c23');
  const camera = new THREE.PerspectiveCamera(45, 1.5, 0.1, 100);
  camera.position.z = 4;
  const batch = new BatchedRenderer();
  const particles = new ParticleSystem({duration: 2, looping: false, startLife: new ConstantValue(2),
    startSpeed: new ConstantValue(2), startSize: new ConstantValue(0.15),
    startColor: new ConstantColor(new THREE.Vector4(1, 0.55, 0.2, 1)), maxParticle: 100,
    emissionOverTime: new ConstantValue(30), shape: new PointEmitter(),
    material: new THREE.MeshBasicMaterial({transparent: true}), renderMode: RenderMode.BillBoard});
  scene.add(batch, particles.emitter);
  batch.addSystem(particles);
  renderer.render(scene, camera);
  const blank = canvas.toDataURL();
  for (let frame = 0; frame < 30; frame++) batch.update(1 / 60);
  renderer.render(scene, camera);
  check(canvas.toDataURL() !== blank, 'Quarks GPU image stayed blank');
  check(particles.particleNum > 0, 'Quarks particles missing');
  checks.quarks = {fixed_steps: 30, particles: particles.particleNum, webgl_render: true};
  document.querySelector('#status').textContent = 'PASS — technical checks; production review remains per project';
  window.checkResults = {ok: true, checks};
  return window.checkResults;
};
