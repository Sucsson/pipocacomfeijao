// 30/12/2026 (André): até as 18h30 deste dia nenhuma conversa do chat era guardada na conta (o banco recusava a gravação).
// O aparelho pode ainda ter as últimas mensagens: elas entram UMA vez na conta da própria pessoa (Meu Perfil e "não repetir").
// Não usa IA e não mexe em créditos. Quem apagou o histórico não tem nada reposto.
import { json, getUser, db } from '../_lib.js';
import CATALOG from '../_catalog.js';
import { insiste, lerRegistro, gravarRegistro } from '../_gosto.js';
export const CORTE = '2026-12-30T21:30:00.000Z';
const INICIO = Date.parse('2026-12-01T00:00:00Z'), TITULOS = new Set(CATALOG.map((d) => d[0])), enc = encodeURIComponent;

export function limparMsgs(lista) {
  return (Array.isArray(lista) ? lista : []).slice(-30).map((m) => {
    const at = Date.parse((m && m.at) || ''), content = String((m && m.content) || '').trim();
    if (!m || !['user', 'assistant'].includes(m.role) || !content || !(at >= INICIO && at < Date.parse(CORTE))) return null;
    const films = m.role === 'assistant' ? [...new Set((Array.isArray(m.films) ? m.films : []).map((f) => (typeof f === 'string' ? f : f && f.t)).filter((t) => TITULOS.has(t)))].slice(0, 2) : [];
    return { role: m.role, content: content.slice(0, m.role === 'user' ? 1000 : 4000), films: films.length ? films : null, conv: /^[A-Za-z0-9_-]{8,48}$/.test(m.conv || '') ? m.conv : null, created_at: new Date(at).toISOString() };
  }).filter(Boolean);
}

export const onRequestPost = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  const msgs = limparMsgs((await request.json().catch(() => ({}))).msgs);
  if (!msgs.length) return json({ ok: true, n: 0 });
  try {
    const apagou = await insiste(() => db(env, `events?kind=eq.chat_apagado&detail=eq.${enc(user.email)}&select=id&limit=1`));
    if (apagou && apagou.length) return json({ ok: true, n: 0 });
    const tem = await insiste(() => db(env, `chat_messages?email=eq.${enc(user.email)}&select=role,content&order=created_at.desc&limit=500`));
    if ((tem || []).length >= 300) return json({ ok: true, n: 0 });
    const ja = new Set((tem || []).map((r) => r.role + '|' + r.content)), novas = msgs.filter((m) => !ja.has(m.role + '|' + m.content));
    const reg = new Set(await lerRegistro(db, env, user.email)), films = [...new Set(msgs.flatMap((m) => m.films || []))].filter((t) => !reg.has(t));
    if (films.length) await gravarRegistro(db, env, user.email, films);
    if (novas.length) await db(env, 'chat_messages', { method: 'POST', body: novas.map((m) => ({ email: user.email, ...m })) });
    await db(env, 'events', { method: 'POST', body: [{ kind: 'chat_recuperado', level: 'info', detail: `${user.email}|${novas.length} mensagens, ${films.length} filmes` }] }).catch(() => {});
    return json({ ok: true, n: novas.length });
  } catch (e) { console.log('chat recuperar', String(e).slice(0, 200)); return json({ error: 'tente depois' }, 503); } // o aparelho tenta de novo na próxima visita
};
