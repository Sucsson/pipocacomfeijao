// 28/12/2026 (André): a análise detalhada cresce com o que a pessoa conta.
import * as P from '../functions/_perfil.js';
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const N = (b, n) => P.nivelDe(b, n).n;
ok(N({ t: 1 }) === 1 && N({ t: 1, l: 9 }) === 1 && N({ k: 4 }) === 1, 'só quiz, ingresso e filmes salvos: primeiras pistas');
ok(N({ k: 5 }) === 2 && N({ k: 3 }, { nuances: [{ txt: 'x' }] }) === 2 && N({ m: 10, k: 5 }) === 3 && N({ m: 20, k: 11, r: 2 }) === 4, 'avaliações, nuances, conversas e resenhas fazem a análise crescer');
const fr = 'Você parece gostar de histórias que começam comuns e viram outra coisa. ', longo = Array.from({ length: 6 }, () => fr.repeat(5).trim()).join('\n\n');
const T = P.NIVEIS.map((v) => P.noTamanho(longo, v));
ok(T.every((t, i) => t.length <= P.NIVEIS[i].chars + 10 && t.split('\n\n').length <= P.NIVEIS[i].par && /[.!?]$/.test(t)) && T[0].length < T[1].length && T[1].length < T[2].length && T[2].length < T[3].length, 'texto antigo e longo é cortado no tamanho do nível, em fim de frase: ' + T.map((t) => t.length).join(' < '));
ok(P.noTamanho('Curto. Fica igual.', P.NIVEIS[0]) === 'Curto. Fica igual.' && P.noTamanho('', P.NIVEIS[0]) === '', 'texto curto fica como está');
const perfil = { resumo: 'r', detalhe: longo, itens: [], nivel: 1 }, tela = P.paraTela(perfil, {}, { t: 1 });
ok(tela.nivel.n === 1 && tela.nivel.sinais === 3 && tela.detalhe.length <= 320 && perfil.detalhe === longo, 'a tela recebe o nível e o texto curto; o guardado não muda');
ok(P.nivelTela({ k: 10 }, {}).pct === 50 && P.nivelTela({ k: 90 }, {}).pct === 100, 'progresso até a próxima etapa');
const now = Date.now(), row = { perfil: { detalhe: '', nivel: 1 }, base: { k: 4 }, updated_at: new Date(now - 40 * 6e4).toISOString() };
ok(P.deveGerar(row, { k: 5 }, { now, nivel: 2 }).gerar && !P.deveGerar(row, { k: 5 }, { now, nivel: 1 }).gerar, 'subiu de etapa: a análise é refeita, maior');
ok(/1 parágrafo só, até 320/.test(P.pedidoTamanho(P.NIVEIS[0])) && /no máximo 5 parágrafos, até 2200/.test(P.pedidoTamanho(P.NIVEIS[3])) && !/4 a 6 parágrafos/.test(P.INSTR), 'a IA recebe o tamanho pedido');
console.log(f ? f + ' falharam' : 'todos ok'); process.exit(f ? 1 : 0);
