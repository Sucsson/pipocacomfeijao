// Crédito promocional de recuperação (12/12/2026, docs/monetizacao-recuperacao.md, functions/_promo.js):
// Maratona completa → 5 dias sem assinar → 1 crédito (uma vez, 7 dias) para um sorteio personalizado + e-mail (com aceite).
// Supabase, Auth, Resend e Anthropic simulados.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'anon', SUPABASE_SERVICE_KEY: 'svc', ADMIN_EMAIL: 'dono@site.test', RESEND_API_KEY: 're', ANTHROPIC_API_KEY: 'ak' };
const T = { promo_credits: [], subscriptions: [], events: [], site_config: [], free_picks: [], trail_answers: [], chat_messages: [], cine_profiles: [], user_state: [], chat_usage: [] };
const USERS = { 'ana@ex.com': { marketing: true }, 'bia@ex.com': { marketing: false }, 'dono@site.test': { marketing: true }, 'cai@ex.com': { marketing: true }, 'dan@ex.com': { marketing: true } };
const tokens = { tA: 'ana@ex.com', tB: 'bia@ex.com', tC: 'cai@ex.com', tD: 'dan@ex.com', tE: 'eva@ex.com' };
const MAILS = []; let IA = 'ok', IA_PICK = null;
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
// filtros do PostgREST usados pelo código: eq., is.null, not.is.null, gt., gte., lte., lt., like.
function passa(r, k, v) {
  const x = r[k];
  if (v === 'is.null') return x == null;
  if (v === 'not.is.null') return x != null;
  const [op, ...rest] = v.split('.'); const val = rest.join('.');
  if (op === 'eq') return String(x) === val;
  const t = (y) => (/^\d{4}-/.test(String(y)) ? new Date(y).getTime() : Number(y));
  if (op === 'gt') return x != null && t(x) > t(val);
  if (op === 'gte') return x != null && t(x) >= t(val);
  if (op === 'lte') return x != null && t(x) <= t(val);
  if (op === 'lt') return x != null && t(x) < t(val);
  if (op === 'in') return val.replace(/^\(|\)$/g, '').split(',').map((s) => s.replace(/^"|"$/g, '')).includes(String(x));
  return true;
}
const SKIP = new Set(['select', 'order', 'limit', 'offset', 'on_conflict']);
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), body = init.body ? JSON.parse(init.body) : null;
  if (u.hostname === 'api.resend.com') { MAILS.push(body); return J({ id: 'x' }); }
  if (u.hostname === 'api.anthropic.com') {
    if (IA === 'erro') return J({ error: 'x' }, 500);
    return J({ content: [{ type: 'text', text: 'FILMES: ' + IA_PICK }], usage: { input_tokens: 1000, output_tokens: 5 } });
  }
  if (u.pathname === '/auth/v1/user') { const e = tokens[(init.headers.authorization || '').slice(7)]; return e ? J({ id: 'id-' + e, email: e }) : J({}, 401); }
  if (u.pathname === '/auth/v1/admin/users') return J({ users: Object.entries(USERS).map(([email, md]) => ({ id: 'id-' + email, email, user_metadata: md })) });
  if (u.pathname.startsWith('/rest/v1/rpc/')) return J(null);
  if (u.pathname.startsWith('/rest/v1/')) {
    const t = u.pathname.slice(9); T[t] ||= [];
    const fl = [...u.searchParams].filter(([k]) => !SKIP.has(k));
    const hit = () => T[t].filter((r) => fl.every(([k, v]) => passa(r, k, v)));
    if (m === 'GET') return J(hit());
    if (m === 'POST') {
      const pk = u.searchParams.get('on_conflict'), pref = (init.headers && init.headers.prefer) || '';
      for (const r of (Array.isArray(body) ? body : [body])) {
        const ex = pk && T[t].find((x) => x[pk] === r[pk]);
        if (ex) { if (/merge-duplicates/.test(pref)) Object.assign(ex, r); continue; }
        T[t].push({ ...r });
      }
      return J([]);
    }
    if (m === 'PATCH') { const h = hit(); h.forEach((r) => Object.assign(r, body)); return J(h); }
    return J([]);
  }
  throw new Error('fetch não simulado: ' + url);
};
const R = ROOT + '/functions';
const P = await import(R + '/_promo.js');
const cur = await import(R + '/api/curador.js');
const me = await import(R + '/api/me.js');
const pr = await import(R + '/api/promo.js');
const CATALOG = (await import(R + '/_catalog.js')).default;
const DIA = 864e5, t0 = Date.parse('2026-12-13T15:00:00Z');
const rodar = (dias) => P.rodarPromo(env, { agora: t0 + dias * DIA, forcar: true });
const row = (e) => T.promo_credits.find((r) => r.email === e);

