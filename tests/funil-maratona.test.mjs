// Funil de aquisição e resgate da Maratona (12/12/2026, docs/funil-maratona.md): 1º ingresso pelo Quiz, 2º pelo Chat
// (2 seções: entender o momento e refinar), 3º pelos Filtros (Premissa · Emoção · Grau de Feijão, cards borrados),
// página da Maratona na conta grátis (3 vagas com a ferramenta de origem) e conclusão com a assinatura. Supabase simulado.
import fs from 'fs';
import { JSDOM } from 'jsdom';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'anon', SUPABASE_SERVICE_KEY: 'svc', ADMIN_EMAIL: 'dono@site.test' };
const T = { free_picks: [], trail_answers: [], events: [], subscriptions: [], credits: [], chat_credits: [] };
const tokens = { tA: 'ana@ex.com', tB: 'bia@ex.com', tC: 'cai@ex.com', tD: 'dan@ex.com' };
let SQL18 = true;
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
function status(e) {
  const mine = T.free_picks.filter((r) => r.email === e), ntr = mine.filter((r) => r.source === 'trilha').length, nch = mine.filter((r) => r.source === 'chat').length;
  const tot = Math.max(0, 3 - ntr - nch);
  return { used: Math.min(3, ntr + nch), left: tot, trilha_done: ntr > 0, trilha_title: (mine.find((r) => r.source === 'trilha') || {}).title || null,
    trilha_left: ntr === 0 && tot > 0 ? 1 : 0, chat_left: Math.max(0, Math.min(2 - nch, tot - (ntr ? 0 : 1))),
    paid: (T.credits.find((r) => r.email === e) || {}).balance || 0, chat_credits: 0 };
}
function useTres(e, titles) { // imitação de supabase/etapa18.sql
  const mine = T.free_picks.filter((r) => r.email === e);
  if (mine.some((r) => r.source === 'trilha')) return { ok: true, again: true, titles: [...mine.filter((r) => r.source === 'trilha'), ...mine.filter((r) => String(r.conv_id || '').startsWith('trilha:'))].map((r) => r.title) };
  const st = status(e); if (!st.trilha_left) return { ok: false };
  const n = Math.min(st.left, titles.length, 3); if (n < 1) return { ok: false };
  T.free_picks.push({ email: e, source: 'trilha', title: titles[0] });
  for (let i = 2; i <= n; i++) T.free_picks.push({ email: e, source: 'chat', title: titles[i - 1], conv_id: 'trilha:' + i });
  return { ok: true, titles: titles.slice(0, n) };
}
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), body = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') { const e = tokens[(init.headers.authorization || '').slice(7)]; return e ? J({ id: 'id-' + e, email: e }) : J({}, 401); }
  if (u.pathname.startsWith('/rest/v1/rpc/')) {
    const fn = u.pathname.split('/').pop();
    if (fn === 'free_pick_status') return J(status(body.p_email));
    if (fn === 'use_trilha_picks') return SQL18 ? J(useTres(body.p_email, body.p_titles)) : J({ code: 'PGRST202', message: 'not found' }, 404);
    if (fn === 'use_free_pick') { const e = body.p_email; if (T.free_picks.some((r) => r.email === e && r.source === 'trilha')) return J({ ok: true, again: true }); if (!status(e).trilha_left) return J({ ok: false }); T.free_picks.push({ email: e, source: 'trilha', title: body.p_title }); return J({ ok: true }); }
    return J(null);
  }
  if (u.pathname.startsWith('/rest/v1/')) {
    const t = u.pathname.slice(9); T[t] ||= [];
    if (m === 'GET') { const em = u.searchParams.get('email'); return J(T[t].filter((r) => !em || 'eq.' + r.email === em)); }
    if (m === 'POST') { (Array.isArray(body) ? body : [body]).forEach((r) => T[t].push(r)); return J([]); }
    if (m === 'PATCH') { // filtros eq. (email, conv_id), como o PostgREST
      const f = [...u.searchParams].filter(([k, v]) => v.startsWith('eq.')).map(([k, v]) => [k, v.slice(3)]);
      const hit = T[t].filter((r) => f.every(([k, v]) => String(r[k]) === v)); hit.forEach((r) => Object.assign(r, body));
      return J(hit);
    }
    return J([]);
  }
  throw new Error('fetch não simulado: ' + url);
};
const R = ROOT + '/functions';
const trl = await import(R + '/api/trilha.js');
const { choose3, choose } = await import(R + '/_trilha.js');
const { PESADO } = await import(R + '/_pesado.js');
const CATALOG = (await import(R + '/_catalog.js')).default;
const TEC = (await import(R + '/_tecnica.js')).default;
const call = async (body, tok) => { const req = new Request('https://s.test/api/trilha', { method: body ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + tok, 'content-type': 'application/json' }, body: body ? JSON.stringify(body) : undefined }); const r = await (body ? trl.onRequestPost : trl.onRequestGet)({ request: req, env }); return { s: r.status, j: await r.json() }; };

