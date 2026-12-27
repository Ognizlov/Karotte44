// Story 2: three in the morning and the bowl is "empty".
export default {
  title: '3 A.M.',
  hook: 'the bowl is only 98% full',
  sets: ['kitchen'],
  light: 'night',
  base: { z: -0.1 },
  beats: [
    { id: 'three', say: "Three o'clock inna di mawnin.", ipa: 'tɹˈiː aklˈak ˈɪna di mˈaːnɪn.', cam: { d: 8.4, y: 2.5 }, pose: { lid: 0.3, wag: 0.6 }, post: 0.3, sfx: [{ name: 'tick', dt: 0 }, { name: 'tick', dt: 0.5 }, { name: 'tick', dt: 1.0 }, { name: 'tick', dt: 1.5 }] },
    { id: 'bowl', say: 'Mi look inna mi food bowl.', ipa: 'mi lˈʊk ˈɪna mi fˈuːd bˌuol.', cam: { d: 5.6, y: 1.45 }, pose: { headX: 0.5, lookY: -1, lid: 0.1, z: 0.1 }, post: 0.3 },
    { id: 'bottom', say: 'Cho! Mi can see di BOTTOM!', ipa: 'ʧˈuo! mi kjˈan sˌiː di bˈaːtʌm!', cam: { d: 2.5, y: 0.35, tz: 1.75, h: 2.9 }, pose: { headX: 0.5, lookY: -1, lid: 0, z: 0.1 }, post: 0.55, sfx: [{ name: 'dun', dt: 0.9 }], fx: [{ kind: 'arrow', text: 'EMPTY', x: 0.5, y: 0.5, dt: 0.6, dur: 2.2 }] },
    { id: 'dead', say: 'Mi a go STARVE!', ipa: 'mi a ɡˌuo stˈaːɹv!', cam: { d: 7.0, y: 1.25 }, pose: { lie: 1, lid: 0.75, brow: -0.9, ears: 0.5, wag: 0.1, x: 0.2, z: -0.1 }, post: 0.4, sfx: [{ name: 'thud', dt: 0.05 }, { name: 'violin', dt: 0.2 }], fx: [{ kind: 'tear', x: 0.66, y: 0.43, dt: 0.5, dur: 1.6 }] },
    { id: 'call', say: 'So mi call Mommy. Nice and soft.', ipa: 'sˈuo mi kˈaːl mˈami. nˈais an sˈaf.', cam: { d: 4.4, y: 1.75 }, pose: { lid: 0.45, headZ: 0.12, brow: -0.4, browY: 0.5 }, post: 0.35, fx: [{ kind: 'sparkle', x: 0.5, y: 0.3, dt: 0.2, dur: 2 }] },
    { id: 'meow', say: 'MIAAAAOOOW!!!', voice: 'meow', cam: { d: 2.9, y: 1.62, shake: 1, snap: true }, pose: { headX: -0.3, lid: 0.9, brow: 0.9, ears: 0.8, squash: 1.1 }, post: 0.3, big: true, fx: [{ kind: 'burst', dt: 0, dur: 1.5 }] },
    { id: 'wake', who: 'mommy', say: "Mango! A three inna di mawnin!", ipa: 'mˈaŋɡo! a tɹˈiː ˈɪna di mˈaːnɪn!', cam: { d: 5.2, y: 1.9 }, pose: { lid: 0.12, headY: 0.3, lookX: 0.6, browY: 0.6, wag: 1.5 }, post: 0.25, sfx: [{ name: 'click', dt: 0 }] },
    { id: 'shake', say: 'Mommy come. She shake di bowl.', ipa: 'mˈami kˈʌm. ʃi ʃˈiek di bˈuol.', cam: { d: 4.4, y: 0.95, tz: 0.9, h: 2.4 }, pose: { headX: 0.45, lookY: -1, lid: 0, pupil: 1.3, z: 0.1 }, post: 0.35, sfx: [{ name: 'kibble', dt: 0.95 }] },
    { id: 'full', say: 'It full again!', ipa: 'ɪt fˈʊl aɡˈɛn!', cam: { d: 2.6, y: 0.35, tz: 1.75, h: 2.9 }, pose: { headX: 0.45, lookY: -1, lid: 0, z: 0.1 }, post: 0.3, sfx: [{ name: 'choir', dt: 0 }], fx: [{ kind: 'sparkle', x: 0.5, y: 0.45, dt: 0, dur: 1.8 }] },
    { id: 'mir', say: 'Eh-eh! A MIRACLE!', ipa: 'ˈɛ ˈɛː! a mˈɪːɹakl!', cam: { d: 3.9, y: 1.75 }, pose: { headX: -0.28, lookY: 1, lid: 0, pupil: 1.4, brow: -0.6, browY: 1 }, post: 0.4, fx: [{ kind: 'halo', dt: 0, dur: 1.8 }] },
    { id: 'eat', who: 'mommy', say: 'Good. Now eat.', ipa: 'ɡˈʊd. nˈou ˈiːt.', cam: { d: 5.4, y: 1.55 }, pose: { headX: 0.3, lookY: -1, lid: 0.3 }, post: 0.75 },
    { id: 'hungry', say: '...Mi nuh hungry.', ipa: 'mi nʌ ˈʌŋɡɹi.', cam: { d: 4.4, y: 1.85 }, pose: { headX: 0, lid: 0.62, brow: 0.1, headZ: -0.05, wag: 0.4 }, post: 0.9, sfx: [{ name: 'cricket', dt: 0, from: 'end' }], fx: [{ kind: 'dots', from: 'end', x: 0.5, y: 0.13, dt: 0.05, dur: 0.9 }] },
  ],
  update(w, T) {
    w.lightOn = T.p('wake', 0.12, 0);
    const s = T.since('shake');
    const { bowl, spot, fill } = w.set;
    const k = s > 0.95 && s < 1.7 ? 1 : 0;
    bowl.position.x = k * Math.sin(s * 55) * 0.07;
    bowl.rotation.z = k * Math.sin(s * 47) * 0.07;
    spot.visible = !(s > 1.35);
    fill.visible = s > 1.35;
  },
};
