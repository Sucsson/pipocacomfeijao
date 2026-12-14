// 14/12/2026 (André): filtro avançado do Oscar e selo nos vencedores
import fs from 'node:fs';
const R = new URL('../functions', import.meta.url).pathname, P = new URL('../public', import.meta.url).pathname;
const CATALOG = (await import(R + '/_catalog.js')).default, OSCAR = (await import(R + '/_oscar.js')).default;
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const T = new Set(CATALOG.map((d) => d[0]));
ok(Object.keys(OSCAR).every((t) => T.has(t)), 'todo título do _oscar.js existe no catálogo');
ok(Object.values(OSCAR).every((v) => v === 'v' || v === 'i'), "valores só 'v' (venceu) ou 'i' (indicado)");
ok(OSCAR['Parasita (2019)'] === 'v' && OSCAR['Bugonia (2025)'] === 'i' && !OSCAR['Thelma (2017)'] && !OSCAR['Em Chamas (2018)'], 'vencedor, indicado e pré-candidatos que não foram indicados');
const app = fs.readFileSync(P + '/app.js', 'utf8'), idx = fs.readFileSync(P + '/index.html', 'utf8');
ok(/<select id="osc"[^>]*><option value="">🏆 Oscar: todos<\/option><option value="i">🏆 Indicados ao Oscar<\/option><option value="v">🏆 Venceram o Oscar<\/option>/.test(idx), 'filtro avançado com as 3 opções');
ok(/MV\(selOs\)\.some\(\(o\) => \(o === 'v' \? d\[25\] === 'v' : !!d\[25\]\)\)/.test(app), "'Indicados' inclui os vencedores; 'Venceram' só os vencedores");
ok((app.match(/\$\{oscHTML\(d\)\}/g) || []).length === 2 && /d\[25\] === 'v'/.test(app) && /\.osc\{/.test(idx), 'selo no card do catálogo e no filme sorteado, só para quem venceu');
console.log(`${f ? f + ' falha(s)' : 'tudo ok'}`); if (f) process.exit(1);
