// "Comece por aqui" (30/12/2026; antes "Suas 3 primeiras descobertas", docs/historias.md): o assinante faz a Maratona como passo a passo da plataforma.
// Servidor: com { inicio: 1 } a trilha do assinante guarda o progresso (2º e 3º pendentes); sem ele, segue como antes (3 juntos);
// quem não tem como guardar o progresso recebe os 3 juntos (inicio: cheio). Tela: botão na área do assinante. Supabase simulado.
import fs from 'fs';
import { JSDOM } from 'jsdom';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'anon', SUPABASE_SERVICE_KEY: 'svc', ADMIN_EMAIL: 'dono@site.test' };
const T = { free_picks: [], trail_answers: [], events: [], subscriptions: [], credits: [], chat_credits: [] };
const tokens = { tA: 'ana@ex.com', tB: 'bia@ex.com', tC: 'cai@ex.com', tD: 'dan@ex.com' };
let SQL18 = true;
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
function status(e) {
  const mine = T.free_picks.filter((r) => r.email === e), ntr = mine.filter((r) => r.source === 'trilha').length, nch = mine.filter((r) => r.source === 'chat').length;
  const tot = Math.max(0, 3 - ntr - nch);
  return { used: Math.min(3, ntr + nch), left: tot, trilha_done: ntr > 0, trilha_title: (mine.find((r) => r.source === 'trilha') || {}).title || null,
    trilha_left: ntr === 0 && tot > 0 ? 1 : 0, chat_left: Math.max(0, Math.min(2 - nch, tot - (ntr ? 0 : 1))),
    paid: (T.credits.find((r) => r.email === e) || {}).balance || 0, chat_credits: 0 };
}
function useTres(e, titles) { // imitação de supabase/etapa18.sql
  const mine = T.free_picks.filter((r) => r.email === e);
  if (mine.some((r) => r.source === 'trilha')) return { ok: true, again: true, titles: [...mine.filter((r) => r.source === 'trilha'), ...mine.filter((r) => String(r.conv_id || '').startsWith('trilha:'))].map((r) => r.title) };
  const st = status(e); if (!st.trilha_left) return { ok: false };
  const n = Math.min(st.left, titles.length, 3); if (n < 1) return { ok: false };
  T.free_picks.push({ email: e, source: 'trilha', title: titles[0] });
  for (let i = 2; i <= n; i++) T.free_picks.push({ email: e, source: 'chat', title: titles[i - 1], conv_id: 'trilha:' + i });
  return { ok: true, titles: titles.slice(0, n) };
}
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), body = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') { const e = tokens[(init.headers.authorization || '').slice(7)]; return e ? J({ id: 'id-' + e, email: e }) : J({}, 401); }
  if (u.pathname.startsWith('/rest/v1/rpc/')) {
    const fn = u.pathname.split('/').pop();
    if (fn === 'free_pick_status') return J(status(body.p_email));
    if (fn === 'use_trilha_picks') return SQL18 ? J(useTres(body.p_email, body.p_titles)) : J({ code: 'PGRST202', message: 'not found' }, 404);
    if (fn === 'use_free_pick') { const e = body.p_email; if (T.free_picks.some((r) => r.email === e && r.source === 'trilha')) return J({ ok: true, again: true }); if (!status(e).trilha_left) return J({ ok: false }); T.free_picks.push({ email: e, source: 'trilha', title: body.p_title }); return J({ ok: true }); }
    return J(null);
  }
  if (u.pathname.startsWith('/rest/v1/')) {
    const t = u.pathname.slice(9); T[t] ||= [];
    if (m === 'GET') { const em = u.searchParams.get('email'); return J(T[t].filter((r) => !em || 'eq.' + r.email === em)); }
    if (m === 'POST') { (Array.isArray(body) ? body : [body]).forEach((r) => T[t].push(r)); return J([]); }
    if (m === 'PATCH') { // filtros eq. (email, conv_id), como o PostgREST
      const f = [...u.searchParams].filter(([k, v]) => v.startsWith('eq.')).map(([k, v]) => [k, v.slice(3)]);
      const hit = T[t].filter((r) => f.every(([k, v]) => String(r[k]) === v)); hit.forEach((r) => Object.assign(r, body));
      return J(hit);
    }
    return J([]);
  }
  throw new Error('fetch não simulado: ' + url);
};
const R = ROOT + '/functions';
const trl = await import(R + '/api/trilha.js');
const { choose3, choose } = await import(R + '/_trilha.js');
const { PESADO } = await import(R + '/_pesado.js');
const CATALOG = (await import(R + '/_catalog.js')).default;
const TEC = (await import(R + '/_tecnica.js')).default;
const call = async (body, tok) => { const req = new Request('https://s.test/api/trilha', { method: body ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + tok, 'content-type': 'application/json' }, body: body ? JSON.stringify(body) : undefined }); const r = await (body ? trl.onRequestPost : trl.onRequestGet)({ request: req, env }); return { s: r.status, j: await r.json() }; };
const ATE = new Date(Date.now() + 30 * 864e5).toISOString();
T.subscriptions.push({ email: 'ana@ex.com', until: ATE, status: 'authorized' }, { email: 'bia@ex.com', until: ATE, status: 'authorized' }, { email: 'cai@ex.com', until: ATE, status: 'authorized' });
const A = 're-T-e-n-x-x-m';

