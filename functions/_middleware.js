import { PLANOS } from './_lib.js';
import { leCodigo, paginaFilme, ogImagem } from './_filme_link.js';
import { historia } from './_historias.js';
// Troca de domínio (Filmes Fora da Caixa → Pipoca com Feijão).
// Quem abrir o endereço antigo vai para o novo, no mesmo caminho (links antigos continuam funcionando).
// As rotas /api/* do endereço antigo continuam respondendo normalmente, para não quebrar o aviso de
// pagamento do Mercado Pago (webhook) nem quem estiver no meio de alguma ação durante a troca.
const OLD = /^(www\.)?filmesforadacaixa\.com\.br$|^www\.pipocacomfeijao\.com\.br$/i; // endereço antigo e o www do novo
export const NEW_ORIGIN = 'https://pipocacomfeijao.com.br';
// 11/12/2026 (Ciclo 3, Google): em /assinatura, título e canonical próprios e a oferta (planos) nos dados estruturados.
// Os preços vêm de PLANOS (fonte única); a descrição da prévia do link continua a frase oficial (decisão do André).
export function paginaAssinatura(html) {
  const oferta = {"@context": "https://schema.org", "@type": "Product", "name": "Acervo Completo · Pipoca com Feijão", "description": "Assinatura da curadoria de filmes do Pipoca com Feijão: indicações sem limite, catálogo completo com mais de 500 filmes de mais de 40 países, curador no chat e onde assistir cada filme.", "brand": {"@id": "https://pipocacomfeijao.com.br/#org"}, "url": "https://pipocacomfeijao.com.br/assinatura", "offers": [{"@type": "Offer", "name": "Anual", "price": "119.90", "priceCurrency": "BRL", "url": "https://pipocacomfeijao.com.br/assinatura", "availability": "https://schema.org/InStock"}, {"@type": "Offer", "name": "Mensal", "price": "14.90", "priceCurrency": "BRL", "url": "https://pipocacomfeijao.com.br/assinatura", "availability": "https://schema.org/InStock"}]};
  oferta.offers[0].price = PLANOS.anual.valor.toFixed(2); oferta.offers[1].price = PLANOS.mensal.valor.toFixed(2);
  return html
    .replace(/<title>[^<]*<\/title>/, '<title>Assinatura e planos · Pipoca com Feijão</title>')
    .replace('<meta name="description" content="Uma curadoria de filmes que dificilmente chegariam até você. Responda 7 perguntas em cerca de 1 minuto e resgate 3 ingressos grátis.">', '<meta name="description" content="Planos do Pipoca com Feijão: acesso ao acervo completo da curadoria e indicações sem limite. Anual ou mensal.">')
    .replace('<link rel="canonical" href="https://pipocacomfeijao.com.br/">', '<link rel="canonical" href="https://pipocacomfeijao.com.br/assinatura">')
    .replace('<meta property="og:url" content="https://pipocacomfeijao.com.br/">', '<meta property="og:url" content="https://pipocacomfeijao.com.br/assinatura">')
    .replace('</head>', `<script type="application/ld+json" id="ld-oferta">${JSON.stringify(oferta)}</script>\n</head>`);
}
// 16/12/2026 (docs/historias.md): /historias é a porta de entrada vinda do Instagram: o mesmo index.html, no modo "historias".
// Com ?v=<id>, a prévia do link (WhatsApp, Instagram) mostra o título-isca e a capa daquela história, nunca o filme.
const escA = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
export const HIST_DESC = 'Toda história tem um filme por trás. Um convite para sair do óbvio e descobrir histórias que vão além do esperado.';
export function paginaHistorias(html, v) {
  const h = v ? historia(v) : null;
  let out = html
    .replace(/<title>[^<]*<\/title>/, '<title>Histórias · Pipoca com Feijão</title>')
    .replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${HIST_DESC}">`)
    .replace('<link rel="canonical" href="https://pipocacomfeijao.com.br/">', '<link rel="canonical" href="https://pipocacomfeijao.com.br/historias">')
    .replace('<meta property="og:url" content="https://pipocacomfeijao.com.br/">', `<meta property="og:url" content="https://pipocacomfeijao.com.br/historias${h ? '?v=' + encodeURIComponent(h.id) : ''}">`)
    .replace(/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${escA(h ? h.titulo : 'Toda história tem um filme por trás')}">`)
    .replace(/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${escA(h ? 'Descubra qual filme está por trás desta história · Pipoca com Feijão' : 'Pipoca com Feijão · Critério na curadoria e caos na combinação.')}">`);
  if (h && h.capa) out = out
    .replace(/<meta property="og:image" content="[^"]*">/, `<meta property="og:image" content="${NEW_ORIGIN}${escA(h.capa)}">`)
    .replace(/<meta property="og:image:width" content="[^"]*"><meta property="og:image:height" content="[^"]*">/, '')
    .replace('<meta property="og:image:type" content="image/jpeg">', /\.webp$/i.test(h.capa) ? '<meta property="og:image:type" content="image/webp">' : '<meta property="og:image:type" content="image/jpeg">')
    .replace(/<meta property="og:image:alt" content="[^"]*">/, `<meta property="og:image:alt" content="${escA(h.titulo)}">`);
  return out;
}
export const HISTORIAS_RE = /^\/historias\/?$/;
// 10/12/2026 (Ciclo 1): /assinatura é a página de vendas: o mesmo index.html, que entra no modo "salespage" pelo endereço.
export const PAGINAS = /^\/assinatura\/?$/;
export const onRequest = async ({ request, next, env }) => {
  const u = new URL(request.url);
  if (PAGINAS.test(u.pathname) && !OLD.test(u.hostname) && (request.method === 'GET' || request.method === 'HEAD') && env && env.ASSETS) {
    const r = await env.ASSETS.fetch(new Request(new URL('/', u), request));
    if (!r.ok || request.method === 'HEAD' || !/text\/html/.test(r.headers.get('content-type') || '')) return new Response(r.body, { status: r.status, headers: r.headers });
    const h = new Headers(r.headers); h.delete('content-length'); h.delete('etag');
    return new Response(paginaAssinatura(await r.text()), { status: r.status, headers: h });
  }
  if (HISTORIAS_RE.test(u.pathname) && !OLD.test(u.hostname) && (request.method === 'GET' || request.method === 'HEAD') && env && env.ASSETS) {
    const r = await env.ASSETS.fetch(new Request(new URL('/', u), request));
    if (!r.ok || request.method === 'HEAD' || !/text\/html/.test(r.headers.get('content-type') || '')) return new Response(r.body, { status: r.status, headers: r.headers });
    const h = new Headers(r.headers); h.delete('content-length'); h.delete('etag');
    return new Response(paginaHistorias(await r.text(), u.searchParams.get('v') || ''), { status: r.status, headers: h });
  }
  // 11/12/2026: /f/<código> = filme compartilhado por um assinante (código assinado; inválido vai para a página inicial).
  const fm = /^\/f\/([0-9a-z-]{6,30})\/?$/.exec(u.pathname);
  if (fm && !OLD.test(u.hostname) && (request.method === 'GET' || request.method === 'HEAD') && env && env.ASSETS) {
    const d = await leCodigo(env, fm[1]);
    if (!d) return new Response(null, { status: 302, headers: { location: '/' + u.search } });
    const r = await env.ASSETS.fetch(new Request(new URL('/', u), request));
    if (!r.ok || request.method === 'HEAD' || !/text\/html/.test(r.headers.get('content-type') || '')) return new Response(r.body, { status: r.status, headers: r.headers });
    const h = new Headers(r.headers); h.delete('content-length'); h.delete('etag');
    return new Response(paginaFilme(await r.text(), d, NEW_ORIGIN + u.pathname + (u.searchParams.get('tema') === 'dark' ? '?tema=dark' : ''), await ogImagem(d, NEW_ORIGIN, u.searchParams.get('tema'))), { status: 200, headers: h });
  }
  if (OLD.test(u.hostname) && !u.pathname.startsWith('/api/') && (request.method === 'GET' || request.method === 'HEAD')) {
    return new Response(null, { status: 301, headers: { location: NEW_ORIGIN + u.pathname + u.search, 'cache-control': 'public, max-age=3600' } });
  }
  return next();
};