ok(P.PROMO.ativo === false, 'crédito de recuperação desligado para novas contas (28/12/2026)');
P.PROMO.ativo = true; // a régua continua testada, para poder religar
// 1. Maratona marcada uma vez só
await P.marcarMaratona(env, 'Ana@ex.com', t0);
await P.marcarMaratona(env, 'ana@ex.com', t0 + 2 * DIA);
ok(T.promo_credits.filter((r) => r.email === 'ana@ex.com').length === 1 && row('ana@ex.com').maratona_at === new Date(t0).toISOString(), 'conclusão da Maratona registrada uma vez (refazer não reinicia os 5 dias)');
for (const e of ['bia@ex.com', 'cai@ex.com', 'dono@site.test', 'dan@ex.com']) await P.marcarMaratona(env, e, t0);
const src = fs.readFileSync(R + '/api/trilha.js', 'utf8');
ok((src.match(/marcarMaratona\(env, user\.email\)/g) || []).length === 1, 'o resgate do ingresso inicia as 24 h do bônus do Anual');

// 2. Régua: nada antes de 5 dias completos
let r = await rodar(4.9);
ok(r.concedidos === 0 && !MAILS.length && !T.promo_credits.some((x) => x.granted_at), 'antes de 5 dias completos: nenhum crédito, nenhum e-mail');
// cai assina no 3º dia → sai da régua como conversão "antes"
T.subscriptions.push({ email: 'cai@ex.com', until: new Date(t0 + 40 * DIA).toISOString(), status: 'authorized' });
r = await rodar(5.01);
ok(row('cai@ex.com').converted_fase === 'antes' && !row('cai@ex.com').granted_at, 'assinou antes do 5º dia: retirado da régua (conversão nos 5 dias), sem crédito');
ok(row('dono@site.test').skipped === 'dono' && !row('dono@site.test').granted_at, 'conta do dono fica de fora');
const a = row('ana@ex.com'), b = row('bia@ex.com');
ok(a.grupo === 'bonus' && a.granted_at && Math.round((Date.parse(a.expires_at) - Date.parse(a.granted_at)) / DIA) === 7, 'com 5 dias completos sem assinar: 1 crédito, válido por 7 dias');
ok(b.grupo === 'bonus' && b.granted_at, 'quem não aceitou e-mails também recebe o crédito (vê no site)');
const ma = MAILS.filter((x) => x.to[0] === 'ana@ex.com'), mb = MAILS.filter((x) => x.to[0] === 'bia@ex.com');
ok(ma.length === 1 && !mb.length && a.email_at && !b.email_at, 'e-mail só para quem aceitou receber novidades');
ok(ma[0] && ma[0].subject === 'Você ganhou um presente do Pipoca com Feijão 🍿', 'assunto do documento');
ok(ma[0] && /RESGATAR MEU CRÉDITO/.test(ma[0].html) && /\?promo=1&amp;utm_source=email/.test(ma[0].html), 'botão "RESGATAR MEU CRÉDITO" leva ao site com ?promo=1 (e UTM)');
ok(ma[0] && !/fora da caixa/i.test(ma[0].html + ma[0].text) && /fora do comum/.test(ma[0].text), 'sem "fora da caixa" (regra da troca de nome): "fora do comum"');
ok(ma[0] && /Equipe Pipoca com Feijão/.test(ma[0].text) && !/Feij[ãa]o diz|mascote/i.test(ma[0].text), 'assinado pela plataforma, sem personagem');
ok(ma[0] && /Seu crédito vale até \d\d\/\d\d/.test(ma[0].text) && /List-Unsubscribe/.test(JSON.stringify(ma[0].headers)) && /\/api\/promo\?abriu=/.test(ma[0].html), 'prazo no e-mail, link para sair da lista e imagem de abertura');
ok(T.events.filter((x) => x.kind === 'promo_concedido').length === 3, 'evento de concessão registrado');

// 3. Nunca duas vezes
const n0 = MAILS.length, g0 = a.granted_at;
await rodar(6); await rodar(20); await P.rodarPromo(env, { agora: t0 + 30 * DIA, forcar: true });
ok(MAILS.length === n0 && row('ana@ex.com').granted_at === g0, 'rodadas repetidas: nada concedido nem enviado de novo');
ok(T.events.filter((x) => x.kind === 'promo_concedido').length === 3, 'sem eventos duplicados');

