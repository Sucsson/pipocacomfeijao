// 30/12/2026: o estilo dos atalhos (.tl) escondeu os textos das respostas do quiz. As classes dos atalhos só valem dentro da barra do usuário.
import fs from 'fs';
const I = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');
const css = [...I.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)].map((m) => m[1]).join('\n');
const solto = /(^|[},]\s*)\.(tl|ti|lg)\s*(,[^{}]*)?\{/m.test(css.replace(/\/\*[\s\S]*?\*\//g, ''));
const q = /class="tl"/.test(fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8'));
console.log((!solto && q ? '✅ ' : '❌ ') + 'nenhuma regra solta de .tl, .ti ou .lg (o quiz usa .tl nos textos das respostas)');
if (solto || !q) process.exit(1);
