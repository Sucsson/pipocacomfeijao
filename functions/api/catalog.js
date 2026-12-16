import CATALOG from '../_catalog.js';
import { json, getUser, canSeeCatalog, notify } from '../_lib.js';
import { comCuradoria, completa } from '../_linha.js';
// Formato de cada linha: veja functions/_linha.js (o mesmo da página /historias).
const WITH_MOODS = CATALOG.map(comCuradoria);
// Acervo completo: só para assinantes ativos e para o dono.
export const onRequestGet = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  if (!(await canSeeCatalog(user, env))) return json({ error: 'assinatura' }, 403);
  const now = Date.now();
  try {
    return json(WITH_MOODS.map((d) => completa(d, now)));
  } catch (e) { // falha ao montar o catálogo: registra para a central de alertas e devolve erro
    await notify(env, 'erro_catalogo', 'Falha ao carregar o catálogo', [String(e.message || e).slice(0, 300)], 'erro');
    return json({ error: 'catalogo' }, 500);
  }
};
