// Rooms and props. A set is a THREE.Group plus a handful of named parts that
// stories can animate.
import * as THREE from 'three';
import { mat, box, mesh, jitter, rng } from './cat.js';

const glow = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 });

// Floor made of irregular triangles in slightly different shades.
function floor(base, seed = 5, tile = null) {
  const g = new THREE.PlaneGeometry(26, 18, tile ? 26 : 13, tile ? 18 : 9);
  g.rotateX(-Math.PI / 2);
  const p0 = g.attributes.position;
  const r = rng(seed);
  if (!tile) for (let i = 0; i < p0.count; i++) p0.setXYZ(i, p0.getX(i) + (r() - 0.5) * 1.1, 0, p0.getZ(i) + (r() - 0.5) * 1.1);
  const n = g.toNonIndexed();
  const col = new Float32Array(n.attributes.position.count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < col.length / 3; i += 3) {
    if (tile) {
      const q = Math.floor(i / 6);
      c.set((q + Math.floor(q / 26)) % 2 ? tile : base);
    } else c.set(base).offsetHSL(0, 0, (r() - 0.5) * 0.075);
    for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
  }
  n.setAttribute('color', new THREE.BufferAttribute(col, 3));
  n.computeVertexNormals();
  const m = new THREE.Mesh(n, mat('#ffffff', { vertexColors: true }));
  m.receiveShadow = true;
  return m;
}

function shell(wall, trim, floorCol, tile) {
  const g = new THREE.Group();
  g.add(floor(floorCol, 5, tile));
  g.add(box(26, 12, 0.2, mat(wall), 0, 6, -3.2));
  g.add(box(26, 1.5, 0.1, mat(trim), 0, 0.75, -3.06));
  g.add(box(26, 0.1, 0.18, mat('#ffffff'), 0, 1.52, -3.04));
  g.add(box(26, 0.2, 0.16, mat('#ffffff'), 0, 0.1, -3.0));
  return g;
}

function windowPane(x, y, night, curtain) {
  const g = new THREE.Group();
  g.position.set(x, y, -3.02);
  g.add(box(1.75, 1.95, 0.12, mat('#fdfaf2'), 0, 0, 0));
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.7), glow(night ? '#1c2350' : '#8fd3f0'));
  sky.position.z = 0.07;
  g.add(sky);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(night ? 0.22 : 0.26, 9), glow(night ? '#fdf3c9' : '#ffe070'));
  disc.position.set(0.38, 0.45, 0.08);
  g.add(disc);
  const r = rng(9);
  if (night) {
    for (let i = 0; i < 9; i++) {
      const s = new THREE.Mesh(new THREE.CircleGeometry(0.022, 4), glow('#ffffff'));
      s.position.set((r() - 0.5) * 1.3, (r() - 0.35) * 1.2, 0.08);
      g.add(s);
    }
  }
  const hill = new THREE.Mesh(new THREE.CircleGeometry(0.75, 7), glow(night ? '#141a3a' : '#58b368'));
  hill.position.set(-0.05, -0.98, 0.075);
  hill.scale.set(0.98, 0.65, 1);
  g.add(hill);
  g.add(box(0.07, 1.8, 0.1, mat('#fdfaf2'), 0, 0, 0.08), box(1.6, 0.07, 0.1, mat('#fdfaf2'), 0, 0, 0.08));
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) g.add(box(0.17, 2.5, 0.1, mat(i % 2 ? curtain[0] : curtain[1]), s * (0.92 + i * 0.16), -0.05, 0.16 + (i % 2) * 0.05));
  g.add(box(3, 0.08, 0.08, mat('#9a5b2c'), 0, 1.28, 0.22));
  return g;
}

function picture(x, y, bg, fg) {
  const g = new THREE.Group();
  g.position.set(x, y, -3.0);
  g.add(box(0.95, 0.75, 0.08, mat('#a5662f'), 0, 0, 0));
  g.add(box(0.8, 0.6, 0.04, mat(bg), 0, 0, 0.04));
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.2, 7), glow(fg));
  f.position.set(0, -0.06, 0.07);
  g.add(f);
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.CircleGeometry(0.09, 3), glow(fg));
    e.position.set(s * 0.13, 0.14, 0.07);
    e.rotation.z = Math.PI / 2;
    g.add(e);
  }
  return g;
}

