// 28/12/2026 (André): nova porta de entrada. A conta grátis recebe 1 ingresso (o quiz) e conhece 9 títulos do acervo.
//   - 👎 no ingresso (já viu ou não combina) dá direito a uma nova rodada, até TROCAS vezes por conta (1 só, André, 28/12/2026);
//   - os 9 títulos são FIXOS e iguais para todo mundo (lista NOVE, escolhida com o André em 29/12/2026): pouco conhecidos, 1 por premissa.
//     Antes (28/12), cada conta ganhava os seus pelo quiz, gravados em events como gratis_doze9; esses registros não são mais usados.
// Sem SQL novo: tudo fica em events, com o e-mail só como resumo (hash).
import CATALOG from './_catalog.js';
import CUR from './_curadoria.js';
import { hashEmail } from './_recupera.js';
import { db } from './_lib.js';

export const DEGUSTA = { TROCAS: 1 };
const enc = encodeURIComponent;
const IDX = new Map(CATALOG.map((d) => [d[0], d]));

export const PREMISSAS = 'ETRAIXSDM';
export const premPrincipal = (t) => (CUR[t] || ['', 'E'])[1][0] || 'E';
// Na ordem das premissas. Para trocar um filme, troque aqui: precisa estar no acervo, ter Grau publicado, ter a premissa como
// principal e não ter aviso de conteúdo pesado (tests/porta-de-entrada.test.mjs confere).
export const NOVE = [
  'Recife Frio (2009)', // E se…?
  'Além dos Dois Minutos Infinitos (2020)', // Tempo fora de ordem
  'Coherence (2013)', // Realidades alternativas
  'O Homem Ideal (Ich bin dein Mensch, 2021)', // Amores incomuns
  'Homem Olhando para o Sudeste (1986)', // Jogos de identidade
  'Eega (2012)', // O impossível acontece
  'Exam (2009)', // Experimentos psicológicos
  '7 Caixas (2012)', // Destinos improváveis
  'November (2017)', // Mundos imaginários
].filter((t) => IDX.has(t));

// 29/12/2026 (André): os 9 cards têm a mesma estrutura. Quem não é adaptação literária leva uma linha "Você sabia?" no mesmo lugar
// (resumo da curiosidade de bastidores que já está no acervo; até 2 linhas no celular).
export const SABIA = {
  'Recife Frio (2009)': 'É um curta de Kleber Mendonça Filho, o mesmo diretor de “Bacurau”',
  'Além dos Dois Minutos Infinitos (2020)': 'Foi gravado com celular, por uma trupe de teatro',
  'Coherence (2013)': 'O elenco não sabia o que os colegas iam fazer: o susto é real',
  'Homem Olhando para o Sudeste (1986)': 'Muitos acusaram “K-PAX”, de Hollywood, de copiar esta história',
  'Eega (2012)': 'É de S.S. Rajamouli, o mesmo diretor do sucesso indiano “RRR”',
  'Exam (2009)': 'Quase todo o filme se passa dentro de uma única sala',
  '7 Caixas (2012)': 'É um dos maiores sucessos de bilheteria do cinema paraguaio',
};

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
