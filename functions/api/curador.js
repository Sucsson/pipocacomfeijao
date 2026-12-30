import CATALOG from '../_catalog.js';
import { CATALOG_TEXT, INSTRUCTIONS, MODOS, modoDe } from './chat.js';
import { FDC_TEXT } from '../_fdc.js';
import { perfilParaChat } from '../_perfil.js';
import { tasteText, alreadyShown, lerRegistro } from '../_gosto.js';
import { json, getUser, rpc, db, chatStatus, isAdmin, canSeeCatalog, addChatCredits, filmCard } from '../_lib.js';
import CUR from '../_curadoria.js';
import { grauPublico } from '../_grau.js';
import { PESADO } from '../_pesado.js';
import { trilhaTexto, validAnswers, score } from '../_trilha.js';
import { porQue } from './trilha.js';
import { usarPromo, devolverPromo, gravarSorteioPromo } from '../_promo.js';
import { usdChat } from '../_saldo_ia.js';
// Sorteio pelo gosto (09/12/2026, pedido do André): igual ao "Sortear um filme" (aperta e sai a indicação, sem texto),
// mas quem escolhe é a IA, a partir do Meu Perfil Cinematográfico, das conversas, das avaliações e da lista da pessoa.
// Só assinantes. Custa 1 crédito; se a IA falhar, o crédito volta. Usa o mesmo critério do chat (único desde 10/12/2026).
// POST { modo } -> { t: título, chat: saldo }
// 12/12/2026 (crédito de recuperação, functions/_promo.js): a conta grátis com o crédito promocional também sorteia, UMA vez,
// pelo Perfil Cinematográfico construído na Maratona (respostas da trilha + os 3 ingressos). Não gasta créditos do chat.
// A resposta traz o card do filme (a conta grátis não tem o acervo no navegador). Se a IA falhar, a própria curadoria
// da trilha escolhe (o crédito nunca se perde por erro); se nada der certo, o crédito volta.
// POST { promo: 1 } -> { t, film, promo: { usado, film } }

// Card do filme sorteado para a conta grátis (mesmo formato do ingresso da Maratona).
export function promoCard(t) {
  const d = CATALOG.find((x) => x[0] === t); if (!d) return null;
  return { ...filmCard(d, CUR[t] || ['', 'E', '', '', '']), fe: grauPublico(t), cu: porQue(t) };
}
// Reserva sem IA: os mais bem pontuados pelas respostas da trilha, que a pessoa ainda não recebeu.
export function escolhaReserva(ans, shown, rnd = Math.random) {
  const A = validAnswers(ans), evita = A && (A[3].includes('v') || A[3].includes('t'));
  const pool = CATALOG.filter((d) => !shown.has(d[0]) && !(evita && PESADO[d[0]]));
  if (!pool.length) return null;
  if (!A) return pool[Math.floor(rnd() * pool.length)][0];
  const top = pool.map((d) => ({ d, s: score(d, A).s })).filter((x) => x.s > -50).sort((a, b) => b.s - a.s).slice(0, 8);
  return (top.length ? top[Math.floor(rnd() * top.length)].d : pool[0])[0];
}