// 1. Assinante sem o pedido de iniciação: como antes (3 juntos, nada guardado)
let r = await call({ answers: A }, 'tA');
ok(r.s === 200 && r.j.full === true && r.j.films.length === 3 && !r.j.inicio, 'assinante comum: trilha devolve os 3 juntos (full)');
ok(!T.free_picks.some((x) => x.email === 'ana@ex.com'), 'assinante comum: nada é gravado');

// 2. "Comece por aqui": progresso guardado, 2º e 3º pendentes
r = await call({ answers: A, inicio: 1 }, 'tB');
ok(r.s === 200 && !r.j.full && r.j.pend === 2 && r.j.films.length === 1, 'iniciação: 1ª descoberta revelada, 2 pendentes');
ok(r.j.picks && r.j.picks.trilha_done && r.j.picks.pend > 0 && T.free_picks.filter((x) => x.email === 'bia@ex.com' && /:p$/.test(x.conv_id || '')).length === 2, 'iniciação: progresso guardado no servidor (2 pendentes)');
r = await call({ resgate: 2, ajuste: { k: 'manter' } }, 'tB');
ok(r.s === 200 && r.j.pend === 1 && r.j.films.length === 2, 'iniciação: 2ª descoberta (chat) funciona para o assinante');
r = await call({ resgate: 3, filtros: { p: 'S', e: 'r', g: 'x' } }, 'tB');
ok(r.s === 200 && r.j.sel > 0, 'iniciação: 3ª descoberta mostra a seleção dos filtros');
r = await call({ resgate: 3, filtros: { p: 'S', e: 'r', g: 'x' }, escolha: 0 }, 'tB');
ok(r.s === 200 && r.j.pend === 0 && r.j.films.length === 3, 'iniciação: 3ª descoberta concluída (3 filmes, nada pendente)');
r = await call({ answers: A, inicio: 1 }, 'tB');
ok(r.s === 200 && r.j.again && r.j.pend === 0 && r.j.films.length === 3, 'iniciação: refazer devolve as mesmas descobertas, sem gravar de novo');

// 3. Assinante que gastou as indicações grátis antes de assinar: recebe os 3 juntos, sem erro
T.free_picks.push({ email: 'cai@ex.com', source: 'chat', title: CATALOG[5][0] }, { email: 'cai@ex.com', source: 'chat', title: CATALOG[6][0] }, { email: 'cai@ex.com', source: 'chat', title: CATALOG[7][0] });
r = await call({ answers: A, inicio: 1 }, 'tC');
ok(r.s === 200 && r.j.full === true && r.j.inicio === 'cheio' && r.j.films.length === 3, 'sem como guardar o progresso: 3 juntos (inicio: cheio), sem 402');

// 4. Conta grátis continua igual
r = await call({ answers: A }, 'tD');
ok(r.s === 200 && !r.j.full && r.j.pend === 2, 'conta grátis: Maratona igual a antes');

