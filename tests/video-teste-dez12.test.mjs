// Correções do vídeo de teste da Maratona (12/12/2026): visitante sem catálogo, chat da conta grátis dentro da Maratona,
// janela da assinatura com o texto certo, conclusão sem repetição, vaga sem botão duplicado, trilha sem promessas do
// assinante, faixa de premissa igual no card borrado e no revelado, carteira e nome de usuário. Supabase simulado.
import fs from 'fs';
import { JSDOM } from 'jsdom';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const html = fs.readFileSync(ROOT + '/public/index.html', 'utf8').replace(/<script type="module"[^>]*><\/script>/, '');
const app = fs.readFileSync(ROOT + '/public/app.js', 'utf8').replace(/^const SB_LIB = .*$/m, 'const SB_LIB = async () => () => window.__sb;');
const CATALOG = (await import(ROOT + '/functions/_catalog.js')).default;
const CUR = (await import(ROOT + '/functions/_curadoria.js')).default;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RR = (b, s = 200) => ({ ok: s < 300, status: s, json: async () => b, text: async () => JSON.stringify(b) });
const mk = (x) => ({ t: x[0], y: x[4], c: x[5], g: x[8], m: x[11], r: x[9], s: x[7], p: 'E', l: '', fe: 6, cu: 'Uma escolha da curadoria.' });
const F = [mk(CATALOG[0]), mk(CATALOG[1]), mk(CATALOG[2])];
const pk = (pend) => ({ ready: true, used: 3, left: 0, trilha_done: true, trilha_left: 0, chat_left: 0, paid: 0, chat_credits: 0, pend });
async function abre({ logado = true, pend = 0, pre = () => {}, me = {} } = {}) {
  const dom = new JSDOM(html, { url: 'https://pipocacomfeijao.com.br/', runScripts: 'dangerously', pretendToBeVisual: true, beforeParse(w) { pre(w.localStorage); } });
  const w = dom.window;
  w.__sb = { auth: { getSession: async () => ({ data: { session: logado ? { access_token: 'tok', user: { id: 'u1', email: 'z@ex.com' } } : null } }), refreshSession: async () => ({ data: { session: null } }), onAuthStateChange() { return { data: { subscription: { unsubscribe() {} } } }; }, signOut: async () => {} }, from: () => ({ select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: null }) }) }) }) };
  Object.assign(w, { matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), IntersectionObserver: class { observe() {} disconnect() {} }, scrollTo: () => {}, requestAnimationFrame: (fn) => setTimeout(fn, 0) });
  w.HTMLDialogElement.prototype.showModal = function () { this.open = true; }; w.HTMLDialogElement.prototype.close = function () { this.open = false; };
  w.HTMLElement.prototype.scrollIntoView = () => {}; w.navigator.sendBeacon = () => true;
  const films = F.slice(0, 3 - pend);
  w.fetch = async (u) => { const p = String(u);
    if (p.startsWith('/api/config')) return RR({ supabaseUrl: 'x', supabaseAnonKey: 'y' });
    if (p.startsWith('/api/me')) return RR(logado ? { loggedIn: true, active: false, email: 'z@ex.com', nick: 'Zé', regras: true, picks: pk(pend), ...me } : { loggedIn: false });
    if (p.startsWith('/api/trilha')) return RR({ film: F[0], films, pend, picks: pk(pend) });
    if (p.startsWith('/api/chat')) return RR({ chat: 0, mode: 'picks', on: true, history: [] });
    return RR({}); };
  try { w.eval(app); } catch (er) { console.log('erro ao carregar:', er.message); }
  await sleep(700);
  return { w, d: w.document };
}
const css = html.slice(0, html.indexOf('</style>'));

