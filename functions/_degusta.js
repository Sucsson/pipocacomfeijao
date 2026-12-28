// 28/12/2026 (André): nova porta de entrada. A conta grátis recebe 1 ingresso (o quiz) e conhece 12 títulos do acervo.
//   - 👎 no ingresso (já viu ou não combina) dá direito a uma nova rodada, até TROCAS vezes por conta (1 só, André, 28/12/2026);
//   - os 12 títulos são escolhidos UMA vez, pelas respostas do quiz e variando as premissas, e ficam gravados: refazer o quiz,
//     marcar filmes ou trocar de aparelho nunca abre um 13º título (o acervo continua só para assinantes).
// Sem SQL novo: tudo fica em events, com o e-mail só como resumo (hash).
import CATALOG from './_catalog.js';
import CUR from './_curadoria.js';
import { PESADO } from './_pesado.js';
import { grauPublico } from './_grau.js';
import { score, validAnswers } from './_trilha.js';
import { hashEmail } from './_recupera.js';
import { db } from './_lib.js';

export const DEGUSTA = { FILMES: 12, TROCAS: 1 };
const enc = encodeURIComponent;
const IDX = new Map(CATALOG.map((d) => [d[0], d]));
const prem = (d) => (CUR[d[0]] || ['', 'E'])[1][0] || 'E';

// Os 12: os mais bem pontuados pelas respostas, com no máximo 2 por premissa e 3 por país (afrouxa se faltar), só com Grau de Feijão.
export function escolherDoze(ans, fora = new Set(), rnd = Math.random, n = DEGUSTA.FILMES) {
  const A = validAnswers(ans), evita = !!A && (A[3].includes('v') || A[3].includes('t'));
  const pool = CATALOG.filter((d) => !fora.has(d[0]) && !(evita && PESADO[d[0]]) && grauPublico(d[0]))
    .map((d) => ({ d, s: (A ? score(d, A).s : 0) + rnd() * 3 })).filter((x) => x.s > -50).sort((a, b) => b.s - a.s);
  const out = [], cont = {}, conta = (k) => cont[k] || 0;
  for (const [mp, mc] of [[1, 3], [2, 3], [3, 5], [99, 99]]) for (const { d } of pool) {
    if (out.length >= n) return out.map((x) => x[0]);
    const p = 'p' + prem(d), c = 'c' + String(d[5]).split(', ')[0];
    if (out.includes(d) || conta(p) >= mp || conta(c) >= mc) continue;
    out.push(d); cont[p] = conta(p) + 1; cont[c] = conta(c) + 1;
  }
  return out.map((x) => x[0]);
}

// Títulos que a pessoa já marcou com 👍 ou 👎: nunca são a primeira indicação de nenhuma ferramenta.
export async function marcados(env, user) {
  if (!user || !user.id) return new Set();
  const r = await db(env, `user_state?user_id=eq.${enc(user.id)}&select=marks`).catch(() => null);
  const m = (r && r[0] && r[0].marks) || {};
  return new Set(Object.keys(m).filter((t) => m[t] === 'bom' || m[t] === 'ruim'));
}

const ler = async (env, kind, h) => (await db(env, `events?kind=eq.${kind}&detail=like.${enc('e:' + h + '|')}*&select=detail,created_at&order=created_at.asc&limit=20`)) || [];
const resto = (r) => String(r.detail).split('|').slice(1).join('|');

export async function trocasFeitas(env, email) { return (await ler(env, 'gratis_troca', await hashEmail(email))).map(resto); }
export async function gravarTroca(env, email, titulo) {
  await db(env, 'events', { method: 'POST', body: [{ kind: 'gratis_troca', level: 'info', detail: `e:${await hashEmail(email)}|${titulo}` }] });
}
// Os 12 já gravados (sem criar).
export async function dozeGravados(env, email) {
  const r = await ler(env, 'gratis_doze', await hashEmail(email));
  return r[0] ? resto(r[0]).split('||').filter((t) => IDX.has(t)) : [];
}
// Devolve os 12, criando na primeira vez. Lança erro se não der para gravar (sem registro, sem títulos).
export async function dozeDaConta(env, user, ans, fora) {
  const ja = await dozeGravados(env, user.email); if (ja.length) return ja;
  const L = escolherDoze(ans, fora);
  await db(env, 'events', { method: 'POST', body: [{ kind: 'gratis_doze', level: 'info', detail: `e:${await hashEmail(user.email)}|${L.join('||')}` }] });
  return dozeGravados(env, user.email); // duas abas ao mesmo tempo: vale sempre a primeira gravação
}
