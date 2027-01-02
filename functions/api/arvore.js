import { json, getUser, canSeeCatalog } from '../_lib.js';
import { GALHOS, VIDEOS } from '../_arvore.js';
// A Árvore das Descobertas inteira: só para assinantes ativos e para o dono (a mesma regra do acervo).
export const onRequestGet = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  if (!(await canSeeCatalog(user, env))) return json({ error: 'assinatura' }, 403);
  return json({ galhos: GALHOS, videos: VIDEOS });
};