async function sorteioPromo(env, user, body) {
  const row = await usarPromo(env, user.email);
  if (!row) return json({ error: 'assinante', msg: 'O sorteio pelo seu gosto é para assinantes.' }, 403);
  try {
    const e = encodeURIComponent(user.email);
    const [ta, fp, cp, past, st] = await Promise.all([
      db(env, `trail_answers?email=eq.${e}&select=answers`).catch(() => []),
      db(env, `free_picks?email=eq.${e}&select=title`).catch(() => []),
      db(env, `cine_profiles?email=eq.${e}&select=perfil,notas`).catch(() => []),
      db(env, `chat_messages?email=eq.${e}&select=role,content,films,conv&order=created_at.desc&limit=100`).catch(() => []),
      user.id ? db(env, `user_state?user_id=eq.${encodeURIComponent(user.id)}&select=marks,lista`).catch(() => []) : [],
    ]);
    const ans = ta && ta[0] ? ta[0].answers : null, A = validAnswers(ans);
    const me = (st && st[0]) || {};
    const tasteIn = { rows: past || [], marks: me.marks || {}, lista: me.lista || [], trilha: ans ? trilhaTexto(ans) : '' };
    const shown = alreadyShown(tasteIn);
    for (const x of fp || []) shown.add(x.title);
    const evita = A && (A[3].includes('v') || A[3].includes('t'));
    const valido = (t) => t && !shown.has(t) && !(evita && PESADO[t]);
    const tres = (fp || []).map((x) => x.title).filter(Boolean);
    let t = null, custo = null;
    if (env.ANTHROPIC_API_KEY) {
      try {
        const pft = perfilParaChat(cp && cp[0]);
        const taste = [tasteText(tasteIn) || 'PERFIL DE GOSTO (só desta pessoa):', tres.length ? 'Os 3 filmes que ela escolheu na Maratona (base do Perfil Cinematográfico): ' + tres.join('; ') : '', pft].filter(Boolean).join('\n');
        const idx = (x) => CATALOG.findIndex((d) => d[0] === x);
        const ja = [...shown].map(idx).filter((i) => i >= 0);
        const system = [
          { type: 'text', text: INSTRUCTIONS + '\n\nBASE DO PIPOCA COM FEIJÃO (regras públicas vigentes):\n' + FDC_TEXT },
          { type: 'text', text: 'CATÁLOGO:\n' + CATALOG_TEXT, cache_control: { type: 'ephemeral' } },
          { type: 'text', text: taste },
          ...(ja.length ? [{ type: 'text', text: 'JÁ MOSTRADOS (não escolha): ' + ja.slice(0, 400).join(', ') }] : []),
          { type: 'text', text: MODOS[modoDe(body.modo)] + '\n\n' + SORTEIO },
        ];
        const r = await fetch('https://api.anthropic.com/v1/messages', {
          method: 'POST',
          headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
          body: JSON.stringify({ model: env.CHAT_MODEL || 'claude-haiku-5-5', max_tokens: 40, thinking: { type: 'disabled' }, output_config: { effort: 'low' }, system, messages: [{ role: 'user', content: 'Sorteie meu filme de hoje.' }] }),
        });
        const j = await r.json().catch(() => null);
        if (r.ok && j) {
          const txt = Array.isArray(j.content) ? j.content.filter((c) => c.type === 'text').map((c) => c.text).join(' ') : '';
          const k = (txt.match(/\d+/g) || []).map(Number).find((i) => CATALOG[i] && valido(CATALOG[i][0]));
          if (k != null) t = CATALOG[k][0];
          const u = j.usage || {}, uso = { email: user.email, in_tokens: u.input_tokens || 0, cache_read: u.cache_read_input_tokens || 0, cache_write: u.cache_creation_input_tokens || 0, out_tokens: u.output_tokens || 0 };
          custo = usdChat(uso);
          db(env, 'chat_usage', { method: 'POST', body: [uso] }).catch(() => {});
        }
      } catch (er) {}
    }
    if (!t) t = escolhaReserva(ans, shown);
    if (!t) { await devolverPromo(env, user.email); return json({ error: 'acabou', msg: 'Não consegui sortear agora. Seu crédito continua guardado.' }, 409); }
    await gravarSorteioPromo(env, user.email, t, custo);
    await registra(env, user.email, t).catch(() => {});
    db(env, 'events', { method: 'POST', body: [{ kind: 'promo_usado', level: 'info', detail: t }] }).catch(() => {});
    const film = promoCard(t);
    return json({ t, film, promo: { usado: t, film } });
  } catch (err) {
    await devolverPromo(env, user.email);
    return json({ error: 'ia', msg: 'Não consegui sortear agora. Seu crédito continua guardado.' }, 502);
  }
}

// 29/12/2026 (André): o sorteio pelo gosto NUNCA repete um filme. O registro é gravado e confirmado ANTES de mostrar o filme (antes era
// gravado depois da resposta, sem esperar, e o servidor podia cancelar); se a lista do que já saiu não puder ser lida, não sorteia e devolve o crédito.
const insiste = async (fn) => { try { return await fn(); } catch (e) { return await fn(); } };
const anteriores = (env, email) => insiste(() => db(env, `events?kind=eq.sorteio_gosto&detail=like.${encodeURIComponent(email + '|*')}&select=detail&order=created_at.desc&limit=1000`));
const registra = (env, email, t) => insiste(() => db(env, 'events', { method: 'POST', body: [{ kind: 'sorteio_gosto', level: 'info', detail: email + '|' + t }] }));

const SORTEIO = `TAREFA AGORA: SORTEIO PELO GOSTO. Não há conversa: escolha UM filme do CATÁLOGO para esta pessoa assistir hoje, o que mais combina com o PERFIL DE GOSTO e o histórico dela (o que ela curtiu, o que procura, o que evita). Nunca escolha filme que ela já recebeu, avaliou ou salvou, nem os listados como JÁ MOSTRADOS. Varie: não escolha sempre os mesmos tipos. Responda SOMENTE com a linha "FILMES: <número do filme no catálogo>", sem nenhum outro texto.`;