// 1. Visitante com um login antigo de assinante salvo no aparelho: nada de catálogo, abas nem Comunidade
{
  const { d } = await abre({ logado: false, pre: (ls) => { ls.setItem('sb-x-auth-token', '{}'); ls.setItem('fdc:me', JSON.stringify({ loggedIn: true, active: true, email: 'velha@ex.com' })); ls.setItem('pcf:resgatou', '1'); } });
  const b = d.body.classList;
  ok(b.contains('visitor') && b.contains('guest') && d.getElementById('comuBtn').hidden && !d.getElementById('stats').textContent.trim(), 'visitante com login antigo salvo: modo visitante, sem abas nem botão da Comunidade');
  ok(/body\.visitor \.bar,body\.visitor #list,body\.visitor #stats,body\.visitor #sstats,body\.visitor \.comub/.test(css), 'CSS: visitante nunca vê barra de filtros, catálogo, abas nem Comunidade');
  ok(/const FULL = \(\) => !!SESSION && /.test(app), 'sem sessão nunca entra no modo assinante');
}
// 2. Conta grátis logada: só a Maratona (sem Como funciona, exemplo, Comunidade e planos); filtros só no 3º ingresso
ok(/body\.guest:not\(\.visitor\):not\(\.salespage\) \.vsec\.como:not\(:target\)/.test(css) && /body\.guest:not\(\.visitor\):not\(\.salespage\) \.vsec\.hdemo/.test(css) && /body\.guest:not\(\.visitor\):not\(\.salespage\) #comu/.test(css) && /body\.guest:not\(\.visitor\):not\(\.salespage\) \.vsec\.assin/.test(css), 'conta grátis logada: sem Como funciona (só pelo menu), exemplo, Comunidade e planos na página');
ok(/body\.guest:not\(\.mfilt\):not\(\.gfilt\) \.bar\{display:none!important\}/.test(css) && /body\.guest\.mfilt \.bar\{display:flex!important/.test(css), 'conta grátis: a barra de filtros aparece com os 12 títulos (28/12/2026)');

// 3. Conta grátis (28/12/2026): o chat fica fechado e leva à assinatura
for (const pend of [2, 0]) {
  const { d } = await abre({ pend });
  ok(d.getElementById('walBtn').hidden, 'conta grátis sem saldo antigo: sem botão Carteira');
  d.getElementById('chatFab').click(); await sleep(150);
  const cp = d.getElementById('chPay');
  ok(d.getElementById('dChat').open && !cp.hidden && /exclusivo da assinatura/.test(cp.textContent) && d.getElementById('chForm').hidden && cp.querySelector('[data-paywall]'), 'chat fechado, com "Descobertas ilimitadas"');
}
// 6. Trilha: sem promessas do assinante (chat, comunidade, HYPAR, créditos) e sem "n/7" nos avisos
{
  const i = app.indexOf('const TQ = ['), tq = app.slice(i, app.indexOf('];', i));
  ok(!/HYPAR|créditos|Comunidade e resenhas|Converse com nosso assistente/.test(tq), 'avisos da trilha sem comunidade, HYPAR, créditos nem chat do assinante');
  ok(/12 títulos abertos para você explorar/.test(tq) && /O seu gosto vira um retrato/.test(tq) && !/2º ingresso|3º ingresso/.test(tq) && !/k: 'Onde assistir'/.test(tq) && !/3 indicações agora/.test(tq), 'avisos falam dos 12 títulos e do perfil e nada de onde assistir');
  ok(!/\$\{TR\.i \+ 1\}\/7 · /.test(app), 'aviso da trilha sem a numeração "3/7" (confundia com a contagem das perguntas)');
}
// 7. Textos da página e das janelas
ok(/Resgate seu ingresso e abra 12 títulos/.test(html) && !/Receba 3 indicações feitas para você/.test(html) && /resgate seu ingresso e conheça 12 títulos/.test(html), 'Como funciona e descrição falam em ingressos');
ok(/você tem acesso ao acervo completo, a um curador que conhece o seu gosto/.test(html) && !/receber 3 indicações personalizadas de uma vez|recebe 3 indicações personalizadas de uma vez/.test(html), 'assinatura e perguntas frequentes atualizadas');
ok(/pcf:nomeDepois:' \+ String\(ME\.email\)/.test(app), '"Escolher depois" do nome vale por conta (outra conta no mesmo aparelho é perguntada)');
// 8. Filtros: card borrado com a mesma faixa de premissas do revelado
{
  const tr = fs.readFileSync(ROOT + '/functions/api/trilha.js', 'utf8');
  ok(/ps: cand\.map\(\(x\) => cur\(x\.d\[0\]\)\[1\] \|\| f\.p\)/.test(tr) && /\(MFIL\.ps && MFIL\.ps\[i\]\) \|\| MFIL\.p/.test(app), 'card borrado recebe a faixa de premissas real (sem título) e o revelado mostra a mesma');
}
// 9. Curadoria: a reclassificação está de volta (12 emoções) e o gerador não desfaz mais
{
  const cnt = {}; for (const v of Object.values(CUR)) for (const ch of v[0]) cnt[ch] = (cnt[ch] || 0) + 1;
  ok([...'raipnsgdevbc'].every((c) => cnt[c] > 0) && !cnt.t, 'as 12 emoções têm filmes (reclassificação restaurada)');
  const bp = fs.readFileSync(ROOT + '/curadoria/build.py', 'utf8');
  ok(/if d\[0\] in atual:\s*\n\s*out\[d\[0\]\] = atual\[d\[0\]\]/.test(bp), 'curadoria/build.py só acrescenta filmes novos, nunca regera os que existem');
}
// 10. Segundo vídeo (12/12/2026): filtros logo abaixo da Maratona, conta grátis sem a janela do nome, faixa da premissa viva nos dois temas
ok(/body\.mfilt header>\.saved,body\.mfilt header>\.follow/.test(css), '3º ingresso: salvos e Instagram saem durante o passo a passo (a barra fica logo abaixo da Maratona)');
{
  const { d } = await abre({ pend: 2, me: { nick: null } });
  ok(!d.getElementById('dNome').open, 'conta grátis sem nome: a janela "Escolha seu nome de usuário" não interrompe a Maratona');
}
ok(/li:has\(>\.fa\)\{background-image:linear-gradient\(to bottom,color-mix\(in oklab,var\(--c1\)/.test(css) && /style="--c1:\$\{lc1\};--c2:\$\{lc2\}"/.test(app) && /\.fa::after\{content:"";position:absolute;[^}]*repeat-x/.test(css) && /li:has\(>\.fa\)::before/.test(css), 'cor da premissa invade o card (faixa e corpo uma peça só, vivo nos dois temas) e picote preservado');
ok(/li:has\(>\.fa\)\{position:relative;overflow:hidden;--pkc:var\(--bg\)\}/.test(css) && /\.mtk li:has\(>\.fa\)\{--pkc:#ffedc2\}/.test(css), 'design de ingresso (picote + chanfros) em todo card com faixa, inclusive no computador e nos ingressos da Maratona');
ok(/li:has\(>\.fa\.dupla\)\{background-image:[^}]*var\(--c2\)/.test(css), 'com 2 premissas, as duas cores invadem o card');
console.log(f ? `\n${f} falha(s)` : '\nTudo certo');
process.exit(f ? 1 : 0);