function plant(x, z, s = 1) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.scale.setScalar(s);
  g.add(mesh(new THREE.CylinderGeometry(0.34, 0.25, 0.55, 7), mat('#cf6e4b'), 0, 0.28, 0));
  for (let i = 0; i < 9; i++) {
    const leaf = mesh(new THREE.ConeGeometry(0.17, 1.25, 4), mat(i % 2 ? '#3f9e5b' : '#2f8249'), 0, 0.6, 0);
    leaf.geometry.translate(0, 0.62, 0);
    leaf.scale.z = 0.35;
    leaf.rotation.set(0, (i / 9) * 6.28, 0);
    leaf.rotateX(0.25 + (i % 3) * 0.3);
    g.add(leaf);
  }
  return g;
}

function rug(cols, z = 0.3, sx = 1) {
  const g = new THREE.Group();
  cols.forEach((c, i) => {
    const d = mesh(new THREE.CylinderGeometry(2.55 - i * 0.28, 2.55 - i * 0.28, 0.03, 28), mat(c), 0, 0.015 + i * 0.012, z);
    d.castShadow = false;
    d.scale.x = sx;
    g.add(d);
  });
  return g;
}

function sofa(x, z, col, dark) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  const b = (w, h, d, c, X, Y, Z) => {
    const m = box(w, h, d, mat(c), X, Y, Z);
    jitter(m.geometry, 0.05, X * 10 + 3);
    g.add(m);
  };
  b(2.9, 0.5, 1.2, dark, 0, 0.45, 0);
  b(2.9, 1.1, 0.4, col, 0, 1.1, -0.5);
  b(0.4, 0.85, 1.3, col, -1.5, 0.65, 0);
  b(0.4, 0.85, 1.3, col, 1.5, 0.65, 0);
  b(1.2, 0.25, 0.95, col, -0.64, 0.8, 0.08);
  b(1.2, 0.25, 0.95, col, 0.64, 0.8, 0.08);
  b(0.55, 0.5, 0.2, '#f4c430', -0.95, 1.15, 0.0);
  return g;
}

export function makeGlass() {
  const g = new THREE.Group();
  const wall = new THREE.Mesh(
    new THREE.CylinderGeometry(0.21, 0.17, 0.52, 9, 1, true),
    new THREE.MeshStandardMaterial({ color: '#d8f2fb', transparent: true, opacity: 0.5, flatShading: true, side: THREE.DoubleSide, roughness: 0.15, depthWrite: false }),
  );
  wall.position.y = 0.26;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.21, 0.014, 4, 9), glow('#ffffff'));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.52;
  const water = mesh(new THREE.CylinderGeometry(0.18, 0.155, 0.3, 9), new THREE.MeshStandardMaterial({ color: '#4fb4e6', transparent: true, opacity: 0.85, flatShading: true }), 0, 0.17, 0);
  g.add(water, wall, rim);
  g.userData.water = water;
  return g;
}

// ---- Story 1: living room with a table -------------------------------------
export function livingRoom() {
  const g = shell('#f2b88a', '#fbe9d2', '#b8784a');
  g.add(windowPane(-2.35, 3.75, false, ['#3aa59a', '#54bdb1']));
  g.add(picture(0.15, 4.35, '#cfeaf2', '#f0953c'));
  g.add(sofa(2.75, -1.9, '#4a7fb5', '#3b6796'));
  g.add(plant(-3.1, -2.1, 1.35));
  g.add(rug(['#d9372c', '#f4c430', '#2c9a4b'], 0.5, 1.1));
  const wood = mat('#8d5227');
  g.add(box(3.7, 0.16, 1.9, mat('#a8642f'), 0, 1.16, 0.15));
  g.add(box(3.4, 0.14, 1.65, wood, 0, 1.03, 0.15));
  for (const x of [-1.6, 1.6]) for (const z of [-0.6, 0.9]) g.add(box(0.17, 1.0, 0.17, wood, x, 0.5, z));
  return { group: g, tableY: 1.24, edge: 1.85 };
}