// 4. Uso do crédito: estado, sorteio, uma vez só
const ana = { request: new Request('https://s.test/api/me', { headers: { authorization: 'Bearer tA' } }), env };
const m1 = await (await me.onRequestGet(ana)).json();
ok(m1.promo && m1.promo.ate === a.expires_at, '/api/me mostra o crédito disponível e a validade');
T.trail_answers.push({ email: 'ana@ex.com', answers: 're-T-e-n-x-x-m' });
T.free_picks.push({ email: 'ana@ex.com', source: 'trilha', title: CATALOG[0][0] }, { email: 'ana@ex.com', source: 'chat', title: CATALOG[1][0], conv_id: 'trilha:2' }, { email: 'ana@ex.com', source: 'chat', title: CATALOG[2][0], conv_id: 'trilha:3' });
const sortear = (tok) => cur.onRequestPost({ request: new Request('https://s.test/api/curador', { method: 'POST', headers: { authorization: 'Bearer ' + tok, 'content-type': 'application/json' }, body: JSON.stringify({ promo: 1 }) }), env });
IA_PICK = 0; // a IA tenta um filme que ela já recebeu: não vale
let s1 = await sortear('tA'), j1 = await s1.json();
ok(s1.status === 200 && j1.t && ![CATALOG[0][0], CATALOG[1][0], CATALOG[2][0]].includes(j1.t), 'sorteio sai e nunca repete os 3 filmes da Maratona (reserva da curadoria quando a IA repete)');
ok(j1.film && j1.film.t === j1.t && j1.film.s && j1.promo.usado === j1.t, 'devolve o card do filme (a conta grátis não tem o acervo)');
ok(row('ana@ex.com').used_at && row('ana@ex.com').used_title === j1.t && row('ana@ex.com').custo_usd > 0, 'uso e custo da IA registrados');
const s2 = await sortear('tA');
ok(s2.status === 403, 'segundo sorteio recusado: crédito de uso único');
const m2 = await (await me.onRequestGet(ana)).json();
ok(m2.promo && m2.promo.usado === j1.t && m2.promo.film && m2.promo.film.t === j1.t, 'depois de usado, a conta mostra o filme sorteado');
ok(!T.chat_usage.some((x) => x.email !== 'ana@ex.com'), 'não mexe em créditos do chat de ninguém');

// 5. IA respeitada quando escolhe bem; IA fora do ar → reserva, sem perder o crédito
T.trail_answers.push({ email: 'bia@ex.com', answers: 're-T-e-n-x-x-m' });
IA_PICK = 50;
const sb = await (await sortear('tB')).json();
ok(sb.t === CATALOG[50][0], 'com a IA no ar, vale a escolha dela pelo Perfil Cinematográfico');
row('bia@ex.com').used_at = null; row('bia@ex.com').used_title = null; IA = 'erro';
const sb2 = await sortear('tB'), jb2 = await sb2.json();
ok(sb2.status === 200 && jb2.t, 'IA fora do ar: a curadoria da trilha escolhe (o crédito não se perde)');
IA = 'ok';

// 6. Vencido, sem crédito e grupo de controle
const dan = row('dan@ex.com'); // ainda sem crédito (concedido na rodada 5.01? sim) → força vencido
dan.expires_at = new Date(Date.now() - 1000).toISOString();
ok((await sortear('tD')).status === 403, 'crédito vencido não sorteia');
ok(P.estadoPromo(dan) === null, 'vencido some da conta');
ok((await sortear('tE')).status === 403, 'conta grátis sem crédito: não sorteia (sorteio continua sendo do assinante)');
ok(P.estadoPromo({ grupo: 'controle', granted_at: null }) === null, 'grupo de controle não vê nada');
ok(P.PROMO.controle === 0 && await P.noControle('x@y.z') === false, 'grupo de controle desligado por padrão');
const ctl = []; for (let i = 0; i < 400; i++) ctl.push(await P.noControle(`p${i}@ex.com`, 0.2));
const frac = ctl.filter(Boolean).length / 400;
ok(frac > 0.12 && frac < 0.28 && (await P.noControle('p7@ex.com', 0.2)) === ctl[7], 'grupo de controle (se ligado): ~20% e sempre o mesmo para o mesmo e-mail');

