// 3D-Szene: Filztisch, Lederbecher, zwei Würfel. Wird nur gezeichnet, wenn sich etwas bewegt.
import { WebGLRenderer, Scene, PerspectiveCamera, Color, Fog, SpotLight, DirectionalLight, HemisphereLight, Mesh, Group, MeshStandardMaterial, MeshPhysicalMaterial, MeshBasicMaterial,
  PlaneGeometry, LatheGeometry, TorusGeometry, CapsuleGeometry, CircleGeometry, InstancedMesh, Object3D, Vector2, Vector3, Quaternion, Euler, CanvasTexture, RepeatWrapping, SRGBColorSpace, DoubleSide,
  ACESFilmicToneMapping, PCFShadowMap, PMREMGenerator, BufferGeometry, BufferAttribute, Points, PointsMaterial, AdditiveBlending } from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const PI = Math.PI, rnd = (a = 1, b = 0) => b + Math.random() * (a - b), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const E = { io: t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2, out: t => 1 - (1 - t) ** 3, in: t => t ** 3, back: t => 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2 };
const flaeche = (n, f) => { const c = document.createElement('canvas'); c.width = c.height = n; f(c.getContext('2d'), n); return c; };
const tex = (c, farbe, rep) => { const t = new CanvasTexture(c); if (farbe) t.colorSpace = SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(...rep); } t.anisotropy = 8; return t; };
// Höhenbild → Normalenkarte
function normalen(c, k, rand) {
  const n = c.width, a = c.getContext('2d').getImageData(0, 0, n, n).data, h = (x, y) => a[4 * ((rand ? clamp(y, 0, n - 1) : (y + n) % n) * n + (rand ? clamp(x, 0, n - 1) : (x + n) % n))] / 255;
  return flaeche(n, g => {
    const d = g.createImageData(n, n);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const dx = (h(x - 1, y) - h(x + 1, y)) * k, dy = (h(x, y + 1) - h(x, y - 1)) * k, l = Math.hypot(dx, dy, 1), i = 4 * (y * n + x);
      d.data[i] = 127.5 + 127.5 * dx / l; d.data[i + 1] = 127.5 + 127.5 * dy / l; d.data[i + 2] = 127.5 + 127.5 / l; d.data[i + 3] = 255;
    }
    g.putImageData(d, 0, 0);
  });
}
const AUGEN = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, -1], [-1, 1], [1, 1]], 5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]], 6: [[-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1]] };
function wuerfelMat(v) {
  const n = 256, rot = v === 1, R = rot ? 38 : 23, pos = AUGEN[v].map(([x, y]) => [128 + x * 58, 128 + y * 58]);
  const farbe = flaeche(n, g => {
    const h = g.createRadialGradient(128, 128, 30, 128, 128, 190); h.addColorStop(0, '#f6e8c8'); h.addColorStop(1, '#e0c793'); g.fillStyle = h; g.fillRect(0, 0, n, n);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(150,110,50,${rnd(.05)})`; g.fillRect(rnd(n), rnd(n), rnd(3), rnd(1.5)); }
    for (const [x, y] of pos) { const q = g.createRadialGradient(x, y + 5, 2, x, y, R); q.addColorStop(0, rot ? '#d8351f' : '#2c2621'); q.addColorStop(.8, rot ? '#a81a10' : '#100c0a'); q.addColorStop(1, rot ? '#7c0f08' : '#070504'); g.fillStyle = q; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); }
  });
  const hoch = flaeche(n, g => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, n, n);
    for (const [x, y] of pos) { const q = g.createRadialGradient(x, y, 0, x, y, R + 2); q.addColorStop(0, '#000'); q.addColorStop(.55, '#3c3c3c'); q.addColorStop(.88, '#c8c8c8'); q.addColorStop(1, '#fff'); g.fillStyle = q; g.beginPath(); g.arc(x, y, R + 2, 0, 7); g.fill(); }
  });
  const m = new MeshPhysicalMaterial({ map: tex(farbe, 1), normalMap: tex(normalen(hoch, 5, true)), roughness: .3, clearcoat: .7, clearcoatRoughness: .22, envMapIntensity: .75 });
  m.normalScale = new Vector2(1, 1); return m;
}
// Seiten: +x −x +y −y +z −z
const SEITEN = [3, 4, 1, 6, 2, 5], OBEN = { 1: [0, 0], 6: [PI, 0], 3: [0, PI / 2], 4: [0, -PI / 2], 2: [-PI / 2, 0], 5: [PI / 2, 0] };
const lage = (v, dreh) => new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), dreh).multiply(new Quaternion().setFromEuler(new Euler(OBEN[v][0], 0, OBEN[v][1])));
const zufall = () => new Quaternion().setFromEuler(new Euler(rnd(6.3), rnd(6.3), rnd(6.3)));
const W = 1, H = 2.75, HM = H / 2;   // Würfelkante, Becherhöhe

function becher() {
  const g = new Group();
  const korn = flaeche(512, (c, n) => {
    c.fillStyle = '#8a8a8a'; c.fillRect(0, 0, n, n);
    for (let i = 0; i < 5200; i++) { const x = rnd(n), y = rnd(n), r = rnd(9, 3), h = rnd(210, 60); for (const ox of [0, x < 12 ? n : x > n - 12 ? -n : 0]) { c.fillStyle = `rgba(${h},${h},${h},.33)`; c.beginPath(); c.ellipse(x + ox, y, r, r * rnd(.9, .5), rnd(3), 0, 7); c.fill(); } }
  });
  const leder = flaeche(512, (c, n) => {
    c.fillStyle = '#5a1f0e'; c.fillRect(0, 0, n, n);
    for (let i = 0; i < 240; i++) { const x = rnd(n), y = rnd(n), r = rnd(80, 20), q = c.createRadialGradient(x, y, 0, x, y, r), d = Math.random() < .5; q.addColorStop(0, d ? 'rgba(40,12,4,.16)' : 'rgba(205,104,48,.13)'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
    c.globalAlpha = .13; c.drawImage(korn, 0, 0); c.globalAlpha = 1;
  });
  const p = (...a) => a.map(([x, y]) => new Vector2(x, y - HM));
  const aussen = new Mesh(new LatheGeometry(p([1.62, 0], [1.68, .05], [1.67, .22], [1.6, .3], [1.545, .8], [1.47, 1.5], [1.4, 2.2], [1.375, 2.5], [1.33, 2.66], [1.2, H]), 96),
    new MeshPhysicalMaterial({ map: tex(leder, 1, [3, 1]), normalMap: tex(normalen(korn, 2.2), 0, [3, 1]), normalScale: new Vector2(.8, .8), roughness: .52, clearcoat: .22, clearcoatRoughness: .5, envMapIntensity: .7, side: DoubleSide }));
  const innen = new Mesh(new LatheGeometry(p([1.6, 0], [1.53, .06], [1.45, .8], [1.32, 2.2], [1.22, H - .14], [0, H - .12]), 72), new MeshStandardMaterial({ color: '#5a1710', roughness: 1, side: DoubleSide }));
  const deckel = new Mesh(new CircleGeometry(1.215, 72), aussen.material.clone()); for (const k of ['map', 'normalMap']) { deckel.material[k] = deckel.material[k].clone(); deckel.material[k].repeat.set(.8, .8); } deckel.rotation.x = -PI / 2; deckel.position.y = H - HM - .004;
  const messing = new MeshStandardMaterial({ color: '#d9a144', metalness: 1, roughness: .26 });
  const ring = (r, y, d) => { const m = new Mesh(new TorusGeometry(r, d, 14, 96), messing); m.rotation.x = PI / 2; m.position.y = y - HM; return m; };
  // Naht
  const n = 58, naht = new InstancedMesh(new CapsuleGeometry(.02, .085, 3, 8), new MeshStandardMaterial({ color: '#f0d29a', roughness: .8 }), n * 2), o = new Object3D();
  for (let i = 0; i < n * 2; i++) { const u = i % n / n * 2 * PI, oben = i >= n, r = oben ? 1.405 : 1.6, y = (oben ? 2.32 : .42) - HM; o.position.set(Math.cos(u) * r, y, Math.sin(u) * r); o.rotation.set(0, -u, 0); o.rotateX(PI / 2 - .25); o.updateMatrix(); naht.setMatrixAt(i, o.matrix); }
  g.add(aussen, innen, deckel, ring(1.675, .14, .045), ring(1.385, 2.48, .04), naht);
  g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; });
  return g;
}
function tisch() {
  const filz = flaeche(512, (c, n) => {
    c.fillStyle = '#0f3d2a'; c.fillRect(0, 0, n, n);
    for (let i = 0; i < 26000; i++) { const h = Math.random(); c.strokeStyle = h < .5 ? `rgba(4,28,18,${rnd(.24)})` : `rgba(80,160,116,${rnd(.13)})`; const x = rnd(n), y = rnd(n), w = rnd(6.3); c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(w) * 5, y + Math.sin(w) * 5); c.stroke(); }
  });
  const t = new Mesh(new PlaneGeometry(60, 60), new MeshStandardMaterial({ map: tex(filz, 1, [14, 14]), bumpMap: tex(filz, 0, [14, 14]), bumpScale: 1.2, roughness: .96, envMapIntensity: .25 }));
  t.rotation.x = -PI / 2; t.receiveShadow = true;
  // Aufdruck: doppelter Ring mit Schriftzug
  const druck = flaeche(1024, (c, n) => {
    c.translate(n / 2, n / 2); c.strokeStyle = c.fillStyle = '#e9c46a';
    for (const [r, w] of [[500, 5], [394, 3]]) { c.lineWidth = w; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); }
    c.font = '66px "Alfa Slab One", Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const s = 'MÄXCHEN ✦ MÄXCHEN ✦ MÄXCHEN ✦ ', k = s.length;
    for (let i = 0; i < k; i++) { c.save(); c.rotate(-(i + .5) / k * 2 * PI + 4.5 / k * 2 * PI); c.translate(0, 447); c.fillText(s[i], 0, 0); c.restore(); }
  });
  const d = new Mesh(new CircleGeometry(3.6, 64), new MeshStandardMaterial({ map: tex(druck, 1), transparent: true, opacity: .34, roughness: 1, depthWrite: false }));
  d.rotation.x = -PI / 2; d.position.y = .006; d.receiveShadow = true;
  const g = new Group(); g.add(t, d); return g;
}

export function szene(canvas, klang = {}) {
  const r = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  r.toneMapping = ACESFilmicToneMapping; r.toneMappingExposure = 1.12; r.shadowMap.enabled = true; r.shadowMap.type = PCFShadowMap;
  const S = new Scene(); S.background = new Color('#060f0b'); S.fog = new Fog('#060f0b', 13, 30);
  const pm = new PMREMGenerator(r); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .34;
  const K = new PerspectiveCamera(36, 1, .1, 60);
  const lampe = new SpotLight('#ffdcaa', 270, 26, .52, .75, 1.7); lampe.position.set(-2.4, 9.5, 3.4); lampe.target.position.set(0, 0, 0); lampe.castShadow = true; lampe.shadow.mapSize.set(1024, 1024); lampe.shadow.radius = 5; lampe.shadow.bias = -.0006; lampe.shadow.normalBias = .02; lampe.shadow.camera.near = 3;
  const kante = new DirectionalLight('#7fd8c0', .9); kante.position.set(5, 3.5, -6);
  S.add(lampe, lampe.target, kante, new HemisphereLight('#d9ffe9', '#0a2015', .32), tisch());
  const B = becher(), geo = new RoundedBoxGeometry(W, W, W, 5, .17), mats = SEITEN.map(wuerfelMat), D = [0, 1].map(() => { const m = new Mesh(geo, mats); m.castShadow = m.receiveShadow = true; S.add(m); return m; });
  S.add(B);
  // Funken
  const FN = 260, fg = new BufferGeometry(), fp = new Float32Array(FN * 3).fill(-50), fv = new Float32Array(FN * 3); let fl = 0;
  fg.setAttribute('position', new BufferAttribute(fp, 3));
  const punkt = flaeche(64, c => { const q = c.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(.3, '#ffd77a'); q.addColorStop(1, 'rgba(255,140,20,0)'); c.fillStyle = q; c.fillRect(0, 0, 64, 64); });
  const F = new Points(fg, new PointsMaterial({ size: .2, map: tex(punkt, 1), transparent: true, blending: AdditiveBlending, depthWrite: false })); F.frustumCulled = false; F.visible = false; S.add(F);
  const funken = () => { for (let i = 0; i < FN; i++) { const a = rnd(6.3), v = rnd(5, 1); fp.set([0, .8, 0], i * 3); fv.set([Math.cos(a) * v, rnd(8.5, 3), Math.sin(a) * v], i * 3); } fl = 2.4; F.visible = true; };

  // ---- Zustand ----
  const KAM = { tisch: [[0, 6.3, 7.6], [0, 1.0, 0]], wurf: [[0, 7.0, 8.0], [0, 2.1, 0]], guck: [[0, 5.5, 4.4], [0, .25, .25]], auf: [[0, 4.7, 3.3], [0, .35, 0]], held: [[2.6, 4.0, 7.4], [.1, .75, .1]] };
  let kam = 'tisch', fit = 1, oben = 0, unten = 0, wackel = 0, guck = 0, guckZiel = 0, held = false, schuettel = false, an = true, laeuft = false, zuletzt = 0, zeit = 0;
  const kp = new Vector3(0, 6.3, 7.6), kl = new Vector3(0, 1, 0), v1 = new Vector3(), v2 = new Vector3(), anim = new Set();
  let w = [2, 1], platz = [[-.6, .05, .4], [.62, .12, -.5]], frei = false;   // platz: x, z, Drehung
  const wq = [0, 1].map(zufall), ws = [0, 1].map(() => new Vector3());
  const lege = () => D.forEach((m, i) => { m.position.set(platz[i][0], W / 2, platz[i][1]); m.quaternion.copy(lage(w[i], platz[i][2])); });
  const mische = () => { const a = rnd(6.3), q = rnd(.8, .74); platz = [[-Math.cos(a) * q, -Math.sin(a) * q, rnd(6.3)], [Math.cos(a) * q, Math.sin(a) * q, rnd(6.3)]]; };
  const zu = () => { B.position.set(0, HM, 0); B.rotation.set(0, 0, 0); };
  const neben = () => { B.position.set(0, HM, -3.6); B.rotation.set(0, 0, 0); };

  const tween = (d, f, e = E.io) => new Promise(ok => { let t = 0; anim.add({ schritt: dt => { t = Math.min(1, t + dt / d); f(e(t), t); if (t >= 1) { ok(); return true; } } }); los(); });
  const warte = d => tween(d, () => {});
  let zo = 0, zu_ = 0, seite = 0;   // Zielwerte für den verdeckten Rand oben und unten (weich nachgeführt)
  function rand() {
    const b = canvas.clientWidth || 1, h = canvas.clientHeight || 1, f = Math.max(120, h - oben - unten);
    K.aspect = b / h; fit = clamp(Math.max(.74 / ((b - seite) / h), h / f * .8), .95, 2.6); K.setViewOffset(b, h, seite / 2, (unten - oben) / 2, b, h); K.updateProjectionMatrix(); S.fog.near = 13 * fit; S.fog.far = 30 * fit;
  }
  function groesse() { r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.setSize(canvas.clientWidth || 1, canvas.clientHeight || 1, false); rand(); los(); }
  function bild(jetzt) {
    if (!an) { laeuft = false; return; }
    const dt = Math.min(.12, (jetzt - zuletzt) / 1000 || .016); zuletzt = jetzt; zeit += dt;
    for (const a of [...anim]) if (a.schritt(dt)) anim.delete(a);
    let aktiv = anim.size > 0 || held;
    if (Math.abs(guck - guckZiel) > .002) { guck += (guckZiel - guck) * (1 - Math.exp(-dt * 11)); aktiv = true; } else guck = guckZiel;
    if (Math.abs(oben - zo) + Math.abs(unten - zu_) > .5) { const k = 1 - Math.exp(-dt * 9); oben += (zo - oben) * k; unten += (zu_ - unten) * k; rand(); aktiv = true; }
    if (guck > 0 || guckZiel) {   // Becher kippt an der hinteren Kante nach hinten
      const a = -1.22 * guck, y = HM, z = 1.62; B.rotation.set(a, 0, 0); B.position.set(0, y * Math.cos(a) - z * Math.sin(a) , -z + y * Math.sin(a) + z * Math.cos(a)); B.position.z -= .5 * guck;
    }
    if (F.visible) { fl -= dt; for (let i = 0; i < FN; i++) { fv[i * 3 + 1] -= 11 * dt; for (let k = 0; k < 3; k++) fp[i * 3 + k] += fv[i * 3 + k] * dt; } fg.attributes.position.needsUpdate = true; F.material.opacity = clamp(fl, 0, 1); if (fl <= 0) F.visible = false; aktiv = true; }
    const [p, l] = KAM[guckZiel ? 'guck' : kam]; v1.set(...p); v2.set(...l); v1.sub(v2).multiplyScalar(fit).add(v2);
    if (held) { const a = Math.sin(zeit * .35) * .42; v1.set(Math.sin(a + .33) * 7.6 * fit, 3.6 * fit, Math.cos(a + .33) * 7.6 * fit); }
    const k = 1 - Math.exp(-dt * (guckZiel || kam === 'auf' ? 7 : 5)); kp.lerp(v1, k); kl.lerp(v2, k); if (kp.distanceTo(v1) > .004) aktiv = true;
    wackel *= Math.exp(-dt * 9); K.position.copy(kp); if (wackel > .003) { K.position.x += rnd(wackel, -wackel); K.position.y += rnd(wackel, -wackel); aktiv = true; } K.lookAt(kl);
    r.render(S, K); if (aktiv) requestAnimationFrame(bild); else laeuft = false;
  }
  function los() { if (!laeuft && an) { laeuft = true; zuletzt = performance.now(); requestAnimationFrame(bild); } }

  // Würfel im Becher (Öffnung oben) durcheinanderwirbeln
  function imBecher(t, m) {
    B.updateMatrixWorld();
    D.forEach((d, i) => {
      const s = i ? -1 : 1, f = 15 + i * 3.1; v1.set(s * .42 + Math.sin(t * f + i) * .3, .62 - Math.abs(Math.sin(t * f * .8 + i * 2)) * .85, Math.cos(t * f * 1.1 + i) * .45).applyMatrix4(B.matrixWorld);
      d.position.lerpVectors(ws[i], v1, m); v2.set(Math.sin(t * 3 + i), Math.cos(t * 2.3), Math.sin(t * 1.7 + 1)).normalize(); d.quaternion.copy(wq[i]).premultiply(new Quaternion().setFromAxisAngle(v2, t * 13 * m));
    });
  }
  const da = x => { B.visible = x; D.forEach(d => d.visible = x); };
  const api = {
    leer() { held = false; guckZiel = guck = 0; kam = 'tisch'; da(false); los(); },   // nur der Tisch (Siegerehrung)
    groesse, funken,
    raender(o, u, sofort, s = 0) { zo = o; zu_ = u; if (sofort || s !== seite) { seite = s; oben = o; unten = u; rand(); } los(); },
    pause(x) { an = !x; if (an) los(); },
    held() { da(true); held = true; kam = 'held'; w = [2, 1]; platz = [[-.35, 1.5, .35], [.95, 1.25, -.5]]; lege(); B.position.set(-.35, 1.56, -1.0); B.rotation.set(PI / 2 - .1, 0, 0); B.rotation.set(-PI / 2 + .07, 0, -.35); los(); },
    // Rundenbeginn: Würfel liegen offen, Becher steht dahinter
    offen(a, sofort) { da(true); held = false; guckZiel = guck = 0; kam = 'tisch'; if (a) w = a; mische(); lege(); if (sofort) neben(); else { const p = B.position.clone(), q = B.quaternion.clone(); neben(); const z = B.position.clone(); tween(.6, t => { B.position.lerpVectors(p, z, t); B.quaternion.slerpQuaternions(q, new Quaternion(), t); }); } los(); },
    // Nach dem Neuladen: Becher liegt schon über den Würfeln
    verdeckt(a) { da(true); held = false; w = a; mische(); lege(); zu(); kam = 'tisch'; los(); },
    // Schütteln, solange halten() wahr ist, dann auf den Tisch knallen
    async wurf(ergebnis, halten) {   // ergebnis: Augen oder Funktion (Lobby: der Server würfelt, das Ergebnis kommt erst während des Schüttelns)
      held = false; guckZiel = guck = 0; kam = 'wurf'; schuettel = true;
      const abgedeckt = Math.hypot(B.position.x, B.position.z) < .5; if (abgedeckt) D.forEach(d => d.quaternion.copy(zufall()));
      D.forEach((d, i) => { ws[i].copy(d.position); wq[i].copy(d.quaternion); });
      const p0 = B.position.clone(), q0 = B.quaternion.clone(), qh = new Quaternion().setFromEuler(new Euler(PI + .5, 0, .12));
      klang.schieb?.();
      await tween(.55, (e, t) => { B.position.lerpVectors(p0, v2.set(0, 2.55, 0), e); B.position.y += Math.sin(t * PI) * .7; B.quaternion.slerpQuaternions(q0, qh, e); D.forEach((d, i) => { ws[i].y = W / 2 + Math.sin(t * PI) * 2.4; }); imBecher(t * .4, clamp(t * 1.6 - .55, 0, 1) ** 1.5); });
      let t = .4, naechst = 0; const start = zeit;
      await new Promise(ok => { anim.add({ schritt: dt => {
        t += dt; const s = zeit - start, st = Math.min(1, s * 4);
        B.position.set(Math.sin(t * 21) * .3 * st, 2.55 + Math.abs(Math.sin(t * 17)) * .55 * st, Math.sin(t * 13) * .16 * st); B.rotation.set(PI + .5 + Math.sin(t * 19) * .17 * st, 0, .12 + Math.sin(t * 23) * .22 * st); imBecher(t, 1);
        if (s > naechst) { klang.klapper?.(); naechst = s + rnd(.075, .035); }
        if (s > .85 && !(halten && halten() && s < 9)) { ok(); return true; }
      } }); los(); });
      w = (typeof ergebnis === 'function' ? ergebnis() : ergebnis) || w; mische(); const p1 = B.position.clone(), q1 = B.quaternion.clone(); D.forEach((d, i) => { ws[i].copy(d.position); wq[i].copy(d.quaternion); });
      await tween(.16, e => { B.position.y = p1.y + e * .75; });
      p1.copy(B.position);
      await tween(.23, (e, t) => { B.position.lerpVectors(p1, v2.set(0, HM, 0), e); B.quaternion.slerpQuaternions(q1, new Quaternion(), Math.min(1, t * 1.25)); B.updateMatrixWorld(); D.forEach((d, i) => { v1.set(platz[i][0], W / 2, platz[i][1]); d.position.lerpVectors(ws[i], v1, e); d.quaternion.slerpQuaternions(wq[i], lage(w[i], platz[i][2]), e); }); }, E.in);
      zu(); lege(); wackel = .16; klang.knall?.(); kam = 'tisch'; schuettel = false; await warte(.3);
    },
    guck(x) { if (schuettel || held) return; if (!!guckZiel === !!x) return; guckZiel = x ? 1 : 0; klang.kipp?.(); los(); },
    async aufdecken(a) {
      guckZiel = 0; if (a && (a[0] !== w[0] || a[1] !== w[1])) { w = a; lege(); } zu(); kam = 'auf'; klang.trommel?.();
      await tween(1.15, (e, t) => { const s = t * t; B.rotation.set(Math.sin(t * 60) * .035 * s, 0, Math.sin(t * 47) * .045 * s); B.position.y = HM + Math.abs(Math.sin(t * 38)) * .1 * s; });
      klang.auf?.(); const p = new Vector3(0, HM, 0);
      const weg = tween(.62, (e, t) => { B.position.set(p.x + e * 1.2, p.y + e * 7.5, -e * 3.4); B.rotation.set(-e * 1.3, 0, -e * .6); }, E.out);
      if (w[0] + w[1] === 3) { funken(); klang.gold?.(); }
      await weg;
    },
    // Test: Lage der oberen Augen
    obenAuf: () => D.map(d => { const u = new Vector3(0, 1, 0).applyQuaternion(d.quaternion.clone().invert()), a = [u.x, -u.x, u.y, -u.y, u.z, -u.z]; return SEITEN[a.indexOf(Math.max(...a))]; }), lage: () => ({ x: B.position.x, y: B.position.y, z: B.position.z, guck })
  };
  addEventListener('resize', groesse); document.addEventListener('visibilitychange', () => api.pause(document.hidden));
  groesse(); neben(); lege(); return api;
}
