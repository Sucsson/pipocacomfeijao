// Linha de um filme no formato do /api/catalog (a mesma que o card do site usa: item() em public/app.js).
// 16/12/2026: separado do /api/catalog para a página /historias devolver SÓ os filmes da vitrine no mesmo formato.
import CUR from './_curadoria.js';
import INCL from './_inclusao.js';
import ADAPT from './_adaptacoes.js';
import BAST from './_bastidores.js';
import TEC from './_tecnica.js';
import { vodPublic } from './_vod.js';
import { grauPublico } from './_grau.js';
import { ciSelo, CI_ATIVA } from './_ci.js';
import { avisoDe } from './_pesado.js';
import OSCAR from './_oscar.js';
// Cada filme ganha, no fim, a curadoria (veja _curadoria.js): 12 experiências, 13 premissas, 14 "por que leva feijão", 15 "E se…?", 16 premissa.
// Etapa 4: 17 data de inclusão ('' = acervo inicial, nunca é novidade) · 18 adaptação literária confirmada ([tipo, obra, autor] ou '')
// · 19 bastidores (curiosidade curta, '' se não houver) · 20 ficha técnica ({di, ro, el, ps, pr, ba, cu, cf} ou '').
const tec = (t) => { const f = TEC[t]; if (!f) return ''; const o = {}; for (const k of ['di', 'ro', 'el', 'ps', 'pr', 'ba', 'cu', 'cf']) if (f[k]) o[k] = f[k]; return o; };
export const comCuradoria = (d) => [...d, ...(CUR[d[0]] || ['', 'E', '', '', '']), INCL[d[0]] || '', ADAPT[d[0]] || '', BAST[d[0]] || '', tec(d[0])];
// 21: plataformas com confirmação em dia no Brasil (só nomes, veja _vod.js). Calculado a cada pedido, porque a confirmação vence.
// 22: Grau de Feijão publicado (1 a 10; 0 = ainda não revisado pelo dono, não aparece). Veja _grau.js.
// 23: selo de classificação: '18' quando confirmado 18 anos no Brasil; '' nos demais (decisão do André: só o selo 18). Veja _ci.js.
// 24: aviso de conteúdo pesado ('' na maioria; ex.: 'violência extrema, tortura'). Veja _pesado.js.
// 25: Oscar ('v' venceu, 'i' indicado, '' nunca indicado). Veja _oscar.js.
export const completa = (d, now = Date.now()) => [...d, vodPublic(d[0], now).p, grauPublico(d[0]), CI_ATIVA ? ciSelo(d[0]) : '', avisoDe(d[0]), OSCAR[d[0]] || ''];
export const linhaFilme = (d, now = Date.now()) => completa(comCuradoria(d), now);
