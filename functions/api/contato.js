import { json, getUser, canSeeCatalog, adminEmails, db } from '../_lib.js';
import { CONTATO, validarContato, nomeAssunto, mailContato } from '../_contato.js';
import { nomeDaConta } from '../_nome.js';
// "Fale conosco" (assinantes). GET: a própria conversa (e marca as respostas como lidas). POST { assunto, detalhe?, msg }.
// A mensagem fica guardada para o Painel; o e-mail ao dono é só o aviso (se falhar, a mensagem não se perde).
const enc = encodeURIComponent;
async function quem(request, env) {
  const user = await getUser(request, env);
  if (!user) return { erro: json({ error: 'login' }, 401) };
  try { if (!(await canSeeCatalog(user, env))) return { erro: json({ error: 'assinante' }, 403) }; } catch (e) { return { erro: json({ error: 'indisponivel' }, 503) }; }
  return { user, email: user.email.toLowerCase() };
}
export const onRequestGet = async ({ request, env }) => {
  const { erro, email } = await quem(request, env); if (erro) return erro;
  try {
    const rows = (await db(env, `contact_messages?email=eq.${enc(email)}&select=de,assunto,detalhe,msg,created_at&order=created_at.desc,id.desc&limit=60`)) || [];
    await db(env, `contact_messages?email=eq.${enc(email)}&de=eq.equipe&lida_at=is.null`, { method: 'PATCH', body: { lida_at: new Date().toISOString() } }).catch(() => {});
    return json({ msgs: rows.reverse().map((r) => ({ de: r.de, assunto: r.assunto, detalhe: r.detalhe, msg: r.msg, at: r.created_at })) });
  } catch (e) { return json({ error: 'indisponivel' }, 503); }
};
export const onRequestPost = async ({ request, env }) => {
  const { erro, user, email } = await quem(request, env); if (erro) return erro;
  let b = {}; try { b = await request.json(); } catch (e) {}
  const v = validarContato(b);
  if (v.error) return json({ error: v.error }, 400);
  try {
    const desde = new Date(Date.now() - 864e5).toISOString();
    const rows = (await db(env, `contact_messages?email=eq.${enc(email)}&de=eq.pessoa&created_at=gte.${desde}&select=id&limit=${CONTATO.LIMITE_DIA}`)) || [];
    if (rows.length >= CONTATO.LIMITE_DIA) return json({ error: 'limite' }, 429);
    await db(env, 'contact_messages', { method: 'POST', body: [{ email, de: 'pessoa', assunto: v.assunto, detalhe: v.detalhe, msg: v.msg }] });
  } catch (e) { return json({ error: 'indisponivel' }, 503); }
  const nick = ((await nomeDaConta(env, user.email).catch(() => null)) || {}).nick || '', site = (env.SITE_URL || 'https://pipocacomfeijao.com.br').replace(/\/$/, '');
  await mailContato(env, { para: adminEmails(env)[0], assunto: `[Fale conosco] ${nomeAssunto(v.assunto, v.detalhe)} · ${nick || email}`, titulo: nomeAssunto(v.assunto, v.detalhe), sub: 'De: ' + (nick ? `${nick} (${email})` : email), msg: v.msg, link: site + '/admin.html#fale', botao: 'Responder no Painel de Controle' });
  return json({ ok: true });
};
