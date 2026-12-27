// Story 3: Mango is on a diet. Officially.
export default {
  title: 'Di Diet',
  hook: 'one cat, three dinners',
  sets: ['scaleRoom', 'porchA', 'porchB', 'porchC'],
  base: { fat: 1.1, y: 0.22, z: 0.2 },
  beats: [
    { id: 'vet', say: 'Di vet say mi too ROUND.', ipa: 'di vˈɛt sˌie mi tˌuː ɹˈoun.', cam: { d: 6.6, y: 1.9 }, pose: { lid: 0.35, brow: 0.8, ears: 0.4, wag: 1.6 }, post: 0.3 },
    { id: 'fluffy', say: 'Eh-eh! Mi nuh round. Mi FLUFFY!', ipa: 'ˈɛ ˈɛː! mi nʌ ɹˈoun. mi flˈʌːfi!', cam: { d: 4.1, y: 1.9 }, pose: { lid: 0.62, headX: -0.14, headZ: 0.08, browY: 0.7 }, post: 0.3, fx: [{ kind: 'sparkle', x: 0.5, y: 0.28, dt: 0.9, dur: 1.6 }], sfx: [{ name: 'ding', dt: 1.0 }] },
    { id: 'step', who: 'mommy', say: 'Mango, look pon di scale.', ipa: 'mˈaŋɡo, lˈʊk pan di skˈiel.', cam: { d: 6.6, y: 2.0 }, pose: { headX: 0.4, lookY: -1, lid: 0.1 }, post: 0.5, sfx: [{ name: 'beeps', dt: 0.5 }], fx: [{ kind: 'scale', dt: 0.3, dur: 99, until: 'liar' }] },
    { id: 'liar', say: 'Cho! Di scale a LIAR!', ipa: 'ʧˈuo! di skˈiel a lˈaːja!', cam: { d: 3.6, y: 1.95 }, pose: { lid: 0.4, brow: 1, headX: 0.05, ears: 0.6 }, post: 0.35 },
    { id: 'snack', who: 'mommy', say: 'No more snacks fi you!', ipa: 'nˈuo mˈuoɹ snˈaks fi jˈuː!', cam: { d: 5.0, y: 1.8 }, pose: { lid: 0, pupil: 1.45, brow: -1, browY: 0.8, ears: 0.7, wag: 0 }, post: 0.35, sfx: [{ name: 'dun', dt: 0.1 }] },
    { id: 'okay', say: 'Okay, Mommy. Mi a go be strong.', ipa: 'ˈuokˈie, mˈami. mi a ɡˌuo bˌi stɹˈaŋ.', cam: { d: 4.2, y: 1.9 }, pose: { lid: 0.3, brow: -0.7, headZ: 0.1 }, post: 0.3 },
    { id: 'break', say: 'Breakfast, mi eat a Mommy yard.', ipa: 'bɹˈɛkfas, mi ˈiːt a mˈami jˈaɹd.', cam: { d: 7.4, y: 2.05, snap: true }, pose: { lid: 0.3, wag: 1.6, lookY: -0.4, headX: 0.12 }, set: 'porchA', post: 0.15, sfx: [{ name: 'whoosh', dt: 0 }], fx: [{ kind: 'sign', text: 'MOMMY', sub: '7:00', color: '#e8505b', dt: 0.05, dur: 99 }] },
    { id: 'lunch', say: 'Lunch, mi eat a Miss Pat.', ipa: 'lˈʌnʧ, mi ˈiːt a mˈɪs pˈat.', cam: { d: 7.4, y: 2.05, snap: true }, pose: { fat: 1.2, lid: 0.35, wag: 1.8, headZ: 0.06 }, set: 'porchB', post: 0.15, sfx: [{ name: 'whoosh', dt: 0 }], fx: [{ kind: 'sign', text: 'MISS PAT', sub: '12:00', color: '#3f9e5b', dt: 0.05, dur: 99 }] },
    { id: 'dinner', say: 'Dinner, mi eat a Mista Brown.', ipa: 'dˈɪna, mi ˈiːt a mˈɪsta bɹˈoun.', cam: { d: 7.4, y: 2.05, snap: true }, pose: { fat: 1.36, lid: 0.45, wag: 1.8, headZ: -0.06 }, set: 'porchC', post: 0.2, sfx: [{ name: 'whoosh', dt: 0 }], fx: [{ kind: 'sign', text: 'MISTA BROWN', sub: '18:00', color: '#5b4bb0', dt: 0.05, dur: 99 }] },
    { id: 'name', say: 'Him call mi... Kevin.', ipa: 'ɪm kˈaːl mi… kˈɛvɪn.', cam: { d: 5.4, y: 2.3 }, pose: { fat: 1.36, lid: 0.55, brow: -0.1, headZ: 0 }, set: 'porchC', post: 0.6, sfx: [{ name: 'cricket', dt: 0.1, from: 'end' }], fx: [{ kind: 'sign', text: 'KEVIN', sub: 'good boy', color: '#5b4bb0', dt: 0.9, dur: 99 }] },
    { id: 'why', who: 'mommy', say: 'Mango! How yuh get so BIG?!', ipa: 'mˈaŋɡo! hˈou jʌ ɡɛt sˌuo bˈɪɡ?', cam: { d: 7.2, y: 1.8, snap: true }, pose: { fat: 1.62, lid: 0, pupil: 0.7, browY: 0.8, ears: 0.3 }, post: 0.5, sfx: [{ name: 'boing', dt: 0 }], fx: [{ kind: 'pop', text: '?!', color: '#ff5a4f', x: 0.76, y: 0.2, dt: 0.1, dur: 1.4, size: 150 }] },
    { id: 'stress', say: '...Must be STRESS.', ipa: 'mˈʌs bi stɹˈɛs.', cam: { d: 4.6, y: 1.9 }, pose: { fat: 1.62, lid: 0.62, brow: -0.5, headZ: 0.07, wag: 0.5 }, post: 0.35 },
    { id: 'burp', dur: 1.25, voice: 'burp', cam: { d: 4.2, y: 1.95 }, pose: { fat: 1.62, lid: 0.35, browY: 0.8, pupil: 0.8, headX: -0.06 }, fx: [{ kind: 'pop', text: '*burp*', color: '#ffffff', x: 0.68, y: 0.3, dt: 0.1, dur: 1.1, size: 92, rot: -0.08 }] },
  ],
  update() {},
};
