// 29/12/2026 (André): na conta grátis o chat é só a seção de dúvidas, com respostas fixas (functions/_duvidas.js), sem campo livre e sem IA.
import fs from 'node:fs';
import { DUVIDAS } from '../functions/_duvidas.js'; import { PLANOS } from '../functions/_lib.js'; import { SUGGESTIONS } from '../functions/_fdc.js';
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const Q = DUVIDAS.flatMap(([, q]) => q), T = JSON.stringify(DUVIDAS);
ok(DUVIDAS.length === 3 && Q.length === 16 && new Set(Q.map((x) => x[0])).size === 16, '3 categorias e 16 perguntas, sem repetir');
ok(Q.every((x) => Array.isArray(x[1]) && x[1].length && x[1].flat().every((t) => typeof t === 'string' && t.length > 10)), 'toda pergunta tem resposta');
ok(DUVIDAS[0][1][1][0] === 'O que torna a curadoria diferente?' && /vai além do gênero/.test(DUVIDAS[0][1][1][1][0]), 'o diferencial é a 2ª pergunta e abre com "O filme certo vai além do gênero"');
const br = (v) => v.toFixed(2).replace('.', ',');
ok(T.includes(br(PLANOS.mensal.valor)) && T.includes(br(PLANOS.anual.valor)) && !/undefined|fundador|3 ingressos|três indicações/i.test(T) && !/NaN/.test(T) && !/[^A-ZÀ-Ú]IA[^A-ZÀ-Ú]/.test(T), 'preços atuais; sem fundador, IA nem regras antigas');
ok(Q.filter((x) => x[2]).map((x) => x[0]).join('|') === 'O que está incluído na assinatura?|Quanto custa e como pago?|Posso cancelar quando quiser?|Para que servem os créditos?', 'botão dos planos só nas respostas sobre assinatura');
ok(!JSON.stringify(SUGGESTIONS).includes('três indicações'), 'a pergunta antiga saiu também do chat do assinante');
const A = fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8'), H = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8'), C = fs.readFileSync(new URL('../functions/api/chat.js', import.meta.url), 'utf8');
ok(/const DUVCHAT = /.test(A) && /id="chDuv"/.test(H) && /\.chatd\.duv :is\([^)]*[^{]*#chForm/.test(H) && /mode: 'picks'[^\n]*duv: DUVIDAS/.test(C) && !/mode: 'credits'[^\n]*duv:/.test(C), 'só a conta grátis recebe a seção, e nela o campo de texto some');
if (f) process.exit(1); console.log('todos ok');
