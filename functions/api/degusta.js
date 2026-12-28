import { json, getUser, db, canSeeCatalog, pickStatus } from '../_lib.js';
import { DEGUSTA, dozeDaConta, dozeGravados, marcados, trocasFeitas, gravarTroca } from '../_degusta.js';
import { chooseNext, score } from '../_trilha.js';
import { linhaCatalogo } from './catalog.js';
import { card, savedAnswers, trilhaRows, OPTS } from './trilha.js';
import CATALOG from '../_catalog.js';
// Conta grátis (28/12/2026, docs/porta-de-entrada.md). Regras em _degusta.js.
// GET -> { films: [12 linhas do catálogo], trocas: rodadas que restam, filtros: { g, p, a } }
// POST { trocar: título do ingresso atual } -> { film, trocas }: 👎 no ingresso, nova descoberta.
async function conta(request, env) {
  const user = await getUser(request, env);
  if (!user) return { erro: json({ error: 'login' }, 401) };
  if (await canSeeCatalog(user, env)) return { erro: json({ error: 'assinante' }, 409) };
  const picks = await pickStatus(env, user.email);
  if (!picks.trilha_done) return { erro: json({ error: picks.ready ? 'sem trilha' : 'indisponivel' }, picks.ready ? 409 : 503) };
  return { user, rows: await trilhaRows(env, user.email) };
}
// Opções dos filtros avançados (gêneros, países e anos do acervo): só os nomes, sem títulos nem quantidades.
const uniq = (L) => [...new Set(L)].filter((x) => x && x !== 'Não identificado' && x !== 'Indefinido').sort();
const FILTROS = { g: uniq(CATALOG.flatMap((d) => String(d[8]).split(', '))), p: uniq(CATALOG.flatMap((d) => String(d[5]).split(', '))), a: uniq(CATALOG.map((d) => d[4])) };
const restam = (t) => Math.max(0, DEGUSTA.TROCAS - t.length);

export const onRequestGet = async ({ request, env }) => {
  const c = await conta(request, env); if (c.erro) return c.erro;
  try {
    const [ans, mk, tr] = await Promise.all([savedAnswers(env, c.user.email), marcados(env, c.user), trocasFeitas(env, c.user.email)]);
    const doze = await dozeDaConta(env, c.user, ans, new Set([...c.rows.map((r) => r.title), ...mk, ...tr]));
    return json({ films: doze.map((t) => linhaCatalogo(CATALOG.find((d) => d[0] === t))), trocas: restam(tr), filtros: FILTROS });
  } catch (e) { console.log('degusta', String(e).slice(0, 200)); return json({ error: 'indisponivel' }, 503); }
};

export const onRequestPost = async ({ request, env }) => {
  const c = await conta(request, env); if (c.erro) return c.erro;
  const b = await request.json().catch(() => ({}));
  const { user, rows } = c, atual = (rows.find((r) => r.source === 'trilha') || {}).title;
  if (!b.trocar || !atual) return json({ error: 'dados' }, 400);
  try {
    const [ans, mk, tr, doze] = await Promise.all([savedAnswers(env, user.email), marcados(env, user), trocasFeitas(env, user.email), dozeGravados(env, user.email)]);
    const devolve = (t, n, extra = {}) => { const d = CATALOG.find((x) => x[0] === t); return json({ film: { ...card(d, ans), why: ans ? score(d, ans).why : [] }, trocas: n, ...extra }); };
    if (b.trocar !== atual) return devolve(atual, restam(tr), { again: true }); // outra aba já trocou
    if (!restam(tr)) return json({ error: 'limite', trocas: 0 }, 429);
    const nx = chooseNext(ans, [...new Set([atual, ...rows.map((r) => r.title), ...mk, ...tr, ...doze])], { k: 'manter' }, Math.random, OPTS);
    if (!nx) return json({ error: 'indisponivel' }, 503);
    // só troca se o ingresso ainda for o que a pessoa viu (cliques repetidos e várias abas nunca trocam duas vezes)
    const up = await db(env, `free_picks?email=eq.${encodeURIComponent(user.email)}&source=eq.trilha&title=eq.${encodeURIComponent(atual)}`, { method: 'PATCH', body: { title: nx.d[0] }, prefer: 'return=representation' });
    if (!up || !up.length) return devolve((((await trilhaRows(env, user.email)).find((r) => r.source === 'trilha')) || {}).title || atual, restam(tr), { again: true });
    await gravarTroca(env, user.email, atual);
    return devolve(nx.d[0], restam(tr) - 1);
  } catch (e) { console.log('degusta_troca', String(e).slice(0, 200)); return json({ error: 'indisponivel' }, 503); }
};