// ---- Story 2: kitchen at 3 AM ----------------------------------------------
export function kitchen() {
  const g = shell('#9fc7b4', '#e9f0e4', '#e8ded0', '#c9b59c');
  g.add(windowPane(-2.0, 3.95, true, ['#e5b73b', '#f2cc5c']));
  const cab = mat('#e9e2d2');
  g.add(box(4.4, 1.5, 1.0, cab, -2.6, 0.75, -2.5));
  g.add(box(4.6, 0.14, 1.15, mat('#8d5a34'), -2.6, 1.57, -2.45));
  for (let i = 0; i < 4; i++) {
    g.add(box(0.95, 1.15, 0.05, mat('#d8cdb6'), -4.2 + i * 1.07, 0.78, -1.98));
    g.add(box(0.05, 0.25, 0.06, mat('#b5863c'), -3.85 + i * 1.07, 1.05, -1.94));
  }
  g.add(box(1.75, 3.9, 1.3, mat('#d85a4a'), 2.3, 1.95, -2.35));
  g.add(box(1.7, 0.04, 0.05, mat('#8e342a'), 2.3, 2.6, -1.69));
  g.add(box(0.08, 0.7, 0.12, mat('#f3f0ea'), 1.62, 3.1, -1.65), box(0.08, 0.9, 0.12, mat('#f3f0ea'), 1.62, 1.9, -1.65));
  g.add(box(0.34, 0.42, 0.02, mat('#fff7c9'), 2.45, 3.2, -1.68), box(0.3, 0.3, 0.02, mat('#a7dcf0'), 2.75, 2.1, -1.68));

  const clock = new THREE.Group();
  clock.position.set(0.55, 4.55, -3.0);
  const rim = mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.12, 12), mat('#2d2a33'));
  rim.rotation.x = Math.PI / 2;
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.53, 12), glow('#fdf7e3'));
  face.position.z = 0.07;
  clock.add(rim, face);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * 6.283;
    const d = new THREE.Mesh(new THREE.PlaneGeometry(0.035, i % 3 ? 0.06 : 0.12), glow('#2d2a33'));
    d.position.set(Math.sin(a) * 0.44, Math.cos(a) * 0.44, 0.08);
    d.rotation.z = -a;
    clock.add(d);
  }
  const hand = (len, w, a) => {
    const h = new THREE.Mesh(new THREE.PlaneGeometry(w, len), glow('#2d2a33'));
    h.geometry.translate(0, len / 2, 0);
    h.position.z = 0.09;
    h.rotation.z = -a;
    clock.add(h);
    return h;
  };
  hand(0.26, 0.055, Math.PI / 2);
  hand(0.4, 0.035, 0);
  g.add(clock);

  const bowl = new THREE.Group();
  bowl.add(mesh(new THREE.CylinderGeometry(0.5, 0.62, 0.3, 10), mat('#3b7fc4'), 0, 0.15, 0));
  const kib = new THREE.Group();
  const r = rng(4);
  for (let i = 0; i < 95; i++) {
    const a = r() * 6.283;
    const d = 0.17 + Math.sqrt(r()) * 0.26;
    const k = mesh(new THREE.DodecahedronGeometry(0.06, 0), mat(i % 3 ? '#a8642f' : '#c5803f'), Math.cos(a) * d, 0.3 + (0.45 - d) * 0.22 + r() * 0.05, Math.sin(a) * d);
    k.rotation.set(r() * 3, r() * 3, 0);
    kib.add(k);
  }
  bowl.add(kib);
  const spot = mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.02, 10), mat('#e8f3ff', { emissive: '#9fd0ff', emissiveIntensity: 0.35 }), 0, 0.355, 0);
  bowl.add(spot);
  const fill = new THREE.Group();
  for (let i = 0; i < 16; i++) {
    const a = r() * 6.283;
    const d = r() * 0.15;
    fill.add(mesh(new THREE.DodecahedronGeometry(0.06, 0), mat(i % 3 ? '#a8642f' : '#c5803f'), Math.cos(a) * d, 0.38 + r() * 0.05, Math.sin(a) * d));
  }
  fill.visible = false;
  bowl.add(fill);
  bowl.position.set(0, 0, 1.75);
  g.add(bowl);
  return { group: g, bowl, spot, fill, clock };
}

