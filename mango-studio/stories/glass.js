// Story 1: Mango and the glass on the table.
const ON = 1.24; // table height
export default {
  title: 'Di Glass',
  hook: 'gravity did it',
  sets: ['livingRoom'],
  props: ['glass'],
  base: { y: ON, z: 0.0, x: -0.25 },
  beats: [
    { id: 'put', say: 'Mommy put har glass pon di table.', ipa: 'mˈami pˌʊt aɹ ɡlˈaːs pˌan di tˈiebl.', cam: { d: 8.2, y: 2.35 }, pose: { headY: 0.35, headZ: -0.06, lookX: 0.8, lid: 0.2 }, post: 0.25 },
    { id: 'look', say: 'Mi look pon di glass.', ipa: 'mi lˈʊk pˌan di ɡlˈaːs.', cam: { d: 5.0, y: 2.75, x: 0.15 }, pose: { headY: 0.55, headX: 0.22, lookX: 1, lookY: -0.6, pupil: 1.35, lid: 0, browY: 0.8, wag: 1.8 }, post: 0.35, sfx: [{ name: 'ding', dt: -0.1, from: 'end' }] },
    { id: 'no', who: 'mommy', say: 'Mango. No.', ipa: 'mˈaŋɡo… nˈoː.', cam: { d: 5.0, y: 2.75, x: 0.15 }, pose: { headY: 0, lookX: 0, lid: 0.35, brow: -0.2, ears: 0.25 }, post: 0.4 },
    { id: 'lookm', say: 'Mi look pon Mommy.', ipa: 'mi lˈʊk pˌan mˈami.', cam: { d: 3.7, y: 2.95 }, pose: { lid: 0.52, headZ: 0.05, wag: 0.4 }, post: 0.3 },
    { id: 'touch', say: 'Mi touch it. Likkle bit.', ipa: 'mi tˈʌʧ ɪt. lˈɪːkl bˈɪt.', cam: { d: 6.2, y: 2.35, x: 0.4 }, pose: { headY: 0, lid: 0.5, armR: 0.25, armRz: 0.86, bodyZ: -0.06, wag: 2 }, post: 0.35, sfx: [{ name: 'scrape', dt: 0.35 }] },
    { id: 'dare', who: 'mommy', say: "Mango! Don't yuh DARE!", ipa: 'mˈaŋɡo! dˈuont ju dˈɛːɹ!', cam: { d: 5.4, y: 2.55, x: 0.35 }, pose: { headY: -0.15, lid: 0, pupil: 1.4, browY: 1, armR: 0.25, armRz: 0.9, ears: 0.6, wag: 0 }, post: 0.35, fx: [{ kind: 'pop', text: '!', color: '#ff5a4f', x: 0.82, y: 0.16, dt: 0, dur: 1.2, size: 150 }] },
    { id: 'nuttin', say: 'Mi nah do nutten.', ipa: 'mi nˈaː dˌuː nˈʌtn.', cam: { d: 6.0, y: 2.25, x: 0.5 }, pose: { headY: -0.1, headX: -0.12, lid: 0.72, browY: 0.7, armR: 0.25, armRz: 0.98, bodyZ: -0.1, wag: 2 }, post: 0.25, sfx: [{ name: 'scrape', dt: 0.1 }, { name: 'scrape', dt: 0.75 }] },
    { id: 'fall', dur: 1.7, cam: { d: 8.4, y: 1.7, x: 0.7, snap: true }, pose: { headY: 0.6, headX: 0.3, lookX: 1, lookY: -1, lid: 0, pupil: 1.4, browY: 0.8, armR: 0.2, armRz: 1.15, bodyZ: -0.12 }, sfx: [{ name: 'whistle', dt: 0.0 }, { name: 'crash', dt: 0.62 }], fx: [{ kind: 'pop', text: 'CRASH!', color: '#ffd829', x: 0.62, y: 0.5, dt: 0.62, dur: 1.0, size: 165, rot: -0.09 }] },
    { id: 'mango', who: 'mommy', say: 'MANGO!!!', ipa: 'mˈaŋɡˈoː.', cam: { d: 4.4, y: 2.8, shake: 0.6 }, pose: { lid: 0, pupil: 0.55, ears: 1, wag: 0, squash: 0.93, browY: 1 }, post: 0.45 },
    { id: 'me', say: 'Eh-eh! A nuh me!', ipa: 'ˈɛ ˈɛː! a nˈʌ mˈiː!', cam: { d: 3.5, y: 2.95 }, pose: { lid: 0.3, brow: -0.7, browY: 0.4, headZ: 0.13, wag: 0.5 }, post: 0.3 },
    { id: 'grav', say: 'A GRAVITY do dat!', ipa: 'a ɡɹˈaːvɪti dˌuː dˈat!', cam: { d: 5.3, y: 2.95 }, pose: { lid: 0.45, brow: 0.35, headX: -0.1, headZ: -0.05 }, post: 0.6, fx: [{ kind: 'card', title: 'SCIENCE', source: '(source: Mango)', bars: [['GRAVITY', 1, '#4fbf67'], ['MANGO', 0.04, '#e8505b']], dt: 0.2, dur: 2.0 }] },
    { id: 'new', say: 'Mommy buy a new glass.', ipa: 'mˈami bˈai a njˈuː ɡlˈaːs.', cam: { d: 6.6, y: 2.35, x: 0.35 }, pose: { headY: 0.4, lookX: 0.8, lid: 0.25 }, post: 0.35, sfx: [{ name: 'pop', dt: 0 }], fx: [{ kind: 'sparkle', x: 0.72, y: 0.47, dt: 0, dur: 1.8 }] },
    { id: 'like', say: 'Hee hee... Mi like di new glass.', ipa: 'hˈiː hˈiː… mi lˈaik di njˈuː ɡlˈaːs.', cam: { d: 3.6, y: 2.95 }, pose: { headY: 0, lookX: 0, lid: 0.55, brow: 0.7, wag: 2.2, pupil: 1.35 }, post: 0.35, sfx: [{ name: 'sting', dt: -0.15, from: 'end' }] },
    { id: 'again', dur: 0.95, cam: { d: 6.0, y: 2.3, x: 0.5 }, pose: { headY: 0, lid: 0.6, brow: 0.7, armR: 0.25, armRz: 0.98, bodyZ: -0.1, wag: 2.2 }, sfx: [{ name: 'scrape', dt: 0.2 }] },
    { id: 'black', dur: 1.15, black: true, cam: { d: 6 }, pose: {}, sfx: [{ name: 'crash', dt: 0.15 }] },
  ],
  update(w, T) {
    const g = w.props.glass;
    const x0 = 0.95;
    let x = x0 + 0.26 * T.p('touch', 0.45, 0.35) + 0.3 * T.p('nuttin', 0.35, 0.1) + 0.3 * T.p('nuttin', 0.35, 0.75);
    let y = w.set.tableY;
    let rot = 0;
    const f = T.since('fall');
    g.visible = true;
    if (f > 0) {
      const k = Math.min(f, 0.62);
      x += k * 0.75;
      y = Math.max(0.05, y - Math.max(0, k - 0.12) ** 2 * 5.0);
      rot = -k * 3.2;
      if (f >= 0.62) g.visible = false;
    }
    w.shards(T.since('new') > 0 ? 0 : f - 0.62, x, 0.6);
    if (T.since('new') > 0) {
      g.visible = true;
      const s = T.p('new', 0.35, 0);
      g.scale.setScalar(s < 1 ? s * 1.15 + 0.001 : 1);
      x = x0 + 0.5 * T.p('again', 0.6, 0.2);
      y = w.set.tableY;
      rot = 0;
    } else g.scale.setScalar(1);
    g.position.set(x, y, 0.72);
    g.rotation.z = rot;
  },
};
