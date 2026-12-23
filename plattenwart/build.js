// Fügt src/* zu einer einzigen, doppelklickbaren Datei zusammen: plattenwart.html
const fs = require('fs'), p = f => fs.readFileSync(__dirname + '/src/' + f, 'utf8');
let h = p('page.html').replace('<!--GUIDE-->', () => p('guide.html'));
for (const [k, f] of [['STYLE', 'style.css'], ['ENGINE', 'engine.js'], ['DEMO', 'demo.js'], ['APP', 'app.js']]) h = h.replace(`/*${k}*/`, () => p(f));
fs.writeFileSync(__dirname + '/plattenwart.html', h);
console.log('plattenwart.html', Math.round(h.length / 1024) + ' KB');
