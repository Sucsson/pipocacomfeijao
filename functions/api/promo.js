import { json, getUser, db, lower } from '../_lib.js';
import { assinaAbriu } from '../_promo.js';
// Crédito promocional de recuperação (12/12/2026, functions/_promo.js).
// GET ?abriu=<e-mail>&s=<assinatura>: imagem 1x1 do e-mail; marca a abertura (só a 1ª vez).
// POST { acao: 'clique' } (logado): chegou ao site pelo botão do e-mail.
const GIF = Uint8Array.from(atob('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'), (c) => c.charCodeAt(0));
const px = () => new Response(GIF, { headers: { 'content-type': 'image/gif', 'cache-control': 'no-store' } });
export const onRequestGet = async ({ request, env }) => {
  const q = new URL(request.url).searchParams, e = lower(q.get('abriu') || '');
  if (e.includes('@') && q.get('s') === (await assinaAbriu(env, e))) {
    await db(env, `promo_credits?email=eq.${encodeURIComponent(e)}&opened_at=is.null`, { method: 'PATCH', body: { opened_at: new Date().toISOString() }, prefer: 'return=minimal' }).catch(() => {});
  }
  return px();
};
export const onRequestPost = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  const b = await request.json().catch(() => ({}));
  if (b.acao !== 'clique') return json({ error: 'acao' }, 400);
  const now = new Date().toISOString(), e = encodeURIComponent(lower(user.email));
  await db(env, `promo_credits?email=eq.${e}&clicked_at=is.null&granted_at=not.is.null`, { method: 'PATCH', body: { clicked_at: now }, prefer: 'return=minimal' }).catch(() => {});
  // quem não abriu pela imagem (bloqueada pelo aplicativo de e-mail) mas clicou, abriu
  await db(env, `promo_credits?email=eq.${e}&opened_at=is.null&email_at=not.is.null`, { method: 'PATCH', body: { opened_at: now }, prefer: 'return=minimal' }).catch(() => {});
  return json({ ok: true });
};