// ---- Story 3: bathroom scale room, plus three porches ----------------------
export function scaleRoom() {
  const g = shell('#8fb8dc', '#f3f7fb', '#cfa074');
  g.add(windowPane(-2.35, 3.8, false, ['#e8697d', '#f58c9c']));
  g.add(picture(0.9, 4.1, '#fdf0c4', '#f0953c'));
  g.add(plant(3.0, -2.2, 1.4));
  g.add(rug(['#5b4bb0', '#f7efe0', '#8f7fe0'], 0.4, 1.05));
  const scale = new THREE.Group();
  scale.add(box(2.1, 0.16, 1.7, mat('#f4f4f2'), 0, 0.1, 0));
  scale.add(box(1.95, 0.04, 1.2, mat('#56616e'), 0, 0.19, -0.15));
  scale.position.set(0, 0.03, 0.35);
  g.add(scale);
  return { group: g, scale };
}

export function porch(wallCol, doorCol, flip) {
  const g = new THREE.Group();
  const grass = floor('#6fbf5f', 8);
  g.add(grass);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), glow('#8fd6f2'));
  sky.position.set(0, 10, -12);
  g.add(sky);
  const s = flip ? -1 : 1;
  const house = new THREE.Group();
  house.position.x = s * 0.4;
  house.add(box(5.2, 5.2, 0.4, mat(wallCol), 0, 2.6, -2.6));
  for (let i = 0; i < 6; i++) house.add(box(5.24, 0.03, 0.42, mat('#ffffff', { transparent: true, opacity: 0.35 }), 0, 0.7 + i * 0.75, -2.59));
  const roof = box(6.2, 0.35, 2.4, mat('#b5452f'), 0, 5.25, -2.0);
  roof.rotation.x = 0.35;
  house.add(roof);
  house.add(box(1.75, 3.35, 0.12, mat('#ffffff'), s * 1.15, 1.8, -2.4));
  house.add(box(1.45, 3.1, 0.14, mat(doorCol), s * 1.15, 1.75, -2.36));
  house.add(mesh(new THREE.IcosahedronGeometry(0.09, 0), mat('#f4c430'), s * 0.62, 1.7, -2.22));
  house.add(box(1.3, 1.3, 0.1, mat('#ffffff'), -s * 1.35, 2.6, -2.38), box(1.1, 1.1, 0.12, mat('#7fc4e0'), -s * 1.35, 2.6, -2.36));
  house.add(box(0.07, 1.1, 0.14, mat('#ffffff'), -s * 1.35, 2.6, -2.34));
  house.add(box(5.4, 0.22, 2.3, mat('#d9c3a0'), 0, 0.02, -1.4));
  g.add(house);
  // palm
  const palm = new THREE.Group();
  palm.position.set(-s * 3.1, 0, -3.4);
  for (let i = 0; i < 7; i++) palm.add(mesh(new THREE.CylinderGeometry(0.17 - i * 0.01, 0.2 - i * 0.01, 0.95, 6), mat(i % 2 ? '#a8794a' : '#96693c'), s * i * i * 0.025, 0.45 + i * 0.88, 0));
  for (let i = 0; i < 8; i++) {
    const l = mesh(new THREE.ConeGeometry(0.32, 2.3, 4), mat(i % 2 ? '#3a9a50' : '#2c8042'), s * 1.0, 6.3, 0);
    l.geometry.translate(0, 1.1, 0);
    l.scale.z = 0.25;
    l.rotation.y = (i / 8) * 6.283;
    l.rotateX(1.75);
    palm.add(l);
  }
  g.add(palm);
  const bowl = new THREE.Group();
  bowl.add(mesh(new THREE.CylinderGeometry(0.42, 0.52, 0.24, 9), mat(doorCol), 0, 0.12, 0));
  const r = rng(2);
  for (let i = 0; i < 30; i++) bowl.add(mesh(new THREE.DodecahedronGeometry(0.075, 0), mat(i % 3 ? '#a8642f' : '#c5803f'), (r() - 0.5) * 0.5, 0.26 + r() * 0.14, (r() - 0.5) * 0.5));
  bowl.position.set(s * -0.95, 0, 1.25);
  g.add(bowl);
  return { group: g, bowl };
}