// 5. Tela: botão na área do assinante e textos da iniciação
const app = fs.readFileSync(ROOT + '/public/app.js', 'utf8'), html = fs.readFileSync(ROOT + '/public/index.html', 'utf8');
ok(/class="inib" data-ini/.test(app) && /<b>Comece por aqui<\/b>/.test(app) && !/Suas 3 primeiras descobertas</.test(app), 'botão "Comece por aqui" na área do assinante');
ok(/inicio: 1/.test(app) && /iniDraw\(\)/.test(app), 'a trilha do botão pede o passo a passo ao servidor');
ok(/Fazer depois/.test(app) && /Agora a plataforma já te conhece/.test(app) && /data-iniperf/.test(app), '"Fazer depois", conclusão e convite ao Meu Perfil');
ok(/\.quota \.inib\{/.test(html), 'estilo do botão no index.html');

// 6. Tela de verdade (jsdom): assinante novo vê o botão, faz a 1ª descoberta e o passo a passo fica na área dele
{
  const { JSDOM: JD } = await import('jsdom');
  const html2 = html.replace(/<script type="module"[^>]*><\/script>/, '');
  const app2 = app.replace(/^const SB_LIB = .*$/m, 'const SB_LIB = async () => () => window.__sb;');
  const sleep = (ms) => new Promise((ok2) => setTimeout(ok2, ms));
  const dom = new JD(html2, { url: 'https://pipocacomfeijao.com.br/', runScripts: 'outside-only', pretendToBeVisual: true });
  const w = dom.window, d = w.document; const posts = [];
  const mk = (x) => ({ t: x[0], y: x[4], c: x[5], g: x[8], m: x[11], r: x[9], s: x[7], p: 'E', l: '', fe: 6, ex: 'r', pm: 'E', cu: 'Uma escolha da curadoria.', di: '', why: ['para dar boas risadas'] });
  const F = [mk(CATALOG[0]), mk(CATALOG[1]), mk(CATALOG[2])];
  const p0 = { ready: true, used: 0, left: 3, trilha_done: false, trilha_left: 1, chat_left: 0, paid: 0, chat_credits: 0 };
  const pk = (pend) => ({ ...p0, used: 3, left: 0, trilha_done: true, trilha_left: 0, pend });
  let PICKS = p0;
  w.__sb = { auth: { getSession: async () => ({ data: { session: { access_token: 'tok', user: { id: 'u9', email: 'as@ex.com' } } } }), onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; }, signOut: async () => {} }, from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: null }) }) }) }) };
  const RR = (b, s = 200) => ({ ok: s < 300, status: s, json: async () => b, text: async () => JSON.stringify(b) });
  w.fetch = async (url, init = {}) => { const p = String(url);
    if (p.startsWith('/api/config')) return RR({ supabaseUrl: 'x', supabaseAnonKey: 'y' });
    if (p.startsWith('/api/me')) return RR({ loggedIn: true, active: true, until: ATE, email: 'as@ex.com', nick: 'Assi', regras: true, picks: PICKS });
    if (p.startsWith('/api/catalog')) return RR(CATALOG.slice(0, 5));
    if (p.startsWith('/api/trilha') && init.method === 'POST') { const b = JSON.parse(init.body); posts.push(b);
      if (b.ler) return RR({ entendi: ['para dar boas risadas'], feijao: false });
      if (b.resgate === 2) { PICKS = pk(1); return RR({ film: F[0], films: [F[0], { ...F[1], aj: { k: 'chat', entendi: ['para dar boas risadas'] } }], pend: 1, picks: PICKS, novo: F[1].t }); }
      if (b.resgate === 3 && b.escolha == null) return RR({ sel: 4, exato: 2 });
      if (b.resgate === 3) { PICKS = pk(0); return RR({ film: F[0], films: [F[0], F[1], { ...F[2], aj: { k: 'filtros', p: 'T', e: 'n', g: 'a', exato: true } }], pend: 0, picks: PICKS, novo: F[2].t }); }
      PICKS = pk(2); return RR({ film: F[0], why: F[0].why, films: [F[0]], pend: 2, picks: PICKS }); }
    if (p.startsWith('/api/trilha')) return RR({ film: F[0], films: F.slice(0, 3 - (PICKS.pend || 0)), pend: PICKS.pend || 0, picks: PICKS });
    return RR({}); };
  w.HTMLDialogElement.prototype.showModal = function () { this.open = true; }; w.HTMLDialogElement.prototype.close = function () { this.open = false; };
  w.matchMedia = () => ({ matches: false, addEventListener() {}, addListener() {} });
  w.IntersectionObserver = class { observe() {} disconnect() {} };
  w.scrollTo = () => {}; w.HTMLElement.prototype.scrollIntoView = () => {}; w.requestAnimationFrame = (fn) => setTimeout(fn, 0);
  w.navigator.sendBeacon = () => true;
  try { w.eval(app2); } catch (er) { console.log('erro ao carregar:', er.message); }
  await sleep(600);
  const q = d.getElementById('quota');
  ok(!q.hidden && q.querySelector('.inib[data-ini]') && /Comece por aqui/.test(q.textContent) && /quiz/.test(q.textContent) && /Assinante do acervo completo/.test(q.textContent), 'tela: assinante novo vê o botão abaixo da linha da assinatura');
  q.querySelector('[data-ini]').click(); await sleep(60);
  const body = d.getElementById('trBody');
  ok(d.getElementById('dTrilha').open && body.querySelector('[data-a]'), 'tela: o botão abre o quiz (1ª descoberta)');
  for (let i = 0; i < 7; i++) {
    body.querySelector('[data-a]').click(); await sleep(10);
    if (body.querySelector('[data-cont]')) { body.querySelector('[data-cont]').click(); await sleep(10); }
    body.querySelector('[data-next]').click(); await sleep(10);
  }
  await sleep(1700);
  ok(posts[0] && posts[0].inicio === 1, 'tela: a trilha do botão manda inicio: 1');
  ok(/Sua primeira descoberta/.test(body.textContent) && /Continuar/.test(body.textContent) && !/conta grátis/.test(body.textContent), 'tela: 1ª descoberta com a linguagem da iniciação (sem "conta grátis")');
  body.querySelector('[data-mara]').click(); await sleep(700);
  const m = q.querySelector('.mara.maraini');
  ok(m && /Comece por aqui/.test(m.textContent) && /0\/2/.test(m.textContent) && m.querySelectorAll('.mtks>.mtk').length === 2 && !m.querySelector('.mtk[data-i="0"]') && /Conversar com o curador/.test(m.textContent) && !/Resgatar/.test(m.textContent), 'tela: o passo a passo aparece na área do assinante (sem "resgatar ingressos")');
  m.querySelector('[data-inimin]').click(); await sleep(60);
  ok(!q.querySelector('.mara') && /conversando/.test((q.querySelector('.inib') || {}).textContent || '') && !/quiz/.test(q.querySelector('.inib').textContent), 'tela: com o quiz feito, o botão fala só das 2 etapas (chat e filtros)');
  q.querySelector('[data-ini]').click(); await sleep(100);
  ok(q.querySelector('.mara.maraini'), 'tela: tocar de novo no botão reabre de onde parou');
  // 2ª descoberta pelo chat e 3ª pelos filtros (mesmas ferramentas da Maratona), depois a conclusão
  q.querySelector('.mtk[data-i="1"] [data-mbox]').click(); await sleep(80);
  d.querySelector('#mboxd [data-ticket]').click(); await sleep(120);
  const dChat = d.getElementById('dChat'), chLog = d.getElementById('chLog');
  ok(dChat.open && /Vamos encontrar um filme conversando\?/.test(chLog.textContent), 'tela: 2ª descoberta abre o chat com a linguagem da iniciação');
  d.getElementById('chIn').value = 'algo para dar risada';
  d.getElementById('chForm').dispatchEvent(new w.Event('submit', { cancelable: true, bubbles: true })); await sleep(700);
  if (chLog.querySelector('[data-mc^="t"]')) { chLog.querySelector('[data-mc^="t"]').click(); await sleep(500); }
  if (chLog.querySelector('[data-mc="f+"]')) { chLog.querySelector('[data-mc="f+"]').click(); await sleep(500); }
  if (!d.getElementById('chForm').hidden && !chLog.querySelector('[data-mres]')) { d.getElementById('chIn').value = 'sem sustos'; d.getElementById('chForm').dispatchEvent(new w.Event('submit', { cancelable: true, bubbles: true })); await sleep(1300); }
  ok(chLog.querySelector('[data-mres]'), 'tela: o chat revela a 2ª descoberta');
  chLog.querySelector('[data-mres]').click(); await sleep(900);
  ok(!dChat.open && /1\/2/.test(q.querySelector('.mpn').textContent) && q.querySelector('.mara.maraini'), 'tela: volta para o passo a passo do assinante com 1/2');
  q.querySelector('.mtk[data-i="2"] [data-mbox]').click(); await sleep(80);
  d.querySelector('#mboxd [data-ticket]').click(); await sleep(600);
  const muda = (id, v) => { const el = d.getElementById(id); el.value = v; el.dispatchEvent(new w.Event('change', { bubbles: true })); };
  muda('prem', 'T'); await sleep(10); muda('sent', 'n'); await sleep(10); muda('feij', '7'); await sleep(10);
  d.getElementById('mftip').querySelector('[data-mfsel]').click(); await sleep(80);
  d.querySelector('#mfres .mfpick').click(); await sleep(400);
  d.querySelector('[data-mfres]').click(); await sleep(1000);
  const fim = q.querySelector('.inifim');
  ok(/2\/2/.test(q.querySelector('.mpn').textContent) && fim && /Agora a plataforma já te conhece/.test(fim.textContent) && fim.querySelector('[data-iniperf]') && fim.querySelector('[data-inifim]') && !/Quero descobrir sem limites|assinatura/i.test(fim.textContent), 'tela: conclusão do assinante (sem oferta de assinatura), com Meu Perfil e "Explorar o acervo"');
  const sv = (JSON.parse(w.localStorage.getItem('pcf:qind:u9:inilista') || '0'));
  ok(sv > 0, 'tela: os 2 filmes vão para a lista (uma vez só)');
  fim.querySelector('[data-inifim]').click(); await sleep(80);
  ok(!q.querySelector('.inib') && !q.querySelector('.mara'), 'tela: depois de concluir, o botão sai da área do assinante');
  if (process.env.SNAP) fs.writeFileSync(process.env.SNAP + '-ini.html', dom.serialize());
}

console.log(f ? `\n${f} falha(s)` : '\nTudo certo.');
import test from 'node:test';
test('descobertas do assinante', () => { if (f) throw new Error(f + ' falha(s)'); });