const T3 = await import(R + '/_trilha.js');
const { KINDS } = await import(R + '/_metricas.js');
const { grauPublico } = await import(R + '/_grau.js');
const CUR = (await import(R + '/_curadoria.js')).default;

// 1. Regras dos filtros (sem IA)
let vazio = 0, combos = 0, det = true, faixa = true;
for (const p of 'ETRAIXSDM') for (const e of T3.EMO12) for (const g of 'bmax') {
  combos++; const c = T3.candidatosFiltro({ p, e, g }, [], 're-T-e-n-x-x-m', { pesado: PESADO });
  if (!c.length) vazio++;
  if (c.map((x) => x.d[0]).join('|') !== T3.candidatosFiltro({ p, e, g }, [], 're-T-e-n-x-x-m', { pesado: PESADO }).map((x) => x.d[0]).join('|')) det = false;
  const [lo, hi] = T3.FILTRO_G[g];
  for (const x of c) { const cu = CUR[x.d[0]], gr = grauPublico(x.d[0]) || 0; if (x.n === 3 && !(cu[1].includes(p) && cu[0].includes(e) && gr >= lo && gr <= hi)) faixa = false; }
}
ok(combos === 432 && vazio === 0, 'as 432 combinações de filtros sempre têm seleção');
ok(det, 'mesmos filtros = mesma seleção, na mesma ordem (a escolha do card vale entre os dois pedidos)');
ok(faixa, 'os marcados com as 3 características têm de fato Premissa, Emoção e Grau de Feijão pedidos');
const c1 = T3.candidatosFiltro({ p: 'T', e: 'n', g: 'a' }, [], null);
ok(c1.length >= 3 && c1.length <= 6 && c1.every((x) => x.n === 3), 'Tempo fora de ordem + nó na cabeça + Grau alto: até 6, todos com as 3');
const usados = c1.slice(0, 2).map((x) => x.d[0]);
ok(!T3.candidatosFiltro({ p: 'T', e: 'n', g: 'a' }, usados, null).some((x) => usados.includes(x.d[0])), 'nunca repete um ingresso já resgatado');
ok(!T3.candidatosFiltro({ p: 'E', e: 'r', g: 'm' }, [], 're-T-e-v-x-x-m', { pesado: PESADO }).some((x) => PESADO[x.d[0]]), 'quem pediu para evitar violência não recebe filme pesado nos filtros');
ok(T3.porqueFiltro(c1[0], { p: 'T', e: 'n', g: 'a' }).join('|') === 'premissa Tempo fora de ordem|para dar um nó na cabeça|Grau de Feijão alto', 'motivos do ingresso = as características que o filme tem');
ok(!T3.filtrosOk({ p: 'Z', e: 'r', g: 'b' }) && !T3.filtrosOk({ p: 'E', e: 'q', g: 'b' }) && !T3.filtrosOk({ p: 'E', e: 'r', g: 'z' }) && T3.filtrosOk({ p: 'E', e: 'r', g: 'b' }), 'filtros inválidos são recusados');
const ch = T3.ajustar('re-T-e-n-x-x-m', { k: 'chat', txt: 'quero dar risada', d: '+', tm: 'c' });
ok(ch.A[0] === 'r' && ch.A[2] === 'x' && ch.A[6] === 'c' && ch.fe === '+', 'chat: o texto (seção 1) e o refinamento (seção 2) entram juntos');
ok(T3.ajustar('re-T-e-n-x-x-m', { k: 'chat', txt: 'algo bem estranho', d: '-' }).A[2] === 'x', 'chat: se o texto já falou do Grau de Feijão, vale o que a pessoa escreveu');
ok(KINDS.trilha_passo === 5, 'métrica trilha_passo vai até 5 (abriu Filtros · viu a conclusão)');

