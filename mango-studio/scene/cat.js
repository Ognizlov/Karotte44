// Mango, the low-poly cat. Everything is built from jittered primitives with
// flat shading, so there are no external 3D assets.
import * as THREE from 'three';

export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function mat(color, extra = {}) {
  return new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: 0.85, metalness: 0, ...extra });
}

// Shift vertices a little (same shift for shared positions) for the facetted look.
export function jitter(geo, amount, seed = 1) {
  const r = rng(seed);
  const pos = geo.attributes.position;
  const seen = new Map();
  for (let i = 0; i < pos.count; i++) {
    const key = [pos.getX(i), pos.getY(i), pos.getZ(i)].map((v) => v.toFixed(3)).join();
    if (!seen.has(key)) seen.set(key, [r() - 0.5, r() - 0.5, r() - 0.5]);
    const d = seen.get(key);
    pos.setXYZ(i, pos.getX(i) + d[0] * amount, pos.getY(i) + d[1] * amount, pos.getZ(i) + d[2] * amount);
  }
  geo.computeVertexNormals();
  return geo;
}

export function mesh(geo, material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  return m;
}

export const box = (w, h, d, material, x, y, z) => mesh(new THREE.BoxGeometry(w, h, d), material, x, y, z);

function blob(rx, ry, rz, material, seed, detail = 1, jit = 0.09) {
  const g = new THREE.IcosahedronGeometry(1, detail);
  jitter(g, jit, seed);
  g.scale(rx, ry, rz);
  g.computeVertexNormals();
  return mesh(g, material);
}

