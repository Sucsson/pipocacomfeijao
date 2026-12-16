// /historias (16/12/2026, docs/historias.md): porta de entrada vinda do Instagram.
// Confere a vitrine, a regra do e-mail no SERVIDOR (1ª revelação livre, 2ª pede e-mail), que só sai o filme revelado,
// as contagens de "Mais N histórias como esta", a rota no middleware, os textos aprovados e os preços iguais ao código.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname;
const H = fs.readFileSync(ROOT + 'public/index.html', 'utf8'), A = fs.readFileSync(ROOT + 'public/app.js', 'utf8');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const brl = (n) => n.toFixed(2).replace('.', ',');
const HM = await import(ROOT + 'functions/_historias.js');
const API = await import(ROOT + 'functions/api/historias.js');
const CAT = (await import(ROOT + 'functions/_catalog.js')).default;
const { PLANOS } = await import(ROOT + 'functions/_lib.js');
const { SQLS } = await import(ROOT + 'functions/_avisos.js');
const { KINDS, REF_KINDS } = await import(ROOT + 'functions/_metricas.js');

// vitrine
const nomes = new Set(CAT.map((d) => d[0]));
ok(HM.HISTORIAS.length >= 1 && HM.HISTORIAS[0].id === 'lagosta' && HM.HISTORIAS[0].titulo === 'O hotel onde ficar sozinho é proibido', 'vitrine começa com O Lagosta e o título-isca aprovado');
ok(HM.HISTORIAS.every((h) => nomes.has(h.filme)), 'toda história aponta para um filme do catálogo (chave exata)');
ok(HM.HISTORIAS.every((h) => !h.capa || fs.existsSync(ROOT + 'public' + h.capa)) && HM.HISTORIAS.every((h) => !h.video || fs.existsSync(ROOT + 'public' + h.video)), 'capas e vídeos existem em public/');
ok(new Set(HM.HISTORIAS.map((h) => h.id)).size === HM.HISTORIAS.length && HM.MAX_VITRINE === 5, 'ids únicos e no máximo 5 na vitrine');
const pub = HM.publica(HM.HISTORIAS[0], 0);
ok(!JSON.stringify(pub).includes('Lagosta') && !('filme' in pub) && pub.rotulo === 'História 1 · último vídeo', 'antes de revelar, nada do filme vai para o navegador');

// contagens (exemplo real do André em 16/12: Experimentos psicológicos 80, Amores incomuns 53, Grau 9+ 91, combinação 25)
const m = HM.maisComoEsta('O Lagosta (2015)');
ok(m && m.n === 25 && m.crit === 'peg', 'O Lagosta: "Mais 25 histórias como esta" (premissa + emoção + Grau ≥ 8)');
ok(m.linhas.find((x) => x.p === 'S').n === 80 && m.linhas.find((x) => x.p === 'A').n === 53 && m.linhas.find((x) => x.g === 9).n === 91, 'linhas: 80 · 53 · 91 (Grau 9 ou mais)');
// fallback e mínimo de 5
const cat2 = [['X'], ['a'], ['b'], ['c'], ['d'], ['e'], ['f']], cur2 = { X: ['r', 'S'], a: ['r', 'S'], b: ['p', 'S'], c: ['p', 'S'], d: ['p', 'S'], e: ['p', 'S'], f: ['p', 'A'] };
const m2 = HM.maisComoEsta('X', cat2, cur2, () => 0);
ok(m2 && m2.crit === 'p' && m2.n === 5 && m2.linhas.length === 1, 'sem 5 na combinação, cai para "só a premissa"; sem Grau publicado, sem linha de Grau');
ok(HM.maisComoEsta('X', cat2.slice(0, 4), cur2, () => 0) === null, 'nunca mostra combinação nem linha com menos de 5');

// regra da revelação (pura)
const E0 = { r: [], e: false };
ok(HM.podeRevelar({ logado: false, estado: E0, id: 'a', livresRede: 0 }).ok, '1ª revelação: livre');
ok(!HM.podeRevelar({ logado: false, estado: { r: ['a'], e: false }, id: 'b', livresRede: 0 }).ok, '2ª revelação sem e-mail: pede o e-mail');
ok(HM.podeRevelar({ logado: false, estado: { r: ['a'], e: false }, id: 'a', livresRede: 0 }).ok, 'a mesma história de novo continua aberta');
ok(HM.podeRevelar({ logado: false, estado: { r: ['a'], e: true }, id: 'b', livresRede: 0 }).ok && HM.podeRevelar({ logado: true, estado: { r: ['a'], e: false }, id: 'b', livresRede: 9 }).ok, 'com e-mail ou logado: todas abrem');
ok(!HM.podeRevelar({ logado: false, estado: E0, id: 'a', livresRede: HM.LIVRES_IP_DIA }).ok, 'rede que já passou do limite de revelações livres no dia: pede o e-mail (aba anônima)');

