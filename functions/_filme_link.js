// 11/12/2026 (André): o compartilhar do assinante manda um LINK que abre a página do filme compartilhado.
// /f/<código>?ref=<indicação>: o código é o título assinado pelo servidor (HMAC), então ninguém monta links
// para percorrer o acervo (continua sem catálogo público, decisão D1). A página não entra no Google (noindex).
import CATALOG from './_catalog.js';
import CUR from './_curadoria.js';
import FICHAS from './_fichas.js';
import TEC from './_tecnica.js';
import { grauPublico } from './_grau.js';
import OG from './_og.js';
import BAST from './_bastidores.js';

const enc = new TextEncoder();
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const chave = (env) => (env && (env.PAINEL_2FA_CHAVE || env.SUPABASE_SERVICE_KEY)) || 'pcf';
async function hmac(env, txt) {
  const k = await crypto.subtle.importKey('raw', enc.encode(chave(env)), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, enc.encode('pcf-filme|' + txt))).slice(0, 16);
}
// Código curto: posição do filme no catálogo + assinatura do título (o título não muda de posição sem mudar o código).
export async function codigoFilme(env, t) {
  const i = CATALOG.findIndex((d) => d[0] === t); if (i < 0) return null;
  return i.toString(36) + '-' + await hmac(env, t);
}
export async function leCodigo(env, cod) {
  const m = /^([0-9a-z]{1,4})-([0-9a-f]{16})$/.exec(String(cod || '')); if (!m) return null;
  const d = CATALOG[parseInt(m[1], 36)]; if (!d) return null;
  return (await hmac(env, d[0])) === m[2] ? d : null;
}
const cap = (t) => (t ? t[0].toUpperCase() + t.slice(1) : '');
// Só o que o card compartilhado mostra (o mesmo que a imagem de compartilhar já leva).
export function cardPublico(d) {
  const c = CUR[d[0]] || ['', 'E', '', '', ''], f = FICHAS[d[0]] || {};
  const cu = c[4] || [f.cl && cap(f.cl.trim()) + '.', f.pq && `Indicado para ${f.pq.trim()}.`].filter(Boolean).join(' ');
  return { t: d[0], o: d[10] || '', y: d[4], c: d[5], g: d[8], m: d[11] || null, r: d[9], s: d[7], p: c[1], l: c[2], fe: grauPublico(d[0]), di: ((TEC[d[0]] || {}).di || '').trim(), cu, b: BAST[d[0]] || '' }; // 17/12/2026: bastidores no card compartilhado
}
const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
const base = (t) => t.replace(/\s*\(\d{4}\)\s*$/, '');
// Imagem da prévia do link (gerada por scripts/og-imagens.py): public/og/<chave>.jpg. Filme sem imagem usa a geral do site.
// Ao refazer as imagens, suba OG_V: o WhatsApp guarda a imagem pelo endereço.
export const OG_V = 7; // 14/12/2026: card igual ao do site; versões clara e escura
export async function ogChave(t) { return hex(await crypto.subtle.digest('SHA-256', enc.encode('pcf-og|' + t))).slice(0, 16); }
// 14/12/2026 (André): link compartilhado do modo escuro (?tema=dark) usa a prévia escura (<chave>-e.jpg)
export async function ogImagem(d, origin, tema = '') { return OG.has(d[0]) ? `${origin}/og/${await ogChave(d[0])}${tema === 'dark' ? '-e' : ''}.jpg?v=${OG_V}` : null; }
export const OG_TIT = '🎟️ Seu ingresso para a próxima sessão está disponível';
export const OG_DESC = 'Uma indicação do Pipoca com Feijão, escolhida a dedo. Abra e descubra o filme';
export function paginaFilme(html, d, url, img = null) {
  const f = cardPublico(d), tit = `${base(d[0])}${d[4] ? ` (${d[4]})` : ''} · uma indicação do Pipoca com Feijão`;
  const desc = esc(d[7] || 'Critério na curadoria e caos na combinação.');
  return html
    .replace(/<title>[^<]*<\/title>/, `<title>${esc(tit)}</title>`)
    .replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${desc}"><meta name="robots" content="noindex">`)
    // 13/12/2026 (André): a prévia do link não entrega o filme: convite para abrir, sem título nem sinopse
    .replace(/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(OG_TIT)}">`)
    .replace(/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(OG_DESC)}">`)
    .replace(/<meta property="og:url" content="[^"]*">/, `<meta property="og:url" content="${esc(url)}">`)
    .replace(/<meta property="og:image" content="[^"]*">/, (m) => (img ? `<meta property="og:image" content="${esc(img)}">` : m))
    .replace(/<meta property="og:image:height" content="[^"]*">/, (m) => (img ? '<meta property="og:image:height" content="630">' : m))
    .replace(/<meta property="og:image:alt" content="[^"]*">/, (m) => (img ? `<meta property="og:image:alt" content="${esc('Card do filme ' + tit)}">` : m))
    .replace('</head>', `<script>window.__FILME=${JSON.stringify(f).replace(/</g, '\\u003c')};</script>\n</head>`);
}