// 7. Conversão depois do crédito, abertura e clique
T.subscriptions.push({ email: 'ana@ex.com', until: new Date(t0 + 60 * DIA).toISOString(), status: 'authorized' });
await rodar(9);
ok(row('ana@ex.com').converted_fase === 'depois', 'assinou depois do crédito: conversão recuperada');
const sig = await P.assinaAbriu(env, 'ana@ex.com');
await pr.onRequestGet({ request: new Request(`https://s.test/api/promo?abriu=ana%40ex.com&s=${sig}`), env });
await pr.onRequestGet({ request: new Request('https://s.test/api/promo?abriu=bia%40ex.com&s=errada'), env });
ok(row('ana@ex.com').opened_at && !row('bia@ex.com').opened_at, 'abertura só com a assinatura certa');
await pr.onRequestPost({ request: new Request('https://s.test/api/promo', { method: 'POST', headers: { authorization: 'Bearer tA', 'content-type': 'application/json' }, body: JSON.stringify({ acao: 'clique' }) }), env });
ok(row('ana@ex.com').clicked_at, 'clique no botão do e-mail registrado');

// 8. Indicadores do Painel
const S = P.resumoPromo(T.promo_credits, [{ email: 'ana@ex.com', amount: 12.9, net: 12.2 }, { email: 'cai@ex.com', amount: 12.9, net: 12.2 }], t0 + 9 * DIA);
ok(S.completaram === 5 && S.assinaram5dias === 1 && S.concedidos === 3 && S.emails === 2 && S.abertos === 1 && S.cliques === 1, 'Painel: completaram, assinaram em 5 dias, concedidos, e-mails, aberturas, cliques');
ok(S.usados === 2 && S.assinaramDepoisBonus === 1 && S.assinaramTotal === 2 && S.receitaRecuperada === 12.2 && S.custoUSD > 0, 'Painel: usados, recuperados, conversão total, receita só das recuperadas e custo');

