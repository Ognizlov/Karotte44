// node film/times.mjs <song> : songs/<song>/text.js with [[['WORD', second], ...], ...] -> work/<song>/timeline.json for the 3D films
import fs from 'node:fs';
const n = process.argv[2], L = (await import(`../songs/${n}/text.js`)).default;
fs.mkdirSync(`work/${n}`, { recursive: true });
fs.writeFileSync(`work/${n}/timeline.json`, JSON.stringify({ lines: L.map((l) => l.map(([w, start]) => ({ w, start }))) }));
