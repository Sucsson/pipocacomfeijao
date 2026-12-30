// 29/12/2026 (André): o painel de Filtros avançados recolhe ao rolar para baixo, menos com um menu aberto.
import fs from 'node:fs';
const A = fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8'); const i = A.indexOf('let FMY = null;'), t = A.slice(i, i + 1100);
const ok = i > 0 && /y - FMY > 48\) fmoreSet\(false\)/.test(t) && /\.mcpop:not\(\[hidden\]\)/.test(t) && /getBoundingClientRect\(\)\.top > 1/.test(t);
console.log((ok ? '✅ ' : '❌ ') + 'filtros avançados recolhem ao rolar para baixo'); process.exit(ok ? 0 : 1);
