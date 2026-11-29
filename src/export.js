// Collects everything needed for an analysis into ONE file:  npm run export  ->  export.txt
// (report, diagnosis of all trades and of the last 24 h, optimizer report, active settings, bot starts)
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const root = path.join(__dirname, '..');
const out = [];
const add = (title, text) => out.push(`\n==================== ${title} ====================\n${text.trim()}\n`);
const run = (args) => {
  try { return execFileSync(process.execPath, args, { cwd: root, encoding: 'utf8', maxBuffer: 50 * 1024 * 1024, timeout: 10 * 60000 }); }
  catch (e) { return `FEHLER: ${(e.stdout || '') + (e.stderr || e.message)}`; }
};

add('Zeitpunkt', new Date().toString());
let pkgVersion = '?';
try { pkgVersion = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version; } catch {}
let commit = '?';
try { commit = execFileSync('git', ['log', '-1', '--format=%h %s'], { cwd: root, encoding: 'utf8' }).trim(); } catch {}
add('Version', `package ${pkgVersion} · git ${commit}`);
add('Report (alle Trades)', run(['src/report.js']));
add('Diagnose (alle Trades)', run(['src/diagnose.js']));
add('Diagnose (letzte 24 h)', run(['src/diagnose.js', '--hours', '24']));
add('Optimizer', run(['src/optimizer.js']));
let tuned = 'keine (Startwerte aus config.json)';
try { tuned = fs.readFileSync(path.join(root, 'data', 'tuned.json'), 'utf8'); } catch {}
add('Vom Optimizer übernommene Werte (data/tuned.json)', tuned);
try {
  const cfg = JSON.parse(fs.readFileSync(path.join(root, 'config.json'), 'utf8'));
  add('Einstellungen (config.json: Strategie, Einsatz, Optimizer)', JSON.stringify({ strategy: cfg.strategy, executor: cfg.executor, graduation: cfg.graduation, optimizer: cfg.optimizer }, null, 2));
} catch {}
try {
  const lines = fs.readFileSync(path.join(root, 'log.txt'), 'utf8').split('\n');
  add('Starts und Optimizer-Entscheidungen (log.txt)', lines.filter((l) => /\[system\] INFO Start – |\[optimizer\] INFO (APPLY|KEEP)|\[optimizer\] ERROR/.test(l)).slice(-60).map((l) => l.slice(0, 400)).join('\n'));
} catch { add('log.txt', 'nicht gefunden'); }

const file = path.join(root, 'export.txt');
fs.writeFileSync(file, out.join(''));
console.log(`Fertig: ${file}\nDiese Datei bitte an Claude schicken (im Chat anhängen oder den Inhalt hineinkopieren).`);
