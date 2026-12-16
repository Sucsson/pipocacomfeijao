// Página /historias (16/12/2026, docs/historias.md): a vitrine das histórias dos vídeos do Instagram.
// O vídeo conta a história sem dizer o filme; a página revela o filme (o card real do site).
//
// COMO ACRESCENTAR UMA HISTÓRIA: uma linha no começo de HISTORIAS (a mais recente fica em cima; no máximo 5 aparecem).
//   id:      curto, sem espaço (vira o link /historias?v=<id>)
//   titulo:  o título-isca, o MESMO da capa do reel e da legenda (conta a situação estranha, nunca o gênero nem pistas do título)
//   filme:   a chave do filme no catálogo (functions/_catalog.js), com o ano, exatamente igual
//   video:   MP4 leve (≤ 720p, poucos MB) em public/historias/; '' enquanto não houver (aparece só a capa)
//   capa:    imagem de capa em public/historias/ (vertical, 3:4 ou 9:16)
//   duracao: texto do vídeo, ex. '1:11' ('' esconde)
//   data:    AAAA-MM-DD de publicação do vídeo
import CATALOG from './_catalog.js';
import CUR from './_curadoria.js';
import { grauPublico } from './_grau.js';

export const HISTORIAS = [
  { id: 'lagosta', titulo: 'O hotel onde ficar sozinho é proibido', filme: 'O Lagosta (2015)', video: '', capa: '/historias/lagosta.jpg', duracao: '1:11', data: '2026-12-16' },
];
export const MAX_VITRINE = 5;
// A primeira revelação é livre; da segunda em diante, o e-mail (decisão do André). Por rede (IP), no máximo isto de revelações
// livres por dia (a mesma regra da prévia da trilha), para a aba anônima não abrir a vitrine inteira.
export const LIVRES_IP_DIA = 3;

const POR_T = new Map(CATALOG.map((d) => [d[0], d]));
export const vitrine = () => HISTORIAS.filter((h) => POR_T.has(h.filme)).slice(0, MAX_VITRINE);
export const historia = (id) => vitrine().find((h) => h.id === id) || null;
export const filmeDa = (h) => (h ? POR_T.get(h.filme) || null : null);
// O que vai para o navegador antes da revelação: nada do filme.
export const publica = (h, i) => ({ id: h.id, titulo: h.titulo, video: h.video || '', capa: h.capa || '', duracao: h.duracao || '', rotulo: i === 0 ? 'História 1 · último vídeo' : `História ${i + 1}` });

// ---------- "Mais N histórias como esta te esperam" (André, 16/12/2026, 12h22) ----------
// N = filmes do acervo (sem o próprio) com a combinação mais completa que tenha pelo menos MIN filmes, nesta ordem:
// premissa + emoção + Grau de Feijão alto (≥ 8) → premissa + emoção → premissa + Grau alto → só a premissa.
// "premissa" = a premissa principal do card (a 1ª da faixa); "emoção" = qualquer uma das emoções do filme.
// Os passos com Grau alto só valem quando o próprio filme tem Grau ≥ 8. Nunca mostra combinação nem linha com menos de MIN.
export const MIN = 5, GRAU_ALTO = 8;
export const CRITERIOS = {
  peg: 'Com a mesma premissa, a mesma emoção e Grau de Feijão alto. E isso é só uma das combinações:',
  pe: 'Com a mesma premissa e a mesma emoção. E isso é só uma das combinações:',
  pg: 'Com a mesma premissa e Grau de Feijão alto. E isso é só uma das combinações:',
  p: 'Com a mesma premissa. E isso é só uma das combinações:',
};
export function maisComoEsta(t, cat = CATALOG, cur = CUR, grau = grauPublico) {
  const c = cur[t]; if (!c) return null;
  const prems = [...(c[1] || '')], emos = [...(c[0] || '')], g = grau(t), p0 = prems[0];
  const outros = cat.map((d) => d[0]).filter((x) => x !== t);
  const P = (x) => (cur[x] || [])[1] || '', E = (x) => (cur[x] || [])[0] || '';
  const temP = (x, p) => P(x).includes(p), temE = (x) => emos.some((e) => E(x).includes(e)), alto = (x) => grau(x) >= GRAU_ALTO;
  const conta = (f) => outros.filter(f).length;
  const passos = [
    ['peg', g >= GRAU_ALTO && emos.length, (x) => temP(x, p0) && temE(x) && alto(x)],
    ['pe', emos.length, (x) => temP(x, p0) && temE(x)],
    ['pg', g >= GRAU_ALTO, (x) => temP(x, p0) && alto(x)],
    ['p', true, (x) => temP(x, p0)],
  ];
  let n = 0, crit = '';
  if (p0) for (const [k, ok, f] of passos) { if (!ok) continue; const v = conta(f); if (v >= MIN) { n = v; crit = k; break; } }
  const linhas = [];
  for (const p of prems) { const v = conta((x) => temP(x, p)); if (v >= MIN) linhas.push({ p, n: v }); }
  if (g >= 1) { const v = conta((x) => grau(x) >= g); if (v >= MIN) linhas.push({ g, n: v }); }
  if (!n && !linhas.length) return null;
  return { n, crit, frase: crit ? CRITERIOS[crit] : '', linhas };
}

