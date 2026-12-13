// Packt alle Dateien aus public/ in src/assets.gen.js, damit der Worker sie selbst ausliefert.
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join, relative, extname } from 'node:path';

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json' };
const out = {};
(function walk(dir) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) { walk(p); continue; }
    const ext = extname(f);
    if (!TYPES[ext]) continue;
    const bin = !/^text|json|svg/.test(TYPES[ext]);
    out['/' + relative('public', p).split('\\').join('/')] = { type: TYPES[ext], b64: bin, body: readFileSync(p, bin ? 'base64' : 'utf8') };
  }
})('public');
writeFileSync('src/assets.gen.js', 'export default ' + JSON.stringify(out) + ';\n');
console.log('Assets gepackt:', Object.keys(out).length);
