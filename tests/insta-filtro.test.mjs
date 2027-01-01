// 01/01/2027 (André): filtro dos filmes citados nos vídeos do Instagram
import fs from 'node:fs';
const R = new URL('../functions', import.meta.url).pathname, P = new URL('../public', import.meta.url).pathname;
const CATALOG = (await import(R + '/_catalog.js')).default, INSTA = (await import(R + '/_insta.js')).default;
const { PALAVRAS } = await import(R + '/_palavras.js'), { linhaCatalogo } = await import(R + '/api/catalog.js');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const T = new Set(CATALOG.map((d) => d[0]));
ok(Object.keys(INSTA).every((t) => T.has(t)), 'todo título do _insta.js existe no catálogo');
ok(Object.values(PALAVRAS).every((p) => INSTA[p.t] === p.v), 'todo filme com palavra-chave está no filtro, no mesmo vídeo');
const L = CATALOG.map(linhaCatalogo);
ok(L.every((d) => d.length === 30 && d[29] === (INSTA[d[0]] ? 1 : '')), 'campo 29 marca só os citados, sem dizer qual é o vídeo');
const app = fs.readFileSync(P + '/app.js', 'utf8'), idx = fs.readFileSync(P + '/index.html', 'utf8');
ok(/<select id="insta"[^>]*>.*<option value="1">🎥 Nos vídeos<\/option>/.test(idx), 'filtro na barra de avançados');
ok(/selIg\.value && !d\[29\]/.test(app) && (app.match(/selOs, selIg/g) || []).length === 3, 'filtra, limpa, conta e registra como os outros');
const CIT = eval(/const CITADOS = (\[[\s\S]*?\n\]);/.exec(app)[1]), nm = (x) => x.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ \(.*$/, '');
ok(CIT.length === 27 && CIT.every((c) => c.length === 6 && c[0] && c[1] > 1900 && c[3] && c[4] && c[5]), 'fora do acervo: todos com ano, direção, país e sinopse');
ok(!CIT.some((c) => CATALOG.some((d) => d[4] === c[1] && nm(d[0]) === nm(c[0]))), 'nenhum citado de fora já está no acervo (entrou? passa para o _insta.js)');
console.log(`${f ? f + ' falha(s)' : 'tudo ok'}`); if (f) process.exit(1);
