// /api/historias (16/12/2026, docs/historias.md) — a vitrine da página /historias.
// GET: a lista das histórias SEM o filme (título-isca, vídeo, capa) e se a pessoa já liberou a vitrine (e-mail ou login).
// POST { id, email?, acao?, sid?, src? }:
//   acao 'revelar' (padrão): devolve a linha do catálogo SÓ do filme daquela história (o mesmo formato do /api/catalog) e
//     as contagens de "Mais N histórias como esta". A 1ª revelação é livre; da 2ª em diante pede o e-mail (401 { error: 'email' }).
//     A regra vale aqui no servidor (cookie assinado + limite por rede), não só no navegador: o acervo continua fechado.
//   acao 'gostei' | 'nao_gostei' | 'salvar' | 'assinar' com e-mail: só guarda o lead.
// Os e-mails viram leads (tabela historias_leads, supabase/etapa20.sql), com a história e a ação.
import { json, getUser, db, lower } from '../_lib.js';
import { validSid } from '../_metricas.js';
import { linhaFilme } from '../_linha.js';
import { vitrine, historia, filmeDa, publica, maisComoEsta, leEstado, assinaEstado, cookieHeader, podeRevelar, resumo, EMAIL_RE, ACOES, LIVRES_IP_DIA } from '../_historias.js';

export const onRequestGet = async ({ request, env }) => {
  const [estado, user] = await Promise.all([leEstado(env, request), getUser(request, env).catch(() => null)]);
  return json({ lista: vitrine().map(publica), liberada: !!(user || estado.e), reveladas: estado.r });
};

async function guardaLead(env, email, h, acao, body) {
  const row = { email, historia: h ? h.id : null, acao, origem: 'historias', src: String(body.src || '').slice(0, 20) || null, sid: validSid(body.sid) ? body.sid : null };
  try { await db(env, 'historias_leads', { method: 'POST', body: [row] }); }
  catch (e) { // tabela ainda não criada (etapa20.sql): não perde o e-mail
    await db(env, 'events', { method: 'POST', body: [{ kind: 'historias_lead', level: 'info', detail: `${email}|${row.historia || ''}|${acao}` }] }).catch(() => {});
  }
}

export const onRequestPost = async ({ request, env }) => {
  const body = await request.json().catch(() => ({}));
  const acao = ACOES.includes(body.acao) ? body.acao : 'revelar';
  const h = body.id ? historia(String(body.id)) : null;
  if (acao === 'revelar' && !h) return json({ error: 'historia' }, 404);
  const [estado, user] = await Promise.all([leEstado(env, request), getUser(request, env).catch(() => null)]);
  const email = lower(body.email);
  if (email && !EMAIL_RE.test(email)) return json({ error: 'email_invalido', msg: 'Confira o seu e-mail.' }, 400);
  if (email) { await guardaLead(env, email, h, acao, body); estado.e = true; }
  const headers = {};
  if (acao !== 'revelar') {
    if (!email) return json({ error: 'email', msg: 'Deixe seu e-mail.' }, 400);
    headers['set-cookie'] = cookieHeader(await assinaEstado(env, estado));
    return json({ ok: true }, 200, headers);
  }
  let livresRede = 0, hi = '';
  if (!user && !estado.e && !estado.r.length) {
    try {
      const ip = request.headers.get('cf-connecting-ip') || request.headers.get('x-forwarded-for') || '';
      hi = await resumo(env, 'ip:' + ip);
      const since = new Date(Date.now() - 864e5).toISOString();
      const rede = await db(env, `events?kind=eq.historias_livre&created_at=gte.${since}&detail=like.${encodeURIComponent('ip:' + hi + '|')}*&select=detail&limit=${LIVRES_IP_DIA}`);
      livresRede = (rede || []).length;
    } catch (e) { livresRede = 0; } // sem como conferir a rede, a 1ª revelação continua livre (o cookie segura as próximas)
  }
  const r = podeRevelar({ logado: !!user, estado, id: h.id, livresRede });
  if (!r.ok) return json({ error: 'email', msg: 'Deixe seu e-mail para revelar a próxima história.' }, 401);
  if (r.livre && hi) await db(env, 'events', { method: 'POST', body: [{ kind: 'historias_livre', level: 'info', detail: `ip:${hi}|h:${h.id}` }] }).catch(() => {});
  if (!estado.r.includes(h.id)) estado.r.push(h.id);
  headers['set-cookie'] = cookieHeader(await assinaEstado(env, estado));
  const d = filmeDa(h);
  return json({ id: h.id, row: linhaFilme(d), mais: maisComoEsta(d[0]), liberada: !!(user || estado.e) }, 200, headers);
};
