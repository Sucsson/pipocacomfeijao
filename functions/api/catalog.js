import CATALOG from '../_catalog.js';
import CUR from '../_curadoria.js';
import INCL from '../_inclusao.js';
import ADAPT from '../_adaptacoes.js';
import BAST from '../_bastidores.js';
import TEC from '../_tecnica.js';
// Cada filme ganha, no fim, a curadoria (veja _curadoria.js): 12 experiências, 13 premissas, 14 "por que leva feijão", 15 "E se…?", 16 premissa.
// Etapa 4: 17 data de inclusão ('' = acervo inicial, nunca é novidade) · 18 adaptação literária confirmada ([tipo, obra, autor] ou '')
// · 19 bastidores (curiosidade curta, '' se não houver) · 20 ficha técnica ({di, ro, el, ps, pr, ba, cu, cf} ou '').
const tec = (t) => { const f = TEC[t]; if (!f) return ''; const o = {}; for (const k of ['di', 'ro', 'el', 'ps', 'pr', 'ba', 'cu', 'cf']) if (f[k]) o[k] = f[k]; return o; };
const WITH_MOODS = CATALOG.map((d) => [...d, ...(CUR[d[0]] || ['', 'E', '', '', '']), INCL[d[0]] || '', ADAPT[d[0]] || '', BAST[d[0]] || '', tec(d[0])]);
import { json, getUser, canSeeCatalog, notify } from '../_lib.js';
import { grauPublico } from '../_grau.js';
import { ciSelo, CI_ATIVA } from '../_ci.js';
import { avisoDe } from '../_pesado.js';
import OSCAR from '../_oscar.js';
import CANNES from '../_cannes.js';
import { SABIA, REPETE } from '../_sabia.js';
import INSTA from '../_insta.js';
// 29: 1 quando o filme é citado num vídeo do Instagram ('' nos demais). Veja _insta.js (01/01/2027).
// 27: "Você sabia?" em versão curta ('' = o site usa os bastidores). Veja _sabia.js. 28: o que muda no painel Bastidores do card para não repetir o "Você sabia?".
// 25: Oscar ('v' venceu, 'i' indicado, '' nunca indicado). Veja _oscar.js.
// 26: Cannes ('v' premiado, 'i' concorreu à Palma de Ouro, '' não concorreu). Veja _cannes.js (18/12/2026).
// 21: sempre vazio desde 28/12/2026 (era a lista de plataformas; o site não mostra mais onde assistir). O lugar fica para não mudar os índices.
// 22: Grau de Feijão publicado (1 a 10; 0 = ainda não revisado pelo dono, não aparece). Veja _grau.js.
// 24: aviso de conteúdo pesado ('' na maioria; ex.: 'violência extrema, tortura'). Veja _pesado.js.
// 23: selo de classificação: '18' quando confirmado 18 anos no Brasil; '' nos demais (decisão do André: só o selo 18). Veja _ci.js.
export const linhaCatalogo = (d) => { const w = WITH_MOODS.find((x) => x[0] === d[0]); return [...w, [], grauPublico(w[0]), CI_ATIVA ? ciSelo(w[0]) : '', avisoDe(w[0]), OSCAR[w[0]] || '', CANNES[w[0]] || '', SABIA[w[0]] || '', REPETE[w[0]] || '', INSTA[w[0]] ? 1 : '']; }; // também nos 9 títulos da conta grátis
// Acervo completo: só para assinantes ativos e para o dono.
export const onRequestGet = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ error: 'login' }, 401);
  if (!(await canSeeCatalog(user, env))) return json({ error: 'assinatura' }, 403);
  try {
    return json(WITH_MOODS.map(linhaCatalogo));
  } catch (e) { // falha ao montar o catálogo: registra para a central de alertas e devolve erro
    await notify(env, 'erro_catalogo', 'Falha ao carregar o catálogo', [String(e.message || e).slice(0, 300)], 'erro');
    return json({ error: 'catalogo' }, 500);
  }
};
