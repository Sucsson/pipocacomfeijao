// 18/12/2026 (André): filtro "Premiados" (Oscar + Cannes) e emblema de Cannes nos cards
import fs from 'node:fs';
const R = new URL('../functions', import.meta.url).pathname, P = new URL('../public', import.meta.url).pathname;
const CATALOG = (await import(R + '/_catalog.js')).default, CANNES = (await import(R + '/_cannes.js')).default;
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const T = new Set(CATALOG.map((d) => d[0]));
ok(Object.keys(CANNES).every((t) => T.has(t)), 'todo título do _cannes.js existe no catálogo');
ok(Object.values(CANNES).every((v) => v === 'v' || v === 'i'), "valores só 'v' (premiado) ou 'i' (concorreu)");
ok(CANNES['Reality (2012)'] === 'v' && CANNES['Parasita (2019)'] === 'v' && CANNES['Dente Canino (2009)'] === 'v' && CANNES['Holy Motors (2012)'] === 'i' && !CANNES['Druk: Mais uma Rodada (2020)'] && !CANNES['Sonhos (1990)'], 'premiados, concorrente e casos que não contam (selo 2020, fora de competição)');
const cat = fs.readFileSync(R + '/api/catalog.js', 'utf8');
ok(/OSCAR\[w\[0\]\] \|\| '', CANNES\[w\[0\]\] \|\| '', SABIA\[w\[0\]\] \|\| '', REPETE\[w\[0\]\] \|\| '', INSTA\[w\[0\]\] \? 1 : ''\]/.test(cat), 'catálogo entrega Cannes no campo 26');
const app = fs.readFileSync(P + '/app.js', 'utf8'), idx = fs.readFileSync(P + '/index.html', 'utf8');
ok(/<select id="osc" aria-label="Premiados">.*<option value="ci">🌴 Concorreram em Cannes<\/option><option value="cv">🌴 Premiados em Cannes<\/option><\/select>/.test(idx), 'filtro "Premiados" com as opções de Cannes');
ok(/o === 'cv' \? d\[26\] === 'v' : o === 'ci' \? !!d\[26\]/.test(app), "'Concorreram' inclui os premiados; 'Premiados' só os premiados");
ok(/class="cnn"/.test(app) && /class="cnn ci"/.test(app) && /\+ cnnHTML\(d\)/.test(app) && /\.cnn\{/.test(idx) && /\.cnn\.ci\{/.test(idx), 'emblema cheio para premiado e contornado para quem concorreu, junto do selo do Oscar');
ok(/cat\[0\]\.length >= 30/.test(app), 'cópia antiga do catálogo (sem Cannes) é descartada');
console.log(`${f ? f + ' falha(s)' : 'tudo ok'}`); if (f) process.exit(1);
