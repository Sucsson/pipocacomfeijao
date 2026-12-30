// 28/12/2026 (André): nova porta de entrada: 1 ingresso (com nova rodada no 👎) + 9 títulos na conta grátis; Perfil aberto, chat
// fechado; filmes marcados nunca são a primeira indicação e aparecem em cinza. docs/porta-de-entrada.md
import fs from 'fs';
import { JSDOM } from 'jsdom';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, ''), R = ROOT + '/functions';
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'anon', SUPABASE_SERVICE_KEY: 'svc', ADMIN_EMAIL: 'dono@site.test' };
const T = { free_picks: [], trail_answers: [], events: [], subscriptions: [], credits: [], chat_credits: [], user_state: [], promo_credits: [] };
const tokens = { tA: 'ana@ex.com', tB: 'bia@ex.com', tS: 'sub@ex.com' };
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
const status = (e) => { const m = T.free_picks.filter((r) => r.email === e), tr = m.find((r) => r.source === 'trilha'); return { used: m.length, left: 3 - m.length, trilha_done: !!tr, trilha_title: tr ? tr.title : null, trilha_left: tr ? 0 : 1, chat_left: 0, paid: 0, chat_credits: 0 }; };
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), body = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') { const e = tokens[(init.headers.authorization || '').slice(7)]; return e ? J({ id: 'id-' + e, email: e }) : J({}, 401); }
  if (u.pathname.startsWith('/rest/v1/rpc/')) {
    const fn = u.pathname.split('/').pop();
    if (fn === 'free_pick_status') return J(status(body.p_email));
    if (fn === 'use_trilha_picks') { const e = body.p_email; if (status(e).trilha_done) return J({ ok: true, again: true }); body.p_titles.forEach((t, i) => T.free_picks.push({ email: e, title: t, source: i ? 'chat' : 'trilha', conv_id: i ? 'trilha:' + (i + 1) : null })); return J({ ok: true, titles: body.p_titles }); }
    return J(null);
  }
  const t = u.pathname.slice(9); T[t] ||= [];
  const F = [...u.searchParams].filter(([k, v]) => /^(eq|like)\./.test(v));
  const hit = T[t].filter((r) => F.every(([k, v]) => v.startsWith('eq.') ? String(r[k]) === v.slice(3) : new RegExp('^' + v.slice(5).replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*') + '$').test(String(r[k] || ''))));
  if (m === 'POST') { (Array.isArray(body) ? body : [body]).forEach((r) => T[t].push(r)); return J([]); }
  if (m === 'PATCH') { hit.forEach((r) => Object.assign(r, body)); return J(hit); }
  return J(hit);
};
const CAT = (await import(R + '/_catalog.js')).default, D = await import(R + '/_degusta.js'), TR = await import(R + '/_trilha.js');
const trl = await import(R + '/api/trilha.js'), deg = await import(R + '/api/degusta.js');
const call = async (mod, body, tok) => { const req = new Request('https://s.test/x', { method: body ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + tok }, body: body ? JSON.stringify(body) : undefined }); const r = await (body ? mod.onRequestPost : mod.onRequestGet)({ request: req, env }); return { s: r.status, j: await r.json() }; };

// 1. Os 9
const cat0 = await import(R + '/api/catalog.js');
{ const { grauPublico } = await import(R + '/_grau.js'), { PESADO } = await import(R + '/_pesado.js');
  ok(D.NOVE.length === 9 && D.NOVE.map(D.premPrincipal).join('') === D.PREMISSAS, 'os 9 fixos existem no acervo e são 1 de cada premissa');
  ok(D.NOVE.every((t) => grauPublico(t) && !PESADO[t]) && new Set(D.NOVE.map((t) => CAT.find((d) => d[0] === t)[5])).size === 9, 'com Grau, sem conteúdo pesado, de 9 países');
  ok(D.NOVE.every((t) => !!cat0.linhaCatalogo(CAT.find((d) => d[0] === t))[18] !== !!D.SABIA[t]) && D.NOVE.every((t) => (D.SABIA[t] || '').length <= 70) && Object.keys(D.SABIA).every((t) => CAT.some((d) => d[0] === t)) && Object.values(D.SABIA).every((x) => x.length <= 82), 'mesma estrutura: cada um tem Adaptação literária ou Você sabia?'); }
let r = await call(deg, null, 'tA'); ok(r.s === 409, 'sem o ingresso, os 9 não abrem');
r = await call(trl, { answers: 're-T-e-n-x-x-m' }, 'tA'); const t1 = r.j.film.t;
ok(r.s === 200 && r.j.films.length === 1 && T.promo_credits.length === 1, 'quiz: 1 ingresso; começam as 24 h do bônus do Anual');
r = await call(deg, null, 'tA'); const doze = r.j.films.map((x) => x[0]);
ok(r.s === 200 && doze.length === 9 && r.j.films.every((x) => x.length === 29) && Object.keys(r.j.sabia).every((t) => doze.includes(t)) && !doze.includes(t1) && r.j.trocas === 1, '9 títulos no formato do catálogo, sem repetir o ingresso');
await call(trl, { answers: 'g-EX-c-v-c-u-l' }, 'tA');
T.user_state.push({ user_id: 'id-ana@ex.com', marks: { [doze[0]]: 'bom', [doze[1]]: 'ruim' } });
r = await call(deg, null, 'tA'); ok(JSON.stringify(r.j.films.map((x) => x[0])) === JSON.stringify(D.NOVE), 'refazer o quiz ou marcar filmes não muda os 9');
{ let livre = true; for (const a of ['re-T-e-n-x-x-m', 'n-R-x-n-x-x-m', 'g-S-x-n-x-x-m', 'r-D-x-n-x-x-m']) for (let i = 0; i < 25; i++) if (TR.choose3(TR.validAnswers(a), Math.random, { ...trl.OPTS, fora: new Set(D.NOVE) }).some((x) => D.NOVE.includes(x.d[0]))) livre = false; ok(livre, 'o ingresso nunca é um dos 9'); }
ok(!JSON.stringify(T.events.filter((e) => /^gratis_/.test(e.kind))).includes('ana@ex.com'), 'registro sem o e-mail');

// 2. Nova rodada
const vistos = [t1]; let atual = t1, lim = true;
for (const n of [0]) { r = await call(deg, { trocar: atual }, 'tA'); if (r.s !== 200 || r.j.trocas !== n || vistos.includes(r.j.film.t) || doze.includes(r.j.film.t)) lim = false; atual = r.j.film.t; vistos.push(atual); }
ok(lim, '1 nova descoberta, com um filme novo');
r = await call(deg, { trocar: atual }, 'tA'); ok(r.s === 429, 'depois dela, acabou');
r = await call(deg, { trocar: t1 }, 'tA'); ok(r.s === 200 && r.j.again && r.j.film.t === atual, 'pedido atrasado de outra aba não troca de novo');
r = await call(trl, null, 'tA'); ok(r.j.film.t === atual, 'o ingresso trocado vale em qualquer aparelho');
r = await call(trl, { resgate: 2, ajuste: { k: 'manter' } }, 'tA'); ok(r.s === 403, 'o 2º e o 3º ingresso são só do assinante');
T.subscriptions.push({ email: 'sub@ex.com', until: new Date(Date.now() + 864e5).toISOString() });
r = await call(deg, null, 'tS'); ok(r.s === 409, 'assinante não usa a amostra (tem o acervo)');

// 3. A primeira indicação nunca é filme marcado
const top = CAT.map((d) => ({ t: d[0], s: TR.score(d, 're-T-e-n-x-x-m').s })).sort((a, b) => b.s - a.s).slice(0, 25).map((x) => x.t), fora = new Set(top); let rep = false;
for (let i = 0; i < 40; i++) if (TR.choose3('re-T-e-n-x-x-m', Math.random, { fora }).some((x) => fora.has(x.d[0]))) rep = true;
ok(!rep, 'quiz: filme com 👍 ou 👎 não volta como indicação');

// 4. Tela
const html = fs.readFileSync(ROOT + '/public/index.html', 'utf8').replace(/<script type="module"[^>]*><\/script>/, '');
const app = fs.readFileSync(ROOT + '/public/app.js', 'utf8').replace(/^const SB_LIB = .*$/m, 'const SB_LIB = async () => () => window.__sb;');
const sleep = (ms) => new Promise((x) => setTimeout(x, ms)), cat = await import(R + '/api/catalog.js');
const DZ = D.NOVE;
const RR = (b, s = 200) => ({ ok: s < 300, status: s, json: async () => b, text: async () => '' });
async function abre(sub, marks = {}) {
  const dom = new JSDOM(html, { url: 'https://pipocacomfeijao.com.br/', runScripts: 'outside-only', pretendToBeVisual: true }), w = dom.window; let ing = trl.card(CAT[20], null), n = 1;
  w.__sb = { auth: { getSession: async () => ({ data: { session: { access_token: 't', user: { id: 'u1', email: 'z@ex.com' } } } }), onAuthStateChange() {} }, from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: { marks, lista: [] } }) }) }), upsert: async () => ({}) }) };
  Object.assign(w, { matchMedia: () => ({ matches: false, addEventListener() {} }), IntersectionObserver: class { observe() {} disconnect() {} }, scrollTo() {}, requestAnimationFrame: (fn) => setTimeout(fn, 0) });
  w.HTMLDialogElement.prototype.showModal = function () { this.open = true; }; w.HTMLDialogElement.prototype.close = function () { this.open = false; }; w.HTMLElement.prototype.scrollIntoView = () => {};
  w.fetch = async (u, i = {}) => { const p = String(u);
    if (p.startsWith('/api/config')) return RR({ supabaseUrl: 'x', supabaseAnonKey: 'y' });
    if (p.startsWith('/api/me')) return RR({ loggedIn: true, active: sub, until: '2099-01-01', email: 'z@ex.com', nick: 'Zé', picks: { ready: true, trilha_done: true, pend: 2, left: 0, used: 3 } });
    if (p.startsWith('/api/catalog')) return RR(CAT.slice(0, 40).map(cat.linhaCatalogo));
    if (p.startsWith('/api/degusta')) { if (i.method === 'POST') { ing = trl.card(CAT[30], null); return RR({ film: ing, trocas: --n }); } return RR({ films: DZ.map((t) => cat.linhaCatalogo(CAT.find((x) => x[0] === t))), trocas: n, sabia: D.SABIA, filtros: { g: ['Comédia', 'Drama'], p: ['Brasil', 'EUA'], a: [1999, 2001] } }); }
    if (p.startsWith('/api/trilha')) return RR({ film: ing, films: [ing], pend: 2 });
    return RR({}); };
  try { w.eval(app); } catch (e) { console.log('erro ao carregar:', e.message); }
  await sleep(700); return w.document;
}
let d = await abre(false); const q = () => d.querySelector('.grat');
ok(q() && q().querySelectorAll('.gring .tkv').length === 1 && q().querySelectorAll('[data-gp]').length === 9 && !q().querySelector('.grdoze') && !DZ.some((t) => q().textContent.includes(t.replace(/ \(\d{4}\)$/, ''))), 'conta grátis: 1 ingresso e 9 premissas; nenhum título antes de filtrar');
ok(q().querySelector('.gring [data-paywall]') && /Descobertas ilimitadas/.test(q().querySelector('.gring [data-paywall]').textContent), 'botão "Descobertas ilimitadas" junto do ingresso');
ok(!q().querySelector('[data-gnova]') && !d.getElementById('pfBtn').hidden, 'sem 👎 não oferece troca; Meu perfil à vista');
q().querySelector('[data-gv=bom]').click(); await sleep(20); ok(!q().querySelector('[data-gnova]'), '👍 deixa como está');
q().querySelector('[data-gv=ruim]').click(); await sleep(20); const antes = q().querySelector('.gring h4').textContent;
ok(q().querySelector('[data-gnova]'), '👎 oferece uma nova descoberta');
q().querySelector('[data-gnova]').click(); await sleep(80);
ok(q().querySelector('.gring h4').textContent !== antes && !q().querySelector('[data-gnova]'), 'o ingresso é trocado no lugar');
q().querySelector('[data-gv=ruim]').click(); await sleep(20);
ok(!q().querySelector('[data-gnova]') && /já usou a sua nova descoberta/.test(q().textContent), 'no segundo 👎 não oferece outra troca');
q().querySelector('[data-gv=ruim]').click(); await sleep(20);
const gp = (p) => q().querySelector(`[data-gp="${p}"]`), cards = () => q().querySelectorAll('.grdoze>li').length;
const muda = async (id, v) => { const el = d.getElementById(id); el.value = v; el.dispatchEvent(new d.defaultView.Event('change', { bubbles: true })); await sleep(20); };
{ const tx = new Set(); for (const g of ['1', '4', '7', '9']) { q().querySelector(`[data-gg="${g}"]`).click(); tx.add(q().querySelector('#grgt').textContent); } ok(tx.size === 4 && q().querySelectorAll('.grgm .on').length === 10 && !cards() && !d.getElementById('feij').value, 'Grau de Feijão explicado em 4 faixas, sem mexer nos filtros'); }
ok(/Chega de rótulos frios/.test(q().querySelector('.grfecho').textContent) && q().querySelectorAll('.grmix li').length === 5 && !q().querySelector('.grfecho>p'), 'o convite mostra o diferencial: combinar ideia, emoção e Grau');
gp('T').click(); await sleep(20); ok(!cards() && /A premissa/.test(q().querySelector('.grpx').textContent) && q().querySelector('.grpq').textContent.length > 20 && gp('T').getAttribute('aria-expanded') === 'true' && /^0 de 9|^1 de 9/.test(q().querySelector('.grprog p').textContent) && !DZ.some((t) => q().querySelector('#grpx').textContent.includes(t.replace(/ \(\d{4}\)$/, ''))), 'tocar na premissa abre só a explicação, sem card');
gp('M').click(); await sleep(20); ok(!cards() && q().querySelectorAll('.grpx').length === 1 && /Mundos imaginários/.test(q().querySelector('.grpx').textContent), 'uma explicação por vez');
{ const tx = {}; for (const p of 'ETRAIXSDM') { if (gp(p).getAttribute('aria-expanded') !== 'true') gp(p).click(); await sleep(2); tx[p] = ['.grpq', '.grpd', '.grps'].map((c) => q().querySelector(c).textContent).join(' ').toLowerCase(); }
  const n = {}; for (const p in tx) for (const w of new Set(tx[p].match(/[a-zà-ú]{6,}/g))) (n[w] = n[w] || []).push(p); const rep = Object.entries(n).filter(([w, v]) => v.length > 2 && !['alguém', 'ninguém', 'própri', 'quando'].includes(w)).map(([w]) => w);
  ok(!rep.length && Object.entries(tx).every(([p, x]) => p === 'E' || !x.startsWith('e se')), 'cada premissa tem explicação própria (sem vocabulário repetido) ' + rep.join(', ')); gp('M').getAttribute('aria-expanded') === 'true' || gp('M').click(); await sleep(5); }
