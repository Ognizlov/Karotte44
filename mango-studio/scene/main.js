// Renders one story deterministically: frame(i) draws frame i, whatever was
// drawn before, so several browser pages can share one video.
import * as THREE from 'three';
import { makeCat, applyPose, NEUTRAL, mat, rng } from './cat.js';
import * as sets from './sets.js';
import { drawOverlay } from './overlay.js';

const W = 1080, H = 1920;
const clamp = (v) => Math.min(1, Math.max(0, v));
const smooth = (k) => k * k * (3 - 2 * k);
const back = (k) => 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2;

const SETS = {
  livingRoom: sets.livingRoom,
  kitchen: sets.kitchen,
  scaleRoom: sets.scaleRoom,
  porchA: () => sets.porch('#f7c9d2', '#e8505b', false),
  porchB: () => sets.porch('#f6e2a2', '#3f9e5b', true),
  porchC: () => sets.porch('#bcd9ee', '#5b4bb0', false),
};
const PROPS = { glass: sets.makeGlass };

window.boot = async (story, tl) => {
  const mod = (await import(`/stories/${story}.js`)).default;
  await Promise.all([document.fonts.load('700 60px Pop'), document.fonts.load('800 60px Pop')]);

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, W / H, 0.1, 80);

  const hemi = new THREE.HemisphereLight('#fff4e2', '#b98a66', 1.5);
  const sun = new THREE.DirectionalLight('#ffe9c4', 2.7);
  sun.position.set(-4, 8, 6.5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 7, bottom: -3, near: 1, far: 24 });
  sun.shadow.bias = -0.0008;
  sun.shadow.normalBias = 0.04;
  const rim = new THREE.DirectionalLight('#9fc4ff', 0.9);
  rim.position.set(5, 5, -3);
  scene.add(hemi, sun, sun.target, rim);

  const world = { sets: {}, props: {}, lightOn: mod.light === 'night' ? 0 : 1 };
  for (const s of mod.sets) {
    world.sets[s] = SETS[s]();
    scene.add(world.sets[s].group);
  }
  for (const p of mod.props || []) {
    world.props[p] = PROPS[p]();
    scene.add(world.props[p]);
  }
  const cat = makeCat();
  scene.add(cat.root);

  // Glass shards, thrown on simple ballistic paths.
  const r = rng(77);
  const shards = Array.from({ length: 34 }, () => {
    const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.05 + r() * 0.09), mat(r() > 0.5 ? '#bfeaf8' : '#5cbbe8', { transparent: true, opacity: 0.9 }));
    m.userData = { a: r() * 6.283, v: 0.7 + r() * 1.7, u: 2 + r() * 3, spin: r() * 12 };
    scene.add(m);
    return m;
  });
  world.shards = (t, x, z) => {
    for (const m of shards) {
      m.visible = t > 0;
      if (t <= 0) continue;
      const { a, v, u, spin } = m.userData;
      const land = (2 * u) / 9;
      const k = Math.min(t, land);
      m.position.set(x + Math.cos(a) * v * k, Math.max(0.05, 0.05 + u * k - 4.5 * k * k), z + Math.sin(a) * v * k * 0.7);
      m.rotation.set(spin * k, spin * k * 0.7, 0);
    }
  };
  world.shards(0);

  const out = document.createElement('canvas');
  out.width = W;
  out.height = H;
  document.body.append(out);
  const ctx = out.getContext('2d');

  const beats = tl.beats.map((b, i) => ({ ...mod.beats[i], ...b }));
  const byId = Object.fromEntries(beats.map((b) => [b.id, b]));
  const poseOf = (b) => ({ ...NEUTRAL, ...mod.base, ...b.pose });
  const camOf = (b) => ({ d: 5, x: 0, y: 2, tz: 0, h: 0, shake: 0, ...b.cam });

  // Every number at time t, computed from scratch (blend from the previous beat).
  const mix = (get, i, t, dur, ease) => {
    const cur = get(beats[i]);
    if (!i) return cur;
    const k = clamp((t - beats[i].start) / dur);
    if (k >= 1) return cur;
    const prev = get(beats[i - 1]);
    const e = ease(k);
    const o = {};
    for (const key in cur) o[key] = typeof cur[key] === 'number' ? prev[key] + (cur[key] - prev[key]) * e : cur[key];
    return o;
  };

  window.frame = (n) => {
    const t = n / tl.fps;
    let i = beats.findIndex((b) => t < b.next);
    if (i < 0) i = beats.length - 1;
    const b = beats[i];
    const T = {
      t, beat: b, beats,
      since: (id) => t - byId[id].start,
      p: (id, dur, delay = 0) => smooth(clamp((t - byId[id].start - delay) / dur)),
    };
    world.set = world.sets[b.set || mod.sets[0]];
    for (const s in world.sets) world.sets[s].group.visible = world.sets[s] === world.set;

    const talk = b.who === 'mommy' ? 0 : tl.talk[n] || 0;
    const pose = mix(poseOf, i, t, b.snap ? 0.01 : 0.3, back);
    const bt = (t * 0.31 + 0.2) % 1;
    const blink = bt > 0.965 ? 1 : 0;
    applyPose(cat, pose, t, talk, blink);
    mod.update(world, T);

    const c = mix(camOf, i, t, b.cam?.snap || (b.set && b.set !== beats[i - 1]?.set) ? 0.01 : 0.4, smooth);
    const push = 1 - 0.05 * clamp((t - b.start) / Math.max(1, b.next - b.start));
    // Phone framing: the cat sits in the upper-middle, subtitles go underneath.
    const dist = c.d * push * 1.34;
    const sh = c.shake * 0.07 * Math.exp(-Math.max(0, t - b.start) * 1.2);
    const cx = c.x + pose.x * 0.5 + Math.sin(t * 0.5) * 0.04;
    const drop = dist * 0.075;
    camera.position.set(cx + Math.sin(t * 91) * sh, c.y + 0.35 + c.h + Math.cos(t * 83) * sh, c.tz + dist);
    camera.lookAt(cx, c.y - drop, c.tz);

    const on = world.lightOn;
    const lerp = (a, z) => a + (z - a) * on;
    hemi.intensity = lerp(1.25, 1.5);
    hemi.color.set('#93a0f0').lerp(new THREE.Color('#fff4e2'), on);
    hemi.groundColor.set('#5a4a78').lerp(new THREE.Color('#b98a66'), on);
    sun.intensity = lerp(1.35, 2.7);
    sun.color.set('#c3bdf5').lerp(new THREE.Color('#ffe9c4'), on);
    renderer.render(scene, camera);
    ctx.drawImage(renderer.domElement, 0, 0);
    drawOverlay(ctx, T, tl, beats);
  };
  window.grab = (n, q = 0.93) => {
    window.frame(n);
    return out.toDataURL('image/jpeg', q);
  };
  return beats.length;
};
window.ready = true;
