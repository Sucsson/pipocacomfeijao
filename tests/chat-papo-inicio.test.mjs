// 13/12/2026 (André): a opção "Não quero indicação, quero conversar sobre filmes" aparece já na tela inicial do chat do assinante.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname;
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const app = fs.readFileSync(ROOT + 'public/app.js', 'utf8'), html = fs.readFileSync(ROOT + 'public/index.html', 'utf8');
ok(/FREECHAT\(\) \? '' : '<button type="button" class="chpapo" data-papo>🎙️ Só conversar, sem indicação/.test(app), 'botão de conversar na tela inicial, só para assinante');
ok(/hasAttribute\('data-papo'\)\) \{ chPapo\(\); return; \}/.test(app), 'tocar no botão abre o modo conversa');
ok(/function chPapo\(\)[\s\S]{0,200}cheSet\('papo'\)/.test(app), 'o modo conversa usa o estilo papo (1 crédito por mensagem, sem indicação)');
ok(/\.chsug button\.chpapo\{/.test(html), 'estilo próprio do botão na tela inicial');
ok(!/toque em Nova indicação\.' : 'Para pedir/.test(app), 'assinante é orientado a tocar em Nova conversa (nome real do botão)');
console.log(`\n${f ? f + ' falharam' : 'todos ok'}`); process.exit(f ? 1 : 0);ok(/const pap = !FREECHAT\(\)/.test(app) && /pap \? '<button type="button" class="chpapo" data-papo>[^<]*Só conversar, sem indicação/.test(app), 'botão de conversar na tela inicial, só para assinante (destaque amarelo)');