// 9. Banco, site e textos
const sql = fs.readFileSync(ROOT + '/supabase/etapa19.sql', 'utf8');
ok(/email\s+text primary key/.test(sql) && /enable row level security/.test(sql), 'etapa19.sql: uma linha por pessoa (nunca dois créditos) e tabela fechada ao público');
const av = fs.readFileSync(R + '/_avisos.js', 'utf8');
ok(/'etapa19', 'supabase\/etapa19\.sql'/.test(av), 'etapa19 na aba 🗄️ Supabase do Painel');
const app = fs.readFileSync(ROOT + '/public/app.js', 'utf8');
ok(/\+ promoHTML\(\)/.test(app) && /data-promo/.test(app) && /askLogin\('promo'\)/.test(app), 'site: presente acima da conclusão da Maratona, botão de sorteio e login ao chegar pelo e-mail');
ok(!/fora da caixa/i.test(app.slice(app.indexOf('function promoHTML'), app.indexOf('function promoChegada'))), 'texto do site sem "fora da caixa"');
const ter = fs.readFileSync(ROOT + '/public/termos.html', 'utf8');
ok(/não recebe créditos do chat nem pode comprar créditos/.test(ter) && /valem até o fim do prazo/.test(ter), 'Termos: conta grátis sem créditos; os promocionais já dados continuam valendo');
const gi = fs.readFileSync(R + '/api/giros.js', 'utf8');
ok(/canSeeCatalog\(user, env\)\)\) return json\(\{ error: 'assinante'/.test(gi), 'compra de créditos continua só para assinantes');
const adm = fs.readFileSync(ROOT + '/public/admin.html', 'utf8');
ok(/id="recuperacao"/.test(adm) && /drawPromo\(\)/.test(adm), 'Painel: seção 🎁 Recuperação');

// 10. Tela (jsdom): o presente já concedido aparece acima dos 12 títulos, sorteia e mostra o filme
{
  const { JSDOM } = await import('jsdom');
  const html = fs.readFileSync(ROOT + '/public/index.html', 'utf8').replace(/<script type="module"[^>]*><\/script>/, '');
  const app2 = fs.readFileSync(ROOT + '/public/app.js', 'utf8').replace(/^const SB_LIB = .*$/m, 'const SB_LIB = async () => () => window.__sb;');
  const sleep = (ms) => new Promise((r2) => setTimeout(r2, ms));
  const RR = (b, s = 200) => ({ ok: s < 300, status: s, json: async () => b, text: async () => JSON.stringify(b) });
  const mk = (x) => ({ t: x[0], y: x[4], c: x[5], g: x[8], m: x[11], r: x[9], s: x[7], p: 'E', l: '', fe: 6, cu: 'Uma escolha da curadoria.' });
  const F = [mk(CATALOG[0]), mk(CATALOG[1]), mk(CATALOG[2])], SORT = mk(CATALOG[60]);
  const pk0 = { ready: true, used: 3, left: 0, trilha_done: true, trilha_left: 0, chat_left: 0, paid: 0, chat_credits: 0, pend: 0 };
  async function abre({ logado = true, promo = null, url = 'https://pipocacomfeijao.com.br/' } = {}) {
    const dom = new JSDOM(html, { url, runScripts: 'outside-only', pretendToBeVisual: true }), w = dom.window, posts = [];
    w.__sb = { auth: { getSession: async () => ({ data: { session: logado ? { access_token: 'tok', user: { id: 'u1', email: 'z@ex.com' } } : null } }), onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; }, signOut: async () => {} }, from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: null }) }) }) }) };
    Object.assign(w, { matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), IntersectionObserver: class { observe() {} disconnect() {} }, scrollTo: () => {}, requestAnimationFrame: (fn) => setTimeout(fn, 0) });
    w.HTMLDialogElement.prototype.showModal = function () { this.open = true; }; w.HTMLDialogElement.prototype.close = function () { this.open = false; };
    w.HTMLElement.prototype.scrollIntoView = () => {}; w.navigator.sendBeacon = () => true;
    w.fetch = async (u2, init = {}) => { const p = String(u2);
      if (p.startsWith('/api/config')) return RR({ supabaseUrl: 'x', supabaseAnonKey: 'y' });
      if (p.startsWith('/api/me')) return RR(logado ? { loggedIn: true, active: false, email: 'z@ex.com', nick: 'Zé', regras: true, picks: pk0, ...(promo ? { promo } : {}) } : { loggedIn: false });
      if (p.startsWith('/api/trilha')) return RR({ film: F[0], films: F, pend: 0, picks: pk0 });
      if (p.startsWith('/api/curador')) { posts.push(['curador', JSON.parse(init.body)]); return RR({ t: SORT.t, film: SORT, promo: { usado: SORT.t, film: SORT } }); }
      if (p.startsWith('/api/promo')) { posts.push(['promo', JSON.parse(init.body)]); return RR({ ok: true }); }
      return RR({}); };
    try { w.eval(app2); } catch (er) { console.log('erro ao carregar:', er.message); }
    await sleep(700);
    return { w, d: w.document, posts };
  }
  const ate = new Date(Date.now() + 5 * DIA).toISOString();
  let { w, d, posts } = await abre({ promo: { ate } });
  let q = d.getElementById('quota'), pb = q.querySelector('.mpromo');
  ok(pb && q.querySelector('.grcab') && pb.compareDocumentPosition(q.querySelector('.grcab')) & w.Node.DOCUMENT_POSITION_FOLLOWING, 'conta grátis com crédito: o presente já concedido aparece acima dos 12 títulos');
  ok(/Você ganhou 1 crédito para sortear um filme que combina com você!/.test(pb.textContent) && /a partir dos três filmes da sua Maratona/.test(pb.textContent) && /Válido até \d\d\/\d\d/.test(pb.textContent), 'texto do presente com a validade');
  ok(!q.querySelector('table'), 'sem tabela de planos no site');
  pb.querySelector('[data-promo]').click(); await sleep(300);
  q = d.getElementById('quota'); pb = q.querySelector('.mpromo');
  ok(posts.some(([k, b]) => k === 'curador' && b.promo === 1) && pb && pb.classList.contains('usado') && pb.querySelector('.mtkc li') && pb.textContent.includes(SORT.t.replace(/\s*\(\d{4}\)$/, '')) && !pb.querySelector('[data-promo]'), 'sorteia e mostra o filme no card original; o botão some');
  ({ d } = await abre({ promo: null }));
  ok(!d.getElementById('quota').querySelector('.mpromo'), 'sem crédito: nada de presente (a conta grátis não sorteia)');
  ({ d, posts } = await abre({ promo: { ate }, url: 'https://pipocacomfeijao.com.br/?promo=1&utm_source=email&utm_medium=recuperacao&utm_campaign=promo' }));
  await sleep(200);
  ok(posts.some(([k, b]) => k === 'promo' && b.acao === 'clique') && !/promo=1/.test(d.defaultView.location.href), 'chegou pelo e-mail logado: registra o clique e limpa o endereço');
  ({ d } = await abre({ logado: false, url: 'https://pipocacomfeijao.com.br/?promo=1' }));
  ok(d.getElementById('dLogin').open && /presente/.test(d.getElementById('lgTx').textContent), 'chegou pelo e-mail sem login: pede para entrar com o e-mail do presente');
}

console.log(f ? `\n${f} falha(s)` : '\nTudo certo');
process.exit(f ? 1 : 0);
