// 30/12/2026 (André): guia único "Comece por aqui" (chat, filtros, sorteio, Perfil), um passo de cada vez, com "Fazer depois".
// Substitui os "primeiros passos" de 10/12. Teste de interface em jsdom.
import fs from 'fs';
import { JSDOM } from 'jsdom';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const CATALOG = (await import(ROOT + '/functions/_catalog.js')).default;
const rows = CATALOG.slice(0, 8).map((d) => [...d, '', 'E', '', '', '', '', '', '', '', [], 7, '', '']);
const html = fs.readFileSync(ROOT + '/public/index.html', 'utf8').replace(/<script type="module"[^>]*><\/script>/, '');
const app = fs.readFileSync(ROOT + '/public/app.js', 'utf8').replace(/^const SB_LIB = .*$/m, 'const SB_LIB = async () => () => window.__sb;');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function abrir(me) {
  const dom = new JSDOM(html, { url: 'https://pipocacomfeijao.com.br/', runScripts: 'outside-only', pretendToBeVisual: true });
  const w = dom.window; const TR = [];
  w.__sb = { auth: { getSession: async () => ({ data: { session: { access_token: 'tok', user: { id: 'u1', email: 'a@ex.com' } } } }), onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; }, signOut: async () => {} }, from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: null }) }) }), upsert: async () => ({}) }) };
  const R = (b) => ({ ok: true, status: 200, json: async () => b, text: async () => JSON.stringify(b) });
  w.fetch = async (url, init = {}) => { const p = String(url);
    if (p.startsWith('/api/track')) { TR.push(JSON.parse(init.body || '{}')); return R({}); }
    if (p.startsWith('/api/config')) return R({ supabaseUrl: 'x', supabaseAnonKey: 'y' });
    if (p.startsWith('/api/me')) return R(me);
    if (p.startsWith('/api/catalog')) return R(rows);
    return R({}); };
  w.HTMLDialogElement.prototype.showModal = function () { this.open = true; }; w.HTMLDialogElement.prototype.close = function () { this.open = false; };
  w.matchMedia = () => ({ matches: false, addEventListener() {}, addListener() {} });
  w.IntersectionObserver = class { observe() {} disconnect() {} };
  w.scrollTo = () => {}; w.HTMLElement.prototype.scrollIntoView = () => {}; w.requestAnimationFrame = (fn) => setTimeout(fn, 0);
  w.navigator.sendBeacon = (u, b) => { try { TR.push(JSON.parse(b)); } catch (e) {} return true; };
  try { w.eval(app); } catch (e) { console.log('erro ao carregar:', e.message); }
  await sleep(500); return { w, d: w.document, TR };
}
const PK = { ready: true, used: 3, left: 0, trilha_done: true, trilha_left: 0, pend: 0 };
const ME = { loggedIn: true, active: true, email: 'a@ex.com', nick: 'Ana', regras: true, until: '2027-01-10T12:00:00Z', pontos: 3 };
let { w, d } = await abrir({ ...ME, picks: PK });
const g = () => d.querySelector('#quota .guia'), n = () => g().querySelectorAll('.guiap i.on').length;
ok(g() && /Comece por aqui/.test(g().textContent) && n() === 2 && g().querySelector('[data-guia="sorteio"]'), 'chat e filtros já feitos: o guia começa no sorteio (2 de 4)');
ok(g().querySelectorAll('.guiab').length === 1 && !d.getElementById('pp'), 'um passo de cada vez, num guia só');
g().querySelector('[data-guia-depois]').click(); await sleep(30);
ok(!g() && /2 de 4/.test(d.querySelector('.guiam').textContent), '"Fazer depois" recolhe numa linha com o progresso');
d.querySelector('.guiam').click(); await sleep(30);
g().querySelector('[data-guia]').click(); await sleep(100);
ok(n() === 3 && g().querySelector('[data-guia="perfil"]'), 'sortear marca o passo e o próximo é o Perfil');
g().querySelector('[data-guia]').click(); await sleep(80);
ok(!g() && !d.querySelector('.guiam') && d.getElementById('quota').hidden, 'concluído, o guia some');
ok(d.getElementById('dPerf').open && /Assinatura ativa até/.test(d.getElementById('pfConta').textContent) && d.querySelector('#pfConta [data-trocar-nome]'), 'Meu Perfil mostra a validade da assinatura e a troca de nome');
({ d } = await abrir({ ...ME, picks: { ...PK, pend: 2 } }));
ok(g() && n() === 0 && g().querySelector('[data-guia="chat"]') && !/quiz/i.test(g().textContent), 'quem fez o quiz na conta começa pelo chat');
({ d } = await abrir({ ...ME, admin: true, picks: { ...PK, pend: 1 } }));
ok(g() && n() === 1 && g().querySelector('[data-guia="filtros"]'), 'o dono também vê o guia');
({ d } = await abrir({ loggedIn: true, active: false, email: 'g@ex.com', picks: { ready: true, used: 0, left: 3, trilha_left: 1, chat_left: 2 } }));
ok(!g(), 'conta grátis não vê o guia');
const H = fs.readFileSync(ROOT + '/public/index.html', 'utf8');
ok(/body:not\(\.guest\) \.rolls \.sgr\{/.test(H), '"Sugira um filme" vira link discreto no topo do assinante');
const M = await import(ROOT + '/functions/_metricas.js');
ok(M.cleanEvent({ k: 'boasvindas', s: 3, sid: 'a'.repeat(20) }) && !M.cleanEvent({ k: 'boasvindas', s: 6, sid: 'a'.repeat(20) }), 'evento boasvindas (0 a 5) aceito');
console.log(`\n${f ? f + ' falharam' : 'todos ok'}`); process.exit(f ? 1 : 0);