// API de ponta a ponta (sem banco: o db falha e nada quebra)
HM.HISTORIAS.push({ id: 'teste2', titulo: 'Teste', filme: CAT[5][0], video: '', capa: '', duracao: '', data: '2026-12-01' });
const env = { SUPABASE_URL: 'http://127.0.0.1:9', SUPABASE_SERVICE_KEY: 'chave-teste' };
const post = (b, cookie) => API.onRequestPost({ request: new Request('https://pipocacomfeijao.com.br/api/historias', { method: 'POST', headers: { 'content-type': 'application/json', ...(cookie ? { cookie } : {}) }, body: JSON.stringify(b) }), env });
const ck = (r) => (r.headers.get('set-cookie') || '').split(';')[0];
let g = await API.onRequestGet({ request: new Request('https://pipocacomfeijao.com.br/api/historias'), env }); let gj = await g.json();
ok(gj.lista.length === 2 && !JSON.stringify(gj).includes('Lagosta') && gj.liberada === false, 'GET: lista sem filmes, vitrine ainda não liberada');
let r = await post({ id: 'lagosta' }); let j = await r.json(); const c1 = ck(r);
ok(r.status === 200 && j.row[0] === 'O Lagosta (2015)' && j.row.length === 26 && j.mais.n === 25 && /^pcf_hs=lagosta\.0\./.test(c1), '1ª revelação: só a linha do filme (26 campos, igual ao /api/catalog) + contagens + cookie assinado');
r = await post({ id: 'teste2' }, c1); j = await r.json();
ok(r.status === 401 && j.error === 'email' && !j.row, '2ª revelação sem e-mail: 401 no servidor, sem filme');
r = await post({ id: 'teste2' }, 'pcf_hs=lagosta~teste2.1.000000000000000000000000');
j = await r.json(); ok(r.status === 200 && j.liberada === false && /^pcf_hs=teste2\.0\./.test(ck(r)), 'cookie adulterado vale como nenhum (não libera a vitrine; conta como a 1ª revelação)');
r = await post({ id: 'teste2', email: 'nao-e-email' }, c1); ok(r.status === 400, 'e-mail inválido é recusado');
r = await post({ id: 'teste2', email: 'Pessoa@Exemplo.com' }, c1); j = await r.json(); const c2 = ck(r);
ok(r.status === 200 && j.row[0] === CAT[5][0] && j.liberada === true && /\.1\./.test(c2), 'com e-mail: revela e libera a vitrine (cookie com e=1)');
r = await post({ id: 'lagosta' }, c2); ok(r.status === 200, 'depois do e-mail, todas abrem direto');
r = await post({ id: 'nao-existe' }); ok(r.status === 404, 'história inexistente: 404');
r = await post({ acao: 'gostei' }); ok(r.status === 400, 'avaliação sem e-mail não grava lead');
r = await post({ acao: 'gostei', email: 'a@b.com', id: 'lagosta' }); ok(r.status === 200 && /\.1\./.test(ck(r)), 'avaliação com e-mail grava o lead e libera a vitrine');
HM.HISTORIAS.pop();

// rota e prévia do link
const mw = await import(ROOT + 'functions/_middleware.js');
let pedido = null;
const envA = { ASSETS: { fetch: async (req) => { pedido = new URL(req.url).pathname; return new Response(H, { status: 200, headers: { 'content-type': 'text/html' } }); } } };
r = await mw.onRequest({ request: new Request('https://pipocacomfeijao.com.br/historias?v=lagosta&utm_source=instagram'), next: async () => new Response('next'), env: envA });
let t = await r.text();
ok(r.status === 200 && pedido === '/' && /<title>Histórias · Pipoca com Feijão<\/title>/.test(t) && t.includes('href="https://pipocacomfeijao.com.br/historias"'), '/historias devolve o index.html com título e canonical próprios');
ok(t.includes('og:title" content="O hotel onde ficar sozinho é proibido"') && t.includes('og:image" content="https://pipocacomfeijao.com.br/historias/lagosta.jpg"') && !/og:[^>]*Lagosta/.test(t), '?v=: prévia com o título-isca e a capa, sem o nome do filme');
r = await mw.onRequest({ request: new Request('https://filmesforadacaixa.com.br/historias'), next: async () => new Response('next'), env: envA });
ok(r.status === 301 && r.headers.get('location') === 'https://pipocacomfeijao.com.br/historias', 'domínio antigo redireciona');
ok(/\/historias<\/loc>/.test(fs.readFileSync(ROOT + 'public/sitemap.xml', 'utf8')), '/historias no sitemap');