// 2. Servidor
let r = await call({ answers: 're-T-e-n-x-x-m' }, 'tA');
ok(r.s === 200 && r.j.pend === 2 && r.j.films.length === 1, 'Quiz: revela o 1º e guarda 2 vagas');
ok((await call({ resgate: 2, ajuste: { k: 'manter' } }, 'tA')).s === 403, 'conta grátis não resgata o 2º nem o 3º (28/12/2026)');
T.subscriptions.push({ email: 'ana@ex.com', until: new Date(Date.now() + 864e5).toISOString() }); // Suas 3 primeiras descobertas
r = await call({ resgate: 3, filtros: { p: 'T', e: 'n', g: 'a' } }, 'tA');
ok(r.s === 409, 'os ingressos saem na ordem: Filtros só depois do Chat');
const antes = JSON.stringify(T.free_picks);
r = await call({ resgate: 2, ler: 'quero algo para dar risada, sem terror' }, 'tA');
ok(r.s === 200 && r.j.entendi.includes('para dar boas risadas') && r.j.entendi.includes('sem sustos') && r.j.feijao === false && JSON.stringify(T.free_picks) === antes, 'Chat, seção 1: o curador diz o que entendeu e nada é gravado');
r = await call({ resgate: 2, ajuste: { k: 'chat', txt: 'quero algo para dar risada, sem terror', d: '+' } }, 'tA');
const f2 = r.j.films && r.j.films[1];
ok(r.s === 200 && r.j.pend === 1 && f2 && f2.aj.k === 'chat' && f2.aj.entendi.length === 2, 'Chat, seção 2: refina e revela o 2º');
const fl = { p: 'T', e: 'n', g: 'a' };
r = await call({ resgate: 3, filtros: fl }, 'tA');
const naoGravou = T.free_picks.some((x) => x.email === 'ana@ex.com' && x.conv_id === 'trilha:3:p');
ok(r.s === 200 && r.j.sel >= 3 && r.j.exato === r.j.sel && !r.j.films && !JSON.stringify(r.j).includes('(') && naoGravou, 'Filtros: a seleção volta só com a quantidade (nenhum título antes da escolha) e nada é gravado');
ok((await call({ resgate: 3, filtros: { p: 'Q', e: 'n', g: 'a' } }, 'tA')).s === 400 && (await call({ resgate: 3, filtros: fl, escolha: 9 }, 'tA')).s === 400, 'filtro inválido ou card fora da seleção: 400');
const usadosA = r.j.sel && T.free_picks.filter((x) => x.email === 'ana@ex.com' && !/:p$/.test(x.conv_id || '')).map((x) => x.title);
const esperado = T3.candidatosFiltro(fl, usadosA, 're-T-e-n-x-x-m', { pesado: PESADO })[1].d[0];
r = await call({ resgate: 3, filtros: fl, escolha: 1 }, 'tA');
const f3 = r.j.films && r.j.films[2];
ok(r.s === 200 && r.j.pend === 0 && f3 && f3.t === esperado && f3.aj.k === 'filtros' && f3.aj.exato === true && f3.pm === 'T' && f3.why.length === 3, 'Filtros: o card escolhido é revelado (o mesmo da seleção) e vira o 3º');
ok(T.free_picks.some((x) => x.email === 'ana@ex.com' && x.conv_id === 'trilha:3' && x.title === esperado), 'o 3º fica gravado na vaga reservada (contagem igual)');
r = await call({ resgate: 3, filtros: fl, escolha: 0 }, 'tA');
ok(r.s === 200 && r.j.again && r.j.films[2].t === esperado, 'pedir de novo não troca o ingresso já revelado');
ok(T.events.some((e) => /^n:3\|a:filtros\|f:Tna\|x:1$/.test(e.detail || '')), 'evento trilha_resgate registra os filtros usados');

// 3. A tela da Maratona na conta grátis saiu em 28/12/2026 (tests/porta-de-entrada.test.mjs); a do assinante está em descobertas-assinante.test.mjs.
console.log(f ? `${f} falharam` : 'todos ok'); process.exit(f ? 1 : 0);