// ---------- quem já revelou o quê (cookie assinado, conferido no servidor) ----------
const enc = new TextEncoder();
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const chave = (env) => (env && (env.PAINEL_2FA_CHAVE || env.SUPABASE_SERVICE_KEY)) || 'pcf';
async function hmac(env, txt) {
  const k = await crypto.subtle.importKey('raw', enc.encode(chave(env)), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, enc.encode('pcf-historias|' + txt))).slice(0, 24);
}
export async function resumo(env, txt) { return hex(await crypto.subtle.digest('SHA-256', enc.encode(chave(env) + '|' + txt))).slice(0, 16); }
export const COOKIE = 'pcf_hs';
// Valor: "<ids separados por ~>.<e: 1 se deu e-mail, 0 se não>.<assinatura>"
export async function assinaEstado(env, st) {
  const ids = [...new Set(st.r || [])].filter((x) => /^[a-z0-9-]{1,30}$/.test(x)).slice(0, 20).join('~'), e = st.e ? 1 : 0;
  return `${ids}.${e}.${await hmac(env, ids + '|' + e)}`;
}
export async function leEstado(env, request) {
  const ck = String(request.headers.get('cookie') || '').split(/;\s*/).find((c) => c.startsWith(COOKIE + '='));
  const v = ck ? decodeURIComponent(ck.slice(COOKIE.length + 1)) : '';
  const m = /^([a-z0-9~-]{0,400})\.([01])\.([0-9a-f]{24})$/.exec(v);
  if (!m || (await hmac(env, m[1] + '|' + m[2])) !== m[3]) return { r: [], e: false };
  return { r: m[1] ? m[1].split('~') : [], e: m[2] === '1' };
}
export const cookieHeader = (valor) => `${COOKIE}=${encodeURIComponent(valor)}; Path=/; Max-Age=${365 * 864e2}; HttpOnly; Secure; SameSite=Lax`;
// Regra da revelação (pura, testável): pode revelar? precisa de e-mail?
//   logado ou já deu e-mail → sempre · a mesma história de novo → sempre · nenhuma revelada ainda → livre (se a rede não passou do limite)
export function podeRevelar({ logado, estado, id, livresRede }) {
  if (logado || estado.e) return { ok: true };
  if (estado.r.includes(id)) return { ok: true };
  if (!estado.r.length && livresRede < LIVRES_IP_DIA) return { ok: true, livre: true };
  return { ok: false };
}
export const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/;
// Ações que guardam o e-mail como lead (origem "historias").
export const ACOES = ['revelar', 'gostei', 'nao_gostei', 'salvar', 'assinar'];