// textos aprovados (sem mudar) e preços iguais ao código
const hs = H.slice(H.indexOf('<div id="hs"'), H.indexOf('<header>', H.indexOf('<div id="hs"')));
for (const tx of ['Você viu no Instagram', 'Toda história tem um filme por trás<', 'Um convite para sair do óbvio e descobrir histórias que vão além do esperado<', 'Sua jornada começa agora!', 'A história que te trouxe até aqui é só o começo<', 'No Pipoca com Feijão, você explora narrativas surpreendentes, descobre novas perspectivas e encontra filmes que talvez nunca chegassem até você.', 'Descubra todas as histórias', 'Chega de rolar o catálogo por horas sem achar nada com a sua cara<', 'Cada título passa pela nossa curadoria. Só entra o que foge do óbvio — de qualquer gênero, de qualquer país.', 'Pagamento seguro pelo Mercado Pago · cartão de crédito', 'Critério na curadoria e caos na combinação.'])
  ok(hs.includes(tx), 'texto aprovado: ' + tx.replace(/<$/, '').slice(0, 60));
ok(!/As histórias dos nossos vídeos são só a porta/.test(hs) && !/chat|curador no chat/i.test(hs.slice(hs.indexOf('hsben'))) , 'sem o parágrafo retirado e sem o chat na lista de benefícios (IA é objeção)');
ok(hs.includes(`R$ ${brl(PLANOS.anual.valor)} por ano, cobrado à vista`) && hs.includes(`R$ ${brl(PLANOS.mensal.valor)}</b> por mês`) && hs.includes('R$ 9,99</b> por mês') && /data-hsplano="anual"[^>]*>|aria-checked="true" data-hsplano="anual"/.test(hs), 'planos: Anual R$ 9,99/mês (à vista no ano) pré-selecionado e Mensal, iguais ao código');
ok(/fundador/i.test(hs) === false && !/mpago\.la|mercadopago\.com\.br\/subscriptions/.test(hs + A.slice(A.indexOf('async function hsAssinar'), A.indexOf('async function hsAssinar') + 2000)), 'sem plano de fundador e sem link fixo do Mercado Pago');
ok(/async function hsAssinar[\s\S]{0,1600}api\('\/api\/subscribe'/.test(A), 'botão de assinar chama o /api/subscribe (checkout ligado ao e-mail)');
ok(/d\.qsh = true/.test(A) && /HS_ID\.has\(t\) && !FULL\(\)/.test(A), 'card revelado com 📤 Compartilhar também para visitante (link da história)');
ok(/v === 'rv'[^\n]*hsAssin/.test(A), '💬 Resenhas leva à parte da assinatura na própria página');
ok(A.includes("/^\\/historias\\/?$/.test(location.pathname) ? ''"), '?v= na /historias não é confundido com o código do e-mail');
ok(/href="\/historias"/.test(H.slice(H.indexOf('<header>'))) && /id="hsBtn"/.test(H), 'aba/link "Histórias" no site (visitante, logado e rodapé)');
ok(/classList\.add\("historias"\)/.test(H), '/historias entra no modo antes do primeiro desenho');

// banco e métricas
ok(SQLS.some(([k, arq, , prova]) => k === 'etapa20' && arq === 'supabase/etapa20.sql' && /historias_leads/.test(prova)) && fs.existsSync(ROOT + 'supabase/etapa20.sql'), 'tabela de leads no SQLS (aba 🗄️ Supabase)');
ok(KINDS.historias === 4 && REF_KINDS.includes('historias'), 'evento "historias" nas Métricas (abriu, revelou, pediu e-mail, deixou e-mail, assinar)');

console.log(`\n${f ? f + ' falharam' : 'todos ok'}`); process.exit(f ? 1 : 0);