await muda('prem', 'T'); ok(cards() === 1 && /Mundos imaginários/.test(q().querySelector('.grpx').textContent), 'o filtro Premissa abre o filme dela, e a explicação aberta não muda');
gp('M').click(); await sleep(20); ok(!q().querySelector('.grpx') && cards() === 1, 'fechar a explicação não mexe no filtro');
d.getElementById('clr').click(); await sleep(20); ok(!cards() && /^[12] de 9/.test(q().querySelector('.grprog p').textContent), 'limpar esconde os filmes e mantém o progresso');
ok(q().contains(d.getElementById('bar')) && d.body.classList.contains('gfilt') && ['prem', 'sent', 'feij', 'gen', 'ano', 'dur', 'nota', 'orig', 'osc', 'q'].every((x) => q().contains(d.getElementById(x))) && [...d.getElementById('gen').options].some((o) => o.value === 'Drama') && /Brasil|América do Sul/.test(d.getElementById('mcPop').textContent), 'todos os filtros do site na conta grátis, com as opções do acervo');
for (const v of ['1', '4', '7', '9']) { await muda('feij', v); const [a, b] = { 1: [1, 3], 4: [4, 6], 7: [7, 8], 9: [9, 10] }[v]; const { grauPublico } = await import(R + '/_grau.js'); if (cards() !== DZ.filter((t) => grauPublico(t) >= a && grauPublico(t) <= b).length) ok(false, 'Grau de Feijão ' + v); }
await muda('feij', '9'); await muda('nota', '-6'); await muda('dur', 'c'); ok(!cards() && /Nenhum dos seus 9 títulos/.test(q().textContent) && q().querySelector('.grvazio [data-paywall]'), 'combinação sem filme: convite para as descobertas ilimitadas');
d.getElementById('clr').click(); await sleep(20);
let umCada = true; for (const p of 'ETRAIXSDM') { await muda('prem', p); if (cards() !== 1) umCada = false; } ok(umCada && /9 de 9/.test(q().querySelector('.grprog p').textContent), 'as 9 premissas somam os 9 títulos');
q().querySelector('.grdoze>li [data-v=bom]').click(); await sleep(20);
{ const li = q().querySelector('.grdoze>li'); ok(li.classList.contains('bom') && !li.classList.contains('visto') && !li.querySelector('.jv') && li.querySelector('[data-v=bom]').getAttribute('aria-pressed') === 'true', '👍 nos 9: card igual, só o botão marcado'); }
q().querySelector('.grdoze>li [data-v=ruim]').click(); await sleep(20); ok(q().querySelector('.grdoze>li').classList.contains('visto') && /Você já viu/.test(q().querySelector('.grdoze>li').textContent), '👎 nos 9: cinza, "Você já viu"');
ok(q().querySelector('.grfecho').classList.contains('fim') && /Quer descobrir de outros jeitos/.test(q().querySelector('.grfecho h3').textContent) && q().querySelectorAll('.grvias li [data-paywall][data-via]').length === 5 && /Novas perspectivas/.test(q().querySelector('.grvias .bonus [data-paywall]').textContent) && q().querySelector('.grpx2.ult'), 'completou: o convite acende e mostra os outros 4 caminhos');
q().querySelector('.grpx2').click(); await sleep(10); ok(q().querySelector('.grfecho').classList.contains('chegou'), 'do último filme, cai no "Descobertas ilimitadas"');
ok(/function gratAltura/.test(app) && /min-height:var\(--gli,0\)/.test(html) && !q().querySelector('.grmede'), 'os 9 cards usam a altura do maior, sem sobra na página');
// de filme em filme, só pelo botão
d = await abre(false); { const vistos = new Set(); q().querySelector('.grgo').click(); await sleep(20); for (let i = 0; i < 9; i++) { vistos.add(q().querySelector('.grdoze>li .acts').dataset.t); if (i === 3) { q().querySelector('.grdoze>li [data-v=bom]').click(); await sleep(2100); } else { q().querySelector('.grpx2').click(); await sleep(10); } }
  ok(vistos.size === 9 && q().querySelectorAll('.grfita .foi').length === 9 && q().querySelector('.grfecho.fim.chegou'), 'passa pelos 9 sem repetir (e sozinho depois do 👍) e termina no convite: ' + vistos.size);
  d.getElementById('clr').click(); await sleep(10); await muda('prem', 'M'); q().querySelector('.grfecho').classList.remove('chegou'); d.dispatchEvent(new d.defaultView.Event('pointerdown', { bubbles: true })); await sleep(2500); const cedo = q().querySelector('.grfecho').classList.contains('chegou'); await sleep(2400); ok(!cedo && q().querySelector('.grfecho').classList.contains('chegou'), 'no último filme, a página desce sozinha até o convite, mesmo com toque');
  d.getElementById('clr').click(); await sleep(10); q().querySelector('.grgo').click(); await sleep(10); let r = 1; while (!q().querySelector('.grpx2.ult') && r < 12) { q().querySelector('.grpx2').click(); await sleep(5); r++; } ok(r === 9, 'rever: passa pelos 9 de novo'); }
