import { json, db, getUser, isAdmin } from '../../_lib.js';
import { resumoPromo, rodarPromo } from '../../_promo.js';
// Painel › Funil › 🎁 Recuperação: indicadores do crédito promocional (functions/_promo.js, supabase/etapa19.sql).
export const onRequestGet = async ({ request, env }) => {
  if (!isAdmin(await getUser(request, env), env)) return json({ error: 'proibido' }, 403);
  const rows = await db(env, 'promo_credits?select=*&limit=10000').catch(() => null);
  if (!rows) return json({ pronto: false });
  const recup = rows.filter((r) => r.grupo === 'bonus' && r.converted_fase === 'depois').map((r) => r.email);
  const pagos = recup.length ? await db(env, `payments?status=eq.approved&email=in.(${recup.map((e) => '"' + encodeURIComponent(e) + '"').join(',')})&select=email,amount,net`).catch(() => []) : [];
  return json({ pronto: true, ...resumoPromo(rows, pagos || []) });
};
// POST: roda a rotina agora (sem esperar a próxima visita).
export const onRequestPost = async ({ request, env }) => {
  if (!isAdmin(await getUser(request, env), env)) return json({ error: 'proibido' }, 403);
  return json(await rodarPromo(env, { forcar: true }));
};
