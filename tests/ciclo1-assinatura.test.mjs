// Ciclo 1 · parte 2 (10/12/2026): página /assinatura, "Como funciona", "além da experiência gratuita" e perguntas frequentes.
// Os preços e créditos escritos no site têm de bater com o código (fonte única: _lib.js e _creditos.js).
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname;
const H = fs.readFileSync(ROOT + 'public/index.html', 'utf8'), A = fs.readFileSync(ROOT + 'public/app.js', 'utf8');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const brl = (n) => n.toFixed(2).replace('.', ',');
const { PLANOS } = await import(ROOT + 'functions/_lib.js');
const { PACOTES, REWARDS } = await import(ROOT + 'functions/_creditos.js');
const sec = (id) => { const i = H.indexOf(`id="${id}"`); return H.slice(i, H.indexOf('</section>', i)); };
const como = sec('como'), alem = sec('alem'), as = sec('assinatura');
ok(/Como funciona/.test(como) && (como.match(/<li>/g) || []).length === 3 && !/data-trilha/.test(como), '"Como funciona" em 3 passos (o botão fica só no topo, depois do ingresso e no fim; 11/12/2026)');
// 11/12/2026 (André, home enxuta): a seção "além da experiência gratuita" virou 4 cartões curtos junto dos planos
ok(!/id="alem"/.test(H) && !/id="pilares"/.test(H) && /Com a assinatura, você desbloqueia o catálogo completo e o curador no chat/.test(como), 'o que a assinatura inclui fica no passo 3 (pilares juntados ao Como funciona, 11/12/2026; Perfil é da conta grátis desde 12/12/2026)');
ok(!/class="fa\b|<li class=""><div class="fa/.test(como + alem), 'sem vitrine de filmes na página inicial (D1)');
ok(/Chega de rolar o catálogo por horas sem achar nada com a sua cara<\/h2>/.test(as), 'promessa comercial como título da assinatura (13/12/2026)');
ok(as.includes(`R$ ${brl(PLANOS.anual.valor)}`) && as.includes(`R$ ${brl(PLANOS.mensal.valor)}`) && as.includes('R$ 9,99') && as.includes('33%'), 'preços dos planos iguais ao código (Anual, Mensal, R$ 9,99, 33%)');
ok(!/fundador/i.test(as), 'Mensal de fundador fora da página pública');
ok(REWARDS.GIFT === 0 && as.includes(`Bônus: +${REWARDS.ANUAL} créditos no chat</b> assinando em até ${REWARDS.ANUAL_H} h depois de resgatar o seu ingresso`) && as.includes(`${REWARDS.MENSAL} créditos de atendimento personalizado com o curador todo mês`), 'sem presente ao assinar: 3 por mês e, no Anual, 5 de bônus (12/12/2026)');
// 14/12/2026 (André): saiu da página de planos o aviso "Quer mais indicações do curador?" com os pacotes de créditos (continuam na carteira)
ok(!/class="aextra/.test(as) && !/Quer mais indicações do curador/.test(as), 'sem o aviso de pacotes de créditos na página de planos (14/12/2026)');
ok(/Cada filme indicado pelo curador usa 1 crédito/.test(as) && !/chat ilimitado/i.test(as), 'deixa claro que o chat usa créditos (não é ilimitado)');
ok(!/toda semana/i.test(as), 'sem promessa de frequência');
ok((as.match(/<details/g) || []).length >= 6, 'perguntas frequentes');
ok(/data-plano="anual"/.test(as) && /data-plano="mensal"/.test(as) && /function abrirPlano/.test(A), 'botões dos planos abrem a assinatura com o plano marcado');
ok(/href="\/assinatura"><span class="plw">Conheça os <\/span><span class="plt">planos</.test(H) && /href="\/assinatura">Assinatura e planos</.test(H), 'link para /assinatura no topo e no rodapé');
ok(/classList\.add\("salespage"\)/.test(H), '/assinatura entra no modo página de vendas antes do primeiro desenho');
ok(/\/assinatura<\/loc>/.test(fs.readFileSync(ROOT + 'public/sitemap.xml', 'utf8')), '/assinatura no sitemap');
// rota no servidor
const mw = await import(ROOT + 'functions/_middleware.js');
let pedido = null;
const env = { ASSETS: { fetch: async (req) => { pedido = new URL(req.url).pathname; return new Response('<html>index</html>', { status: 200, headers: { 'content-type': 'text/html' } }); } } };
let r = await mw.onRequest({ request: new Request('https://pipocacomfeijao.com.br/assinatura'), next: async () => new Response('next'), env });
ok(r.status === 200 && pedido === '/' && (await r.text()).includes('index'), '/assinatura devolve o index.html');
r = await mw.onRequest({ request: new Request('https://pipocacomfeijao.com.br/outra'), next: async () => new Response('next'), env });
ok((await r.text()) === 'next', 'outras rotas seguem normais');
r = await mw.onRequest({ request: new Request('https://filmesforadacaixa.com.br/assinatura'), next: async () => new Response('next'), env });
ok(r.status === 301 && r.headers.get('location') === 'https://pipocacomfeijao.com.br/assinatura', 'domínio antigo continua redirecionando');
console.log(`\n${f ? f + ' falharam' : 'todos ok'}`); process.exit(f ? 1 : 0);