const alfa = CAT.slice(0, 40).map((x) => x[0]).sort((a, b) => a.localeCompare(b, 'pt', { sensitivity: 'base', numeric: true }));
d = await abre(true, { [alfa[0]]: 'bom', [alfa[1]]: 'ruim' });
ok(!d.getElementById('quota').contains(d.getElementById('bar')), 'assinante: a barra fica no lugar dela');
const lis = () => [...d.querySelectorAll('#list>ul>li')];
ok(lis().length === 40 && !lis()[0].classList.contains('visto') && lis().slice(-2).map((x) => ['bom', 'ruim', 'visto'].filter((c) => x.classList.contains(c)).join(' ')).sort().join() === 'bom,ruim visto' && !lis().slice(-2).find((x) => x.classList.contains('bom')).querySelector('.jv') && /Você já viu/.test(lis().slice(-2).find((x) => !x.classList.contains('bom')).textContent), 'assinante: marcados no fim da lista, 👍 sem selo e 👎 em cinza');
d.querySelector('[data-tab=aval]').click(); await sleep(20);
ok(lis().length === 2 && !lis().some((x) => x.classList.contains('visto')), 'em "avaliados", aparecem normais');
console.log(f ? `${f} falharam` : 'todos ok'); process.exit(f ? 1 : 0);
