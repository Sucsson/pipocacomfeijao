// 28/12/2026 (André): o site não mostra mais onde assistir: nem plataforma, nem botão, nem link, nem promessa nos textos.
import fs from 'fs';
let ok = 0, bad = 0; const t = (c, m) => { c ? ok++ : bad++; console.log((c ? '✅ ' : '❌ ') + m); };
const L = (f) => fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8');
const semCom = (s) => s.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '').replace(/ \/\/ \d\d\/\d\d\/.*$/gm, '');
for (const f of ['public/app.js', 'public/index.html', 'public/termos.html', 'functions/_middleware.js', 'functions/_recupera.js']) {
  const s = semCom(L(f));
  t(!/onde assistir|data-onde=|watchUrl/i.test(s), f + ': sem "onde assistir" nem plataformas');
}
t(!/justwatch|google\.com\/search|youtube\.com\/results/i.test(L('public/app.js')), 'nenhum link de busca no lugar');
t(/não informa nem garante onde cada filme está disponível/.test(L('public/termos.html')), 'Termos dizem que o site não informa onde assistir');
console.log(`\n${ok} ok, ${bad} falharam`); if (bad) process.exit(1);
