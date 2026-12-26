// Bündelt client/ (Oberfläche + 3D-Szene) zu src/spiel.txt.  Aufruf: node maexchen/build.mjs  (vorher node shared/build.mjs)
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const D = import.meta.dirname, o = await build({ entryPoints: [path.join(D, 'client/spiel.js')], bundle: true, minify: true, format: 'iife', target: 'es2021', charset: 'utf8', legalComments: 'none', write: false });
const t = o.outputFiles[0].text, v = crypto.createHash('sha256').update(t).digest('hex').slice(0, 10);
fs.writeFileSync(path.join(D, 'src/spiel.txt'), t); fs.writeFileSync(path.join(D, 'src/spiel-version.js'), `export default '${v}';\n`);
console.log('spiel', t.length, v);
