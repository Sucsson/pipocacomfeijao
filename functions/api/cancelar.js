import { json, getUser, getSub, mp, db, lower, syncPreapproval, notify } from '../_lib.js';
// Cancelar a assinatura pelo próprio site (01/01/2027, André): quem paga com o cartão no site, sem conta no Mercado Pago,
// não teria onde cancelar. Só a pessoa logada cancela a PRÓPRIA assinatura. O acesso já pago continua até o fim do período.
// Na migração para a conta do CNPJ pode haver uma renovação já autorizada, ainda sem cobrança: ela é cancelada antes,
// para ninguém "cancelar" e ser cobrado depois. Se algo falhar, responde erro (nunca diz que cancelou sem ter cancelado).
const cancela = async (env, id) => {
  const p = `/preapproval/${encodeURIComponent(id)}`;
  const atual = await mp(env, p);
  if (atual && ['cancelled', 'finished'].includes(atual.status)) return false;
  await mp(env, p, { method: 'PUT', body: { status: 'cancelled' } });
  const depois = await mp(env, p); // só vale como cancelada se o Mercado Pago confirmar
  if (!depois || depois.status !== 'cancelled') throw new Error('o Mercado Pago não confirmou o cancelamento de ' + id);
  return true;
};
export const onRequestPost = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  const body = await request.json().catch(() => ({}));
  if (body.confirmo !== true) return json({ error: 'confirmar' }, 400);
  let sub = await getSub(env, user.email);
  // O banco pode estar atrasado: pendente aqui, mas já aprovada no Mercado Pago.
  if (sub && sub.status === 'pending' && sub.preapproval_id) { await syncPreapproval(env, sub.preapproval_id, { email: user.email }).catch(() => {}); sub = await getSub(env, user.email); }
  if (!sub || !sub.preapproval_id || !['authorized', 'paused'].includes(sub.status)) return json({ error: 'sem_assinatura', msg: 'Não há assinatura ativa no cartão nesta conta.' }, 409);
  try {
    // Antes de cancelar, traz a data paga do Mercado Pago (a cobrança pode ter caído e o aviso ainda não).
    if (sub.status === 'authorized') { await syncPreapproval(env, sub.preapproval_id, { email: user.email }); sub = await getSub(env, user.email); }
    const evs = ((await db(env, `events?kind=eq.checkout_migracao&detail=like.${encodeURIComponent(lower(user.email) + '|*')}&select=detail`)) || []).filter((e) => String(e.detail || '').split('|')[0] === lower(user.email)); // e-mail exato: no like, _ vale por qualquer letra
    for (const id of new Set(evs.map((e) => String(e.detail || '').split('|')[1]).filter((x) => x && x !== sub.preapproval_id))) await cancela(env, id);
    await cancela(env, sub.preapproval_id);
  } catch (e) {
    await notify(env, 'erro_cancelamento', 'Uma pessoa não conseguiu cancelar a assinatura', [`${user.email} tentou cancelar pelo site e o Mercado Pago não concluiu. Cancele por ela no Mercado Pago.`, String(e.message || e).slice(0, 200)], 'erro').catch(() => {});
    return json({ error: 'mp', msg: 'Não consegui concluir o cancelamento agora. Tente de novo em instantes ou escreva para contato@pipocacomfeijao.com.br.' }, 502);
  }
  // Já cancelou no Mercado Pago. Se a gravação falhar aqui, o aviso dele (webhook) atualiza o banco.
  await syncPreapproval(env, sub.preapproval_id, { email: user.email }).catch((e) => console.log('cancelar sync', String(e).slice(0, 160)));
  return json({ ok: true, until: sub.until });
};