export const onRequestPost = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  const owner = isAdmin(user, env);
  const body = await request.json().catch(() => ({}));
  if (!owner && !(await canSeeCatalog(user, env))) return sorteioPromo(env, user, body);
  if (!env.ANTHROPIC_API_KEY) return json({ error: 'ia', msg: 'Indisponível agora.' }, 503);
  const modo = modoDe(body.modo);
  if (!owner) await chatStatus(env, user); // garante o presente de assinante antes de cobrar
  const left = owner ? 999 : await rpc(env, 'use_chat_credit', { p_email: user.email }).catch(() => -1);
  if (left < 0) return json({ error: 'sem créditos', msg: 'Seus créditos acabaram.', chat: 0 }, 402);
  let estornado = false; // o crédito volta uma vez só
  const devolve = async () => { if (!owner) await addChatCredits(env, user.email, 1, 'estorno').catch(() => {}); };
  try {
    const e = encodeURIComponent(user.email);
    const [past, fb, st, cp, ant, fp, ind] = await Promise.all([
      db(env, `chat_messages?email=eq.${e}&select=role,content,films,conv&order=created_at.desc&limit=1000`).catch(() => []),
      db(env, `chat_feedback?email=eq.${e}&select=title,vote`).catch(() => []),
      user.id ? db(env, `user_state?user_id=eq.${encodeURIComponent(user.id)}&select=marks,lista`).catch(() => []) : [],
      db(env, `cine_profiles?email=eq.${e}&select=perfil,notas`).catch(() => []),
      anteriores(env, user.email),
      db(env, `free_picks?email=eq.${e}&select=title`).catch(() => []), // ingressos da conta grátis
      lerRegistro(db, env, user.email), // o que o chat já indicou (30/12/2026)
    ]);
    const me = (st && st[0]) || {};
    const tasteIn = { rows: (past || []).slice(0, 300), feedback: Object.fromEntries((fb || []).map((f) => [f.title, f.vote])), marks: me.marks || {}, lista: me.lista || [] };
    const shown = alreadyShown({ ...tasteIn, rows: past || [] });
    for (const x of ant || []) shown.add(String(x.detail).split('|').slice(1).join('|'));
    for (const t of me.lista || []) shown.add(typeof t === 'string' ? t : t && t.t);
    for (const x of fp || []) shown.add(x.title);
    for (const t of ind) shown.add(t);
    for (const t of (Array.isArray(body.vistos) ? body.vistos : []).slice(0, 1200)) if (typeof t === 'string') shown.add(t); // 2ª trava: o que este aparelho já mostrou
    const pft = perfilParaChat(cp && cp[0]);
    const taste = [tasteText(tasteIn) || (pft ? 'PERFIL DE GOSTO (só desta pessoa):' : ''), pft].filter(Boolean).join('\n');
    const idx = (t) => CATALOG.findIndex((d) => d[0] === t);
    const ja = [...shown].map(idx).filter((i) => i >= 0);
    const system = [
      { type: 'text', text: INSTRUCTIONS + '\n\nBASE DO PIPOCA COM FEIJÃO (regras públicas vigentes):\n' + FDC_TEXT },
      { type: 'text', text: 'CATÁLOGO:\n' + CATALOG_TEXT, cache_control: { type: 'ephemeral' } },
      ...(taste ? [{ type: 'text', text: taste }] : [{ type: 'text', text: 'Esta pessoa ainda não tem perfil de gosto: escolha um filme marcante e acessível do catálogo.' }]),
      ...(ja.length ? [{ type: 'text', text: 'JÁ MOSTRADOS (não escolha): ' + ja.slice(0, 400).join(', ') }] : []),
      { type: 'text', text: MODOS[modo] + '\n\n' + SORTEIO },
    ];
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({ model: env.CHAT_MODEL || 'claude-haiku-5-5', max_tokens: 40, thinking: { type: 'disabled' }, output_config: { effort: 'low' }, system, messages: [{ role: 'user', content: 'Sorteie meu filme de hoje.' }] }),
    });
    const j = await r.json().catch(() => null);
    const txt = j && Array.isArray(j.content) ? j.content.filter((c) => c.type === 'text').map((c) => c.text).join(' ') : '';
    const nums = (txt.match(/\d+/g) || []).map(Number).filter((i) => CATALOG[i] && !shown.has(CATALOG[i][0]));
    let i = nums[0];
    if (!r.ok || i == null) { // IA falhou ou só trouxe repetido: sorteia entre os que ela ainda não viu, sem cobrar
      await devolve();
      if (!r.ok) return json({ error: 'ia', msg: 'Não consegui sortear agora. Seu crédito foi devolvido.', chat: owner ? 999 : left + 1 }, 502);
      const pool = CATALOG.map((d, k) => k).filter((k) => !shown.has(CATALOG[k][0]));
      i = pool[Math.floor(Math.random() * pool.length)];
      if (i == null) return json({ error: 'acabou', msg: 'Você já viu todo o catálogo!', chat: owner ? 999 : left + 1 }, 409);
    }
    const t = CATALOG[i][0], u = (j && j.usage) || {};
    if (nums[0] == null) estornado = true;
    await registra(env, user.email, t); // falhou de verdade: cai no catch, o crédito volta e o filme não aparece
    await db(env, 'chat_usage', { method: 'POST', body: [{ email: user.email, in_tokens: u.input_tokens || 0, cache_read: u.cache_read_input_tokens || 0, cache_write: u.cache_creation_input_tokens || 0, out_tokens: u.output_tokens || 0 }] }).catch(() => {});
    return json({ t, modo, chat: owner ? 999 : (nums[0] == null ? left + 1 : left) });
  } catch (err) {
    if (!estornado) await devolve();
    return json({ error: 'ia', msg: 'Não consegui sortear agora. Seu crédito foi devolvido.' }, 502);
  }
};
