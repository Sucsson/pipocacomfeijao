// 29/12/2026 (André): o "Você sabia?" do card nunca repete o que está no painel Bastidores.
import fs from 'node:fs';
import CAT from '../functions/_catalog.js'; import TEC from '../functions/_tecnica.js'; import BAST from '../functions/_bastidores.js';
import { SABIA, REPETE } from '../functions/_sabia.js';
let f = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FALHOU ') + m); if (!c) f++; };
const W = (s) => new Set((String(s || '').toLowerCase().match(/[\p{L}\d]+/gu) || []).filter((w) => w.length > 4));
const par = (a, b) => { const x = W(a), y = W(b); let n = 0; x.forEach((w) => { if (y.has(w)) n++; }); return n / Math.max(1, Math.min(x.size, y.size)); };
const T = new Set(CAT.map((d) => d[0]));
ok(Object.keys(REPETE).every((t) => T.has(t)), 'todo título de REPETE existe no acervo');
ok(Object.values(REPETE).every((r) => Object.keys(r).every((k) => ['b', 'cu', 'pr', 'ba', 'el'].includes(k))), 'REPETE só mexe em b, cu, pr, ba, el');
const ruim = [];
for (const [t, s] of Object.entries(SABIA)) { const r = REPETE[t] || {}, x = TEC[t] || {};
  for (const [k, v] of [['b', 'b' in r ? r.b : BAST[t]], ['cu', 'cu' in r ? r.cu : x.cu]]) if (v && par(s, v) >= 0.5) ruim.push(`${t} [${k}]`); }
ok(!ruim.length, 'nenhum "Você sabia?" escrito à mão repete o painel' + (ruim.length ? ': ' + ruim.join(', ') : ''));
const app = fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8');
ok(/const bastSem = /.test(app) && /hasB\(d\) \? bastSem\(d, sab\)/.test(app), 'o card monta o painel com bastSem');
if (f) process.exit(1); console.log('TUDO OK');
