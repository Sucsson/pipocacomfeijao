// Refinos dos cards (Ciclo 1, 10/12/2026): C1 ações em duas linhas (1ª: 👍 👎 Salvar Onde assistir; 2ª: 🎬 💬 ✏️ discreto),
// C2 título original numa linha à parte, C3 "1h 32min" e "IMDb 6,9" sem quebra, C5 símbolo da arte com posição/tamanho por filme.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname;
const H = fs.readFileSync(ROOT + 'public/index.html', 'utf8'), A = fs.readFileSync(ROOT + 'public/app.js', 'utf8');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const item = A.slice(A.indexOf('function item(d, muralArg)'), A.indexOf('function stats()'));
const iW = item.indexOf('class="watch"'), iS = item.indexOf('${SAVEB}'), iB = item.indexOf('<i class="brk"></i>'), iBs = item.indexOf('data-v="bast"'), iC = item.indexOf('data-corrigir');
ok(iW < 0 && iS > 0 && iS < iB && iB < iBs && iBs > 0 && iBs < iC, 'C1: Salvar na 1ª linha; Bastidores, Resenhas e correção depois; sem Onde assistir (28/12/2026)');
ok(/class="corr" data-corrigir/.test(item) && !/class="bsb crb"/.test(A) && /\.acts button\.corr\{/.test(H), 'C1: ✏️ discreto (sem dourado e sem herdar o estilo das resenhas)');
ok(/<div class="t">\$\{dispH\(d\)\.replace\(/.test(item) && /class="gfr">\$\{orig\}/.test(item) && /<h3>\$\{dispH\(d\)\.replace\(/.test(A) && /class=\\?"tor\\?"/.test(A), 'C2: título original numa linha à parte (card e sorteio)');
ok(item.indexOf("synOrPrem(d, 'div')") < item.indexOf('<div class="m">') && item.indexOf('<div class="m">') < item.indexOf('litHTML(d[18])'), 'país, gênero, duração e nota logo abaixo da sinopse (André, 29/12/2026)');
const meta = A.match(/const meta = \(d\) => .*$/m)[0];
ok(/IMDb\\u00a0/.test(meta) && /\)\.replace\(\/ \/g, '\\u00a0'\)/.test(meta) && /durTxt\(d\)/.test(meta), 'C3: duração e IMDb sem quebra no meio');
ok(/translate\(\$\{dx\}px,\$\{dy\}px\) rotate\(\$\{tilt\}deg\) scale\(\$\{sc\}\)/.test(A), 'C5: símbolo da arte com posição e tamanho próprios de cada filme');
const css = H.slice(H.indexOf('refinos dos cards'), H.indexOf('refinos dos cards') + 1500);
ok(!/mask|filter|backdrop-filter/.test(css.replace(/Nada de mask\/filter aqui/, '')), 'nenhum mask/filter novo nos cards (regra do iPhone)');
console.log(`\n${f ? f + ' falharam' : 'todos ok'}`); process.exit(f ? 1 : 0);