// Colour faces by a rule on their centre: this is how the tabby stripes work.
function paintFaces(m, base, rule) {
  let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry;
  const p = g.attributes.position;
  const col = new Float32Array(p.count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < p.count; i += 3) {
    const x = (p.getX(i) + p.getX(i + 1) + p.getX(i + 2)) / 3;
    const y = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3;
    const z = (p.getZ(i) + p.getZ(i + 1) + p.getZ(i + 2)) / 3;
    c.set(rule(x, y, z) || base);
    for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  m.geometry = g;
  m.material = mat(0xffffff, { vertexColors: true });
  return m;
}

const ORANGE = '#f0953c';
const STRIPE = '#cf6a1f';
const CREAM = '#fbe6c8';

export function makeCat() {
  const cat = new THREE.Group();
  const body = new THREE.Group();
  cat.add(body);

  const torso = blob(0.8, 0.82, 0.74, null, 3, 2, 0.07);
  paintFaces(torso, ORANGE, (x, y, z) => {
    if (z > 0.36 && Math.abs(x) < 0.5 && y < 0.5) return CREAM;
    if (z < 0.45 && Math.sin(y * 13 + Math.abs(x) * 2) > 0.45) return STRIPE;
    return null;
  });
  torso.position.y = 0.78;
  body.add(torso);

  const feet = [];
  for (const s of [-1, 1]) {
    const foot = blob(0.22, 0.13, 0.3, mat(CREAM), 10 + s, 1, 0.08);
    foot.position.set(s * 0.42, 0.12, 0.58);
    body.add(foot);
    feet.push(foot);
    const haunch = blob(0.34, 0.36, 0.42, mat(ORANGE), 20 + s, 1, 0.1);
    haunch.position.set(s * 0.62, 0.38, 0.12);
    body.add(haunch);
  }

  // Front legs hang from a shoulder pivot, so a paw can be raised and swiped.
  const arms = [-1, 1].map((s) => {
    const arm = new THREE.Group();
    arm.position.set(s * 0.4, 0.92, 0.5);
    const g = new THREE.CylinderGeometry(0.15, 0.13, 0.62, 6);
    jitter(g, 0.03, 30 + s);
    const upper = mesh(g, mat(ORANGE), 0, -0.3, 0);
    const band = mesh(new THREE.CylinderGeometry(0.153, 0.148, 0.1, 6), mat(STRIPE), 0, -0.28, 0);
    const paw = blob(0.18, 0.15, 0.2, mat(CREAM), 35 + s, 1, 0.08);
    paw.position.set(0, -0.64, 0.04);
    arm.add(upper, band, paw);
    body.add(arm);
    return arm;
  });

  const tail = [];
  let parent = body;
  for (let i = 0; i < 7; i++) {
    const seg = new THREE.Group();
    seg.position.set(i ? 0 : 0.5, i ? 0.2 : 0.35, i ? 0 : -0.55);
    const r = 0.13 - i * 0.008;
    seg.add(mesh(new THREE.CylinderGeometry(r * 0.95, r, 0.24, 6), mat(i === 6 ? CREAM : i % 2 ? STRIPE : ORANGE), 0, 0.1, 0));
    parent.add(seg);
    tail.push(seg);
    parent = seg;
  }

  const head = new THREE.Group();
  head.position.set(0, 1.62, 0.14);
  body.add(head);
  const skull = blob(0.74, 0.6, 0.6, null, 7, 2, 0.06);
  paintFaces(skull, ORANGE, (x, y, z) => {
    if (y > 0.28 && z > -0.1 && Math.abs(x) < 0.34 && Math.sin(x * 26 + 1.57) > 0.35) return STRIPE;
    if (Math.abs(x) > 0.5 && Math.sin(y * 22) > 0.45) return STRIPE;
    return null;
  });
  head.add(skull);

  const ears = [-1, 1].map((s) => {
    const ear = new THREE.Group();
    ear.position.set(s * 0.43, 0.42, 0.02);
    ear.rotation.z = -s * 0.28;
    const outer = mesh(new THREE.ConeGeometry(0.25, 0.44, 4), mat(ORANGE), 0, 0.16, 0);
    outer.rotation.y = Math.PI / 4;
    outer.scale.z = 0.6;
    const inner = mesh(new THREE.ConeGeometry(0.15, 0.3, 4), mat('#f08d95'), 0, 0.13, 0.09);
    inner.rotation.y = Math.PI / 4;
    inner.scale.z = 0.5;
    ear.add(outer, inner);
    head.add(ear);
    return ear;
  });

  const eyes = [-1, 1].map((s) => {
    const eye = new THREE.Group();
    eye.position.set(s * 0.29, 0.07, 0.53);
    eye.rotation.y = s * 0.3;
    const white = box(0.27, 0.27, 0.06, mat('#f6d447', { emissive: '#f6d447', emissiveIntensity: 0.18 }), 0, 0, 0);
    const pupil = box(0.13, 0.23, 0.05, mat('#15110f'), 0, 0, 0.03);
    const glint = box(0.05, 0.06, 0.02, new THREE.MeshBasicMaterial({ color: '#ffffff' }), 0.03, 0.06, 0.03);
    pupil.add(glint);
    const lid = box(0.3, 0.3, 0.09, mat(ORANGE), 0, 0.3, 0.045);
    const brow = box(0.27, 0.06, 0.08, mat('#8a4313'), 0, 0.24, 0.1);
    [white, pupil, glint, lid, brow].forEach((o) => (o.castShadow = false));
    eye.add(white, pupil, lid, brow);
    head.add(eye);
    return { eye, white, pupil, lid, brow, s };
  });

  for (const s of [-1, 1]) {
    const cheek = blob(0.2, 0.15, 0.15, mat('#fff3df'), 50 + s, 1, 0.12);
    cheek.position.set(s * 0.15, -0.21, 0.55);
    head.add(cheek);
    for (let i = 0; i < 3; i++) {
      const w = box(0.42, 0.013, 0.013, new THREE.MeshBasicMaterial({ color: '#fff8ea' }), s * 0.5, -0.17 - i * 0.055, 0.6);
      w.rotation.z = s * (0.16 - i * 0.16);
      w.rotation.y = s * 0.35;
      w.castShadow = false;
      head.add(w);
    }
  }
  const nose = blob(0.075, 0.05, 0.05, mat('#ef7f8d'), 61, 0, 0.02);
  nose.position.set(0, -0.11, 0.7);
  const mouth = box(0.17, 0.12, 0.05, mat('#5b2320'), 0, -0.33, 0.62);
  const tongue = box(0.1, 0.04, 0.03, mat('#e8707e'), 0, -0.03, 0.02);
  mouth.add(tongue);
  const chin = blob(0.17, 0.1, 0.12, mat('#fff3df'), 63, 1, 0.1);
  chin.position.set(0, -0.42, 0.5);
  head.add(nose, mouth, chin);

  // Red-gold-green collar with a bell.
  const collar = new THREE.Group();
  ['#d9372c', '#f4c430', '#2c9a4b'].forEach((c, i) => {
    const ring = mesh(new THREE.CylinderGeometry(0.53, 0.55, 0.05, 10), mat(c), 0, 0.05 - i * 0.05, 0);
    collar.add(ring);
  });
  const bell = mesh(new THREE.IcosahedronGeometry(0.1, 0), mat('#f8cf3a', { metalness: 0.4, roughness: 0.4 }), 0, -0.09, 0.56);
  collar.add(bell);
  collar.position.set(0, 1.2, 0.1);
  body.add(collar);

  return { root: cat, body, torso, head, ears, eyes, arms, feet, tail, mouth, chin, tongue };
}

// pose: all numbers, so poses can be blended by interpolation.
export const NEUTRAL = {
  lid: 0.12, lidLow: 0, brow: 0, browY: 0, lookX: 0, lookY: 0, pupil: 1,
  headX: 0, headY: 0, headZ: 0, bodyX: 0, bodyY: 0, bodyZ: 0, x: 0, y: 0, z: 0,
  armL: 0, armR: 0, armRz: 0, squash: 1, fat: 1, ears: 0, wag: 1, lie: 0,
};

export function applyPose(c, p, t, talk, blink) {
  const breathe = Math.sin(t * 2.4) * 0.012;
  c.root.position.set(p.x, p.y, p.z);
  c.body.rotation.set(p.bodyX, p.bodyY, p.bodyZ - p.lie * 1.42);
  c.body.position.set(-p.lie * 0.95, p.lie * 0.72, 0);
  c.body.scale.set((2 - p.squash) * p.fat, p.squash + breathe, (2 - p.squash) * p.fat);
  c.head.rotation.set(p.headX - talk * 0.07, p.headY, p.headZ + Math.sin(t * 1.7) * 0.015);
  c.head.position.y = 1.62 + breathe + talk * 0.02;
  c.head.scale.set(1 / Math.sqrt(p.fat), 1, 1 / Math.sqrt(p.fat));
  c.ears.forEach((e, i) => {
    const s = i ? 1 : -1;
    const twitch = Math.max(0, Math.sin(t * 1.3 + i * 2.1) - 0.965) * 8;
    e.rotation.z = -s * (0.28 + p.ears * 0.75 + twitch * 0.5);
  });
  for (const e of c.eyes) {
    const close = Math.min(1, Math.max(p.lid, blink));
    // The lid is a shutter: its top edge stays put and it grows downwards.
    e.lid.scale.y = Math.max(0.05, close);
    e.lid.position.y = 0.15 - close * 0.145;
    e.pupil.position.x = p.lookX * 0.07;
    e.pupil.position.y = p.lookY * 0.03;
    e.pupil.scale.set(p.pupil, close > 0.93 ? 0.01 : 1, 1);
    e.brow.position.y = 0.23 + p.browY * 0.1 - close * 0.05;
    e.brow.rotation.z = e.s * p.brow * 0.45;
  }
  const open = 0.18 + talk * 1.35;
  c.mouth.scale.set(1 - talk * 0.12, open, 1);
  c.mouth.position.y = -0.31 - open * 0.045;
  c.chin.position.y = -0.4 - talk * 0.07;
  c.arms[0].rotation.set(-p.armL, 0, 0);
  c.arms[1].rotation.set(-p.armR, 0, p.armRz);
  c.tail.forEach((s, i) => {
    s.rotation.z = (i ? 0.12 : -1.0) + Math.sin(t * 2.6 * (0.6 + p.wag * 0.4) - i * 0.55) * 0.13 * p.wag;
    s.rotation.x = i ? 0.02 : -0.2;
  });
}
