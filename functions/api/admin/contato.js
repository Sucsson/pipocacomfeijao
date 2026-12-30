import { json, getUser, isAdmin, db } from '../../_lib.js';
import { ASSUNTOS, conversas, limparMsg, nomeAssunto, mailContato, CONTATO } from '../../_contato.js';
import { perfilDe } from '../../_nome.js';
// Painel › Comunidade › Fale conosco. GET: conversas por pessoa. POST { email, acao: 'responder', msg } ou { email, acao: 'resolver' }, com ate = id da última mensagem vista.
const enc = encodeURIComponent;
export const onRequestGet = async ({ request, env }) => {
  if (!isAdmin(await getUser(request, env), env)) return json({ error: 'proibido' }, 403);
  try {
    const rows = (await db(env, 'contact_messages?select=*&order=created_at.desc,id.desc&limit=1000')) || [];
    const L = conversas(rows.reverse()).slice(0, 100);
    await Promise.all(L.slice(0, 40).map(async (c) => { const p = await perfilDe(env, c.email).catch(() => null); c.nick = (p && p.nick) || ''; }));
    return json({ ready: true, conversas: L, assuntos: Object.fromEntries(Object.entries(ASSUNTOS).map(([k, a]) => [k, { nome: a[0], onde: a[2] }])) });
  } catch (e) { return json({ ready: false }); }
};
export const onRequestPost = async ({ request, env }) => {
  if (!isAdmin(await getUser(request, env), env)) return json({ error: 'proibido' }, 403);
  const b = await request.json().catch(() => ({})), email = String(b.email || '').toLowerCase(), ate = Number(b.ate);
  if (!email || !Number.isInteger(ate)) return json({ error: 'dados' }, 400);
  try {
    const ult = ((await db(env, `contact_messages?email=eq.${enc(email)}&de=eq.pessoa&id=lte.${ate}&select=assunto,detalhe&order=id.desc&limit=1`)) || [])[0];
    if (!ult) return json({ error: 'conversa' }, 404);
    // só fecha o que o dono viu na tela: mensagem que chegou depois continua como nova
    const fecha = (status) => db(env, `contact_messages?email=eq.${enc(email)}&de=eq.pessoa&status=eq.nova&id=lte.${ate}`, { method: 'PATCH', body: { status } });
    if (b.acao === 'resolver') { await fecha('resolvida'); return json({ ok: true }); }
    if (b.acao !== 'responder') return json({ error: 'acao' }, 400);
    const msg = limparMsg(b.msg); if (msg.length < CONTATO.MIN) return json({ error: 'mensagem', msg: 'Escreva a resposta.' }, 400);
    await db(env, 'contact_messages', { method: 'POST', body: [{ email, de: 'equipe', assunto: ult.assunto, detalhe: ult.detalhe, msg, status: 'respondida' }] });
    await fecha('respondida');
    const site = (env.SITE_URL || 'https://pipocacomfeijao.com.br').replace(/\/$/, '');
    const mail = await mailContato(env, { para: email, assunto: 'Respondemos sua mensagem · Pipoca com Feijão', titulo: 'Respondemos sua mensagem', sub: 'Assunto: ' + nomeAssunto(ult.assunto, ult.detalhe), msg, link: site + '/?fale=1', botao: 'Continuar a conversa no site' });
    return json({ ok: true, mail });
  } catch (e) { return json({ error: 'indisponivel', msg: 'Não consegui gravar agora.' }, 503); }
};
