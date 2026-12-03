import * as THREE from 'three';

const cfg = await (await fetch('/project.json')).json();
const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setSize(cfg.width, cfg.height);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color('#101827');
scene.add(new THREE.HemisphereLight('#d9edff', '#233526', 2));
const light = new THREE.DirectionalLight('#fff1d5', 4);
light.position.set(4, 7, 5); light.castShadow = true; scene.add(light);
const stage = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.9, 0.3, 48),
  new THREE.MeshStandardMaterial({color:'#31546b', roughness:0.8}));
stage.position.y = -0.15; stage.receiveShadow = true; scene.add(stage);
const hero = new THREE.Group(); scene.add(hero);
const body = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.3, 1.3),
  new THREE.MeshStandardMaterial({color:'#ffbd59', roughness:0.35}));
body.position.y = 1.1; body.castShadow = true; hero.add(body);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.055, 16, 64),
  new THREE.MeshStandardMaterial({color:'#78e0d4', metalness:0.3, roughness:0.25}));
ring.rotation.x = Math.PI / 2; ring.position.y = 0.2; scene.add(ring);
const camera = new THREE.PerspectiveCamera(38, cfg.width / cfg.height, 0.1, 100);
window.renderFrame = t => {
  // Absolute time prevents accumulation and makes reverse seeks reproducible.
  const phase = Math.max(0, Math.min(1, t / cfg.duration));
  hero.rotation.y = phase * Math.PI * 1.6;
  body.position.y = 1.1 + 0.12 * Math.sin(phase * Math.PI * 4);
  camera.position.set(4.5 * Math.cos(0.6 + phase * 0.8), 3.2 - phase * 0.3,
                      6.5 * Math.sin(0.6 + phase * 0.8));
  camera.lookAt(0, 0.9, 0); renderer.render(scene, camera);
};
window.renderFrame(0);
window.NILE_READY = {technique:'real mesh 3D', meshes:3, duration:cfg.duration};
