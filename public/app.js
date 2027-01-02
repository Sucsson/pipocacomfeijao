// Biblioteca de login carregada só quando precisa (08/12/2026): antes, o import no topo travava o app.js inteiro até a CDN responder,
// e a página aparecia como visitante por alguns instantes ao atualizar.
const SB_LIB = () => import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm').then((m) => m.createClient);

// ---------- utilidades ----------
if (location.hostname.endsWith('.pages.dev')) location.replace('https://pipocacomfeijao.com.br' + location.pathname + location.search + location.hash);
// 6F: ao atualizar a página, ela começa no topo (o navegador não devolve a rolagem antiga).
try { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; } catch (e) {}
// 13/12/2026 (André): a página abre sempre do topo
try { scrollTo(0, 0); addEventListener('load', () => { if (!location.hash || location.hash.startsWith('#comunidade')) scrollTo(0, 0); }, { once: true }); } catch (e) {}
if (!location.hash) scrollTo(0, 0);
addEventListener('pageshow', (e) => { if (e.persisted && !location.hash) scrollTo(0, 0); });
// 10/12/2026 (André, D6): zoom liberado por acessibilidade (antes o gesto de pinça era cancelado aqui).
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
// 10/12/2026 (André): por enquanto, nenhuma função de conversa entre usuários: sem Discussões e sem respostas em resenhas.
// Mesma chave do servidor (CONVERSA em functions/_comunidade.js). Para religar, true nos dois.
const CONVERSA = false;
let RVC = {}; // resenhas/discussões por filme: selo do 💬 e número no alto do card (declarado cedo: o card sorteado é desenhado antes)
const LS = {
  get(k, def) { try { const v = localStorage.getItem(k); return v == null ? def : JSON.parse(v); } catch (e) { return def; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
};

// ---------- estado ----------
let D = [];                 // acervo (só chega para assinantes)
let ME = { loggedIn: false, active: false, admin: false };
let SESSION = null;
// Link de teste do cartão no site (?teste=código): fica neste aparelho por 24 h, para não se perder quando a pessoa entra pelo link do
// e-mail (que abre outra aba). Em 02/01/2027 o primeiro teste caiu no caminho pelo Mercado Pago por isso.
const TESTE = (() => { try { const c = new URLSearchParams(location.search).get('teste') || '', ok = (x) => /^[a-f0-9]{24}$/.test(x || ''); if (ok(c)) { localStorage.setItem('pcf:teste', JSON.stringify({ c, at: Date.now() })); return c; } const g = JSON.parse(localStorage.getItem('pcf:teste') || 'null'); if (g && ok(g.c) && Date.now() - g.at < 864e5) return g.c; localStorage.removeItem('pcf:teste'); return ''; } catch (e) { return ''; } })();
const LINK_MORTO = 'Este link de teste já foi usado ou venceu. Não pague por aqui: avise quem te mandou.', linkMorto = () => !!TESTE && !CARTAO && !(ME && ME.cartao);
let CARTAO = null; // { pk } quando o cartão no site está liberado para todos
let RWD = { gift: 0, anual: 5, mensal: 3, review: 0, firstReview: 2, firstLines: 7, discussion: 5, discussionPeople: 3, referral: 10 }; // recompensas públicas (vêm de /api/config)
let MK = LS.get('filmes-marcas', {}) || {};        // avaliações {titulo: 'bom'|'ruim'}
let SV = new Set(LS.get('filmes-lista', []));      // minha lista (títulos)
let SVD = LS.get('filmes-lista-dados', {}) || {};  // dados dos filmes salvos no modo grátis
let FAV = new Set();                               // Favoritos do Público: os mais bem avaliados pelos usuários (servidor)
let tab = 'all';
// 10/12/2026 (Ciclo 2): "Minhas descobertas" = filmes que a plataforma te indicou: curador no chat (vem do histórico do servidor),
// sorteio pelo gosto, sorteios e ingresso da trilha (estes três ficam neste aparelho, em pcf:desc). Mais recentes primeiro.
const DESC_LBL = { curador: '💬 Indicado pelo curador', gosto: '🫘 Sorteado pelo seu gosto', sorteio: '🎲 Sorteado', trilha: '🎟️ Ingresso da trilha', premissa: '💡 Descoberto pelos filtros', arvore: '🌳 Descoberto na árvore' };
const descAdd = (t, o) => { if (!t) return; const m = LS.get('pcf:desc', {}) || {}; m[t] = { o, at: Date.now() }; const k = Object.keys(m); if (k.length > 800) k.sort((a, b) => m[a].at - m[b].at).slice(0, k.length - 800).forEach((x) => delete m[x]); LS.set('pcf:desc', m); };
function descMap() {
  const m = new Map(Object.entries(LS.get('pcf:desc', {}) || {}));
  for (const msg of CHM) if (msg.role !== 'user') for (const fl of msg.films || []) { const t = fl && (fl.t || fl[0]); const at = Date.parse(msg.at || '') || 0; if (t && (!m.has(t) || m.get(t).at < at)) m.set(t, { o: 'curador', at }); }
  return m;
}
let DESC = new Map();
let AVF = ''; // dentro de "avaliados": '' todos, 'bom' 👍, 'ruim' 👎
const KEEP = new Set();
const FULL = () => !!SESSION && !!(ME.admin || ME.active); // 12/12/2026 (vídeo de teste): sem sessão nunca é o modo assinante (estado salvo de outra conta não vale)
// Filtro da curadoria por Grau de Feijão: faixas 1–3, 4–6, 7–8, 9–10 (só filmes com grau publicado)
const GF_FX = { 1: [1, 3], 4: [4, 6], 7: [7, 8], 9: [9, 10] };
const gfFaixa = (d, v) => { const g = +d[22] || 0, f = GF_FX[v]; return !!f && g >= f[0] && g <= f[1]; };
// Classificação indicativa: o site mostra SÓ o selo 18 (d[23] = '18' quando confirmado no Brasil). As outras faixas, a pessoa pergunta ao chat.
// Classificação desligada (10/12/2026): nada de selo nem filtro 18+, mesmo com catálogo antigo guardado no navegador.
const CI_SITE = false;
const ciOf = (d) => (CI_SITE && d && d[23] === '18' ? '18' : '');
// Aviso de conteúdo pesado (10/12/2026): d[24] = motivos ('' na maioria). Veja functions/_pesado.js.
const avisoHTML = (d) => (d && d[24] ? `<div class="avp" role="note"><span aria-hidden="true">⚠️</span> <b>Conteúdo pesado:</b> ${esc(d[24])}</div>` : '');
const ciOk = (d, v) => (!v ? true : v === 'sem18' ? !ciOf(d) : !!ciOf(d));
const ciHTML = (d) => { if (!ciOf(d)) return ''; const t = 'Classificação indicativa: não recomendado para menores de 18 anos. Dúvida sobre a classificação de outro filme? Pergunte ao chat.';
  return `<span class="ci ci18" title="${t}" aria-label="${t}">18</span>`; };

// ---------- Supabase ----------
let sb = null;
// Entrada pelo link do e-mail (o Supabase lê o token do endereço) e código de confirmação (?v=).
const URL_LOGIN = /access_token=|[?&]code=|token_hash=/.test(location.hash + location.search);
// Navegador embutido de app (Instagram, Facebook, TikTok…): o Google bloqueia o login ali, então o botão do Google não aparece.
const UA = navigator.userAgent || '';
const IN_APP = /Instagram|FBAN|FBAV|FB_IAB|FBIOS|Messenger|Threads|TikTok|musical_ly|Bytedance|Snapchat|Pinterest|LinkedInApp|Line\//i.test(UA) || /; wv\)/.test(UA) || (/iPhone|iPad|iPod/.test(UA) && !/Safari\//.test(UA));
const GSVG = '<svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>';
let GCID = ''; // ID do cliente Google (público). Com ele, o Google volta direto para pipocacomfeijao.com.br
let GOOGLE = false; // login com Google ligado no Supabase e navegador comum (Safari, Chrome…)
{ const t0 = new URLSearchParams(location.search).get('trilha'); if (t0) { if (/^[A-Za-z*]{7}$|^([A-Za-z*]{1,5}-){6}[A-Za-z*]{1,5}$/.test(t0)) { const pv0 = new URLSearchParams(location.search).get('pv'); try { localStorage.setItem('fdc:trilha', JSON.stringify({ a: t0, at: Date.now(), ...(/^[A-Za-z0-9_.-]{20,500}$/.test(pv0 || '') ? { pv: pv0 } : {}) })); } catch (e) {} } const u = new URL(location.href); u.searchParams.delete('trilha'); u.searchParams.delete('pv'); history.replaceState(null, '', u.pathname + u.search + u.hash); } }
// 12/12/2026: botão do e-mail do crédito de recuperação (?promo=1): guarda o pedido e tira só esse parâmetro do endereço.
{ if (new URLSearchParams(location.search).get('promo') === '1') { try { localStorage.setItem('pcf:promo', JSON.stringify(Date.now())); } catch (e) {} const u = new URL(location.href); u.searchParams.delete('promo'); history.replaceState(null, '', u.pathname + u.search + u.hash); } }
{ const v0 = new URLSearchParams(location.search).get('v'); if (v0) { try { localStorage.setItem('fdc:v', JSON.stringify(v0)); } catch (e) {} history.replaceState(null, '', location.pathname + location.hash); } }
// ---------- métricas (Etapa 5B) ----------
// Anônimas: um número aleatório por navegador, sem IP e sem e-mail (o servidor só liga a conta no evento "ativo").
// Cada etapa conta uma vez por dia por navegador. A origem é a da primeira visita (Instagram, indicação…).
// Membros online (08/12/2026): enquanto a aba está visível, um sinal por minuto (anônimo: sid + tipo de conta + área).
// O dono não manda. Painel › "membros online" conta os sinais dos últimos 2 minutos.
function pulso() {
  try {
    if (document.hidden || /bot|headless/i.test(UA) || ME.admin) return;
    const k = SESSION ? (FULL() ? 'assinante' : 'gratis') : 'visitante';
    const dlg = (id) => { const d = document.getElementById(id); return !!(d && d.open); };
    const p = dlg('dChat') ? 'chat' : dlg('dTrilha') ? 'trilha' : document.body.classList.contains('cmode') ? 'comunidade' : 'catalogo';
    fetch('/api/presenca', { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json', ...(SESSION && SESSION.access_token ? { authorization: 'Bearer ' + SESSION.access_token } : {}) }, body: JSON.stringify({ sid: MSID, k, p }) }).catch(() => {});
  } catch (e) {}
}
if (!/jsdom/i.test(UA)) { setInterval(pulso, 60e3); setTimeout(pulso, 4000); } // (nos testes em jsdom o relógio não roda)
document.addEventListener('visibilitychange', () => { if (!document.hidden) pulso(); });
const MSID = (() => { let s = LS.get('fdc:sid', ''); if (!/^[A-Za-z0-9]{16,40}$/.test(s)) { const a = crypto.getRandomValues(new Uint8Array(16)); s = [...a].map((b) => (b % 36).toString(36)).join('') + Date.now().toString(36); LS.set('fdc:sid', s); } return s; })();
const MSRC = (() => {
  let s = LS.get('fdc:src', ''); if (s) return s;
  const q = new URLSearchParams(location.search), u = (q.get('utm_source') || '').toLowerCase(), r = (document.referrer || '').toLowerCase();
  const ext = r && !r.includes(location.hostname);
  s = /insta|^ig$/.test(u) || /Instagram/i.test(UA) || /instagram\.com/.test(r) ? 'instagram'
    : /tiktok/.test(u) || /TikTok|musical_ly|Bytedance/i.test(UA) || /tiktok\.com/.test(r) ? 'tiktok'
    : /face|^fb$/.test(u) || /FBAN|FBAV|FB_IAB/i.test(UA) || /facebook\.com/.test(r) ? 'facebook'
    : /whats/.test(u) || /WhatsApp/i.test(UA) || /whatsapp/.test(r) ? 'whatsapp'
    : /youtube|^yt$/.test(u) || /youtube\.com|youtu\.be/.test(r) ? 'youtube'
    : q.get('ref') ? 'indicacao' : u === 'google' || /google\./.test(r) ? 'google' : u || ext ? 'outro' : 'direto';
  LS.set('fdc:src', s); return s;
})();
// Fase 2 do painel: aparelho e origem completa da 1ª visita (UTM, domínio de onde veio, página de entrada).
// Guardados no navegador e mandados junto com a visita, o login e a assinatura, para a origem chegar até a conta.
const MDEV = /iPad|Tablet|PlayBook|Silk|(Android(?!.*Mobile))/i.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1) ? 'tablet'
  : /Mobi|iPhone|iPod|Android|Windows Phone|BlackBerry|Opera Mini/i.test(UA) ? 'celular' : 'computador';
const MATTR = (() => {
  let a = LS.get('fdc:attr', null); if (a && a.d) return a;
  const q = new URLSearchParams(location.search), g = (k) => (q.get(k) || '').slice(0, 80);
  let rf = ''; try { const h = document.referrer ? new URL(document.referrer).hostname : ''; if (h && h !== location.hostname) rf = h; } catch (e) {}
  a = { us: g('utm_source'), um: g('utm_medium'), uc: g('utm_campaign'), ut: g('utm_content'), uk: g('utm_term'), rf, lp: location.pathname, dv: MDEV, d: new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10) };
  LS.set('fdc:attr', a); return a;
})();
// r = objeto do evento (filme, busca, filtro). Cada combinação conta uma vez por dia neste navegador.
// 11/12/2026 (Ciclo 3): ações de assinante que contam como uso (para o funil saber o 1º uso depois de assinar)
const USO_K = new Set(['sorteio', 'sorteio_gosto', 'salvar', 'avaliar', 'bastidores', 'compartilhar']);
const TRACK_AUTH = new Set(['ativo', 'uso', 'assinar']);
function track(k, s = 0, r = '') {
  try { if (USO_K.has(k) && !(k === 'sorteio' && s !== 1) && SESSION && FULL()) track('uso'); } catch (e) {}
  try {
    const day = new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10), key = k + ':' + s + (r ? ':' + r : '');
    let m = LS.get('fdc:mt', null); if (!m || m.d !== day) m = { d: day, k: [] };
    if (m.k.includes(key)) return; m.k.push(key); if (m.k.length > 400) m.k = m.k.slice(-400); LS.set('fdc:mt', m);
    const b = { sid: MSID, k, s, src: MSRC, dev: MDEV };
    if (r) b.r = String(r).slice(0, 120);
    if (k === 'visita' || k === 'ativo') b.a = MATTR;
    fetch('/api/track', { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json', ...(TRACK_AUTH.has(k) ? authHeaders() : {}) }, body: JSON.stringify(b) }).catch(() => {});
  } catch (e) {}
}
// 11/12/2026 (briefing, seção 14): teste A/B. Cada navegador cai sempre na mesma versão (mesma conta de functions/_ab.js).
function abVersao(id, sid) { let h = 0x811c9dc5; const s = id + ':' + sid; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h % 2 ? 'B' : 'A'; }
let AB = null;
function abAplicar(t) {
  if (!t || !t.id || !t.versoes) return;
  const v = abVersao(t.id, MSID); AB = { id: t.id, v };
  for (const [sel, txt] of t.versoes[v] || []) document.querySelectorAll(sel).forEach((el) => { const n = [...el.childNodes].reverse().find((x) => x.nodeType === 3 && x.textContent.trim()); if (n) n.textContent = txt; else el.append(txt); });
  track('ab', 0, t.id + ':' + v);
}
async function initSupabase() {
  const [cfg, createClient] = await Promise.all([fetch('/api/config' + (TESTE ? '?teste=' + TESTE : '')).then((r) => r.json()), SB_LIB()]);
  CH.on = cfg.chat !== false; $('chatFab').hidden = !CH.on; if (cfg.rewards) RWD = cfg.rewards;
  try { abAplicar(cfg.ab); } catch (e) {}
  GCID = cfg.googleClientId || ''; CARTAO = cfg.cartao || null; if (TESTE && !CARTAO) { try { localStorage.removeItem('pcf:teste'); } catch (e) {} } // link usado ou vencido: avisa nesta visita e não prende as próximas
  GOOGLE = !!cfg.google && !IN_APP; document.querySelectorAll('[data-gsi]').forEach((x) => { x.hidden = !GOOGLE; });
  sb = createClient(cfg.supabaseUrl, cfg.supabaseAnonKey, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } });
  const { data } = await sb.auth.getSession();
  SESSION = data.session;
  sb.auth.onAuthStateChange((_ev, session) => {
    const changed = (session && session.user && session.user.id) !== (SESSION && SESSION.user && SESSION.user.id);
    SESSION = session;
    if (changed) refreshMe();
  });
  // Entrou (ou saiu) em outra aba, por exemplo pelo link do e-mail: esta aba percebe e se atualiza sozinha.
  addEventListener('storage', (e) => { if (!e.key || /^sb-.*-auth-token/.test(e.key)) syncAuth(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) syncAuth(); });
  addEventListener('focus', syncAuth);
}
async function syncAuth() {
  if (!sb) return;
  try {
    const { data } = await sb.auth.getSession(), s = data && data.session;
    if ((s && s.user && s.user.id) === (SESSION && SESSION.user && SESSION.user.id)) return;
    SESSION = s; await refreshMe();
  } catch (e) {}
}
const authHeaders = () => (SESSION && SESSION.access_token ? { authorization: `Bearer ${SESSION.access_token}` } : {});
const api = (path, opts = {}) => fetch(path, { ...opts, headers: { 'content-type': 'application/json', ...authHeaders(), ...(opts.headers || {}) } });

async function refreshMe() {
  let failed = false;
  try { ME = SESSION ? await api('/api/me').then((r) => r.json()) : { loggedIn: false }; } catch (e) { failed = true; ME = LS.get('fdc:me', null) || { loggedIn: false }; }
  // Sessão que o servidor não aceita mais (ex.: encerrada em outro aparelho): tenta renovar; se não der, sai só daqui.
  if (SESSION && !failed && ME && ME.loggedIn === false) {
    let fresh = null; try { const { data } = await sb.auth.refreshSession(); fresh = data && data.session; } catch (e) {}
    if (fresh) { SESSION = fresh; try { ME = await api('/api/me').then((r) => r.json()); } catch (e) {} }
    if (!ME || !ME.loggedIn) { try { await sb.auth.signOut({ scope: 'local' }); } catch (e) {} SESSION = null; ME = { loggedIn: false }; try { localStorage.removeItem('fdc:me'); } catch (e) {} }
  }
  if (!failed) { if (ME.loggedIn) LS.set('fdc:me', ME); else { try { localStorage.removeItem('fdc:me'); } catch (e) {} } }
  // nomes no Brasil (para todos: catálogo, ingressos e listas)
  fetch('/nomes-br.json').then((r) => (r.ok ? r.json() : {})).then((j) => { if (j && typeof j === 'object' && Object.keys(j).length) { NB = j; try { render(); } catch (e) {} } }).catch(() => {});
  if (FULL() && (!D.length || CACHED_CAT)) {
    try { const r = await api('/api/catalog'); if (r.ok) { D = await r.json(); CACHED_CAT = false; initFilters(); LS.set('fdc:cat', D); rvCounts(); } } catch (e) {}
  }
  if (!FULL() && !failed && D.length) { D = []; try { localStorage.removeItem('fdc:cat'); } catch (e) {} }
  if (ME.loggedIn) await loadUserState();
  if (ME.loggedIn) { bindRef(); voltaCompra(); }
  setMode();
  // 10/12/2026: toda conta escolhe um nome de usuário; dá para deixar para depois (aí o pedido volta ao escrever na comunidade).
  // 12/12/2026 (vídeo de teste): só assinante é perguntado ao abrir o site; o nome serve à Comunidade, e na conta grátis a janela interrompia a Maratona
  if (ME.loggedIn && ME.email && !ME.nick && FULL() && !LS.get('pcf:nomeDepois:' + String(ME.email).toLowerCase(), false)) pedirNome(true); // 12/12/2026: "deixar para depois" vale por conta, não pelo aparelho
  // Já entrou: a janela "Entrar" (esperando o link do e-mail) não faz mais sentido nesta aba.
  const dl = document.getElementById('dLogin'); if (ME.loggedIn && dl && dl.open) dl.close();
  try { promoChegada(); } catch (e) {}
}

// ---------- avaliações e lista sincronizadas ----------
let pushT = null;
function saveLocal() { LS.set('filmes-marcas', MK); LS.set('filmes-lista', [...SV]); LS.set('filmes-lista-dados', SVD); }
function pushState() {
  saveLocal();
  if (!sb || !SESSION) return;
  clearTimeout(pushT);
  pushT = setTimeout(async () => {
    const marks = Object.fromEntries(Object.entries(MK).filter(([, v]) => v === 'bom' || v === 'ruim'));
    try { await sb.from('user_state').upsert({ user_id: SESSION.user.id, marks, lista: [...SV], updated_at: new Date().toISOString() }); } catch (e) {}
  }, 600);
}
async function loadUserState() {
  try {
    const { data } = await sb.from('user_state').select('marks,lista').eq('user_id', SESSION.user.id).maybeSingle();
    if (data) {
      for (const [t, v] of Object.entries(data.marks || {})) if (!(t in MK) && (v === 'bom' || v === 'ruim')) MK[t] = v;
      (data.lista || []).forEach((t) => typeof t === 'string' && SV.add(t));
    }
    pushState();
  } catch (e) {}
}
// ---------- bastidores e ficha técnica (Etapa 4) ----------
// Vêm do servidor junto com o filme: d[19] curiosidade de bastidores, d[20] ficha técnica (só no catálogo do assinante).
// Filme já revelado na conta grátis (ingresso, chat) traz só a curiosidade (f.b).
const TL = [['di', 'Direção'], ['ro', 'Roteiro'], ['el', 'Elenco principal'], ['ps', 'Participações'], ['pr', 'Prêmios e indicações'], ['ba', 'Baseado em'], ['cu', 'Curiosidade de produção']];
const pplOf = (f) => [...String(f.di || '').split(/,| e /), ...String(f.el || '').replace(/\([^)]*\)/g, '').split(';')]
  .map((x) => x.replace(/^\s*(animação:.*|vozes.*)$/i, '').trim()).filter((x) => /\S+\s+\S+/.test(x) && x.length <= 40);
let PPL = null, PPL_D = null; // pessoa da ficha (direção/elenco) -> filmes do catálogo: a "filmografia" dentro do Pipoca com Feijão
function people() {
  if (PPL && PPL_D === D) return PPL;
  PPL = new Map(); PPL_D = D;
  D.forEach((d) => { if (d[20]) for (const n of new Set(pplOf(d[20]))) { const k = norm(n); if (!PPL.has(k)) PPL.set(k, { n, ts: [] }); PPL.get(k).ts.push(d[0]); } });
  return PPL;
}
const hasB = (d) => !!(d && (d[19] || (d[20] && typeof d[20] === 'object')));
function bastHTML(t, b, f) {
  let h = b ? `<p>${esc(b)}</p>` : '';
  if (f && typeof f === 'object') {
    const rows = TL.filter(([k]) => f[k]).map(([k, l]) => `<li><strong>${l}</strong> ${esc(f[k])}</li>`).join('');
    if (rows) h += `<h5>🎞️ Ficha técnica</h5><ul class="tec">${rows}</ul>` + (f.cf ? `<p class="tcf">Ficha com confiança ${esc(f.cf)}: alguns dados ainda podem ser revisados.</p>` : '');
    const also = [...new Set(pplOf(f))].map((n) => { const p = people().get(norm(n)); const o = p ? p.ts.filter((x) => x !== t) : [];
      return o.length ? `<li><strong>${esc(n)}</strong> também em ${o.slice(0, 4).map((x) => `<button type="button" class="tfl" data-find="${esc(x)}">${esc(base(x))}</button>`).join(', ')}</li>` : ''; }).join('');
    if (also) h += `<h5>🔗 Também no catálogo</h5><ul class="tec">${also}</ul>`;
  }
  return h ? `<div class="bst" hidden><b>🎬 Bastidores</b>${h}</div>` : '';
}
// "Também no catálogo": tocar num título leva até ele na lista
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-find]'); if (!b || !FULL()) return;
  if (document.body.classList.contains('cmode')) { history.pushState(null, '', location.pathname + location.search); document.body.classList.remove('cmode'); $('cview').hidden = true; }
  tab = 'all'; KEEP.clear(); FILT.forEach((x) => { x.value = ''; }); q.value = base(b.dataset.find); render(); list.scrollIntoView({ block: 'start' });
});
async function loadFavs() {
  try { const L = await fetch('/api/favs').then((r) => r.json()); FAV = new Set(Array.isArray(L) ? L : []); } catch (e) {}
  render();
}

// ---------- catálogo: filtros ----------
const list = $('list'), q = $('q'), selP = $('pais'), selA = $('ano'), selG = $('grp'), selV = $('vis'), selGe = $('gen'), selN = $('nota'), selC = $('cont'), selDu = $('dur'), selS = $('sent'), selPr = $('prem'), selGf = $('feij'), selO = $('orig'), selCi = $('cind'), selOs = $('osc'), selIg = $('insta');
// 14/12/2026 (André): filtro avançado "Baseados em fatos reais" (casos, experimentos e histórias reais que inspiraram o filme).
// Ao incluir um filme baseado em fatos reais no acervo, acrescente o título aqui.
const FATOS = new Set(['The Contestant (2023)', 'Experimenter (2015)', 'Close-Up (1990)', 'A Experiência (2001)', 'A Onda (2008)', 'Gêmeos – Mórbida Semelhança (1988)', 'Te Peguei! (2018)',
  'Valsa com Bashir (2008)', 'Branco Sai, Preto Fica (2014)', 'Os Homens que Encaravam Cabras (2009)', 'Ilha das Flores (1989)',
  'Kumiko, a Caçadora de Tesouros (2014)', 'Histórias de Cozinha (2003)', 'Mary e Max: Uma Amizade Diferente (2009)']);
const CONT = { 'EUA': 'América do Norte', 'Canadá': 'América do Norte', 'México': 'América do Norte', 'Brasil': 'América do Sul', 'Argentina': 'América do Sul', 'Chile': 'América do Sul', 'Uruguai': 'América do Sul', 'Paraguai': 'América do Sul', 'Colômbia': 'América do Sul', 'Peru': 'América do Sul', 'Japão': 'Ásia', 'Coreia do Sul': 'Ásia', 'Hong Kong': 'Ásia', 'China': 'Ásia', 'Índia': 'Ásia', 'Taiwan': 'Ásia', 'Tailândia': 'Ásia', 'Irã': 'Ásia', 'Austrália': 'Oceania', 'Israel': 'Ásia', 'Nova Zelândia': 'Oceania' };
const ctry = (d) => d[5].split(', ');
const conts = (d) => [...new Set(ctry(d).filter((c) => c !== 'Não identificado').map((c) => CONT[c] || 'Europa'))];
const gens = (d) => (d[8] === 'Indefinido' ? [] : d[8].split(', '));
const dec = (y) => (y ? Math.floor(y / 10) * 10 : null);
const durOk = (d, v) => { const m = d[11]; if (!v) return true; if (v === 's') return m == null; if (m == null) return false; if (v === 'c') return m <= 40; if (v === '90') return m > 40 && m <= 90; if (v === '120') return m > 90 && m <= 120; return m > 120; };
const st = (d) => MK[d[0]] || '';
// 11/12/2026 (André): nome no Brasil quando o acervo guarda o título original (public/nomes-br.json, editado pelo Painel).
// A chave do filme continua a mesma (listas, notas e resenhas não mudam); só o nome mostrado muda.
let NB = {};
const base = (t) => (NB[t] || t.replace(/\s*\([^()]*\)\s*$/, '')).trim();
const sameT = (a, b) => norm(a).replace(/[^a-z0-9]/g, '') === norm(b).replace(/[^a-z0-9]/g, '');
const disp = (d) => { const b = base(d[0]), o = d[10] || ''; const parts = [d[4] || '', o && !sameT(b, o) ? o : ''].filter(Boolean); return b + (parts.length ? ' (' + parts.join(' · ') + ')' : ''); };
const durTxt = (d) => { const m = d[11]; if (m == null) return 'Série'; const h = Math.floor(m / 60), mm = m % 60; return h ? h + 'h' + (mm ? ' ' + String(mm).padStart(2, '0') + 'min' : '') : mm + ' min'; };
// 10/12/2026 (refino C2): título + (ano) e, quando existe, o título original numa linha pequena abaixo (antes ia no mesmo parêntese do ano).
const dispH = (d) => { const b = base(d[0]), o = d[10] || ''; return esc(b) + (d[4] ? ` <span class="ty">(${d[4]})</span>` : '') + (o && !sameT(b, o) ? `<span class="tor">${esc(o)}</span>` : ''); };
const meta = (d) => [d[5] === 'Não identificado' ? '' : d[5], d[8] === 'Indefinido' ? '' : d[8], (durTxt(d) === 'Série' && /Série/.test(d[8] || '') ? '' : durTxt(d)).replace(/ /g, '\u00a0'), /* 11/12/2026: não repete "Série" (já está no gênero) */ d[9] != null ? 'IMDb\u00a0' + d[9].toFixed(1).replace('.', ',') : ''].filter(Boolean).join(' · '); // 10/12/2026 (refino C3): "1h 32min" e "IMDb 6,9" não quebram no meio
// ---------- Etapa 4: novidades e adaptações literárias ----------
// d[17] = data de inclusão ('' = acervo inicial, que nunca conta como novidade); d[18] = [tipo, obra, autor] da adaptação confirmada.
const DAY = 864e5, NOVO_DIAS = 21; // mesma janela de functions/_inclusao.js (JANELA_DIAS)
const addedAt = (d) => (d && d[17] ? Date.parse(d[17] + 'T12:00:00-03:00') : NaN);
const isNew = (d) => { const t = addedAt(d), a = Date.now() - t; return t === t && a < NOVO_DIAS * DAY && a >= -DAY; };
const LITP = { romance: 'no romance', novela: 'na novela', conto: 'no conto', contos: 'nos contos', livro: 'no livro', 'não ficção': 'no livro de não ficção', 'memórias': 'no livro de memórias' };
// 14/12/2026 (André): selo dourado nos filmes que venceram o Oscar (troféu genérico, não a estatueta)
const oscHTML = (d) => (d && d[25] === 'v' ? '<span class="osc" title="Venceu o Oscar" aria-label="Venceu o Oscar"><i aria-hidden="true">🏆</i>Oscar</span>' : '') + cnnHTML(d);
// 18/12/2026 (André): emblema de Cannes, cheio para quem ganhou prêmio e contornado para quem concorreu à Palma de Ouro
const cnnHTML = (d) => (d && d[26] === 'v' ? '<span class="cnn" title="Premiado em Cannes" aria-label="Premiado em Cannes"><i aria-hidden="true">🌴</i>Cannes</span>'
  : d && d[26] === 'i' ? '<span class="cnn ci" title="Concorreu à Palma de Ouro em Cannes" aria-label="Concorreu à Palma de Ouro em Cannes"><i aria-hidden="true">🌴</i>Seleção Cannes</span>' : '');
// 18/12/2026 (André): filtro "Premiados" junta Oscar (i, v) e Cannes (ci, cv); "indicados/selecionados" incluem os vencedores
const premOk = (d, o) => (o === 'v' ? d[25] === 'v' : o === 'i' ? !!d[25] : o === 'cv' ? d[26] === 'v' : o === 'ci' ? !!d[26] : true);
const litHTML = (a) => (Array.isArray(a) && a[1] ? `<div class="lit"><span class="tag">📚 Adaptação literária</span>Baseado ${esc(LITP[a[0]] || 'no livro')} <i>${esc(a[1])}</i>, de ${esc(a[2])}</div>` : '');
const nvdHTML = (d) => (isNew(d) ? `<span class="nvd">Novo no catálogo</span>` : '');
// 28/12/2026 (André): o site não mostra mais onde assistir (nem plataforma, nem botão, nem link): a promessa é a descoberta.

const NC = (n) => (ME.admin ? ' (' + n + ')' : ''); // contagens só para o dono
// 14/12/2026 (André): o filtro de país só aparece depois de escolher o continente, e lista só os países dele
function paisOpts() {
  const ct = selC.value, CS = ct ? ct.split('|') : [], cur = selP.value, cnt = {};
  (D.length ? D : gratStubs()).forEach((d) => ctry(d).forEach((c) => { if (c !== 'Não identificado' && (!ct || CS.includes(CONT[c] || 'Europa'))) cnt[c] = (cnt[c] || 0) + 1; }));
  const ks = Object.keys(cnt).sort((x, y) => x.localeCompare(y, 'pt'));
  selP.innerHTML = `<option value="">Todos os países${CS.length === 1 ? ' (' + esc(ct) + ')' : CS.length ? ' (' + CS.length + ' continentes)' : ''}</option>` + (cnt.EUA ? '<option value="!EUA">Fora dos EUA</option>' : '') + ks.map((k) => `<option value="${esc(k)}">${esc(k)}${NC(cnt[k])}</option>`).join('');
  { const keep = ct ? cur.split('|').filter((v) => v && [...selP.options].some((o) => o.value === v)) : []; MVSET(selP, keep, true); } // sem continente, o país volta a todos
  selP.hidden = !ct;
  mcSync();
}
selC.addEventListener('change', paisOpts);
// 14/12/2026 (André): dá para escolher mais de um continente. A caixa de marcar fica numa janelinha; a escolha vai para o
// select escondido #cont como "A|B" (assim limpar filtros, contagem e registro continuam iguais).
const CONTS = ['América do Norte', 'América do Sul', 'Europa', 'Ásia', 'Oceania'];
function mcSync() {
  const CS = selC.value ? selC.value.split('|') : [], b = $('mcBtn'); if (!b) return;
  $('mcTx').textContent = !CS.length ? 'Todos os continentes' : CS.length === 1 ? CS[0] : CS.length + ' continentes';
  b.classList.toggle('on', !!CS.length); b.title = CS.join(', ');
  $('mcPop').querySelectorAll('input').forEach((i) => { i.checked = CS.includes(i.value); });
}
function mcSet(CS) {
  const v = CONTS.filter((c) => CS.includes(c)).join('|');
  if (v && ![...selC.options].some((o) => o.value === v)) { const o = document.createElement('option'); o.value = v; o.textContent = v; selC.append(o); }
  if (selC.value === v) return; selC.value = v; selC.dispatchEvent(new Event('change'));
}
function mcAbre(on) { const p = $('mcPop'); p.hidden = !on; $('mcBtn').setAttribute('aria-expanded', String(on)); }
$('mcBtn').addEventListener('click', (e) => { e.stopPropagation(); mcAbre($('mcPop').hidden); });
$('mcPop').addEventListener('change', () => mcSet([...$('mcPop').querySelectorAll('input:checked')].map((i) => i.value)));
$('mcPop').addEventListener('click', (e) => { e.stopPropagation(); if (e.target.closest('[data-mcok]')) mcAbre(false); if (e.target.closest('[data-mcx]')) { mcSet([]); } });
document.addEventListener('click', () => { const p = $('mcPop'); if (p && !p.hidden) mcAbre(false); });
// 14/12/2026 (André): escolha múltipla nos filtros avançados que não se excluem. O select original fica escondido e guarda
// a escolha como "a|b" (limpar filtros, contagem e registro continuam iguais); um botão abre a janelinha de caixas de marcar.
const MV = (s) => (s.value ? s.value.split('|') : []);
function MVSET(s, vs, quiet) {
  const v = vs.join('|');
  if (v && ![...s.options].some((o) => o.value === v)) { const o = document.createElement('option'); o.value = v; o.textContent = v; o.dataset.mv = '1'; s.append(o); }
  const mud = s.value !== v; s.value = v; mvSync(s); if (mud && !quiet) s.dispatchEvent(new Event('change'));
}
const MVN = { pais: 'países', ano: 'períodos', gen: 'gêneros', dur: 'durações', nota: 'faixas de nota', orig: 'origens', osc: 'prêmios', cind: 'classificações' };
function mvSync(s) {
  const w = s._mv; if (!w) return; const vs = MV(s), opts = [...s.options].filter((o) => !o.dataset.mv);
  const txt = (v) => { const o = opts.find((x) => x.value === v); return o ? o.textContent : v; };
  w.tx.textContent = !vs.length ? txt('') : vs.length === 1 ? txt(vs[0]) : vs.length + ' ' + MVN[s.id];
  w.b.classList.toggle('on', !!vs.length); w.box.hidden = s.hidden;
}
function mvAbre(s) {
  const w = s._mv, vs = MV(s);
  document.querySelectorAll('.mvpop:not([hidden])').forEach((p) => { if (p !== w.pop) p.hidden = true; });
  if (!w.pop.hidden) { w.pop.hidden = true; return; }
  w.pop.innerHTML = [...s.options].filter((o) => o.value && !o.dataset.mv).map((o) => `<label><input type="checkbox" value="${esc(o.value)}"${vs.includes(o.value) ? ' checked' : ''}>${esc(o.textContent)}</label>`).join('')
    + '<div class="mcf"><button type="button" data-mvx>Limpar</button><button type="button" class="ok2" data-mvok>Pronto</button></div>';
  w.pop.hidden = false; const r = w.box.getBoundingClientRect(); w.pop.classList.toggle('dir', r.left + 260 > innerWidth);
}
[selP, selA, selGe, selDu, selN, selO, selOs, selCi].forEach((s) => {
  const box = document.createElement('div'); box.className = 'mcont mvbox';
  box.innerHTML = `<button type="button" class="mcb" aria-haspopup="true"><span></span><i aria-hidden="true">▾</i></button><div class="mcpop mvpop" hidden role="group" aria-label="${esc(s.getAttribute('aria-label') || '')}: escolha uma ou mais opções"></div>`;
  s.before(box); box.append(s); s.hidden = s.hidden; s.classList.add('mvsel');
  s._mv = { box, b: box.querySelector('.mcb'), tx: box.querySelector('.mcb span'), pop: box.querySelector('.mvpop') };
  s._mv.b.addEventListener('click', (e) => { e.stopPropagation(); mvAbre(s); });
  s._mv.pop.addEventListener('click', (e) => { e.stopPropagation(); if (e.target.closest('[data-mvok]')) s._mv.pop.hidden = true; if (e.target.closest('[data-mvx]')) { s._mv.pop.querySelectorAll('input').forEach((i) => { i.checked = false; }); MVSET(s, []); } });
  s._mv.pop.addEventListener('change', () => MVSET(s, [...s._mv.pop.querySelectorAll('input:checked')].map((i) => i.value)));
  new MutationObserver(() => mvSync(s)).observe(s, { attributes: true, attributeFilter: ['hidden'], childList: true });
  mvSync(s);
});
document.addEventListener('click', () => document.querySelectorAll('.mvpop:not([hidden])').forEach((p) => { p.hidden = true; }));
function initFilters() {
  { const cnt = {}; D.forEach((d) => conts(d).forEach((c) => (cnt[c] = (cnt[c] || 0) + 1)));
    const curC = selC.value; selC.innerHTML = '<option value="">Todos os continentes</option>' + (curC ? `<option value="${esc(curC)}">${esc(curC)}</option>` : ''); selC.value = curC;
    $('mcPop').innerHTML = CONTS.filter((k) => cnt[k]).map((k) => `<label><input type="checkbox" value="${k}">${k}${NC(cnt[k])}</label>`).join('') + '<div class="mcf"><button type="button" data-mcx>Limpar</button><button type="button" class="ok2" data-mcok>Pronto</button></div>'; }
  paisOpts();
  { const ds = [...new Set(D.map((d) => dec(d[4])))].filter((x) => x !== null).sort((x, y) => x - y);
    const yrs = [...new Set(D.map((d) => d[4]).filter(Boolean))].sort((x, y) => y - x);
    selA.innerHTML = '<option value="">Todos os anos</option><optgroup label="Década">' + ds.map((x) => `<option value="d${x}">${x < 1950 ? 'Antes de 1950' : x + '–' + (x + 9)}</option>`).join('') + '</optgroup><optgroup label="Ano">' + yrs.map((y) => `<option value="y${y}">${y}</option>`).join('') + '</optgroup>'; }
  { const cnt = {}; D.forEach((d) => gens(d).forEach((g) => (cnt[g] = (cnt[g] || 0) + 1)));
    selGe.innerHTML = '<option value="">Todos os gêneros</option>' + Object.keys(cnt).sort((x, y) => x.localeCompare(y, 'pt')).map((k) => `<option value="${esc(k)}">${esc(k)}${NC(cnt[k])}</option>`).join(''); }
  { const r = D.map((d) => d[9]); const c = (f) => r.filter(f).length;
    const L = { '': 'Todas as notas IMDb' + NC(D.length), '8': 'IMDb 8 ou mais' + NC(c((x) => x != null && x >= 8)), '7': 'IMDb 7 ou mais' + NC(c((x) => x != null && x >= 7)), '6': 'IMDb 6 ou mais' + NC(c((x) => x != null && x >= 6)), '-6': 'IMDb abaixo de 6' + NC(c((x) => x != null && x < 6)), 'none': 'Sem nota' + NC(c((x) => x == null)) };
    for (const o of selN.options) o.textContent = L[o.value]; }
  for (const o of selS.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => (d[12] || '').includes(o.value)).length) : ''); }
  for (const o of selGf.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => gfFaixa(d, o.value)).length) : ''); }
  for (const o of selPr.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => (d[13] || '').includes(o.value)).length) : ''); }
  for (const o of selO.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => (o.value === 'real' ? FATOS.has(d[0]) : d[18])).length) : ''); }
  for (const o of selOs.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => premOk(d, o.value)).length) : ''); }
  for (const o of selIg.options) { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + (o.value ? NC(D.filter((d) => d[29]).length) : ''); }
  for (const o of selV.options) if (o.value === 'novo') { if (!o.dataset.l) o.dataset.l = o.textContent; o.textContent = o.dataset.l + NC(D.filter(isNew).length); }
  { const L = { '': 'Com e sem 18+', sem18: 'Sem filmes 18+', '18': 'Só filmes 18+' };
    for (const o of selCi.options) o.textContent = L[o.value] + NC(D.filter((d) => ciOk(d, o.value)).length);
    if (!CI_SITE) selCi.value = '';
    selCi.hidden = !CI_SITE || (!D.some((d) => ciOf(d)) && !selCi.value); } // sem nenhum filme classificado, o filtro não aparece
  { const L = { '': 'Todas as durações', c: 'Curtas (até 40 min)', '90': 'Até 1h30', '120': 'De 1h30 a 2h', '121': 'Mais de 2h', s: 'Séries' };
    for (const o of selDu.options) o.textContent = L[o.value] + NC(D.filter((d) => durOk(d, o.value)).length); }
}

function ok(d, t) {
  const v = selV.value, x = st(d);
  if (v === 'fav') { if (!FAV.has(d[0])) return false; }
  if (v === 'novo' && !isNew(d)) return false;
  // 14/12/2026 (André): país, anos, gêneros, durações, notas IMDb e origens aceitam mais de uma escolha (vale qualquer uma delas)
  if (selO.value && !MV(selO).some((o) => (o === 'lit' ? d[18] : o === 'real' ? FATOS.has(d[0]) : true))) return false;
  if (selOs.value && !MV(selOs).some((o) => premOk(d, o))) return false; // 14/12/2026 (André): Oscar; 18/12/2026: virou "Premiados", com Cannes
  if (selIg.value && !d[29]) return false; // 01/01/2027 (André): filmes citados nos vídeos do Instagram
  if (tab === 'aval' && !x && !KEEP.has(d[0])) return false;
  if (tab === 'aval' && AVF && x !== AVF && !KEEP.has(d[0])) return false;
  if (tab === 'fav' && !FAV.has(d[0])) return false;
  if (tab === 'lista' && !SV.has(d[0]) && !KEEP.has(d[0])) return false;
  if (tab === 'desc' && !DESC.has(d[0])) return false;
  if (selGe.value && !MV(selGe).some((g) => gens(d).includes(g))) return false;
  if (selDu.value && !MV(selDu).some((u) => durOk(d, u))) return false;
  if (selCi.value && !MV(selCi).some((c) => ciOk(d, c))) return false;
  if (selS.value && !(d[12] || '').includes(selS.value)) return false;
  if (selPr.value && !(d[13] || '').includes(selPr.value)) return false;
  if (selGf.value && !gfFaixa(d, selGf.value)) return false;
  if (selC.value) { const CS = selC.value.split('|'); if (!conts(d).some((c) => CS.includes(c))) return false; } // 14/12/2026: um ou mais continentes
  const r = d[9];
  if (selN.value && !MV(selN).some((nv) => (nv === 'none' ? r == null : r != null && (+nv > 0 ? r >= +nv : r < -nv)))) return false;
  if (v === 'nao' && x) return false;
  if ((v === 'bom' || v === 'ruim') && x !== v) return false;
  if (t && !norm(d[0] + ' ' + (NB[d[0]] || '') + ' ' + (d[10] || '') + ' ' + d[7]).includes(t)) return false;
  if (selP.value && !MV(selP).some((p) => (p === '!EUA' ? !((ctry(d).includes('EUA') && ctry(d).length === 1) || d[5] === 'Não identificado') : ctry(d).includes(p)))) return false;
  if (selA.value && !MV(selA).some((a) => (a[0] === 'd' ? (+a.slice(1) < 1950 ? !!(d[4] && d[4] < 1950) : dec(d[4]) === +a.slice(1)) : a[0] === 'y' ? d[4] === +a.slice(1) : true))) return false;
  return true;
}

const THUMB = '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M7 10v10H4.5A1.5 1.5 0 0 1 3 18.5v-7A1.5 1.5 0 0 1 4.5 10H7zm0 0l3.6-6.3a1.9 1.9 0 0 1 3.5 1.2L13.4 9h5.1a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 17.3 20H7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const STAR = (w) => `<svg class="ic star${w < 20 ? ' sm' : ''}" viewBox="0 0 24 24" width="${w}" height="${w}" aria-hidden="true"><path d="M12 3.2l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.6l-5.3 2.9 1.1-5.9-4.4-4.1 6-.8z" fill="#f2b41f" stroke="#c98a07" stroke-width="1.3" stroke-linejoin="round"/></svg>`;
const TICK = '<svg class="tick" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const LBL = { bom: THUMB.replace('width="20" height="20"', 'width="14" height="14"'), ruim: THUMB.replace('width="20" height="20"', 'width="14" height="14" style="transform:scaleY(-1)"') };

// Grau de Feijão (d[22], 1 a 10): o quanto o filme foge do convencional. Não é nota de qualidade. 0 = ainda não revisado (não aparece).
const GF_TIP = 'Grau de Feijão: o quanto o filme foge do cinema convencional (1 = mais perto do comum, 10 = extremamente inesperado). Não é nota de qualidade.';
// Mascote do feijão: grão vinho em formato de rim, com o "olhinho" claro na curva, olhos grandes e sorriso de lado
const BEAN = '<svg class="bean" viewBox="0 0 40 48" aria-hidden="true"><defs><radialGradient id="bnG" cx="32%" cy="26%" r="80%"><stop offset="0" stop-color="#c7484a"/><stop offset=".5" stop-color="#932328"/><stop offset="1" stop-color="#561015"/></radialGradient><radialGradient id="bnH" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff3df"/><stop offset="1" stop-color="#e7c9a8"/></radialGradient></defs><path d="M19.5 2.5C29.5 2.5 36 9 35.2 16.8c-.4 3.8-3.6 5.6-4.2 8.2-.6 2.7 3.4 5 3.4 10.3C34.4 42.2 28 46 19.6 46 9.8 46 4.2 38.6 4.2 25 4.2 11.2 9.6 2.5 19.5 2.5z" fill="url(#bnG)" stroke="#3d0a0d" stroke-width="1.3" stroke-linejoin="round"/><ellipse cx="30.6" cy="25.2" rx="1.9" ry="4" transform="rotate(8 30.6 25.2)" fill="url(#bnH)" stroke="#5a1014" stroke-width=".8"/><path d="M30.9 22.4v5.6" stroke="#9a5a4a" stroke-width=".7" stroke-linecap="round"/><path d="M10.2 12.5c1.8-4 5-6.2 8.8-6.5" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".38"/><circle cx="9.1" cy="16.6" r="1.2" fill="#fff" opacity=".38"/><path d="M10.4 15.2c1.7-1.5 3.9-1.8 5.8-.8M20.6 13.6c1.9-1.1 4-1 5.6.4" fill="none" stroke="#2b0608" stroke-width="1.5" stroke-linecap="round"/><ellipse cx="13.6" cy="20.4" rx="3.6" ry="3.9" fill="#fff8ec"/><ellipse cx="23.4" cy="19.6" rx="3.6" ry="3.9" fill="#fff8ec"/><circle cx="14.6" cy="21" r="2" fill="#2b0608"/><circle cx="24.4" cy="20.2" r="2" fill="#2b0608"/><circle cx="15.3" cy="20.2" r=".7" fill="#fff"/><circle cx="25.1" cy="19.4" r=".7" fill="#fff"/><ellipse cx="9.8" cy="27" rx="2.6" ry="1.5" fill="#ff7a7a" opacity=".35"/><ellipse cx="26.6" cy="26.2" rx="2.4" ry="1.4" fill="#ff7a7a" opacity=".35"/><path d="M13.8 28.2c3 2.4 7.6 2.4 10.6-.8" fill="none" stroke="#2b0608" stroke-width="1.6" stroke-linecap="round"/><path d="M23.6 26.6l1.6.9" stroke="#2b0608" stroke-width="1.3" stroke-linecap="round"/></svg>';
// Selo do Grau de Feijão: mascote + nota + medidor de 10 grãos (sem texto: o mascote já diz o que é)
const grauHTML = (d) => { const g = +d[22] || 0; if (!(g >= 1 && g <= 10)) return '';
  const lv = g >= 9 ? 'h' : g >= 6 ? 'm' : 'l';
  return `<span class="gf g${lv}" title="${GF_TIP}" aria-label="Grau de Feijão ${g} de 10"><span class="bw">${BEAN}</span><span class="gn"><b>${g}</b>/10</span><span class="gb" aria-hidden="true">${Array.from({ length: 10 }, (_, i) => `<i${i < g ? ' class="on"' : ''}></i>`).join('')}</span></span>`; };
const jaVisto = (d) => !!st(d) && tab === 'all' && !/^(bom|ruim)$/.test(selV.value);
// Vão para o fim da lista: os primeiros resultados são sempre filmes que a pessoa ainda não marcou. O que ela acabou de marcar
// nesta tela (KEEP) fica no lugar, para o card não fugir do dedo; na próxima busca ou filtro, desce.
const noFim = (d) => jaVisto(d) && !KEEP.has(d[0]);
// 29/12/2026 (André): "✨ Você sabia?" também nos cards menores do acervo, como nos 9 da amostra. Usa a curiosidade já conferida e sem spoiler
// (bastidores ou ficha técnica com confiança alta); não entra nos cards com adaptação literária nem quando o texto não cabe na altura padrão.
const mesmoDir = (d) => { const n = d[20] && d[20].di, o = n && D.find((x) => x !== d && x[20] && x[20].di === n); return o ? `É de ${n}, o mesmo diretor de “${base(o[0])}”, também no acervo.` : ''; };
// painel Bastidores do card sem o fato que já está no "Você sabia?"
const bastSem = (d, sab) => { if (!sab) return bastHTML(d[0], d[19], d[20]); const r = d[28] || {}, f = d[20] && typeof d[20] === 'object' ? { ...d[20] } : null;
  if (f) { ['cu', 'pr', 'ba', 'el'].forEach((k) => { if (k in r) f[k] = r[k]; }); if (f.cu === sab) f.cu = ''; } return bastHTML(d[0], 'b' in r ? r.b : d[19] === sab ? '' : d[19], f); };
const sabiaDe = (d) => { if (!FULL()) return !d[18] && (GRT.sabia || {})[d[0]] || ''; if (d[18] && d[18][1]) return ''; const f = d[20] && typeof d[20] === 'object' ? d[20] : {}, c = [d[19], f.cf ? '' : f.cu].filter((x) => typeof x === 'string' && x.length > 24);
  const cabe = 285 - String(d[7] || '').length - (base(d[0]).length > 24 ? 40 : 0) - (d[24] ? 60 : 0) - (String(d[10] || '').length > 22 ? 25 : 0); if (d[27]) return d[27]; return c.find((x) => x.length <= 115 && x.length <= cabe) || c.sort((x, y) => x.length - y.length).find((x) => x.length <= Math.min(cabe, 170)) || (c.length ? '' : mesmoDir(d)); };
var MEDE = false, SF = {}; // letra da sinopse de cada card do acervo (letraCards)
function item(d, muralArg) { const mural = muralArg === true; // mural: o 💬 leva à página do filme (o painel abre só na lista principal)
  const x = st(d), k = esc(d[0]), fav = FAV.has(d[0]);
  const SAVEB = `<button type="button" class="save" data-v="salvar" aria-pressed="${SV.has(d[0])}" aria-label="${SV.has(d[0]) ? 'Salvo na lista. Tocar para remover' : 'Salvar na lista'}">${SV.has(d[0]) ? TICK : 'Salvar'}</button>`;
  const rvo = !mural && RV && RV.t === d[0];
  // 12/12/2026 (André): a cor da premissa invade o card inteiro (faixa e corpo são uma peça só); as cores vão no li
  // 28/12/2026 (André): filme com 👎 aparece em cinza ("Você já viu"); com 👍, o card fica igual e só o botão aparece marcado (29/12) (nas listas de avaliados, salvos e descobertas, normal)
  const jv = jaVisto(d);
  const ps0 = premOf(d), lc1 = PREM[ps0[0] || 'E'][0], lc2 = PREM[ps0[1] || ps0[0] || 'E'][0];
  const sab = sabiaDe(d), n7 = String(d[7] || '').length, fl = Array.isArray(d[18]) ? 14 + String(d[18][1] || '').length + String(d[18][2] || '').length : sab.length, np = n7 + (d[24] ? 55 : 0) + (base(d[0]).length > 28 ? 25 : 0) + (fl > 66 ? 20 : 0), // muito texto = letra um pouco menor, para um card não esticar todos
    sl = (np > 195 ? ' s4' : np > 150 ? ' s3' : np > 122 ? ' s2' : !d[18] && !sab && n7 < 95 ? ' s0' : '') + (fl > 66 || (np > 165 && fl > 50) ? ' fl' : ''), bs = MEDE ? '' : hasB(d) ? bastSem(d, sab) : '', orig = (dispH(d).match(/<span class="tor">.*?<\/span>/) || [''])[0], selos = oscHTML(d), nvd = nvdHTML(d);
  // 29/12/2026 (André): card reorganizado: título, título original, Grau (esquerda) e selos (direita), sinopse maior, ficha, fato numa caixa. Botões como antes (ele não gostou de tudo numa linha), sem o ✏️ de correção
  return `<li class="${x}${rvo ? ' rvopen' : ''}${jv && x !== 'bom' ? ' visto' : ''}${sl} cx" style="--c1:${lc1};--c2:${lc2}${SF[d[0]] ? `;--sf:${SF[d[0]][0]}px${SF[d[0]][1] ? `;--lf:${SF[d[0]][1]}px` : ''}` : ''}">${filmArt(d[0], d[13], d[4], d[14], false, fav)}<div class="t">${dispH(d).replace(/<span class="tor">.*?<\/span>/, '')}${x ? `<span class="st ${x}">${LBL[x]}</span>` : ''}${jv && x !== 'bom' ? '<span class="jv">Você já viu</span>' : ''}</div>${tab === 'desc' && DESC.has(d[0]) && !mural ? `<p class="dorig">${DESC_LBL[DESC.get(d[0]).o] || ''}${DESC.get(d[0]).at ? ' · ' + new Date(DESC.get(d[0]).at).toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' }) : ''}</p>` : ''}${orig || selos || nvd || +d[22] ? `<div class="gfr">${orig}${nvd}${grauHTML(d)}${selos ? `<span class="selos">${selos}</span>` : ''}</div>` : ''}${synOrPrem(d, 'div')}<div class="m">${ciHTML(d)}${esc(meta(d))}</div>${avisoHTML(d)}${litHTML(d[18])}${sab ? `<div class="lit"><span class="tag sab">✨ Você sabia?</span>${esc(sab)}</div>` : ''}${premBtn(d)}${premHTML(d)}${bs}<div class="acts" data-t="${k}"><button type="button" class="ico" data-v="bom" aria-pressed="${x === 'bom'}" aria-label="Gostei">${THUMB}</button><button type="button" class="ico" data-v="ruim" aria-pressed="${x === 'ruim'}" aria-label="Não gostei">${THUMB.replace('aria-hidden="true"', 'aria-hidden="true" style="transform:scaleY(-1)"')}</button>${SAVEB}<i class="brk"></i><i class="brk brk2"></i>${bs ? '<button type="button" class="bsb" data-v="bast" aria-expanded="false" aria-label="Bastidores" title="Bastidores">🎬</button>' : ''}${rvBtn(d[0], mural)}${FULL() || d.qsh ? `<button type="button" class="shb" data-share="${k}" aria-label="Compartilhar este filme" title="Compartilhar este filme">📤</button>` : ''}</div>${rvo ? `<div class="rvx">${rvInner()}</div>` : ''}<p class="pcfsig" aria-hidden="true"><b>Pipoca com Feijão</b> · pipocacomfeijao.com.br</p></li>`; // 13/12/2026 (André): assinatura do site (vai junto em qualquer print)
}

// 13/12/2026 (André): nos cards, segurar o dedo (ou botão direito) não abre o menu de copiar/salvar. Campos de texto seguem normais.
document.addEventListener('contextmenu', (e) => { if (e.target.closest && e.target.closest('#list li, .qcards li') && !e.target.closest('input, textarea')) e.preventDefault(); });
function stats() {
  if (!FULL()) { $('stats').innerHTML = ''; $('sstats').innerHTML = ''; $('avf').hidden = true; $('comuBtn').hidden = true; return; }
  const n = D.filter((d) => st(d)).length, fv = D.filter((d) => FAV.has(d[0])).length;
  // Com filtro ou busca ativos, o card "Todos" mostra quantos filmes correspondem a eles.
  const filt = q.value.trim() || FILT.some((x) => x.value);
  DESC = descMap(); const ndesc = D.filter((d) => DESC.has(d[0])).length;
  const t0 = norm(q.value.trim()), keepTab = tab; tab = 'all'; const nf = filt ? D.filter((d) => ok(d, t0)).length : D.length; tab = keepTab;
  $('stats').innerHTML = `<button type="button" class="stat tab" data-tab="all" aria-pressed="${tab === 'all'}"><b>${ME.admin ? nf : 'Todos'}</b><span>${ME.admin ? (filt ? (nf === 1 ? 'título no filtro' : 'títulos no filtro') : 'títulos') : 'os filmes'}</span></button><button type="button" class="stat tab" data-tab="aval" aria-pressed="${tab === 'aval'}"><b>${n}</b><span>avaliados</span></button><button type="button" class="stat tab" data-tab="lista" aria-pressed="${tab === 'lista'}"><b>${D.filter((d) => SV.has(d[0])).length}</b><span>minha lista</span></button><button type="button" class="stat tab" data-tab="desc" aria-pressed="${tab === 'desc'}"><b>${ndesc}</b><span>descobertas</span></button>`;
  const cb = $('comuBtn'); cb.hidden = false; cb.classList.toggle('on', document.body.classList.contains('cmode')); cb.setAttribute('aria-label', document.body.classList.contains('cmode') && matchMedia('(max-width:899px)').matches ? 'Voltar ao catálogo' : 'Comunidade');
  // Faixa que fica no topo ao rolar: títulos no filtro, avaliados e minha lista
  const nb = D.filter((d) => st(d) === 'bom').length, nr = D.filter((d) => st(d) === 'ruim').length, nl = D.filter((d) => SV.has(d[0])).length;
  $('sstats').innerHTML = `<button type="button" class="sst" data-tab="all" aria-pressed="${tab === 'all'}"><b>${ME.admin ? nf : '🎬'}</b> ${ME.admin ? (filt ? 'no filtro' : 'títulos') : (filt ? 'no filtro' : 'todos')}</button><button type="button" class="sst" data-tab="aval" aria-pressed="${tab === 'aval'}"><b>${n}</b> avaliados</button><button type="button" class="sst" data-tab="lista" aria-pressed="${tab === 'lista'}"><b>${nl}</b> lista</button><button type="button" class="sst" data-tab="desc" aria-pressed="${tab === 'desc'}"><b>${ndesc}</b> descobertas</button>`;
  const avf = $('avf'); avf.hidden = tab !== 'aval';
  avf.innerHTML = `<button type="button" data-avf="" aria-pressed="${AVF === ''}">Todos <b>${n}</b></button><button type="button" data-avf="bom" aria-pressed="${AVF === 'bom'}">👍 Gostei <b>${nb}</b></button><button type="button" data-avf="ruim" aria-pressed="${AVF === 'ruim'}">👎 Não gostei <b>${nr}</b></button>`;
}

// 01/01/2027 (André): "🎥 Instagram › Nos vídeos" mostra TODOS os filmes citados nos vídeos. Os do acervo vêm com o card (functions/_insta.js);
// os que não estão no acervo ficam aqui, só com a ficha simples: não entram em sorteio, chat, Grau de Feijão nem contagem do acervo.
// Vídeo novo: uma linha por filme [título, ano, título original, direção, país, sinopse curta]. Passou a fazer parte do acervo? Sai daqui e vai para o _insta.js.
const CITADOS = [
  ['100 Years', 2115, '', 'Robert Rodriguez', 'EUA', 'Um filme com John Malkovich trancado num cofre até 2115. Quase ninguém vivo hoje vai poder assistir.'],
  ['À Procura da Felicidade', 2006, 'The Pursuit of Happyness', 'Gabriele Muccino', 'EUA', 'Sem dinheiro e sem casa, um pai disputa uma vaga de trabalho enquanto cuida do filho pequeno.'],
  ['A Bela e a Fera', 1991, 'Beauty and the Beast', 'Gary Trousdale e Kirk Wise', 'EUA', 'Uma jovem toma o lugar do pai como prisioneira de uma fera que precisa aprender a amar.'],
  ['A Vida é Bela', 1997, 'La vita è bella', 'Roberto Benigni', 'Itália', 'Num campo de concentração, um pai faz o filho acreditar que tudo não passa de um jogo.'],
  ['Aftersun', 2022, '', 'Charlotte Wells', 'Reino Unido', 'Já adulta, uma mulher revê as férias que passou com o pai e o que não percebeu naqueles dias.'],
  ['Apollo 13', 1995, '', 'Ron Howard', 'EUA', 'Uma explosão a caminho da Lua transforma a missão numa corrida para trazer três astronautas de volta.'],
  ['Barbie', 2023, '', 'Greta Gerwig', 'EUA', 'Barbie sai do seu mundo perfeito para conhecer o nosso, e Ken vai junto sem saber quem é sem ela.'],
  ['Branca de Neve e os Sete Anões', 1937, 'Snow White and the Seven Dwarfs', 'David Hand', 'EUA', 'Perseguida pela rainha, uma princesa se esconde na casa de sete anões.'],
  ['Casablanca', 1942, '', 'Michael Curtiz', 'EUA', 'Na guerra, o dono de um bar reencontra o grande amor, que agora precisa da ajuda dele para fugir.'],
  ['Charlie Says', 2018, '', 'Mary Harron', 'EUA', 'Presas, três seguidoras de Charles Manson começam a encarar o que fizeram em nome dele.'],
  ['Curtindo a Vida Adoidado', 1986, "Ferris Bueller's Day Off", 'John Hughes', 'EUA', 'Um estudante finge estar doente para viver, com os amigos, o melhor dia possível em Chicago.'],
  ['De Volta para o Futuro 2', 1989, 'Back to the Future Part II', 'Robert Zemeckis', 'EUA', 'Marty viaja a 2015, e um almanaque de resultados esportivos bagunça o passado e o presente.'],
  ['Debi & Lóide', 1994, 'Dumb and Dumber', 'Peter Farrelly', 'EUA', 'Dois amigos sem noção cruzam o país para devolver uma maleta a uma desconhecida.'],
  ['Forrest Gump', 1994, '', 'Robert Zemeckis', 'EUA', 'Num banco de praça, um homem simples conta como atravessou décadas da história americana.'],
  ['Jurassic Park', 1993, '', 'Steven Spielberg', 'EUA', 'Um parque com dinossauros de verdade recebe os primeiros convidados, e a segurança falha.'],
  ['Não Olhe para Cima', 2021, "Don't Look Up", 'Adam McKay', 'EUA', 'Dois cientistas tentam avisar que um cometa vai destruir a Terra. Ninguém leva a sério.'],
  ['Nascido para Matar', 1987, 'Full Metal Jacket', 'Stanley Kubrick', 'EUA · Reino Unido', 'Do treinamento brutal ao Vietnã, o que a guerra faz com um grupo de jovens recrutas.'],
  ['O Iluminado', 1980, 'The Shining', 'Stanley Kubrick', 'EUA · Reino Unido', 'Um escritor aceita cuidar de um hotel isolado no inverno e aos poucos ameaça a própria família.'],
  ['O Império Contra-Ataca', 1980, 'The Empire Strikes Back', 'Irvin Kershner', 'EUA', 'Enquanto a Aliança foge do Império, Luke treina com Yoda e vai ao encontro de Darth Vader.'],
  ['O Palhaço', 2011, '', 'Selton Mello', 'Brasil', 'Um palhaço acha que perdeu a graça e deixa o circo do pai para descobrir quem é.'],
  ['O Planeta dos Macacos', 1968, 'Planet of the Apes', 'Franklin J. Schaffner', 'EUA', 'Astronautas caem num planeta em que os macacos mandam e os humanos vivem caçados.'],
  ['O Poderoso Chefão', 1972, 'The Godfather', 'Francis Ford Coppola', 'EUA', 'O filho que queria distância dos negócios da família acaba no comando da máfia.'],
  ['Os Vingadores', 2012, 'The Avengers', 'Joss Whedon', 'EUA', 'Heróis que mal se suportam precisam agir juntos para deter a invasão trazida por Loki.'],
  ['Patch Adams: O Amor É Contagioso', 1998, 'Patch Adams', 'Tom Shadyac', 'EUA', 'Um estudante de medicina leva humor aos pacientes e compra briga com a direção.'],
  ['Psicose', 1960, 'Psycho', 'Alfred Hitchcock', 'EUA', 'Em fuga com dinheiro roubado, uma mulher para num motel à beira da estrada.'],
  ['Rocky: Um Lutador', 1976, 'Rocky', 'John G. Avildsen', 'EUA', 'Um boxeador de bairro recebe a chance improvável de enfrentar o campeão mundial.'],
  ['Tubarão', 1975, 'Jaws', 'Steven Spielberg', 'EUA', 'Um tubarão aterroriza uma cidade de praia que não quer fechar o mar no verão.'],
];
// Só com o filtro do Instagram e, no máximo, a busca: os outros filtros são da curadoria do acervo.
function citadosHTML(t) {
  if (!selIg.value || (FULL() && tab !== 'all') || FILT.some((x) => x !== selIg && x.value)) return '';
  const L = CITADOS.filter((c) => !t || norm(c.join(' ')).includes(t)).sort((a, b) => a[0].localeCompare(b[0], 'pt', { sensitivity: 'base', numeric: true })); if (!L.length) return '';
  return `<section class="cits" aria-labelledby="citT"><h2 id="citT">🎥 Também citados nos vídeos</h2><p class="cith">Participações especiais que ajudaram a contar as nossas histórias.</p><div class="citg" role="list">${L.map((c) => `<article class="cit" role="listitem"><h3>${esc(c[0])} <span>(${c[1]})</span></h3>${c[2] ? `<i>${esc(c[2])}</i>` : ''}<p class="citm">${esc(c[3])} · ${esc(c[4])}</p><p>${esc(c[5])}</p></article>`).join('')}</div></section>`;
}

function render() {
  stats(); showClr();
  if (!FULL()) { list.innerHTML = ''; if (gratOn()) gratRes(); return; }
  const t = norm(q.value.trim());
  const rows = D.filter((d) => ok(d, t)).sort((x, y) => (tab === 'desc' ? (DESC.get(y[0]) || {}).at - (DESC.get(x[0]) || {}).at : 0) || noFim(x) - noFim(y) || x[0].localeCompare(y[0], 'pt', { sensitivity: 'base', numeric: true }));
  const g = selG.value; let groups = [];
  if (g === 'fonte') groups = [['', rows]];
  else if (g === 'cont') { const m = {}; rows.forEach((d) => { const cs = conts(d); (cs.length ? cs : ['Continente não identificado']).forEach((c) => (m[c] = m[c] || []).push(d)); });
    groups = ['América do Norte', 'América do Sul', 'Europa', 'Ásia', 'Oceania', 'Continente não identificado'].filter((k) => m[k]).map((k) => [k, m[k]]); }
  else if (g === 'pais') { const m = {}; rows.forEach((d) => ctry(d).forEach((c) => (m[c] = m[c] || []).push(d)));
    groups = Object.keys(m).sort((x, y) => (x === 'Não identificado' ? 1 : y === 'Não identificado' ? -1 : m[y].length - m[x].length || x.localeCompare(y, 'pt'))).map((k) => [k, m[k]]); }
  else { const m = {}; rows.forEach((d) => { const k = d[4] ? (d[4] < 1950 ? 1900 : dec(d[4])) : '?'; (m[k] = m[k] || []).push(d); });
    groups = Object.keys(m).sort((x, y) => (x === '?' ? 1 : y === '?' ? -1 : y - x)).map((k) => [k === '?' ? 'Ano desconhecido' : k == 1900 ? 'Antes de 1950' : k + '–' + (+k + 9), m[k]]); }
  const nv = D.filter((d) => st(d)).length;
  let html = `<p class="keep">${ME.admin ? rows.length + (rows.length === 1 ? ' título · ' : ' títulos · ') : ''}${ME.admin ? 'você' : 'Você'} avaliou ${nv}. Notas IMDb e durações aproximadas: podem diferir um pouco do site.</p>`;
  // Mural "Recém Adicionados do Mês": só com inclusões reais; cada filme fica 3 semanas (André, 29/12/2026), sem filtro nem busca ativos
  const novos = D.filter(isNew).sort((a, b) => noFim(a) - noFim(b) || addedAt(b) - addedAt(a) || a[0].localeCompare(b[0], 'pt'));
  let mural = '';
  if (tab === 'all' && !(q.value.trim() || FILT.some((x) => x.value))) {
    if (novos.length) mural = `<section class="novos" aria-labelledby="nvT"><h2 id="nvT">🆕 Recém Adicionados do Mês</h2><ul>${novos.slice(0, 6).map((d) => item(d, true)).join('')}</ul>${novos.length > 6 ? `<button type="button" class="nvall" data-novos>Ver todos os ${novos.length} recém-adicionados</button>` : ''}</section>`;
    else if (ME.admin) mural = '<p class="keep">🆕 Mural de novidades escondido: nenhum filme entrou no catálogo nas últimas 3 semanas (datas em functions/_inclusao.js).</p>';
  }
  html = mural + html;
  for (const [name, rs] of groups) { if (!rs.length) continue; html += (name ? `<h2>${esc(name)}${ME.admin ? ` <span class="note">· ${rs.length}</span>` : ''}</h2>` : '') + `<ul style="margin-top:${name ? 0 : 14}px">` + rs.map(item).join('') + '</ul>'; }
  const cits = citadosHTML(t); if (cits) html += cits;
  list.innerHTML = rows.length ? html : cits ? cits : tab === 'lista' && !SV.size ? '<p class="empty">Sua lista está vazia. Toque em Salvar num filme para guardá-lo aqui.</p>' : tab === 'aval' && !nv ? '<p class="empty">Você ainda não avaliou nenhum filme.</p>' : tab === 'desc' && !DESC.size ? '<p class="empty">Suas descobertas aparecem aqui: os filmes que o curador te indicar, os do sorteio e o do seu ingresso da trilha.</p>' : '<p class="empty">Nenhum título com esses filtros. <button type="button" class="clr2" data-clear>Limpar filtros</button>' + (q.value.trim() ? ` <button type="button" class="sgb2" data-sugerir="${esc(q.value.trim())}">Não está no acervo? Sugira</button>` : '') + '</p>';
  acervoAltura();
}

// ---------- 28/12/2026 (André): conta grátis = 1 ingresso + 9 títulos (docs/porta-de-entrada.md) ----------
// O ingresso vem com 👍/👎: no 👎 (já viu ou não combina), a pessoa pode pedir uma nova descoberta (o servidor limita as rodadas).
// Os 9 títulos são fixos, iguais para todos, e vêm do servidor (/api/degusta), no card original, com tudo funcionando.
var GRT = { k: '', films: null, trocas: 1, st: '', n: 0 };
const GRT_K = () => 'pcf:nove:' + (SESSION && SESSION.user ? SESSION.user.id : '');
function gratLoad() {
  const k = GRT_K(); if (GRT.k !== k) { const c = LS.get(k, null); GRT = { k, sabia: c && c.sabia || {}, films: c && c.films || null, filtros: c && c.filtros || null, trocas: c ? c.trocas : 1, st: '', n: 0 }; }
  if (GRT.films) GRT.films.forEach((d) => { d.qsh = true; QSH.set(d[0], d); });
  if (GRT.st) return;
  if (!SESSION || !SESSION.access_token) { READY.then(() => { if (!GRT.st && SESSION && SESSION.access_token) showQuota(); }); return; }
  GRT.st = 'load';
  api('/api/degusta').then(async (r) => { if (!r.ok) throw r.status; const j = await r.json(); if (GRT.k !== k) return; GRT.films = j.films; GRT.filtros = j.filtros; GRT.sabia = j.sabia || {}; GRT.trocas = j.trocas; GRT.st = 'ok'; LS.set(k, { sabia: j.sabia, films: j.films, filtros: j.filtros, trocas: j.trocas }); if (!FULL()) showQuota(); })
    .catch(() => { if (GRT.k !== k) return; if (GRT.n++ < 2) { setTimeout(() => { if (GRT.k === k) { GRT.st = ''; gratLoad(); } }, 900 * GRT.n); return; } GRT.st = 'erro'; if (!FULL()) showQuota(); });
}
// 28/12/2026 (André): os 9 títulos só aparecem filtrando, com TODOS os filtros do site: as 9 premissas em botões (cada
// uma só explica o seu sentido) e a barra ORIGINAL do acervo (#bar: busca, Premissa, Emoção, Grau de Feijão e avançados), que entra na página da conta
// grátis e vale sobre os 9. O que já foi descoberto fica anotado neste aparelho.
const GRV_K = () => GRT_K() + ':abertos';
var GR_CASA = null, GR_OPC = '';
const gratOn = () => !FULL() && !!SESSION && !!(GRT.films && $('grres'));
const gratPrem = (d) => premOf(d)[0] || 'E';
const gratAbertos = () => { const v = new Set(LS.get(GRV_K(), []) || []); return (GRT.films || []).filter((d) => v.has(d[0]) || st(d)); };
// A barra sai da página da conta grátis antes de cada redesenho (senão seria apagada junto) e volta para o lugar dela no modo assinante.
function gratBarraSai() { const b = $('bar'); if (GR_CASA && b && quotaEl.contains(b)) GR_CASA.after(b); document.body.classList.remove('gfilt'); }
function gratBarraEntra() {
  const b = $('bar'), v = $('grbar'); if (!b || !v) return;
  if (!GR_CASA) { GR_CASA = document.createComment('lugar da barra de filtros'); b.before(GR_CASA); }
  if (GR_OPC !== GRT.k && GRT.filtros) { const D0 = D, vals = FILT.map((x) => x.value); D = gratStubs(); try { initFilters(); } finally { D = D0; } FILT.forEach((x, i) => { x.value = vals[i]; if (x._mv) mvSync(x); }); GR_OPC = GRT.k; }
  v.append(b); document.body.classList.add('gfilt');
}
// Linhas vazias só para montar as opções (gêneros, países e anos de todo o acervo; nenhum título vem do servidor).
function gratStubs() {
  const F = GRT.filtros || { g: [], p: [], a: [] }, L = (o) => Object.assign(Array(27).fill(''), { 5: 'Não identificado', 8: 'Indefinido', 9: null, 11: 90 }, o);
  return [...F.g.map((g) => L({ 8: g })), ...F.p.map((c) => L({ 5: c })), ...F.a.map((y) => L({ 4: y }))];
}
// 28/12/2026 (André): tocar na premissa abre SÓ a explicação dela (uma por vez). O filme aparece pelos filtros, que incluem o de premissa.
// 28/12/2026 (André): cada explicação tem um eixo só dela, que não serve para outra premissa: E a hipótese, T o relógio, R o lugar onde
// se está, A o vínculo, I a pessoa por dentro, X a coisa impossível, S quem controla, D o percurso, M o mundo inventado.
const PREMTX = {
  E: ['E se alguém levasse essa hipótese a sério?', 'Tudo nasce de uma pergunta improvável, daquelas de mesa de bar, e o filme passa duas horas respondendo. Dá para resumir a história em uma frase, e essa frase sozinha já deixa qualquer um curioso.', 'começa conversas com “tá, mas imagina se…”'],
  T: ['Que horas são quando ontem vem depois de amanhã?', 'Aqui quem manda é o relógio. Há manhãs que recomeçam, recados que chegam do futuro, cenas contadas de trás para a frente. Para entender o que aconteceu, primeiro você precisa descobrir quando.', 'monta a linha do tempo na cabeça enquanto assiste'],
  R: ['Como saber se você já acordou?', 'A dúvida é sobre onde se está. Pode ser sonho, simulação, delírio ou uma cópia quase perfeita da realidade. A parede que parecia firme cede, e a cada cena você tenta adivinhar em qual camada está pisando.', 'já beliscou o próprio braço só para conferir'],
  A: ['Dá para escolher por quem o coração dispara?', 'No centro está um par que ninguém juntaria: pela idade, pela espécie ou porque um dos dois nem é de carne e osso. O casal é estranho. O ciúme, a saudade e o medo de perder são iguais aos seus.', 'torce pelo romance que a família não aprovaria'],
  I: ['Quem sobra quando a máscara cai?', 'O mistério mora dentro de alguém. É quem veste a vida de outro, acorda em um corpo que não é o seu, encontra um sósia ou mente tanto sobre o próprio nome que passa a acreditar.', 'procura no personagem o que ele esconde até de si mesmo'],
  X: ['O que você faria se a poltrona olhasse de volta?', 'Algo que a natureza não permite entra em cena, com corpo, fome ou vontade própria: um objeto que pensa, uma criatura sem nome, um poder que ninguém pediu. Os vizinhos continuam normais, e são eles que têm de lidar com a visita.', 'quer ver o monstro inteiro, e não só a sombra dele'],
  S: ['Até onde você obedeceria?', 'Alguém criou as regras, trancou a porta e ficou observando. Pode ser um jogo, uma seita, um governo ou um jantar. Conforme a pressão sobe, cada um mostra do que é capaz para continuar ali, ou para escapar.', 'assiste calculando o que faria no lugar deles'],
  D: ['Como é que eu vim parar aqui?', 'É uma história de percurso. Uma coisa puxa a outra, que puxa mais uma, até o personagem se ver a quilômetros da vida que levava no começo. Dispensa magia: bastam o acaso, a teimosia e as companhias erradas.', 'adora casos que começam com “você não vai acreditar no meu dia”'],
  M: ['Que mapa serve para um lugar que não existe?', 'O cenário foi inventado do zero, com bichos, cidades, comidas e costumes próprios. Nada precisa parecer com a sua rua. O prazer é explorar, porque cada canto da tela guarda um detalhe que você nunca viu.', 'pausa a cena só para olhar o fundo'],
};
// 28/12/2026 (André): o Grau de Feijão explicado abaixo das premissas (só explica; o filtro continua na barra). Mesmas faixas do filtro.
const GRAUTX = {
  1: ['Baixo', '1 a 3', 1, 3, 'Fogo baixo', 'Tem um tempero diferente, mas você reconhece a receita: começo, meio e fim no lugar. Bom para ver com quem não topa maluquice.'],
  4: ['Médio', '4 a 6', 4, 6, 'Começou a borbulhar', 'A história parece normal até uma ideia sair do trilho. Você acompanha sem se perder e termina com assunto para a mesa.'],
  7: ['Alto', '7 a 8', 7, 8, 'A tampa tremeu', 'O filme quebra regras que você nem sabia que esperava. Pede curiosidade e costuma deixar uma pergunta: “o que foi que eu acabei de ver?”'],
  9: ['Extremo', '9 a 10', 9, 10, 'Voou feijão no teto', 'Quase nada ali se comporta como um filme comum. É para a noite em que você quer ser pego de surpresa e não faz questão de entender tudo.'],
};
const GRAO = '<svg viewBox="0 0 40 48" aria-hidden="true"><path d="M19.5 2.5C29.5 2.5 36 9 35.2 16.8c-.4 3.8-3.6 5.6-4.2 8.2-.6 2.7 3.4 5 3.4 10.3C34.4 42.2 28 46 19.6 46 9.8 46 4.2 38.6 4.2 25 4.2 11.2 9.6 2.5 19.5 2.5z"/><path class="br" d="M10.2 14c1.8-4.6 5-7 8.8-7.4"/></svg>';
const gratGrauHTML = () => '<section class="grgrau" aria-labelledby="grgT"><h4 id="grgT">E o Grau de Feijão?</h4><p class="grgi">De 1 a 10, o quanto o filme foge do convencional. Não é nota: um 3 pode ser ótimo, e um 9 pode não ser para hoje.</p>'
  + `<div class="grgm" aria-hidden="true">${GRAO.repeat(10)}</div><div class="grgb" role="group" aria-label="Faixas do Grau de Feijão">${Object.keys(GRAUTX).map((k) => `<button type="button" data-gg="${k}" aria-pressed="false"><b>${GRAUTX[k][0]}</b><small>${GRAUTX[k][1]}</small></button>`).join('')}</div><div class="grgt" id="grgt" aria-live="polite"></div></section>`;
function gratGrau(k) {
  GRT.gg = k = GRAUTX[k] ? k : 1; const g = GRAUTX[k];
  quotaEl.querySelectorAll('[data-gg]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.gg === String(k))));
  quotaEl.querySelectorAll('.grgm svg').forEach((s, i) => { s.classList.toggle('on', i < g[3]); s.classList.toggle('fx', i + 1 >= g[2] && i < g[3]); s.style.transitionDelay = i * 28 + 'ms'; });
  const t = $('grgt'); if (t) t.innerHTML = `<b>${esc(g[4])}</b><p>${esc(g[5])}</p>`;
}
function gratExplica(p) {
  const abre = GRT.px !== p; GRT.px = abre ? p : ''; if (abre) track('filtro', 0, 'explica=' + p); gratPremissa(abre);
  const x = abre && $('grpx').firstElementChild; if (!x) return;
  const topo = x.getBoundingClientRect().top; if (topo > innerHeight * 0.55 || topo < 0) try { x.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); } catch (e) {}
}
function gratPremissa(novo) {
  const p = GRT.px, tx = p && PREMTX[p];
  quotaEl.querySelectorAll('.grprem [data-gp]').forEach((b) => { const on = b.dataset.gp === p; b.setAttribute('aria-expanded', String(on)); b.querySelector('small').textContent = on ? 'Fechar' : 'O que significa?'; });
  $('grpx').innerHTML = !tx ? '' : `<article class="grpx${novo ? ' novo' : ''}" style="--c1:${PREM[p][0]}"><div class="grpt"><svg class="grpi" viewBox="0 0 64 64" aria-hidden="true" style="--c:var(--c1)">${ICON[p]}</svg><button type="button" class="grpf" data-gp="${p}" aria-label="Fechar">×</button>`
    + `<p class="grpk">A premissa</p><h4>${esc(PREM[p][1])}</h4><p class="grpq">${esc(tx[0])}</p><p class="grpd">${esc(tx[1])}</p><p class="grps"><b>É para você que</b> ${esc(tx[2])}.</p></div></article>`;
}
// 28/12/2026 (André): de filme em filme. A fita mostra os 9 (o próximo pisca), "Próximo filme" escolhe a premissa seguinte no filtro
// (o card continua vindo só dos filtros) e, depois do 👍/👎, passa sozinho. No 9º, cai no "Descobertas ilimitadas", que acende.
const gratCalmo = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const gratOrdem = () => Object.keys(PREM).filter((p) => (GRT.films || []).some((d) => gratPrem(d) === p));
// Próxima premissa: a seguinte ainda não descoberta; com as 9 abertas, segue a ordem até a última e devolve '' (hora do final).
function gratProx() {
  const O = gratOrdem(), ab = new Set(gratAbertos().map(gratPrem)), i = O.indexOf(selPr.value), giro = [...O.slice(i + 1), ...O.slice(0, i + 1)];
  if (ab.size < O.length) return giro.find((p) => !ab.has(p)) || '';
  if (GRT.ult && (GRT.ult === selPr.value || GRT.ult === '*')) return ''; // acabou de abrir o 9º
  return O[i + 1] || '';
}
const gratProxHTML = (px) => `<button type="button" class="grpx2${px ? '' : ' ult'}${GRT.vai ? ' vai' : ''}" data-gprox style="--c1:${px ? PREM[px][0] : '#ffd76a'};--tv:${GRT.tv || 1900}ms">${px ? `<svg viewBox="0 0 64 64" aria-hidden="true">${ICON[px]}</svg><span><small>Próximo filme</small>${esc(PREM[px][1])}</span>` : '<span><small>Você chegou ao último</small>Suas descobertas continuam</span>'}<i aria-hidden="true">${px ? '→' : '↓'}</i></button>`;
function gratPara() { if (!GRT.vai) return; clearTimeout(GRT.vai); GRT.vai = 0; quotaEl.querySelectorAll('.grpx2.vai').forEach((x) => x.classList.remove('vai')); }
function gratAbre(p) {
  gratPara(); GRT.fimP = ''; KEEP.clear(); q.value = ''; FILT.forEach((x) => { x.value = ''; if (x._mv) mvSync(x); }); paisOpts(); selPr.value = p; render(); track('filtro', 0, 'prem=' + p);
  const x = $('grprog'); try { x.focus({ preventScroll: true }); x.scrollIntoView({ behavior: gratCalmo() ? 'auto' : 'smooth', block: 'start' }); } catch (e) {}
}
function gratSegue() {
  const p = gratProx(); if (p) { gratAbre(p); return; }
  gratPara(); GRT.ult = ''; const x = quotaEl.querySelector('.grfecho'); if (!x) return;
  x.classList.remove('chegou'); void x.offsetWidth; x.classList.add('chegou'); track('degusta', 3);
  try { x.querySelector('.grilim').focus({ preventScroll: true }); x.scrollIntoView({ behavior: gratCalmo() ? 'auto' : 'smooth', block: x.offsetHeight > innerHeight - 40 ? 'end' : 'center' }); } catch (e) {}
}
// 28/12/2026 (André): no último filme a página SEMPRE desce até o "Descobertas ilimitadas", sem precisar tocar. Um toque só recomeça a
// contagem (dá tempo de ler); com uma janela aberta, espera fechar.
function gratDesce(ms = 4500) {
  clearTimeout(GRT.vai); GRT.tv = ms;
  GRT.vai = setTimeout(() => { if (!gratOn() || !quotaEl.querySelector('.grpx2.ult')) { gratPara(); return; } if (document.querySelector('dialog[open]')) { gratDesce(1500); return; } gratSegue(); }, ms);
  const b = quotaEl.querySelector('.grpx2.ult'); if (b) { b.style.setProperty('--tv', ms + 'ms'); b.classList.remove('vai'); void b.offsetWidth; b.classList.add('vai'); }
}
// Depois do voto, um instante para ver o card mudar de cor e segue. Qualquer toque ou rolagem para longe cancela.
function gratVotou(t) {
  if (!gratOn() || !GRT.films.some((d) => d[0] === t)) return;
  if (quotaEl.querySelector('.grpx2.ult')) { gratDesce(1900); return; }
  if (!selPr.value || gratCalmo()) return;
  gratPara(); GRT.tv = 1900; GRT.vai = setTimeout(() => { const b = quotaEl.querySelector('.grpx2'), r = b && b.getBoundingClientRect(), ve = r && r.bottom >= 0 && r.top < innerHeight * 1.5; if (!ve || document.querySelector('dialog[open]')) { gratPara(); return; } gratSegue(); }, 1900);
  const b = quotaEl.querySelector('.grpx2'); if (b) b.classList.add('vai');
}
document.addEventListener('pointerdown', (e) => { if (GRT.vai && quotaEl.querySelector('.grpx2.ult')) { if (!e.target.closest || !e.target.closest('.grpx2')) gratDesce(); } else gratPara(); }, true);
// Mascote e seta somem enquanto o botão "Descobertas ilimitadas" do convite está na tela (cobriam o botão no celular).
var GR_IO = null;
function gratLivre() { if (GR_IO) GR_IO.disconnect(); document.body.classList.remove('grlivre'); const b = quotaEl.querySelector('.grfecho .grilim'); if (!b) return; GR_IO = new IntersectionObserver((E) => document.body.classList.toggle('grlivre', E[E.length - 1].isIntersecting)); GR_IO.observe(b); }
// 29/12/2026 (André): os 9 cards têm o mesmo tamanho: ao passar de um para o outro, nada sai do lugar. Mede os 9 na largura atual e usa a
// altura do maior (faixa do topo e card). O selo "Você já viu" fica na faixa, para não empurrar o texto.
const gratCard = (d) => item(d, true); // o "Você sabia?" vem de sabiaDe
function gratAltura() {
  const R = $('grres'); if (!R || !GRT.films || R.querySelectorAll('.grdoze>li').length !== 1) return;
  const w = R.clientWidth, ch = w + '|' + GRT.films.map((d) => d[0]).join(); if (!w) return;
  if (GRT.alt !== ch) {
    const m = document.createElement('div'); m.className = 'grmede'; m.setAttribute('aria-hidden', 'true'); m.inert = true; m.style.width = w + 'px';
    m.innerHTML = GRT.films.map((d) => `<ul class="qcards grdoze poucos">${gratCard(d)}</ul>`).join('');
    R.append(m); const max = (s) => Math.ceil(Math.max(0, ...[...m.querySelectorAll(s)].map((x) => x.getBoundingClientRect().height)));
    const fa = max('li>.fa'); m.style.setProperty('--gfa', fa + 'px'); R.style.setProperty('--gfa', fa + 'px');
    const L = [...m.querySelectorAll('.grdoze>li')], s1 = m.querySelector('.sy'), lc = s1 && letraCards(L, s1.getBoundingClientRect().width); // mesma regra do acervo: a letra preenche o card
    if (lc) { L.forEach((l, i) => { SF[l.querySelector('.acts').dataset.t] = [lc[1][i]]; l.style.setProperty('--sf', lc[1][i] + 'px'); }); const c = R.querySelector('.grdoze>li'), a = c && SF[c.querySelector('.acts').dataset.t]; if (a) c.style.setProperty('--sf', a[0] + 'px'); }
    R.style.setProperty('--gli', Math.ceil(Math.max(0, ...L.map((l) => l.getBoundingClientRect().height))) + 'px'); m.remove(); GRT.alt = ch;
  }
}
addEventListener('resize', () => { if (gratOn()) gratAltura(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { GRT.alt = ''; if (gratOn()) gratAltura(); });
// Só o resultado e o contador: a busca não perde o cursor enquanto a pessoa digita. No filtro de premissa vale a principal (1 filme para cada).
function gratRes() {
  const F = GRT.films, t0 = norm(q.value.trim()), t = t0.length > 1 ? t0 : '', ativo = !!(t || FILT.some((x) => x.value));
  const L = !ativo ? [] : F.filter((d) => (!selPr.value || selPr.value === gratPrem(d)) && ok(d, t)).sort((a, b) => noFim(a) - noFim(b));
  const v = new Set(LS.get(GRV_K(), []) || []), novos = L.filter((d) => !v.has(d[0]));
  if (novos.length) { novos.forEach((d) => { v.add(d[0]); descAdd(d[0], 'premissa'); }); LS.set(GRV_K(), [...v]); track('degusta', 1); }
  const n = gratAbertos().length; if (novos.length && n >= F.length) GRT.ult = selPr.value || '*';
  const px = gratProx(), fim = n >= F.length, ab = new Set(gratAbertos().map(gratPrem)), cur = L.length === 1 ? gratPrem(L[0]) : '';
  $('grprog').innerHTML = `<div class="grfita" role="group" aria-label="Seus ${F.length} filmes">${gratOrdem().map((p, i) => { const foi = ab.has(p), gostou = F.some((d) => gratPrem(d) === p && st(d) === 'bom');
    return `<button type="button" data-gf="${p}" class="${foi ? 'foi' : ''}${gostou ? ' gostou' : ''}${p === cur ? ' cur' : ''}${!fim && p === px ? ' prox' : ''}" style="--c1:${PREM[p][0]}" aria-label="Filme ${i + 1}, ${esc(PREM[p][1])}: ${foi ? 'descoberto' : 'descobrir'}"${p === cur ? ' aria-current="true"' : ''}><svg viewBox="0 0 64 64" aria-hidden="true">${foi ? ICON[p] : '<text x="32" y="45" text-anchor="middle">?</text>'}</svg></button>`; }).join('')}</div>`
    + `<p><b>${n} de ${F.length} descobertos</b>${fim ? ' · você abriu todos!' : n ? ` · ${F.length - n === 1 ? 'falta 1' : `faltam ${F.length - n}`}` : ''}</p>`;
  quotaEl.querySelectorAll('.grgo').forEach((b) => { b.textContent = fim ? '↻ Rever os 9 filmes' : n ? `▶ Continuar: ${F.length - n === 1 ? 'falta 1 filme' : `faltam ${F.length - n} filmes`}` : '▶ Descobrir o 1º filme'; b.classList.toggle('calmo', fim); });
  const fe = quotaEl.querySelector('.grfecho'); if (fe) { fe.classList.toggle('fim', fim); fe.querySelector('h3').textContent = fim ? 'Quer descobrir de outros jeitos?' : 'O filme certo vai além do gênero'; }
  $('grres').innerHTML = L.length ? `<p class="grsel">${L.length === 1 ? 'Este é o filme' : `Estes são os ${L.length} filmes`} da sua escolha</p><ul class="qcards grdoze${L.length < 3 ? ' poucos' : ''}">${L.map(gratCard).join('')}</ul>${gratProxHTML(px)}`
    : ativo ? '<div class="grvazio"><p>Nenhum dos seus 9 títulos tem essa combinação. Tente tirar um filtro, ou explore o acervo completo.</p><button type="button" class="grilim" data-paywall>✨ Descobertas ilimitadas</button></div>'
      : `<div class="grvazio"><p>${fim ? 'Use os filtros para rever qualquer um dos seus 9 filmes.' : 'Use os filtros acima ou vá direto ao próximo filme.'}</p><button type="button" class="grgo2" data-gprox>${fim ? '↻ Rever os 9 filmes' : `▶ ${n ? 'Próximo' : 'Primeiro'}: ${esc(PREM[px][1])}`}</button></div>`;
  $('grres').insertAdjacentHTML('beforeend', citadosHTML(t));
  gratAltura();
  const chave = L.length && !px ? selPr.value || '*' : ''; if (!chave) GRT.fimP = ''; else if (GRT.fimP !== chave) { GRT.fimP = chave; gratDesce(); }
}
// 29/12/2026 (André): os cards do acervo inteiro também têm o mesmo tamanho. Mede uma vez por largura (só os que podem ser os maiores:
// os de mais texto) e todos usam a altura do maior; a sobra é dividida entre as partes (CSS "cards do acervo com o mesmo tamanho").
var ACV = '';
const acvPeso = (d) => base(d[0]).length * 2.2 + String(d[10] || '').length * .6 + String(d[7] || '').length + String(meta(d)).length + (d[18] ? 60 + String(typeof d[18] === 'string' ? d[18] : JSON.stringify(d[18])).length : sabiaDe(d) ? 40 + sabiaDe(d).length : 0) + (premOf(d).length > 1 ? 45 : 0) + (isNew(d) ? 40 : 0) + (d[24] ? 70 : 0) + (d[25] || d[26] ? 20 : 0);
// 29/12/2026 (André): o card não pode sobrar espaço nem ficar apertado. A altura é a menor em que todos cabem, e em cada card a letra da
// sinopse é a maior que ainda cabe nela (de SFMIN a SFMAX, sempre menor que o título, 19px). Mede os cards uma vez (guardado no aparelho) e calcula as linhas no canvas.
const SFMIN = 14.5, SFMAX = 16.5, SFLH = 1.47; let acvCtx = null;
function letraCards(L, larg) { // L = [li já desenhados]; devolve [altura, letras]
  const X = acvCtx = acvCtx || document.createElement('canvas').getContext('2d'); if (!X) return null;
  const s0 = L.find((l) => l.querySelector('.sy')); if (!s0) return null; X.font = `400 100px ${getComputedStyle(s0.querySelector('.sy')).fontFamily}`;
  const W = new Map(), wl = (p) => { let v = W.get(p); if (v === undefined) W.set(p, v = X.measureText(p).width / 100); return v; }, sp = wl(' ');
  const R = L.map((l) => { const e = l.querySelector('.sy'); return { x: l.querySelector('.lit') ? SFMAX : SFMAX + 1, h: l.getBoundingClientRect().height - (e ? e.getBoundingClientRect().height - 9 : 0), p: e ? (e.textContent.match(/[^\s-]+-?|-/g) || []).map((x, i, a) => [wl(x), i && !/-$/.test(a[i - 1])]) : [] }; });
  const alt = (p, f) => { let n = 1, x = 0; const m = larg / f * .997; for (const [a, b] of p) { const q = x ? x + (b ? sp : 0) + a : a; if (q > m) { n++; x = a; } else x = q; } return p.length ? n * f * SFLH : 0; };
  const T = Math.max(...R.map((r) => r.h + alt(r.p, SFMIN)));
  return [T, R.map((r) => { let f = r.x; while (f > SFMIN && r.h + alt(r.p, f) > T + .5) f -= .25; return f; })];
}
function acervoAltura(refaz) {
  if (!FULL() || !D.length) return; const u = list.querySelector(':scope>ul'), li = u && u.querySelector('li:not(.rvopen)'); if (!li) return;
  const w = li.getBoundingClientRect().width, ch = w + '|' + D.length + '|' + Object.keys(NB).length; if (!w || ACV === ch) return; ACV = ch;
  const usa = (fa, h, sf) => { list.style.setProperty('--afa', fa + 'px'); list.style.setProperty('--ali', h + 'px'); SF = sf;
    list.querySelectorAll(':scope>ul:not(.acvm)>li,.novos>ul>li').forEach((l) => { const a = l.querySelector('.acts'), f = a && SF[a.dataset.t]; if (f) { l.style.setProperty('--sf', f[0] + 'px'); if (f[1]) l.style.setProperty('--lf', f[1] + 'px'); else l.style.removeProperty('--lf'); } }); };
  const k = ch + '|i|' + Math.round(D.reduce((n, d) => n + acvPeso(d), 0)), g = LS.get('pcf:acv', null);
  const ft = !document.fonts || !document.fonts.check || ['.t', '.t .ty', '.fwhy', '.tor', '.sy', '.m', '.lit', '.avp'].every((q) => { const e = u.querySelector('li ' + q); if (!e) return true; const c = getComputedStyle(e); try { return document.fonts.check(`${c.fontStyle} ${c.fontWeight} 16px ${c.fontFamily}`); } catch (x) { return true; } });
  if (g && g.k === k && g.sf && (g.ft || !refaz)) { usa(g.fa, g.h, g.sf); return; } // já medido neste aparelho
  if (!ft && !refaz) { ACV = ''; return; } // a letra do site ainda está carregando: mede uma vez só, quando ela chegar
  SF = {}; const m = document.createElement('ul'); m.className = 'acvm'; m.style.setProperty('--ali', '0px'); m.style.setProperty('--ach', li.querySelector('.acts').getBoundingClientRect().height + 'px'); m.setAttribute('aria-hidden', 'true'); m.inert = true; m.style.gridTemplateColumns = (w - .5) + 'px'; MEDE = true; try { m.innerHTML = D.map((d) => item(d, true).replace(/<svg[^]*?<\/svg>/g, (x) => x.match(/^<svg[^>]*>/)[0] + '</svg>').replace(/(<div class="acts"[^>]*>)[^]*?<\/div>/, '$1</div>')).join(''); } finally { MEDE = false; } // versão leve: sem desenhos, painel nem botões (a altura dos botões é igual em todos)
  list.append(m); const L = [...m.children], H = (l) => l.getBoundingClientRect().height, fa = Math.ceil(Math.max(0, ...L.map((l) => { const e = l.querySelector('.fa'); return e ? H(e) : 0; }))); m.style.setProperty('--afa', fa + 'px');
  const s1 = L[0].querySelector('.sy'), r = s1 && letraCards(L, s1.getBoundingClientRect().width); let h = 0, sf = [];
  if (r) { sf = r[1]; const lf = [], poe = (i) => { L[i].style.setProperty('--sf', sf[i] + 'px'); if (lf[i]) L[i].style.setProperty('--lf', lf[i] + 'px'); else L[i].style.removeProperty('--lf'); }; L.forEach((l, i) => poe(i)); // confere no próprio card: quem passou diminui
    for (let n = 0; n < 6; n++) { const P = L.map(H).map((x, i) => (x > r[0] + 1 && sf[i] > SFMIN ? i : -1)).filter((i) => i >= 0); if (!P.length) break; P.forEach((i) => { sf[i] = Math.max(SFMIN, sf[i] - .5); poe(i); }); }
    for (const [z, y] of [[15.5, 1.03]]) { // ainda sobrou: cresce também a caixa do fato; o resto vira respiro igual entre as partes (CSS)
      const V = L.map(H).map((x, i) => (r[0] - x > 16 ? i : -1)).filter((i) => i >= 0), ant = V.map((i) => [sf[i], lf[i]]); V.forEach((i) => { lf[i] = z; sf[i] = Math.min(17.5, Math.round(sf[i] * y * 4) / 4); poe(i); });
      V.map((i) => H(L[i])).forEach((x, n) => { if (x > r[0] + 1) { [sf[V[n]], lf[V[n]]] = ant[n]; poe(V[n]); } }); }
    sf = sf.map((f, i) => (lf[i] ? [f, lf[i]] : [f])); }
  h = Math.ceil(Math.max(0, ...L.map(H))); const o = {}; L.forEach((l, i) => { if (sf[i]) o[l.querySelector('.acts').dataset.t] = sf[i]; }); m.remove(); usa(fa, h, o); LS.set('pcf:acv', { k, fa, h, sf: o, ft });
}
let acvT = 0; addEventListener('resize', () => { clearTimeout(acvT); acvT = setTimeout(acervoAltura, 120); });
if (document.fonts) { const re = () => { ACV = ''; try { acervoAltura(true); } catch (e) {} }; if (document.fonts.ready) document.fonts.ready.then(re); if (document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', re); } // letra carregada = medir de novo
const gratFiltroHTML = () => `<div class="grprem" role="group" aria-label="O que significa cada premissa">${Object.keys(PREM).map((p) => `<button type="button" data-gp="${p}" aria-expanded="false" aria-controls="grpx" style="--c1:${PREM[p][0]}"><svg viewBox="0 0 64 64" aria-hidden="true" style="--c:var(--c1)">${ICON[p]}</svg><span>${esc(PREM[p][1])}</span><small></small></button>`).join('')}</div>`
  + '<div id="grpx" aria-live="polite"></div>' + gratGrauHTML() + '<p class="grfk">Agora, encontre os seus filmes</p><div id="grbar"></div><div class="grprog" id="grprog" tabindex="-1"></div><div id="grres" aria-live="polite"></div>';
const gratVoto = (f) => { const v = MK[f.t], n = GRT.trocas;
  return `<div class="grvoto" data-t="${esc(f.t)}"><p>${v === 'bom' ? 'Anotado: esse combina com você.' : v === 'ruim' ? 'Anotado: esse não entra mais nas suas indicações.' : n > 0 ? 'Já viu ou não combina com você? Toque no 👎 e a gente busca outro.' : 'Esta é a sua nova descoberta. O que achou?'}</p>`
    + `<div class="grbts"><button type="button" data-gv="bom" aria-pressed="${v === 'bom'}" aria-label="Gostei">👍</button><button type="button" data-gv="ruim" aria-pressed="${v === 'ruim'}" aria-label="Já vi ou não combina">👎</button><button type="button" class="shb" data-share="${esc(f.t)}">📤 Compartilhar</button></div>`
    + (v !== 'ruim' ? '' : n > 0 ? `<div class="grnova"><button type="button" class="grnb" data-gnova>🎟️ Quero uma nova descoberta</button><small>${n === 1 ? 'Você pode trocar uma única vez' : `Restam ${n} novas rodadas`}</small></div>` : '<p class="grfim">Você já usou a sua nova descoberta, mas os 9 títulos continuam abertos.</p>') + '</div>'; };
// 28/12/2026 (André): o diferencial: combinar premissa, emoção e Grau de Feijão, em vez de rótulos frios como "drama" e "comédia".
const GRMIX = '<ul class="grmix">' + [['❄️', 'Chega de rótulos frios', '“Drama” e “comédia” não dizem o que você procura'], ['💡', 'A ideia que te fisga', 'Escolha pela premissa da história'], ['🎭', 'O que você quer sentir', 'De boas risadas a roer as unhas'], ['🫘', 'O quanto topa sair do comum', 'Grau de Feijão, de 1 a 10'], ['🎬', 'Combine tudo e ache o filme certo', 'Entre mais de 500, de mais de 40 países']].map(([i, t, x]) => `<li><i aria-hidden="true">${i}</i><div><b>${t}</b><span>${x}</span></div></li>`).join('') + '</ul>';
// 30/12/2026 (ideia da Thaaty, pedida pelo André): ao terminar os 9, a pessoa só conheceu a premissa e pode achar que o site é só isso.
// O final mostra, em 4 ingressos de uma linha, os outros caminhos (todos do assinante; tocar abre a assinatura).
const GRVIAS = [
  ['#2f6f8f', 'Sortear um filme', 'Você não escolhe nada. O acaso escolhe.', '<g transform="rotate(-10 32 32)"><rect class="fl" x="13" y="13" width="38" height="38" rx="10"/><rect class="ln" x="13" y="13" width="38" height="38" rx="10"/><circle class="ac" cx="23.5" cy="23.5" r="3.8"/><circle class="ac" cx="40.5" cy="23.5" r="3.8"/><circle class="ac" cx="32" cy="32" r="3.8"/><circle class="ac" cx="23.5" cy="40.5" r="3.8"/><circle class="ac" cx="40.5" cy="40.5" r="3.8"/></g>'],
  ['#a93424', 'Sortear pelo meu gosto', 'Uma surpresa a partir do que você já curtiu.', '<circle class="fl" cx="32" cy="32" r="21"/><circle class="ln" cx="32" cy="32" r="21"/><circle class="ac" cx="32" cy="32" r="3.4"/><g class="ln"><circle cx="32" cy="20" r="5"/><circle cx="43.4" cy="28.3" r="5"/><circle cx="39" cy="41.7" r="5"/><circle cx="25" cy="41.7" r="5"/><circle cx="20.6" cy="28.3" r="5"/></g>'],
  ['#3e8a7e', 'Combinar filtros', 'Premissas, Emoções e Graus de Feijão de uma vez.', '<g class="ln"><path d="M12 19h40M12 32h40M12 45h40"/></g><circle class="ac" cx="24" cy="19" r="5.6"/><circle class="ac" cx="42" cy="32" r="5.6"/><circle class="ac" cx="20" cy="45" r="5.6"/>'],
  ['#6c5aa8', 'Consultar o curador', 'Conte o que quer sentir e ele indica.', '<path class="fl" d="M12 15h40a4 4 0 0 1 4 4v20a4 4 0 0 1-4 4H31L20 53V43h-8a4 4 0 0 1-4-4V19a4 4 0 0 1 4-4z"/><path class="ln" d="M12 15h40a4 4 0 0 1 4 4v20a4 4 0 0 1-4 4H31L20 53V43h-8a4 4 0 0 1-4-4V19a4 4 0 0 1 4-4z"/><circle class="ac" cx="21" cy="29" r="3.2"/><circle class="ac" cx="32" cy="29" r="3.2"/><circle class="ac" cx="43" cy="29" r="3.2"/>'],
  // 30/12/2026 (André): bônus = as resenhas dos outros assinantes. Mesmo ingresso, em dourado, com óculos 3D (cinema + ponto de vista)
  ['#e0a526', 'Novas perspectivas', 'Leia as resenhas de outros assinantes e descubra o filme por outros pontos de vista.', '<path class="fl" d="M8 24h48v15a5 5 0 0 1-5 5H40l-5-8h-6l-5 8H13a5 5 0 0 1-5-5z"/><path class="ln" d="M8 24h48v15a5 5 0 0 1-5 5H40l-5-8h-6l-5 8H13a5 5 0 0 1-5-5z"/><rect class="l1" x="14" y="29" width="12" height="9" rx="2"/><rect class="l2" x="38" y="29" width="12" height="9" rx="2"/>'],
];
const GRVIASH = '<div class="grvias"><p class="grvs">Você descobriu os 10 com o quiz e as premissas. Ainda existem 5 caminhos.</p><ul>' + GRVIAS.map(([c, t, x, i], n) => `<li${n === 4 ? ' class="bonus"' : ''} style="--c1:${c};--n:${n}"><button type="button" data-paywall data-via="${n + 1}"><svg viewBox="0 0 64 64" aria-hidden="true">${i}</svg><b>${t}</b><span>${x}</span></button></li>`).join('') + '</ul></div>';
function gratDraw(pend) {
  const lk = QIND_K() + '|' + pend, fs = (LS.get(QIND_K(), null) || []).slice(0, 3 - pend);
  if (fs.length < 3 - pend && SESSION && SESSION.user && QIND_LOAD !== lk) qLoad(lk);
  gratLoad();
  const fol = (document.querySelector('header>.follow') || {}).outerHTML || '', f = fs[0]; fs.forEach(qRow);
  const doze = GRT.films, ul0 = quotaEl.querySelector('.grdoze'), sx = ul0 ? ul0.scrollLeft : 0;
  const LIM = '<button type="button" class="grilim" data-paywall>✨ Descobertas ilimitadas</button>';
  quotaEl.innerHTML = `<section class="mara qind grat" aria-label="Sua conta grátis">${fol.replace('class="follow"', 'class="follow mfol"')}<p class="mk">🎟️ Seu ingresso</p>`
    + `<div class="gring">${f ? tkvTicket(f, 'Meu ingresso') + gratVoto(f) : QIND_DONE === lk ? '<p class="mtkm">Não consegui mostrar seu ingresso agora.</p><button type="button" class="y" data-mrel>Tentar de novo</button>' : '<p class="mtkm">Carregando seu ingresso…</p>'}${LIM}</div>`
    + (fs.length > 1 ? `<p class="mk grsep">Seus outros ingressos</p><div class="groutros">${fs.slice(1).map((x) => tkvTicket(x, 'Meu ingresso')).join('')}</div>` : '') + promoHTML()
    + `<div class="grcab"><h3>Mais 9 títulos para descobrir</h3><p>Pouco conhecidos e escolhidos pela curadoria, 1 de cada premissa. Passe de filme em filme.</p>${doze ? '<button type="button" class="grgo" data-gprox></button><p class="grou">Quer entender uma premissa antes? Toque nela.</p>' : ''}</div>`
    + (doze ? gratFiltroHTML() : GRT.st === 'erro' ? '<p class="mtkm">Os títulos não carregaram agora.</p><button type="button" class="y" data-gre>Tentar de novo</button>' : '<p class="mtkm">Abrindo os 9 títulos…</p>')
    + `<div class="grfecho"><i class="grluz" aria-hidden="true"></i><h3></h3>${GRMIX}${GRVIASH}${LIM}<i class="grluz" aria-hidden="true"></i></div></section>`;
  if (doze) { gratBarraEntra(); gratPremissa(false); gratGrau(GRT.gg); render(); }
  gratLivre();
  const ul = quotaEl.querySelector('.grdoze'); if (ul && sx) ul.scrollLeft = sx;
}
const trRedraw = () => { if (dTrilha.open && TR && TR.ph === 'ticket' && !FULL()) trDraw(); };
async function gratTrocar(b) {
  const f = (LS.get(QIND_K(), null) || [])[0]; if (!f || b.disabled) return; b.disabled = true; b.textContent = '🎟️ Procurando outro…';
  let j = null; try { const r = await api('/api/degusta', { method: 'POST', body: JSON.stringify({ trocar: f.t }) }); j = await r.json().catch(() => null); if (r.status === 429) { GRT.trocas = 0; j = null; showQuota(); trRedraw(); return; } if (!r.ok) j = null; } catch (e) {}
  if (!j || !j.film) { b.disabled = false; b.textContent = 'Não deu agora. Tentar de novo'; return; }
  GRT.trocas = j.trocas; LS.set(GRT_K(), { sabia: GRT.sabia, films: GRT.films, filtros: GRT.filtros, trocas: j.trocas });
  LS.set(QIND_K(), [j.film, ...(LS.get(QIND_K(), []) || []).slice(1)]); descAdd(j.film.t, 'trilha'); track('degusta', 2);
  if (dTrilha.open && TR && TR.ph === 'ticket') { TR.film = j.film; TR.films = [j.film]; }
  showQuota(); trRedraw();
  document.querySelectorAll('.gring .tkv').forEach((x) => x.classList.add('pop-in'));
  const alvo = dTrilha.open ? trBody.querySelector('.gring') : quotaEl.querySelector('.gring'); try { alvo.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) {}
}
document.addEventListener('click', (e) => {
  const v = e.target.closest('[data-gv]'); if (v) { const t = v.closest('.grvoto').dataset.t; rate(t, v.dataset.gv); if (MK[t]) track('trilha_aval', MK[t] === 'bom' ? 1 : 2, t); clearTimeout(TR_CHAMA); showQuota(); trRedraw(); return; }
  const n = e.target.closest('[data-gnova]'); if (n) { gratTrocar(n); return; }
  const gp = e.target.closest('[data-gp]'); if (gp) { gratExplica(gp.dataset.gp); return; }
  const gg = e.target.closest('[data-gg]'); if (gg) { gratGrau(gg.dataset.gg); return; }
  if (e.target.closest('[data-gprox]')) { gratSegue(); return; }
  const gf = e.target.closest('[data-gf]'); if (gf) { gratAbre(gf.dataset.gf); return; }
  if (e.target.closest('[data-gre]')) { GRT.st = ''; GRT.n = 0; showQuota(); }
});

function rate(t, v) {
  KEEP.add(t);
  const nx = MK[t] === v ? '' : v;
  if (nx) MK[t] = nx; else delete MK[t];
  if (nx) track('avaliar', nx === 'bom' ? 1 : 2, t);
  pushState(); render();
  if (nx === 'bom') refNudge(t);
  if (nx) gratVotou(t);
}
// 11/12/2026 (Plano de execução do funil, etapa 5): depois de um 👍, convite discreto para indicar o filme a um amigo.
// Só assinante (é quem tem link de indicação), no máximo 1 vez a cada 3 dias neste aparelho, com o valor real da recompensa.
const NUDGE_DIAS = 3;
async function refNudge(t) {
  if (!FULL() || ME.admin || !SESSION) return;
  const last = Number(LS.get('pcf:refnudge', 0)) || 0;
  if (Date.now() - last < NUDGE_DIAS * 864e5 || $('refNudge')) return;
  const r = await refInfo(); if (!r || !r.link || !r.reward) return;
  LS.set('pcf:refnudge', Date.now());
  const el = document.createElement('div'); el.id = 'refNudge'; el.className = 'rnudge'; el.setAttribute('role', 'status');
  el.innerHTML = `<p><b>Gostou?</b> Indique este achado a um amigo cinéfilo. Se ele assinar pelo seu link, você ganha <b>+${r.reward} créditos</b> no chat.</p><div><button type="button" class="ok" data-share="${esc(t)}">📤 Compartilhar este filme</button><button type="button" class="lnk" data-rnx>Agora não</button></div>`;
  el.addEventListener('click', (e) => { if (e.target.closest('[data-rnx],[data-share]')) setTimeout(() => el.remove(), 0); });
  document.body.appendChild(el); track('indique_convite', 0, t);
  setTimeout(() => el.remove(), 15000);
}
function toggleSave(t, row) {
  if (SV.has(t)) { SV.delete(t); delete SVD[t]; } else { SV.add(t); if (row && !FULL()) SVD[t] = row; track('salvar', 0, t); ppMark('lista'); }
  pushState();
}
list.addEventListener('click', (e) => {
  if (e.target.closest('.rvx')) { if (e.target.closest('[data-rvx]')) { rvClose(); return; } cClick(e, CX_RV); return; }
  const pb = e.target.closest('.prb'); if (pb) { const box = pb.parentElement.querySelector('.prm'); const open = box.hidden; box.hidden = !open; pb.setAttribute('aria-expanded', open); return; }
  const b = e.target.closest('.acts button'); if (!b) return;
  const t = b.parentElement.dataset.t, v = b.dataset.v;
  if (v === 'rv') { rvToggle(t, b.closest('li')); return; }
  if (v === 'bast') { const box = b.closest('li').querySelector('.bst'); const open = box.hidden; box.hidden = !open; b.setAttribute('aria-expanded', open); if (open) track('bastidores', 0, t); return; }
  if (v === 'salvar') { KEEP.add(t); toggleSave(t); render(); return; }
  rate(t, v);
});
const onTab = (e) => { const b = e.target.closest('[data-tab]'); if (!b) return;
  if (b.dataset.tab === 'comu') { location.hash = '#comunidade'; return; }
  if (document.body.classList.contains('cmode')) history.pushState(null, '', location.pathname + location.search), document.body.classList.remove('cmode'), cview.hidden = true;
  if (tab !== b.dataset.tab) AVF = '';
  tab = b.dataset.tab; KEEP.clear(); render(); };
$('stats').addEventListener('click', onTab); $('sstats').addEventListener('click', onTab);
$('avf').addEventListener('click', (e) => { const b = e.target.closest('[data-avf]'); if (!b) return; AVF = b.dataset.avf; KEEP.clear(); render(); });
// Filtros avançados: abre e fecha; mostra quantos estão em uso
const MORE = [selC, selP, selA, selGe, selDu, selCi, selN, selV, selO, selOs, selIg, selG];
function moreCount() { const n = MORE.filter((x) => x !== selG && x.value).length + (selG.value && selG.value !== 'fonte' ? 1 : 0); $('moreN').textContent = n ? n : ''; $('moreN').hidden = !n; }
// 29/12/2026 (André, vídeo): com o painel aberto, rolar para baixo para ver os cards recolhe os filtros para dentro do botão (o número de
// filtros em uso continua nele). Só depois de 48 px de rolagem com a barra já presa no topo, e nunca com um menu de opções aberto.
let FMY = null; const fmoreSet = (open) => { $('fmore').hidden = !open; $('more').setAttribute('aria-expanded', open); FMY = open ? scrollY : null; };
$('more').addEventListener('click', () => fmoreSet($('fmore').hidden));
$('fmore').addEventListener('pointerdown', () => { FMY = scrollY; }); $('fmore').addEventListener('change', () => { FMY = scrollY; });
addEventListener('scroll', () => { if (FMY === null || $('fmore').hidden) return; const y = scrollY;
  if (y < FMY || document.querySelector('.mcpop:not([hidden])') || $('bar').getBoundingClientRect().top > 1) { FMY = y; return; }
  if (y - FMY > 48) fmoreSet(false); }, { passive: true });
// Ao rolar e os cards do topo sumirem, a faixa compacta aparece na barra fixa.
// 09/12/2026: com folga (histerese). Antes, com uma busca que deixava a página quase do tamanho da tela, compactar a barra
// encurtava a página, o navegador subia a rolagem, a barra voltava ao normal, a página crescia... em ciclo: a tela "travava" piscando.
{ const ST = $('stats'), FOLGA = 48; let stuck = false, raf = 0;
  const check = () => { raf = 0; const r = ST.getBoundingClientRect(); const fundo = r.height ? r.bottom : r.top; // posição do fim dos cards em relação ao topo da tela
    const nv = stuck ? fundo < FOLGA : fundo < -FOLGA; // só gruda depois de passar FOLGA px; só solta ao voltar FOLGA px além
    if (nv !== stuck) { stuck = nv; document.body.classList.toggle('stuck', stuck); } };
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(check); }, { passive: true }); addEventListener('resize', check); check(); }
const FILT = [selPr, selS, selGf, selP, selA, selV, selGe, selN, selC, selDu, selCi, selO, selOs, selIg];
function showClr() { $('clr').hidden = !(q.value.trim() || FILT.some((x) => x.value)); moreCount(); }
function clearFilters() { KEEP.clear(); q.value = ''; FILT.forEach((x) => { x.value = ''; if (x._mv) mvSync(x); }); paisOpts(); render(); }
// Busca e filtros (Fase 2 do painel): a busca conta quando a pessoa para de digitar; o filtro, quando escolhe um valor.
let QT = 0;
q.addEventListener('input', () => { KEEP.clear(); render(); clearTimeout(QT); QT = setTimeout(() => { const v = q.value.trim(); if (v.length >= 2) track('busca', 0, v); }, 1500); });
[selPr, selS, selGf, selP, selA, selG, selV, selGe, selN, selC, selDu, selCi, selO, selOs, selIg].forEach((x) => x.addEventListener('change', () => { KEEP.clear(); render(); if (x.value) track('filtro', 0, (x.id || 'filtro') + '=' + x.value); }));
$('clr').addEventListener('click', clearFilters);
list.addEventListener('click', (e) => { if (e.target.closest('[data-clear]')) clearFilters(); if (e.target.closest('[data-novos]')) { selV.value = 'novo'; KEEP.clear(); render(); list.scrollIntoView({ block: 'start' }); } });
// botão de voltar ao topo
const topB = $('totop');
addEventListener('scroll', () => { const on = scrollY > 700; document.body.classList.toggle('totopon', on); if (on && topB.hidden) { topB.hidden = false; requestAnimationFrame(() => topB.classList.add('on')); } else if (!on && !topB.hidden) { topB.classList.remove('on'); topB.hidden = true; } }, { passive: true });
topB.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' }));

// ---------- sorteio ----------
// Assinante: sorteia no acervo completo. Conta grátis: sorteio ILIMITADO de prévias bloqueadas
// (o servidor só manda a categoria temática; título e detalhes nunca chegam ao navegador).
const pickEl = $('pick'), rollB = $('roll'), quotaEl = $('quota');
const SORTEIO_GRATIS = false; // 12/12/2026 (André): sem sorteio de prévias na conta grátis
const rollG = $('rollG'), rgMsg = $('rollGMsg'); let PICKG = LS.get('fdc:pickg', null); // sorteio pelo gosto (tema do card)
let PICK = LS.get('fdc:pick', null); // último sorteio fica até fechar ou sortear de novo
let PREV = LS.get('fdc:prev', null); // última prévia bloqueada da conta grátis
const pl = (n, a, b) => (n === 1 ? a : b);
const PK = () => (ME && ME.picks) || {};
const extraPicks = () => (PK().paid || 0) + (PK().chat_credits || 0); // compradas antes da Etapa 1: valem no chat
const BENEFITS = ['Acesso ao catálogo e às informações completas dos filmes.', 'Atendimento personalizado pelo chat, com 3 créditos todo mês.', 'Bastidores e curiosidades cinematográficas.', 'Possibilidade de salvar filmes na sua lista.', 'Funcionalidades de avaliação.', 'Acesso à comunidade.', 'Publicação de resenhas sobre os filmes do catálogo.', 'HYPAR e reconhecimento pelas suas contribuições.', 'Créditos para o chat ao publicar sua primeira resenha e ao indicar amigos que assinam.'];
const SOON = []; // recompensas e créditos entraram na Etapa 3B (estão em BENEFITS)
// 10/12/2026 (André): mensagem depois das 3 indicações grátis = texto da Ordem de Execução; benefícios antes do preço; CTA "Quero descobrir sem limites".
const PAY_BEN = ['🎲 Descobertas sem limite', '🎬 Catálogo completo', '💬 Chat com o curador', '🧭 Acompanhamento personalizado no seu Perfil Cinematográfico', '✍️ Resenhas com outras perspectivas sobre cada filme']; // 13/12/2026 (André): reforço do perfil e das resenhas
// 11/12/2026 (Plano do funil, 7.3): bônus de 1º dia (+DIA1 créditos para quem assina até 24 h depois da trilha; o servidor
// confere pelo horário real da trilha, functions/_creditos.js REWARDS.DIA1). Aqui só o aviso, pelo horário guardado neste aparelho.
const DIA1 = 0, DIA1_H = 24; // 12/12/2026 (André): bônus de 1º dia desligado (o +5 é o do Anual)
const dia1Ate = () => { if (!DIA1) return 0; const t = Number(LS.get('pcf:trilhaAt', 0)) || 0, ate = t + DIA1_H * 3600e3; return t && !FULL() && Date.now() < ate ? ate : 0; };
const dia1HTML = () => { const ate = dia1Ate(); if (!ate) return ''; const d = new Date(ate), hoje = d.toDateString() === new Date().toDateString(); return `<p class="dia1">⚡ Assinando até ${hoje ? 'hoje' : 'amanhã'} às ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}, você ganha <b>+${DIA1} créditos extras</b> para conversar com o curador.</p>`; };
// semTopo (conclusão da Maratona, que já tem o próprio título): sem a frase "Você já descobriu três filmes…" (12/12/2026, vídeo de teste)
// 13/12/2026 (André): na Maratona completa, a chamada (lead) vem logo acima do botão, sem o parágrafo explicativo
const paywallHTML = (semTopo, lead) => `<div class="fbp">${semTopo ? '' : '<p><b>O que você viu até aqui é só uma amostra. O acervo tem muito mais esperando por você.</b></p>'}${lead ? '' : '<p>Com a assinatura, suas descobertas não têm limite: explore o catálogo completo, converse com nosso curador e encontre seu próximo filme sempre que quiser.</p>'}<ul class="fbben">${PAY_BEN.map((b) => `<li>${esc(b)}</li>`).join('')}</ul>${lead ? `<p class="mprox">${lead}</p>` : ''}<button type="button" class="ok" data-paywall>Quero descobrir sem limites</button><p class="fbpr">Planos a partir de R$ 9,99/mês no Anual (R$ 119,90 por ano, à vista).</p>${dia1HTML()}</div>`;
function showQuota() {
  gratBarraSai();
  quotaEl.classList.remove('fb');
  rollG.hidden = !FULL();
  rollB.hidden = !FULL() && !SORTEIO_GRATIS; const rw = rollB.closest('.rolls'); if (rw) rw.hidden = !FULL() && !SORTEIO_GRATIS;
  if (!FULL() && !SORTEIO_GRATIS) pickEl.hidden = true;
  if (FULL()) { rollB.disabled = false; // 30/12/2026 (André): a validade da assinatura foi para o Meu Perfil
    if (ME.active && !ME.admin && ME.until) quotaEl.innerHTML = (ME.migrar ? '<button type="button" class="qmig" id="qMig"><span class="qmsh" aria-hidden="true"></span><span class="qmi" aria-hidden="true">🔄</span><span class="qmt"><b>Renove sua assinatura</b><small>Sem cobrança agora · leva 1 minuto</small></span><span class="qma" aria-hidden="true">›</span></button>' : '');
    else quotaEl.innerHTML = '';
    if (ME.migrar && $('qMig')) $('qMig').onclick = () => openApoio(false, ME.migrar);
    try { novosDraw(); guiaDraw(); } catch (e) {} quotaEl.hidden = !quotaEl.innerHTML; return; }
  rollB.disabled = false;
  if (!SESSION) { quotaEl.hidden = true; quotaEl.innerHTML = ''; return; } // visitante: só a chamada da trilha
  const P = PK(), pend = P.pend || 0, used = Math.max(0, Math.min(3, P.used || 0) - pend), left = P.left || 0, extra = extraPicks();
  quotaEl.hidden = false; quotaEl.classList.add('fb');
  if (!P.ready) { quotaEl.innerHTML = '<p class="fbh">Carregando seu ingresso…</p><div class="fba"><button type="button" class="y" data-trilha>🎟️ Resgatar meu ingresso</button></div>'; return; }
  const acts = [];
  if (P.trilha_left) acts.push('<button type="button" class="y" data-trilha>🎟️ Resgatar meu ingresso</button>');
  if (extra) acts.push(`<button type="button" class="${P.trilha_left ? 'w' : 'y'}" data-chat>💬 Pedir indicação ao chat</button>`);
  // 12/12/2026 (André, funil da Maratona): a conta grátis da trilha vira a página da Maratona (3 vagas, condução e ferramentas)
  if (P.trilha_done) { gratDraw(pend); return; } // 28/12/2026 (André): 1 ingresso + 9 títulos (docs/porta-de-entrada.md)
  let head;
  if (P.trilha_left) head = '<b>Seu ingresso está esperando.</b> Responda 7 perguntas, descubra o seu filme e abra 9 títulos do acervo para conhecer a curadoria.';
  else head = '';
  const note = (extra ? `<p class="fbn">Você também tem <b>${extra}</b> ${pl(extra, 'indicação comprada', 'indicações compradas')} antes, que ${pl(extra, 'vale', 'valem')} no chat.</p>` : '')
    + (SORTEIO_GRATIS ? '<p class="fbn">🎲 Sortear prévias é ilimitado e não gasta suas indicações.</p>' : '');
  // 11/12/2026 (André): sem mais indicações, os 3 filmes aparecem no formato do card do assinante, lado a lado (no lugar dos canhotos e do "Ver minhas indicações").
  quotaEl.innerHTML = (P.trilha_left || extra) ? `<p class="fbh">${head}</p><div class="fba">${acts.join('')}</div>${note}` : `${used ? qIndHTML() : ''}${paywallHTML()}`;
  if (!P.trilha_left && !extra) { track('limite'); track('paywall', 1); } // acabaram as 3 indicações grátis: o paywall aparece aqui
}
// ---------- 30/12/2026 (André): "Comece por aqui" (antes "Suas 3 primeiras descobertas", 16/12) ----------
// O quiz a pessoa já fez ao criar a conta: a iniciação do assinante são só as 2 etapas seguintes (chat e filtros).
// No servidor nada muda (o quiz continua sendo a vaga 1 de 3); a tela mostra só as vagas 2 e 3, numeradas 01 e 02.
// Quem assinou sem conta (nunca fez o quiz) responde o quiz ao tocar no botão e segue para as 2 etapas.
// A Maratona vira o passo a passo da plataforma para quem acabou de assinar: um botão fica na área do assinante até a
// pessoa concluir (chat → filtros). O progresso fica no servidor (free_picks, igual à Maratona); "Fazer depois" só
// fecha. No fim, os 2 filmes vão para a lista e o convite é conhecer o Meu Perfil Cinematográfico.
const INI = () => FULL() && !!SESSION && !!SESSION.user;
const INI_K = () => QIND_K() + ':ini'; // 'cheio' = recebeu os 3 juntos (não dava para guardar o passo a passo) · 'ok' = concluída e fechada
var INI_OPEN = 0;
const MOFF = () => (INI() ? 1 : 0); // 1ª vaga que aparece na tela (o assinante não vê a do quiz)
const INI_ROT = (i) => `Comece por aqui · ${i} de 2`;
function iniEstado() {
  const P = PK(); if (!P.ready) return '';
  if (LS.get(INI_K(), 0)) return 'feito';
  if (P.trilha_done && P.pend) return 'andamento';
  if (P.trilha_done) return INI_OPEN ? 'fim' : 'feito'; // concluída: o botão some (vale também para quem fez a Maratona antes de assinar)
  return 'novo';
}
// Filme descoberto no chat (i = 1) ou nos filtros (i = 2): vai para a lista e o guia passa para o próximo passo.
var INI_NOTA = '';
function iniGuarda(i) {
  const f = i > 0 ? (LS.get(QIND_K(), null) || [])[i] : null;
  if (f && f.t) { if (!SV.has(f.t)) toggleSave(f.t); INI_NOTA = `${base(f.t)} está na sua lista.`; try { showSaved(); render(); } catch (e) {} }
  if (!PK().pend) track('inicio_fim', 1);
  guiaVer();
}
function guiaVer() {
  INI_OPEN = 0; showQuota(); const g = quotaEl.querySelector('.guia'); if (!g) return;
  try { g.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' }); } catch (e) {}
}
// ---------- 12/12/2026 (André, funil da Maratona + diretrizes visuais): página da conta grátis ----------
// O ingresso é uma MOLDURA de conquista em volta do CARD ORIGINAL do filme: numeração (01 · 02 · 03), origem (QUIZ · CHAT ·
// FILTROS) e estado (Disponível · Em descoberta · Resgatado). Cada etapa usa a ferramenta original do site: o 2º sai no chat
// (Consulte o PCF) e o 3º na barra de filtros (Premissa · Emoção · Grau de Feijão), com um passo a passo no próprio lugar.
const MTOOL = ['Quiz', 'Chat', 'Filtros'];
const MTOOL_I = ['🧩', '💬', '🎛️']; // 12/12/2026: ícone de cada ferramenta no cabeçalho do ingresso
const MSTAT = { disp: 'Disponível', desc: 'Em descoberta', resg: 'Resgatado', bloq: 'Bloqueado' };
const MSTAT_INI = { resg: 'Descoberto', bloq: 'Em seguida' };
var MDESC = -1; // vaga em descoberta enquanto o chat ou os filtros da Maratona estão abertos
const n2 = (i) => '0' + (i + 1);
const MVAZ = ['Encontre pelo Quiz', 'Encontre conversando no Chat', 'Encontre cruzando os Filtros'];
const MBTN = ['Resgatar primeiro ingresso', 'Resgatar segundo ingresso', 'Resgatar terceiro ingresso'];
const MBTN_INI = ['Responder o quiz', 'Conversar com o curador', 'Usar os filtros']; // 16/12/2026: assinante não "resgata ingressos"
// 13/12/2026 (André): o ingresso resgatado no design horizontal (canhoto "Maratona PCF"); abaixo, só as ações do card
function mtkHTML(i, f, st, extra = '') {
  const ic = st === 'resg' ? '✓ ' : st === 'bloq' ? '🔒 ' : st === 'desc' ? '<i class="mdot" aria-hidden="true"></i>' : '';
  const body = f ? `${tkvTicket(f, INI() ? 'Pipoca com Feijão' : 'Maratona Pipoca com Feijão', ' mtkt2')}${(() => { qRow(f); return `<div class="mtka"><button type="button" class="shb" data-share="${esc(f.t)}">📤 Compartilhar</button></div>`; })()}` : // 13/12/2026 (André): embaixo do ingresso, só Compartilhar
 `<div class="mtkv"><span aria-hidden="true">🎟️</span><small>${MVAZ[i]}</small>${extra}</div>`;
  return `<div class="mtk st-${st}" data-i="${i}"><div class="mtkh">${i < MOFF() ? '' : `<b class="mtkn">${n2(i - MOFF())}</b>`}<span class="mtki" aria-hidden="true">${MTOOL_I[i]}</span><span class="mtko">${MTOOL[i].toUpperCase()}</span><span class="mtkst">${ic}${(INI() && MSTAT_INI[st]) || MSTAT[st]}</span></div><div class="mtkb">${body}</div></div>`;
}
// Progressão sempre à vista (no celular fica presa no topo enquanto a pessoa rola os ingressos): 1/3 → 2/3 → 3/3 e o próximo passo.
function mprogHTML(got) {
  const up = got > (LS.get(QIND_K() + ':got', 0) || 0); LS.set(QIND_K() + ':got', got);
  return `<div class="mprog${up ? ' up' : ''}" role="status" aria-label="${INI() ? `${got - 1} de 2 etapas concluídas` : `${got} de 3 ingressos resgatados`}"><b class="mpn"><span>${got - MOFF()}</span>/${3 - MOFF()}</b><ol>${[0, 1, 2].slice(MOFF()).map((i) => `<li class="${i < got ? 'ok' : i === got ? 'cur' : ''}" data-mi="${i}" role="button" tabindex="0" aria-label="${INI() ? 'Ver a etapa' : 'Ver o ingresso'} ${i + 1 - MOFF()}"><i>${i < got ? '✓' : n2(i - MOFF())}</i>${MTOOL[i]}</li>`).join('')}</ol>`
    + (got < 3 ? (MDESC === got ? '<button type="button" class="mpgo" data-ticket>Em descoberta…</button>' : `<button type="button" class="mpgo" data-mvai="${got}">Próximo: ${MTOOL[got]} ›</button>`) : '') + '</div>';
}
// 30/12/2026: a mesma caixa, na linguagem do "Comece por aqui"
const MARA_BOX_INI = {
  2: ['Conte o que você quer assistir e o curador encontra um filme para você.', 'Quanto mais você contar, mais a escolha fica com a sua cara.', 'Começar a conversa'],
  1: ['Agora, encontre um filme do seu jeito.', 'Cruze Premissa, Emoção e Grau de Feijão e escolha um card da seleção que aparecer.', 'Usar os filtros'],
};
const MBOX = (pend) => (INI() ? MARA_BOX_INI : MARA_BOX)[pend];
const MARA_BOX = {
  2: ['Seu primeiro filme já está escolhido. Mas e se você pudesse simplesmente conversar sobre o que está procurando e deixar a gente encontrar o próximo?', 'Descubra uma segunda maneira de encontrar seu filme.', 'Resgatar segundo ingresso'],
  1: ['Agora vamos encontrar um filme do seu jeito.', 'Você já descobriu filmes pelo quiz e pela conversa. Agora, experimente escolher exatamente o que deseja encontrar. Vamos cruzar três características para chegar a uma seleção cinematográfica muito mais precisa.', 'Resgatar terceiro ingresso'],
};
function maraHTML(pend) {
  const got = 3 - pend, fs = (LS.get(QIND_K(), null) || []).slice(0, got);
  // busca de novo sempre que faltar filme para a situação atual da conta (a chave muda com a conta e com os ingressos pendentes)
  const lk = QIND_K() + '|' + pend, logado = !!(SESSION && SESSION.user);
  if (fs.length < got && logado && QIND_LOAD !== lk) qLoad(lk);
  const tk = (i) => {
    const f = fs[i];
    if (i < got) {
      if (f) return mtkHTML(i, f, 'resg');
      return QIND_DONE !== lk ? mtkHTML(i, null, 'resg', '<p class="mtkm">Carregando…</p>') : mtkHTML(i, null, 'resg', '<p class="mtkm">Não consegui mostrar este filme agora.</p><button type="button" class="y" data-mrel>Tentar de novo</button>');
    }
    if (i === MDESC) return mtkHTML(i, null, 'desc');
    // 12/12/2026 (vídeo de teste): com a caixa de condução logo abaixo, a vaga não repete o botão de resgate
    return i === got ? mtkHTML(i, null, 'disp', `<button type="button" class="y mgold" ${B && MDESC < 0 ? 'data-mbox' : got === 0 && INI() ? 'data-ini' : 'data-ticket'}><span class="mgsh" aria-hidden="true"></span>${(INI() ? MBTN_INI : MBTN)[i]}</button>`) : mtkHTML(i, null, 'bloq');
  };
  const B = MBOX(pend), ini = INI();
  const box = B || ini ? '' : promoHTML() + mfimHTML();
  const fol = ini ? '' : (document.querySelector('header>.follow') || {}).outerHTML || ''; // 13/12/2026 (André): "Siga @pipocacomfeijao1" acima do título
  const tit = ini ? `<p class="mk">Comece por aqui${pend ? '<button type="button" class="lnk inimin" data-inimin>Fazer depois</button>' : ''}</p>` : '<p class="mk">🎟️ Maratona Pipoca com Feijão</p>';
  return `<section class="mara qind${pend ? '' : ' mdone'}${ini ? ' maraini' : ''}" aria-label="${ini ? 'Comece por aqui' : 'Maratona Pipoca com Feijão'}">${fol.replace('class="follow"', 'class="follow mfol"')}${tit}${mprogHTML(got)}`
    + `<div class="mtks">${[0, 1, 2].slice(MOFF()).map(tk).join('')}</div><div class="mnav" aria-label="${ini ? 'Navegar entre as etapas' : 'Navegar entre os ingressos'}"><button type="button" class="mnb" data-mgo="-1" aria-label="${ini ? 'Etapa anterior' : 'Ingresso anterior'}">‹</button><span class="mdots">${[0, 1, 2].slice(MOFF()).map((k) => `<i class="${k === MOFF() ? 'on' : ''}" data-mi="${k}"></i>`).join('')}</span><button type="button" class="mnb" data-mgo="1" aria-label="${ini ? 'Próxima etapa' : 'Próximo ingresso'}">›</button></div>${box}</section>`;
}
// 12/12/2026 (crédito de recuperação, functions/_promo.js): quem completou a Maratona e não assinou em 5 dias ganha UMA vez
// 1 crédito para um sorteio personalizado (válido por 7 dias). Aparece aqui, acima da conclusão; depois de usado, fica o filme.
function promoHTML() {
  const P = ME && ME.promo; if (!P) return '';
  if (P.usado) return P.film ? `<div class="mpromo usado" id="mpromo"><p class="mk">🎁 Seu sorteio personalizado</p><ul class="qcards mtkc">${item(qRow(P.film), true)}</ul><p class="mpv">Escolhido a partir dos três filmes da sua Maratona. Para continuar descobrindo, conheça o acervo completo abaixo.</p></div>` : '';
  const d = new Date(P.ate), ate = d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' }) + ' às ' + d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
  if (!LS.get('pcf:promo:visto', 0)) { LS.set('pcf:promo:visto', Date.now()); track('promo', 1); }
  return `<div class="mpromo" id="mpromo"><p class="mk">🎁 Um presente do Pipoca com Feijão</p><h3>Você ganhou 1 crédito para sortear um filme que combina com você!</h3>`
    + '<p>O sorteio é feito a partir dos três filmes da sua Maratona.</p>'
    + `<button type="button" class="y" data-promo>🎲 Sortear meu filme</button><p class="mpv">Válido até ${ate} · um sorteio</p><p class="mpm" id="mpromoMsg" hidden></p></div>`;
}
async function promoSortear(b) {
  if (b.disabled) return; b.disabled = true; b.textContent = '🎲 Sorteando…'; const m = $('mpromoMsg');
  try {
    const r = await api('/api/curador', { method: 'POST', body: JSON.stringify({ promo: 1 }) }); const j = await r.json().catch(() => ({}));
    if (r.ok && j.promo) { ME.promo = j.promo; LS.set('fdc:me', ME); track('promo', 2, j.t); descAdd(j.t, 'gosto'); showQuota(); const el = $('mpromo'); if (el && el.scrollIntoView) el.scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
    if (r.status === 403) { delete ME.promo; showQuota(); return; } // venceu ou já foi usado em outro aparelho
    if (m) { m.textContent = j.msg || 'Não consegui sortear agora. Seu crédito continua guardado: tente de novo.'; m.hidden = false; }
  } catch (e) { if (m) { m.textContent = 'Não consegui sortear agora. Seu crédito continua guardado: tente de novo.'; m.hidden = false; } }
  b.disabled = false; b.textContent = '🎲 Sortear meu filme';
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-via]'); if (b) track('degusta', 3 + Number(b.dataset.via)); });
document.addEventListener('click', (e) => { const b = e.target.closest('[data-promo]'); if (b) { e.preventDefault(); promoSortear(b); } });
// Chegou pelo botão do e-mail: sem login, pede para entrar; logado, registra o clique e mostra o presente.
function promoChegada() {
  const t = LS.get('pcf:promo', 0); if (!t) return;
  if (Date.now() - t > 3 * 864e5) { try { localStorage.removeItem('pcf:promo'); } catch (e) {} return; }
  if (!ME.loggedIn) { if (!dLogin.open) askLogin('promo'); return; }
  try { localStorage.removeItem('pcf:promo'); } catch (e) {}
  api('/api/promo', { method: 'POST', body: JSON.stringify({ acao: 'clique' }) }).catch(() => {});
  setTimeout(() => { const el = $('mpromo'); if (el && el.scrollIntoView) el.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 400);
}
// Conclusão: os 3 ingressos juntos (acima), o selo MARATONA COMPLETA e o convite com o componente comercial que já existe.
// 13/12/2026 (André): até quando o Anual dá o bônus (24 h depois de completar a Maratona; o servidor confere de novo ao assinar).
// Vem do /api/me (anualAte); logo depois de completar, antes do /api/me atualizar, usa a hora da comemoração guardada no aparelho.
const ANUAL_H = 24;
function anualAte() {
  if (FULL()) return 0; const agora = Date.now(), m = ME && ME.anualAte ? Date.parse(ME.anualAte) : 0; if (m > agora) return m;
  return 0;
}
const ateTxt = (ms) => { const d = new Date(ms), hoje = d.toDateString() === new Date().toDateString(); return `${hoje ? 'hoje' : 'amanhã'} às ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`; };
function mfimHTML() {
  const cele = !LS.get(QIND_K() + ':cele', 0); if (cele) LS.set(QIND_K() + ':cele', Date.now());
  return `<div class="mfim2${cele ? ' cele' : ''}"><p class="mstamp" aria-hidden="true"><span>Maratona completa</span></p><h3>Você desbloqueou seu fim de semana sem perder horas caçando o que assistir!</h3>`
    // 13/12/2026 (André): só os textos em vermelho, a oferta e o botão
    + `<div class="fbp"><p class="mprox">Para não perder os próximos que virão…</p><button type="button" class="ok" data-paywall>Quero descobrir sem limites</button></div></div>`;
}
const maraEl = () => quotaEl.querySelector('.mara');
// 12/12/2026 (André): no celular os 3 ingressos ficam lado a lado e dá para ir de um a outro arrastando, pelas setas, pelos pontinhos
// ou tocando em Quiz/Chat/Filtros na barra de progresso.
const mtksEl = () => quotaEl.querySelector('.mtks');
// 12/12/2026 (André): no celular a fila abre no ingresso da vez (o próximo a resgatar; com a Maratona completa, o último).
// Só se mexe quando a etapa muda, para não puxar de volta quem já arrastou.
let M_INI = '', M_FLY = null;
function mInicio(pend) {
  const i = pend ? 3 - pend : 2, k = QIND_K() + '|' + i;
  requestAnimationFrame(() => { const s = mtksEl(); if (!s || s.scrollWidth <= s.clientWidth + 4) return;
    // 14/12/2026 (André, vídeo): enquanto o ingresso recém-resgatado cola na moldura, a fila fica nele (antes, o redesenho
    // depois do chat pulava para a vaga do 3º e a pessoa não via o 2º colar)
    if (M_FLY && Date.now() < M_FLY.ate) { M_INI = k; M_IDX = M_FLY.i; }
    if (M_INI !== k) { M_INI = k; M_IDX = i; const t = mCh(s, i); if (t) s.scrollLeft = t.getBoundingClientRect().left - s.getBoundingClientRect().left + s.scrollLeft; }
    else if (M_IDX != null) { const t = mCh(s, M_IDX); if (t) s.scrollLeft = t.getBoundingClientRect().left - s.getBoundingClientRect().left + s.scrollLeft; }
    M_REND = Date.now();
    const m = s.closest('.mara'); if (m) m.querySelectorAll('.mdots i').forEach((d, k2) => d.classList.toggle('on', k2 + MOFF() === mAtual(s))); });
}
let M_SCROLL = null, M_IDX = null, M_REND = 0; // 13/12/2026: o carrossel lembra o INGRESSO em que a pessoa estava (não o pixel)
const mCh = (s, i) => s.querySelector(`:scope>.mtk[data-i="${i}"]`); // vaga pelo número (na iniciação a 1ª não está na tela)
const mAtual = (s) => { const w = s.children[0] ? s.children[0].getBoundingClientRect().width + 14 : 1; return Math.max(0, Math.min(2 - MOFF(), Math.round(s.scrollLeft / w))) + MOFF(); };
function mIr(i) {
  const s = mtksEl(); const t = s && mCh(s, i); if (!t) return;
  const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (s.scrollWidth > s.clientWidth + 4) s.scrollTo({ left: t.getBoundingClientRect().left - s.getBoundingClientRect().left + s.scrollLeft, behavior: rm ? 'auto' : 'smooth' });
  else if (t.scrollIntoView) t.scrollIntoView({ behavior: rm ? 'auto' : 'smooth', block: 'nearest' });
}
document.addEventListener('click', (e) => { const b = e.target.closest('.mara [data-mgo], .mara [data-mi]'); if (!b) return; const s = mtksEl(); if (!s) return; e.preventDefault(); mIr(b.dataset.mi != null ? +b.dataset.mi : mAtual(s) + +b.dataset.mgo); });
document.addEventListener('scroll', (e) => { const s = e.target; if (!s.classList || !s.classList.contains('mtks')) return; M_SCROLL = s.scrollLeft; const i = mAtual(s); if (Date.now() - M_REND > 400) M_IDX = i; const m = s.closest('.mara'); if (m) m.querySelectorAll('.mdots i').forEach((d, k) => d.classList.toggle('on', k + MOFF() === i)); }, true);
function maraVer() { if (INI()) { guiaVer(); return; } showQuota(); const m = maraEl(); if (m && m.scrollIntoView) m.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
// Próxima etapa: 2º no chat original, 3º nos filtros originais.
function maraProx() { const P = PK(); if (P.pend === 2) mcOpen(); else if (P.pend === 1) mfStart(); else maraVer(); }
// O ingresso recém-resgatado "voa" até a sua vaga (breve; nada com movimento reduzido) e a vaga confirma com um brilho.
// 13/12/2026 (André): a pessoa VÊ o ingresso ser colado na moldura. A página leva até a vaga (vazia, tracejada), espera um
// instante e o card desce sobre a moldura como um adesivo pressionado; o selo vira "Resgatado" e a seta chama para o próximo.
// Com movimento reduzido, o ingresso só aparece no lugar.
function mFly(from, i) {
  if (INI()) { iniGuarda(i); return; } // 30/12/2026: o assinante segue no guia "Comece por aqui", sem a moldura da Maratona
  M_FLY = { i, ate: Date.now() + 3600 }; M_BOX = 0; showQuota();
  const m = maraEl(); if (!m) return;
  const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const t0 = quotaEl.querySelector(`.mtk[data-i="${i}"]`); if (!t0) return;
  const s = mtksEl();
  if (s && s.scrollWidth > s.clientWidth + 4) { s.scrollLeft = t0.getBoundingClientRect().left - s.getBoundingClientRect().left + s.scrollLeft; M_SCROLL = s.scrollLeft; } M_IDX = i;
  if (rm) { t0.scrollIntoView({ block: 'center' }); mChama(i); return; }
  t0.classList.add('mvazio');
  try { t0.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) { t0.scrollIntoView(); }
  setTimeout(() => {
    const t = quotaEl.querySelector(`.mtk[data-i="${i}"]`); if (!t) return;
    t.classList.add('mvazio');
    const fim = () => { t.classList.remove('mvazio'); t.classList.add('mcola'); try { if (navigator.vibrate) navigator.vibrate(25); } catch (e) {}
      setTimeout(() => t.classList.remove('mcola'), 1600); setTimeout(() => mChama(i), 1300); };
    const r = t.getBoundingClientRect(), mm = maraEl();
    if (!t.animate || !mm) { fim(); return; }
    // o ingresso desce de cima da tela, gira um pouco, é pressionado sobre a moldura e fica
    const g = t.cloneNode(true); g.classList.remove('mvazio'); g.classList.add('mghost2'); g.removeAttribute('data-i');
    Object.assign(g.style, { position: 'fixed', left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px', margin: 0, zIndex: 60, pointerEvents: 'none' });
    mm.append(g);
    const alto = -(r.top + r.height * 0.9);
    g.animate([
      { transform: `translateY(${alto}px) rotate(-9deg) scale(1.12)`, filter: 'drop-shadow(0 40px 30px rgba(0,0,0,.55))', offset: 0 },
      { transform: 'translateY(-18px) rotate(-2deg) scale(1.06)', filter: 'drop-shadow(0 30px 24px rgba(0,0,0,.5))', offset: 0.62 },
      { transform: 'translateY(0) rotate(0) scale(.97)', filter: 'drop-shadow(0 3px 4px rgba(0,0,0,.45))', offset: 0.82 },
      { transform: 'none', filter: 'none', offset: 1 }], { duration: 1250, easing: 'cubic-bezier(.3,.7,.3,1)' })
      .finished.then(() => { g.remove(); fim(); }, () => { g.remove(); fim(); });
  }, 1000);
}
// 13/12/2026 (André, vídeo de teste): a caixa que explica o próximo ingresso só abre quando a pessoa toca em "Próximo: …"
// (ou no botão da vaga). Depois de resgatar, o ingresso é colado na moldura e a seta chama para o próximo.
var M_BOX = 0;
// 13/12/2026 (André): a explicação do próximo ingresso aparece no centro da tela, só depois de tocar em "Resgatar … ingresso"
// dentro da moldura. "Próximo: …" no topo leva até a moldura da vez e destaca esse botão.
function mBoxAbre() {
  const B = MBOX(PK().pend); if (!B) { maraProx(); return; }
  mChamaFim(); let d = $('mboxd');
  if (!d) { d = document.createElement('dialog'); d.id = 'mboxd'; d.className = 'md mboxd'; document.body.append(d);
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-mbx]')) d.close(); else if (e.target.closest('[data-ticket]')) { d.close(); maraProx(); } }); }
  const k = 3 - PK().pend; // 14/12/2026 (André): caixa modernizada (selo do ingresso, passos 1·2·3 e botão dourado com brilho)
  d.innerHTML = `<button type="button" class="x" data-mbx aria-label="Fechar">×</button><div class="mbxh"><span class="mbxn">${n2(k - MOFF())}</span><span class="mbxt"><small>${INI() ? INI_ROT(k) : `Ingresso ${n2(k)} de 03`}</small><b>${MTOOL_I[k]} ${MTOOL[k]}</b></span></div>`
    + `<ol class="mbxs" aria-hidden="true">${[0, 1, 2].slice(MOFF()).map((x) => `<li class="${x < k ? 'ok' : x === k ? 'cur' : ''}">${x < k ? '✓' : x + 1 - MOFF()}<span>${MTOOL[x]}</span></li>`).join('')}</ol>`
    + `<p class="mbt"><b>${B[0]}</b></p><p>${B[1]}</p><button type="button" class="y mgold" data-ticket><span class="mgsh" aria-hidden="true"></span>${INI() ? '' : '🎟️ '}${B[2]}</button>`;
  if (!d.open) { try { d.showModal(); } catch (e) { d.setAttribute('open', ''); } }
}
document.addEventListener('click', (e) => { const b = e.target.closest('.mara [data-mvai]'); if (!b) return; e.preventDefault(); mChamaFim(); mIr(+b.dataset.mvai);
  const m = maraEl(); if (m && m.scrollIntoView) m.scrollIntoView({ behavior: 'smooth', block: 'start' });
  setTimeout(() => { const y = quotaEl.querySelector(`.mtk[data-i="${b.dataset.mvai}"] [data-mbox]`); if (y) y.classList.add('mchama'); }, 450); });
document.addEventListener('click', (e) => { const b = e.target.closest('[data-mbox]'); if (!b) return; e.preventDefault(); mBoxAbre(); });
// 14/12/2026 (André): depois do 3º ingresso, a tela desce até a caixa "Maratona completa" e a moldura pisca em amarelo
function mFimDestaque() {
  const b = quotaEl.querySelector('.mfim2'); if (!b) return; const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  try { b.scrollIntoView({ behavior: rm ? 'auto' : 'smooth', block: 'center' }); } catch (e) {}
  b.classList.remove('mpisca'); void b.offsetWidth; b.classList.add('mpisca');
}
function mChamaFim() { quotaEl.querySelectorAll('.mchama').forEach((x) => x.classList.remove('mchama')); }
function mChama(i) {
  const m = maraEl(); if (!m) return;
  if (PK().pend <= 0) { mFimDestaque(); return; }
  // 14/12/2026 (André, vídeo de teste): depois de colar, a fila anda sozinha até a vaga do próximo ingresso e o botão
  // "Resgatar … ingresso" da moldura ganha brilho (antes só a setinha piscava e a pessoa não achava o próximo passo)
  const nx = i + 1, rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (m.querySelector(`.mtk[data-i="${nx}"] .mtkv button`)) {
    M_IDX = nx; M_REND = Date.now(); mIr(nx);
    setTimeout(() => { const y = quotaEl.querySelector(`.mtk[data-i="${nx}"] .mtkv button`); if (!y) return; y.classList.add('mchama');
      try { y.scrollIntoView({ behavior: rm ? 'auto' : 'smooth', block: 'center', inline: 'nearest' }); } catch (e) {} }, rm ? 0 : 520);
    return;
  }
  const s = mtksEl(), nb = m.querySelector('.mnb[data-mgo="1"]');
  const alvo = s && nb && nb.offsetParent && s.scrollWidth > s.clientWidth + 4 ? nb : m.querySelector('.mpgo[data-mvai]');
  if (!alvo) return; alvo.classList.add('mchama');
  if (alvo === nb) { const fim = () => { mChamaFim(); s.removeEventListener('scroll', olha); }; const olha = () => { if (mAtual(s) > i) fim(); }; s.addEventListener('scroll', olha, { passive: true }); }
}
document.addEventListener('click', (e) => { if (e.target.closest('.mara .mnb, .mara [data-mi], .mara [data-mbox], .mara [data-mvai]')) mChamaFim(); });
async function mResg(n, body) {
  const r = await api('/api/trilha', { method: 'POST', body: JSON.stringify({ resgate: n, ...body }) }); const j = await r.json().catch(() => ({}));
  if (j.picks) { ME.picks = j.picks; LS.set('fdc:me', ME); }
  if (r.ok && j.films) { LS.set(QIND_K(), j.films.slice(0, 3)); const nv = j.films.find((f) => f.t === j.novo); if (nv) descAdd(nv.t, 'trilha'); }
  return { r, j };
}

// ---------- 2º ingresso: no chat ORIGINAL (Consulte o PCF), sem IA ----------
// Seção 1: o que a pessoa quer assistir agora (texto ou atalho). Seção 2: uma pergunta para refinar. Depois, o card original
// do filme na moldura 02 · CHAT, com "Resgatar meu ingresso".
var MCHAT = null, WAL_OK = false;
function mcChrome() {
  if (!MCHAT) return;
  $('chBal').textContent = INI() ? INI_ROT(1) : '🎟️ Ingresso 02 · Chat · Em descoberta'; $('chTop').hidden = true; $('chDone').hidden = true; $('chSug').hidden = true;
  $('chPay').hidden = true; $('chBuy').hidden = true; $('chForm').hidden = MCHAT.step !== 0 && MCHAT.step !== 2; const rl = document.querySelector('.chrule'); if (rl) rl.hidden = true;
  chIn.placeholder = 'Ex.: quero algo leve, para dar risada, sem sustos'; $('chSend').disabled = !!MCHAT.busy;
}
const mcChips = (arr) => { chLog.querySelectorAll('.chnext').forEach((x) => x.remove()); const box = document.createElement('div'); box.className = 'chnext';
  box.innerHTML = arr.map(([v, l]) => `<button type="button" data-mc="${esc(v)}">${esc(l)}</button>`).join(''); chLog.append(box); chLog.scrollTop = chLog.scrollHeight; };
function mcOpen() {
  if (!SESSION) { openTrilha(); return; }
  MCHAT = { step: 0 }; MDESC = 1; M_BOX = 0; showQuota(); dChat.classList.add('mchat');
  chLog.innerHTML = ''; $('chMsg').textContent = '';
  chSay('a', INI() ? 'Que bom ter você por aqui! Vamos encontrar um filme conversando?' : 'Que bom ter você por aqui! Vamos encontrar mais um filme para sua maratona?');
  chSay('a', 'Me conta: o que você gostaria de assistir neste momento?');
  mcChips(C2_ATALHOS.map((t) => ['t:' + t, t]));
  mcChrome(); openD(dChat); lockPage(); track('trilha_passo', 3);
  setTimeout(() => chIn.focus({ preventScroll: true }), 60);
}
async function mcLer(txt) {
  if (!MCHAT || MCHAT.busy) return;
  chLog.querySelectorAll('.chnext').forEach((x) => x.remove());
  chSay('u', esc(txt)); MCHAT = { step: 1, txt, busy: true }; mcChrome();
  const w = chSay('a', 'O curador está lendo…', 'w');
  let j = {};
  try { const r = await api('/api/trilha', { method: 'POST', body: JSON.stringify({ resgate: 2, ler: txt }) }); j = await r.json().catch(() => ({})); } catch (e) {}
  await new Promise((ok) => setTimeout(ok, 400));
  if (!MCHAT) return; w.remove(); MCHAT.busy = false; mcChrome();
  const ent = Array.isArray(j.entendi) ? j.entendi : [], f1 = (LS.get(QIND_K(), null) || [])[0] || {}, g = +f1.fe || 0;
  MCHAT.ent = ent; chSay('a', ent.length ? `Entendi: ${esc(ent.join(' · '))}.` : 'Anotado! Vou buscar algo nessa linha.');
  if (j.feijao) { chSay('a', 'Para refinar a busca: quanto tempo você tem para este filme?'); mcChips([['tc', '⏱️ Até 1h30'], ['tm', '🕑 Até 2h'], ['tl', '🌙 Sem pressa']]); return; }
  chSay('a', `Para refinar a busca: ${g ? `seu 1º filme tem Grau de Feijão ${g}. ` : ''}Quanto você quer fugir do convencional desta vez?`);
  mcChips([['f=', '🫘 Na mesma medida'], ['f-', '🥄 Mais perto do convencional'], ['f+', '🌶️ Mais fora do comum']]);
}
// 13/12/2026 (André): a pessoa escreve 3 vezes antes de o ingresso 02 ser revelado: (1) o que quer assistir, (2) o refinamento
// (Grau de Feijão ou tempo) e (3) o que quer evitar ou um filme que amou. Só então o curador escolhe.
const C2_EVITA = ['Nada a evitar', 'Sem sustos', 'Nada muito pesado', 'Nada muito longo'];
async function mcEscolhe(v, label, livre) {
  if (!MCHAT || MCHAT.busy) return;
  chLog.querySelectorAll('.chnext').forEach((x) => x.remove()); chSay('u', esc(label));
  if (MCHAT.step === 1) { // 2ª resposta: guarda o refinamento e faz a 3ª pergunta
    MCHAT.aj = v[0] === 'f' ? { d: v[1] } : { tm: v[1] }; MCHAT.ajL = String(label).replace(/^[^\p{L}]+/u, ''); MCHAT.step = 2; mcChrome();
    await new Promise((ok) => setTimeout(ok, 350)); if (!MCHAT) return;
    chSay('a', 'Anotado! Última pergunta antes de eu escolher: tem algo que você não quer ver de jeito nenhum? Ou um filme que você amou e quer algo na mesma linha?');
    mcChips(C2_EVITA.map((t) => ['e:' + t, t]));
    setTimeout(() => chIn.focus({ preventScroll: true }), 60);
    return;
  }
  if (MCHAT.step !== 2) return;
  const txt3 = livre ? label : (v.startsWith('e:') ? v.slice(2) : label), txt = [MCHAT.txt || '', txt3 === 'Nada a evitar' ? '' : txt3].filter(Boolean).join('. ');
  MCHAT.busy = true; mcChrome();
  // 13/12/2026 (André): o curador devolve o que entendeu da 3ª resposta e resume as três antes de escolher (a indicação soa pessoal)
  { const w0 = chSay('a', 'O curador está lendo…', 'w'); let e3 = [];
    if (txt3 !== 'Nada a evitar') { try { const r = await api('/api/trilha', { method: 'POST', body: JSON.stringify({ resgate: 2, ler: txt3 }) }); const j = await r.json().catch(() => ({})); e3 = Array.isArray(j.entendi) ? j.entendi : []; } catch (e) {} }
    await new Promise((ok) => setTimeout(ok, 350)); if (!MCHAT) return; w0.remove();
    const p1 = (MCHAT.ent && MCHAT.ent.length ? MCHAT.ent.join(' · ') : MCHAT.txt) || '', p3 = txt3 === 'Nada a evitar' ? 'sem restrições' : (e3.length ? e3.join(' · ') : txt3);
    chSay('a', `Então vou buscar: <b>${esc(p1)}</b> · <b>${esc((MCHAT.ajL || '').toLowerCase())}</b> · <b>${esc(p3)}</b>. Deixa comigo.`); }
  const w = chSay('a', 'O curador está escolhendo…', 'w'); const t0 = Date.now();
  let res = null;
  try { res = await mResg(2, { ajuste: { k: 'chat', txt, ...(MCHAT.aj || {}) } }); } catch (e) {}
  if (Date.now() - t0 < 900) await new Promise((ok) => setTimeout(ok, 900 - (Date.now() - t0)));
  if (!MCHAT) return; w.remove(); MCHAT.busy = false;
  if (!res || !res.r.ok || !res.j.films) { chSay('a', 'Não consegui escolher agora. Nada foi gasto: tente de novo.'); mcChips([['e:' + txt3, txt3]]); mcChrome(); return; }
  const fs = res.j.films, f = fs[1] || fs[fs.length - 1]; MCHAT.step = 3; mcChrome();
  track('trilha_resgate', 2, 'chat' + ((MCHAT.aj && (MCHAT.aj.d || MCHAT.aj.tm)) || ''));
  const aj = trAjTxt(f); if (aj) chSay('a', esc(aj));
  chSay('a', `<div class="qind mtkwrap mrev">${mtkHTML(1, f, 'desc')}</div><button type="button" class="ok mres mgold mchama" data-mres="2"><span class="mgsh" aria-hidden="true"></span>${INI() ? 'Guardar e continuar' : '🎟️ Resgatar meu ingresso'}</button>`, 'mfilm');
  mcTela();
}
// 14/12/2026 (André, vídeo de teste): o ingresso aparecia na metade da janela do chat. Agora o chat ocupa a tela inteira do
// celular, mostra o ingresso inteiro (do topo) e, depois de um instante para olhar, desce até "Resgatar meu ingresso".
function mcTela() {
  dChat.classList.add('mfull'); const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  requestAnimationFrame(() => { const t = chLog.querySelector('.mfilm:last-child .mtk'); if (!t) return;
    try { t.scrollIntoView({ block: 'start', behavior: rm ? 'auto' : 'smooth' }); } catch (e) {}
    setTimeout(() => { if (!MCHAT || MCHAT.step !== 3) return; const b = chLog.querySelector('[data-mres]'); if (b && !b.disabled) try { b.scrollIntoView({ block: 'end', behavior: rm ? 'auto' : 'smooth' }); } catch (e) {} }, rm ? 600 : 2200); });
}
// (ligado depois que o módulo inteiro carregou: chLog e dChat são declarados mais abaixo)
setTimeout(() => chLog.addEventListener('click', (e) => {
  const b = e.target.closest('[data-mc],[data-mres]'); if (!b || !MCHAT) return;
  if (b.dataset.mc) { const v = b.dataset.mc; if (v.startsWith('t:')) mcLer(v.slice(2)); else mcEscolhe(v, b.textContent.trim()); return; }
  const fr = b.parentElement.querySelector('.mtk'), rect = fr ? fr.getBoundingClientRect() : null;
  if (fr) fr.classList.add('stamp'); b.disabled = true;
  setTimeout(() => { dChat.close(); mcFim(); mFly(rect, 1); }, 380);
}), 0);
function mcFim() { if (!MCHAT) return; MCHAT = null; MDESC = -1; dChat.classList.remove('mchat', 'mfull'); chLog.innerHTML = ''; $('chTop').hidden = false; chIn.placeholder = 'Ex.: vi Borgman e não paro de pensar nele'; showQuota(); }
setTimeout(() => dChat.addEventListener('close', mcFim), 0);

// ---------- 3º ingresso: na barra de filtros ORIGINAL, com passo a passo no próprio lugar ----------
// Premissa (select #prem) → Emoção (#sent) → Grau de Feijão (#feij). Depois, a seleção em cards originais borrados; a pessoa
// toca um, ele se revela no design original, dentro da moldura 03 · FILTROS, e vai para a Maratona.
var MFIL = null, MF_CASA = null;
const MF_G = { 1: 'b', 4: 'm', 7: 'a', 9: 'x' };
const MF_STEP = [['Premissas', 'Que tipo de história você quer encontrar?', 'Nove famílias de ideias que organizam os filmes pelo conceito central da história.'],
  ['Emoções', 'O que você quer sentir?', 'Doze estados que traduzem a experiência que cada filme proporciona.'],
  ['Grau de Feijão', 'O quanto você quer fugir do convencional?', 'De 1 a 10: do familiar ao completamente fora do convencional.']];
const mfSel = () => [selPr, selS, selGf];
function mfStart() {
  if (!SESSION) { openTrilha(); return; }
  MFIL = { s: 0 }; MDESC = 2; M_BOX = 0; mfSel().forEach((x) => { x.value = ''; }); document.body.classList.add('mfilt'); showQuota();
  // A barra de filtros original sobe para logo abaixo da Maratona enquanto dura o passo a passo (na conta grátis ela fica no fim da página).
  const bar0 = $('bar'); if (!MF_CASA) { MF_CASA = document.createComment('lugar da barra de filtros'); bar0.before(MF_CASA); } document.querySelector('header').after(bar0);
  let r = $('mfres'); if (!r) { r = document.createElement('section'); r.id = 'mfres'; r.className = 'mfres qind'; r.setAttribute('aria-live', 'polite'); } bar0.after(r); r.innerHTML = '';
  track('trilha_passo', 4);
  const bar = $('bar'); const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  try { scrollTo({ top: bar.getBoundingClientRect().top + scrollY - 8, behavior: rm ? 'auto' : 'smooth' }); } catch (e) {}
  setTimeout(mfCoach, rm ? 0 : 450);
}
function mfTip() { let t = $('mftip'); if (!t) { t = document.createElement('div'); t.id = 'mftip'; t.className = 'mftip'; t.setAttribute('role', 'dialog'); t.setAttribute('aria-live', 'polite'); document.body.append(t); } return t; }
function mfPlace() {
  const t = $('mftip'); if (!t || !MFIL) return;
  const el = MFIL.s < 3 ? mfSel()[MFIL.s] : document.querySelector('.fkey'); if (!el) return;
  // 14/12/2026 (André, vídeo de teste): a caixa ficava parada em Premissa (larga demais no celular). Agora é mais estreita,
  // centrada no filtro da vez (Premissa → Emoção → Grau de Feijão), desliza de um para o outro e a setinha aponta para ele.
  const r = el.getBoundingClientRect(), w = Math.min(MFIL.s < 3 ? 262 : 320, innerWidth - 24), cx = r.left + r.width / 2;
  const x = Math.max(12, Math.min(cx - w / 2, innerWidth - w - 12));
  t.style.width = w + 'px'; t.style.left = x + 'px'; t.style.setProperty('--ax', Math.max(18, Math.min(cx - x, w - 18)) + 'px');
  const h = t.offsetHeight || 220; let y = r.bottom + 14, cima = false; if (y + h > innerHeight - 8 && r.top - h - 14 > 8) { y = r.top - h - 14; cima = true; }
  t.classList.toggle('cima', cima); t.style.top = Math.max(8, Math.min(y, innerHeight - h - 8)) + 'px';
}
function mfCoach() {
  if (!MFIL) return;
  document.querySelectorAll('.mfspot').forEach((x) => x.classList.remove('mfspot'));
  const t = mfTip(), dots = `<ol class="mfdots">${['Premissa', 'Emoção', 'Grau'].map((l, i) => `<li class="${i < MFIL.s ? 'ok' : i === MFIL.s ? 'cur' : ''}"><i>${i < MFIL.s ? '✓' : i + 1}</i>${l}</li>`).join('')}</ol>`;
  if (MFIL.s < 3) {
    const el = mfSel()[MFIL.s], [k, q, d] = MF_STEP[MFIL.s]; el.classList.add('mfspot');
    t.innerHTML = `<p class="mfk">${INI() ? INI_ROT(2) : 'Ingresso 03 · Filtros'}</p>${dots}<b>${k}</b><p>${q}</p><small>${d}</small><p class="mfh">Escolha no filtro destacado ↑</p><button type="button" class="lnk" data-mfx>Sair do passo a passo</button>`;
  } else {
    document.querySelector('.fkey').classList.add('mfspot');
    const L = [selPr.options[selPr.selectedIndex].text, selS.options[selS.selectedIndex].text, selGf.options[selGf.selectedIndex].text];
    t.innerHTML = `<p class="mfk">${INI() ? INI_ROT(2) : 'Ingresso 03 · Filtros'}</p>${dots}<b>Encontramos o caminho da sua próxima descoberta.</b><p>Com suas escolhas, preparamos uma seleção de filmes que combinam com o que você procura.</p><small>${L.map(esc).join(' · ')}</small><button type="button" class="ok mgold" data-mfsel><span class="mgsh" aria-hidden="true"></span>Mostrar minha seleção</button><p class="mfh" data-mferr></p><button type="button" class="lnk" data-mfx>Sair do passo a passo</button>`;
  }
  const novo = !t.style.left; if (novo) { t.classList.remove('in'); void t.offsetWidth; t.classList.add('in'); } else { t.classList.remove('troca'); void t.offsetWidth; t.classList.add('troca'); } mfPlace();
}
function mfChange(e) {
  if (!MFIL || MFIL.s > 3) return;
  const i = mfSel().indexOf(e.target); if (i < 0) return;
  const v = mfSel().map((x) => x.value);
  MFIL.p = v[0]; MFIL.e = v[1]; MFIL.g = MF_G[v[2]] || '';
  const s = !MFIL.p ? 0 : !MFIL.e ? 1 : !MFIL.g ? 2 : 3;
  if (s !== MFIL.s) { MFIL.s = s; mfCoach(); }
}
mfSel().forEach((x) => x.addEventListener('change', mfChange));
addEventListener('resize', mfPlace); addEventListener('scroll', mfPlace, { passive: true });
function mfSair() {
  MFIL = null; MDESC = -1; document.body.classList.remove('mfilt'); document.querySelectorAll('.mfspot').forEach((x) => x.classList.remove('mfspot'));
  const t = $('mftip'); if (t) t.remove(); const r = $('mfres'); if (r) r.innerHTML = ''; mfSel().forEach((x) => { x.value = ''; });
  if (MF_CASA && MF_CASA.parentNode) MF_CASA.parentNode.insertBefore($('bar'), MF_CASA);
  showQuota();
}
// Card original "em segredo": mesma estrutura do card do acervo, com a premissa escolhida e o resto borrado até a escolha.
// 12/12/2026 (vídeo de teste): a faixa do card borrado é a mesma do card revelado (o servidor manda só as premissas, sem título)
const mfFake = (i) => { const d = ['Filme em segredo ' + (i + 1), '', 0, '', 2000, 'Em segredo', '', 'A sinopse fica guardada até você escolher este card.', 'Em segredo', 7, '', 100, '', (MFIL.ps && MFIL.ps[i]) || MFIL.p, '']; d.length = 25; d[22] = 5; return d; };
async function mfMostrar(btn) {
  if (!MFIL) return; btn.disabled = true; const err = document.querySelector('[data-mferr]');
  try {
    const r = await api('/api/trilha', { method: 'POST', body: JSON.stringify({ resgate: 3, filtros: { p: MFIL.p, e: MFIL.e, g: MFIL.g } }) }); const j = await r.json().catch(() => ({}));
    if (r.ok && j.sel) {
      MFIL.s = 4; MFIL.n = j.sel; MFIL.ps = Array.isArray(j.ps) ? j.ps.map((x) => String(x || '').replace(/[^A-Z]/g, '').slice(0, 3)) : null; document.querySelectorAll('.mfspot').forEach((x) => x.classList.remove('mfspot')); const t = $('mftip'); if (t) t.remove();
      // 14/12/2026 (André): texto de antes, sem falar em quantas características cada filme tem
      $('mfres').innerHTML = `<p class="mk">${INI() ? INI_ROT(2) : '🎟️ Ingresso 03 · Filtros'}</p><h3>Sua seleção: escolha um card</h3><p class="mfn">${j.sel} ${pl(j.sel, 'filme combina', 'filmes combinam')} com o que você escolheu. Toque em um card para revelar o seu filme.</p>`
        + `<ul class="qcards mfgrid">${Array.from({ length: j.sel }, (_, i) => item(mfFake(i), true).replace(/^<li class="([^"]*)"(?: style="([^"]*)")?>/, (m, c, st0) => `<li class="${c} mblur" style="${st0 ? st0 + ';' : ''}--d:${i * 70}ms"><button type="button" class="mfpick" data-mfpick="${i}" aria-label="Revelar o card ${i + 1}"><span>Revelar</span></button>`)).join('')}</ul>`
        + '<button type="button" class="lnk" data-mfx>Sair sem escolher</button>';
      const res = $('mfres'); try { scrollTo({ top: res.getBoundingClientRect().top + scrollY - 70, behavior: 'smooth' }); } catch (e) {}
      return;
    }
    if (j.films) { mfSair(); maraVer(); return; } // já resgatado em outra aba
    if (err) err.textContent = 'Não consegui montar a seleção agora. Tente de novo.';
  } catch (e) { if (err) err.textContent = 'Sem conexão. Tente de novo.'; }
  btn.disabled = false;
}
async function mfRevela(i, li) {
  if (!MFIL || MFIL.busy) return; MFIL.busy = true;
  const grid = li.parentElement; grid.classList.add('escolheu'); li.classList.add('abrindo');
  let res = null; try { res = await mResg(3, { filtros: { p: MFIL.p, e: MFIL.e, g: MFIL.g }, escolha: i }); } catch (e) {}
  MFIL.busy = false;
  if (!res || !res.r.ok || !res.j.films) { grid.classList.remove('escolheu'); li.classList.remove('abrindo'); const n = $('mfres').querySelector('.mfn'); if (n) n.textContent = 'Não consegui revelar agora. Nada foi gasto: toque de novo.'; return; }
  const f = res.j.films[2] || res.j.films[res.j.films.length - 1]; track('trilha_resgate', 3, 'filtros');
  const aj = trAjTxt(f);
  $('mfres').innerHTML = `<p class="mk">${INI() ? INI_ROT(2) : '🎟️ Ingresso 03 · Filtros'}</p><h3>${INI() ? 'Sua descoberta foi revelada' : 'Seu ingresso foi revelado'}</h3>${aj ? `<p class="mfn">${esc(aj)}</p>` : ''}<div class="mtkwrap mrev mfone">${mtkHTML(2, f, 'desc')}</div><button type="button" class="ok mres mgold mchama" data-mfres><span class="mgsh" aria-hidden="true"></span>${INI() ? 'Guardar e continuar' : '🎟️ Resgatar meu ingresso'}</button>`;
}
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-mfx],[data-mfsel],[data-mfpick],[data-mfres]'); if (!b) return;
  if (b.hasAttribute('data-mfx')) { mfSair(); return; }
  if (b.hasAttribute('data-mfsel')) { mfMostrar(b); return; }
  if (b.dataset.mfpick != null) { mfRevela(+b.dataset.mfpick, b.closest('li')); return; }
  const fr = $('mfres').querySelector('.mtk'), rect0 = fr ? fr.getBoundingClientRect() : null; if (fr) fr.classList.add('stamp'); b.disabled = true;
  setTimeout(() => { const rect = fr ? fr.getBoundingClientRect() : rect0; mfSair(); track('trilha_passo', 5); mFly(rect, 2); }, 380);
});
// 13/12/2026 (André): ao atualizar a página, a resposta pode chegar incompleta (sessão ainda carregando) e a vaga mostrava
// "Não consegui mostrar este filme" por um instante. Agora tenta de novo em silêncio (até 4 vezes) antes de mostrar o erro.
let QIND_TRY = 0;
function qLoad(k = QIND_K()) { if (QIND_LOAD !== k) QIND_TRY = 0; QIND_LOAD = k;
  // 13/12/2026 (André): ao atualizar, a sessão real ainda está carregando (só o id da conta lido do aparelho). Pedir agora voltava
  // sem login e as tentativas ficavam cada vez mais espaçadas, deixando a vaga vazia por segundos: espera a sessão e pede uma vez.
  if (SESSION && !SESSION.access_token) { setTimeout(() => { if (QIND_LOAD === k && QIND_DONE !== k) { QIND_LOAD = ''; qLoad(k); } }, 120); return; } const need = 3 - (+String(k).split('|')[1] || 0);
  const fim = (l) => { if (l.length) LS.set(QIND_K(), l); if (l.length < need && QIND_TRY < 4 && QIND_LOAD === k) { QIND_TRY++; setTimeout(() => { if (QIND_LOAD === k && QIND_DONE !== k) qLoad(k); }, 700 * QIND_TRY); return; } QIND_DONE = k; showQuota(); };
  api('/api/trilha').then((r) => r.ok ? r.json() : {}).then((j) => { const l = (j.films && j.films.length ? j.films : j.film ? [j.film] : []).concat(j.outras || []).filter((x, i, a) => x && a.findIndex((y) => y.t === x.t) === i).slice(0, 3); if (l.length) { LS.set(QIND_K(), l); showQuota(); } fim(l); }).catch(() => fim([])); }
// Os 3 filmes da conta grátis (GET /api/trilha), guardados neste aparelho para a página abrir já com eles.
const QIND_K = () => 'pcf:qind:' + (SESSION && SESSION.user ? SESSION.user.id : '');
let QIND_LOAD = '', QIND_DONE = '';
const QSH = new Map(); // 13/12/2026 (André): filmes da Maratona (conta grátis) que podem ser compartilhados
const qRow = (f) => { const d = [f.t, '', 0, '', f.y, f.c, '', f.s, f.g, f.r, f.o, f.m, '', f.p, f.l, '', '', '', f.a, f.b, null, '', f.fe]; d.length = 25; d.qsh = true; if (f.t) QSH.set(f.t, d); return d; };
function qIndHTML() {
  const fs = LS.get(QIND_K(), null);
  if (QIND_LOAD !== QIND_K()) qLoad();
  if (!fs || !fs.length) return QIND_DONE === QIND_K() ? '' : '<p class="fbh">Carregando suas indicações grátis…</p>';
  return `<section class="qind"><h3>🎟️ Suas ${fs.length === 3 ? '3 ' : ''}indicações grátis</h3><ul class="qcards">${fs.map((f) => item(qRow(f), true)).join('')}</ul></section>`;
}
quotaEl.addEventListener('click', (e) => {
  const b = e.target.closest('.qcards .acts button');
  if (b) { // ações do card (as mesmas do catálogo)
    const t = b.parentElement.dataset.t, v = b.dataset.v, f = (LS.get(QIND_K(), null) || []).find((x) => x.t === t), g = (GRT.films || []).find((x) => x[0] === t);
    if (v === 'bast') { const box = b.closest('li').querySelector('.bst'); const open = box.hidden; box.hidden = !open; b.setAttribute('aria-expanded', open); if (open) track('bastidores', 0, t); return; }
    if (v === 'salvar') { toggleSave(t, f ? qRow(f).slice(0, 13) : g ? g.slice(0, 13) : undefined); showSaved(); showQuota(); return; }
    if (v === 'bom' || v === 'ruim') { rate(t, v); if (f || !gratOn()) showQuota(); } // nos 9 da conta grátis, rate() já redesenha só o resultado (a página não pula)
    return;
  }
  if (e.target.closest('[data-chat]')) openChat();
  if (e.target.closest('[data-mrel]')) { QIND_LOAD = ''; QIND_DONE = ''; showQuota(); return; }
  if (e.target.closest('[data-ticket]')) { if (PK().trilha_done && PK().pend) maraProx(); else openTrilha(); }
});
// ---------- 30/12/2026 (André): guia único "Comece por aqui" (junta "Primeiros passos" e as descobertas do assinante) ----------
// 4 passos, um de cada vez: conversa com o curador, filtros, sorteio e Meu Perfil. O chat e os filtros ficam gravados no
// servidor (free_picks); sorteio e perfil, neste aparelho. "Fazer depois" recolhe o guia numa linha; concluído, ele some.
const PP_KEY = () => 'pcf:pp:' + (SESSION && SESSION.user ? SESSION.user.id : '');
const ppGet = () => LS.get(PP_KEY(), {}) || {};
const ppMark = (k) => { if (!FULL() || !SESSION) return; const p = ppGet(); if (p[k]) return; p[k] = Date.now(); LS.set(PP_KEY(), p); track('boasvindas', { sorteio: 1, perfil: 2, curador: 3, lista: 4, nome: 5 }[k] || 0); ppDraw(); };
const GUIA = {
  chat: ['Encontre um filme conversando', 'Conte o que você quer assistir e o curador escolhe.', 'Conversar com o curador', 'conversar com o curador'],
  filtros: ['Encontre um filme pelos filtros', 'Cruze Premissa, Emoção e Grau de Feijão.', 'Usar os filtros', 'usar os filtros'],
  sorteio: ['Sorteie um filme do acervo', 'Um toque, e o acervo escolhe por você.', 'Sortear um filme', 'sortear um filme'],
  perfil: ['Veja seu Perfil Cinematográfico', 'O retrato do seu gosto, que melhora conforme você usa o site.', 'Abrir meu perfil', 'ver seu Perfil Cinematográfico'],
};
function guiaFeitos() {
  const st = iniEstado(), p = ppGet();
  return { chat: st === 'feito' || (st === 'andamento' && PK().pend < 2), filtros: st === 'feito', sorteio: !!p.sorteio, perfil: !!p.perfil };
}
// 30/12/2026 (André): aviso de que caíram créditos: uma linha no topo e o número na Carteira. Some ao abrir a Carteira.
function novosDraw() {
  const L = (FULL() && ME.novosCred) || [], v = L.reduce((a, x) => a + x.v, 0), b = $('walN');
  b.hidden = !v; b.textContent = v ? '+' + v : ''; $('walBtn').setAttribute('aria-label', v ? `Carteira de créditos: ${v} ${pl(v, 'crédito novo', 'créditos novos')}` : 'Carteira de créditos');
  quotaEl.querySelectorAll('.novcr').forEach((x) => x.remove()); if (!v) return;
  const q = L[0].k === 'mensal' ? 'Créditos do mês' : L[0].n;
  quotaEl.insertAdjacentHTML('beforeend', `<button type="button" class="novcr" data-wallet><span><b>${pl(v, 'Caiu', 'Caíram')} ${v} ${pl(v, 'crédito', 'créditos')} na sua carteira</b>${L.length > 1 ? `${L.length} ganhos novos. Toque para ver.` : esc(q)}</span><i aria-hidden="true">›</i></button>`);
}
function guiaDraw() {
  quotaEl.querySelectorAll('.guia,.guiam').forEach((x) => x.remove());
  if (!INI() || !iniEstado()) return;
  const p = ppGet(), d = guiaFeitos(), K = Object.keys(GUIA), falta = K.filter((k) => !d[k]), n = K.length - falta.length;
  // quem já tinha ocultado os primeiros passos só volta a ver o guia se faltar o chat ou os filtros, e recolhido
  if (!falta.length || (p.fim && d.chat && d.filtros)) return;
  if (!p.visto) { p.visto = Date.now(); LS.set(PP_KEY(), p); track('boasvindas', 0); }
  if (p.depois || (p.fim && !p.abriu)) { quotaEl.insertAdjacentHTML('beforeend', `<button type="button" class="guiam" data-guia-abre><b>Comece por aqui</b><span>${n} de ${K.length}</span><i aria-hidden="true">›</i></button>`); return; }
  const k = falta[0], quiz = k === 'chat' && iniEstado() === 'novo'; // assinou sem conta: nunca fez o quiz
  const [t, x, b] = quiz ? ['Comece pelo quiz', '7 perguntas para conhecer o seu gosto.', 'Responder o quiz'] : GUIA[k];
  const dep = falta.slice(1).map((y) => GUIA[y][3]), lista = dep.length > 1 ? dep.slice(0, -1).join(', ') + ' e ' + dep[dep.length - 1] : dep[0];
  quotaEl.insertAdjacentHTML('beforeend', `<section class="guia" aria-label="Comece por aqui"><div class="guiah"><h2>Comece por aqui</h2><button type="button" data-guia-depois>Fazer depois</button></div>`
    + `<div class="guiap" role="img" aria-label="${n} de ${K.length} passos concluídos">${K.map((_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</div>`
    + (INI_NOTA ? `<p class="guian" role="status">✓ ${esc(INI_NOTA)}</p>` : '')
    + `<h3>${t}</h3><p>${x}</p><button type="button" class="guiab" data-guia="${k}">${b}</button>${lista ? `<p class="guiad">Depois: ${lista}</p>` : ''}</section>`);
}
function ppDraw() { if (FULL()) showQuota(); }
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-guia],[data-guia-depois],[data-guia-abre]'); if (!b) return;
  e.preventDefault(); const p = ppGet();
  if (b.hasAttribute('data-guia-depois')) { p.depois = Date.now(); delete p.abriu; LS.set(PP_KEY(), p); INI_NOTA = ''; showQuota(); return; }
  if (b.hasAttribute('data-guia-abre')) { delete p.depois; p.abriu = Date.now(); LS.set(PP_KEY(), p); showQuota(); return; }
  INI_NOTA = ''; const k = b.dataset.guia;
  if (k === 'chat' || k === 'filtros') { INI_OPEN = 1; track('inicio_abre', 1); openTrilha(); return; } // com o quiz feito, abre a ferramenta da vez
  if (k === 'sorteio') { roll(); return; }
  openPerfil();
});
// 29/12/2026 (André): sorteio nunca repete. Tudo o que este aparelho já mostrou (sorteios, indicações, ingresso, filtros), marcou ou salvou.
const jaSaiu = () => [...new Set([...descMap().keys(), ...Object.keys(MK), ...SV, ...Object.keys(CHF || {}), ...CHM.flatMap((m) => (m.films || []).map((f) => f.t || f)), ...(PICK ? [PICK[0]] : [])])];
async function roll() {
  if (SESSION && !SESSION.access_token) await READY; // ainda confirmando o login salvo
  if (!FULL() && !SESSION) { openTrilha(); return; }
  if (!FULL() && !SORTEIO_GRATIS) return;
  rollB.disabled = true; track('sorteio', FULL() ? 1 : 0);
  try {
    if (FULL() && D.length) { const outros = D.filter((x) => !PICK || x[0] !== PICK[0]), novos = outros.filter((x) => !st(x)), ja = new Set(jaSaiu()), ineditos = novos.filter((x) => !ja.has(x[0])), pool = ineditos.length ? ineditos : novos.length ? novos : outros; /* 28/12/2026 (André): nunca sai um filme já marcado (👍 ou 👎); 29/12: nem um que já saiu, até o acervo acabar */ PICK = pool[Math.floor(Math.random() * pool.length)]; PICKG = null; LS.set('fdc:pickg', null); if (PICK) { track('sorteado', 0, PICK[0]); ppMark('sorteio'); descAdd(PICK[0], 'sorteio'); } }
    else { const j = await fetch('/api/roll').then((r) => r.json()); if (!j.prev) throw new Error('prev'); PREV = j.prev; }
    rollB.classList.remove('spin'); void rollB.offsetWidth; rollB.classList.add('spin');
    showPick();
  } catch (e) {}
  rollB.disabled = false; showQuota();
}
// ---------- arte própria de cada filme ----------
// A faixa conta "por que este filme leva feijão": o tipo de premissa vira um símbolo e uma cor; o ano vira um número de revista.
const PREM = {
  E: ['#a93424', 'E se…?'], T: ['#284f55', 'Tempo fora de ordem'], R: ['#c99a1c', 'Realidades alternativas'], A: ['#c8607e', 'Amores incomuns'],
  I: ['#6c5aa8', 'Jogos de identidade'], X: ['#d9682b', 'O impossível acontece'], S: ['#4f7a3a', 'Experimentos psicológicos'], D: ['#2f6f8f', 'Destinos improváveis'], M: ['#3e8a7e', 'Mundos imaginários'],
};
const EXPN = { r: 'Para dar boas risadas', a: 'Para se apaixonar', i: 'Para sair inspirado', p: 'Para pensar na vida', n: 'Para dar um nó na cabeça', s: 'Para viver reviravoltas insanas', g: 'Para roer as unhas', d: 'Para não dormir à noite', e: 'Para se emocionar', v: 'Para viajar sem sair do lugar', b: 'Para ficar de boca aberta', c: 'Para ver abraçado' };
// Símbolos em traço (64×64): .ln = traço, .fl = preenchimento suave, .ac = detalhe cheio
const ICON = {
  E: '<path class="fl" d="M14 30h36v24H14z"/><path class="ln" d="M14 30h36v24H14zM14 30l-6-9 34-6 8 15"/><path class="ac" d="M30 6l1.6 3.6 3.6 1.6-3.6 1.6L30 16.4l-1.6-3.6-3.6-1.6 3.6-1.6zM44 2l1 2.2 2.2 1-2.2 1-1 2.2-1-2.2-2.2-1 2.2-1zM22 12l.8 1.7 1.7.8-1.7.8-.8 1.7-.8-1.7-1.7-.8 1.7-.8z"/>',
  T: '<path class="ln" d="M18 6h28M18 58h28M21 6c0 14 22 16 22 26S21 44 21 58M43 6c0 14-22 16-22 26s22 12 22 26"/><path class="fl" d="M24 15h16c-2 6-8 9-8 9s-6-3-8-9zM23 55c1-7 9-11 9-11s8 4 9 11z"/><path class="ac" d="M31 30h2v8h-2z"/>',
  R: '<path class="ln" d="M16 58V8h28v50M10 58h44"/><path class="fl" d="M16 8l20 6v50l-20-6z"/><path class="ln" d="M16 8l20 6v44l-20 0M31 34v4"/><path class="ac" d="M48 16l8-4M50 26h8M48 36l8 4"/>',
  A: '<path class="fl" d="M32 56S8 41 8 24c0-8 6-14 13-14 5 0 9 3 11 7 2-4 6-7 11-7 7 0 13 6 13 14 0 17-24 32-24 32z"/><path class="ln" d="M32 56S8 41 8 24c0-8 6-14 13-14 5 0 9 3 11 7 2-4 6-7 11-7 7 0 13 6 13 14 0 17-24 32-24 32z"/><path class="ac" d="M32 24a4.5 4.5 0 0 1 2.4 8.3L36 41h-8l1.6-8.7A4.5 4.5 0 0 1 32 24z"/>',
  I: '<path class="fl" d="M6 12h22v18c0 9-5 15-11 15S6 39 6 30z"/><path class="ln" d="M6 12h22v18c0 9-5 15-11 15S6 39 6 30zM36 20h22v18c0 9-5 15-11 15s-11-6-11-15z"/><path class="ac" d="M11 23h4v3h-4zM19 23h4v3h-4zM41 31h4v3h-4zM49 31h4v3h-4z"/><path class="ln" d="M12 35q5 4 10 0M42 46q5-4 10 0"/>',
  X: '<path class="fl" d="M20 44l12-10 12 10v14H20z"/><path class="ln" d="M20 44l12-10 12 10v14H20zM29 58v-8h6v8M32 34L22 18M32 34l0-20M32 34l10-16"/><path class="ac" d="M22 18m-6 0a6 7 0 1 0 12 0a6 7 0 1 0-12 0M32 12m-6 0a6 7 0 1 0 12 0a6 7 0 1 0-12 0M42 18m-6 0a6 7 0 1 0 12 0a6 7 0 1 0-12 0"/>',
  S: '<path class="fl" d="M16 56V30c0-10 7-18 16-18s16 8 16 18v26z"/><path class="ln" d="M16 56V30c0-10 7-18 16-18s16 8 16 18v26M10 56h44M32 12V6M28 6h8"/><path class="ac" d="M32 28a5 5 0 1 1 0 10a5 5 0 1 1 0-10zM27 52c0-6 2-10 5-12 3 2 5 6 5 12z"/>',
  D: '<path class="ln" d="M6 54C20 50 26 40 32 32S46 12 58 8M6 10c14 4 20 14 26 22s14 18 26 22" stroke-dasharray="3 5"/><path class="fl" d="M32 32m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0"/><path class="ac" d="M32 23l2.6 6.2 6.4.6-4.9 4.2 1.5 6.3L32 37l-5.6 3.3 1.5-6.3-4.9-4.2 6.4-.6z"/>',
  M: '<path class="fl" d="M8 40h48l-8 12H16z"/><path class="ln" d="M8 40h48l-8 12H16zM32 40V8l-16 28h16M32 8l14 26H32"/><path class="ln" d="M4 58q7-4 14 0t14 0 14 0 14 0"/><path class="ac" d="M50 10a5 5 0 1 0 0 .1z"/>',
};
const hsh = (t) => { let h = 2166136261; for (const ch of String(t)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
const ART = new Map();
const premOf = (d) => [...(d[13] || 'E')].filter((c) => PREM[c]);
// 29/12/2026: a figura destes desenhos não está no meio da própria moldura (64×64); % que recoloca no centro
const ICMEIO = { E: 6.25, R: -6.25 };
function filmArt(t, prem, y, lab, big, fav) {
  // 08/12/2026: o número de resenhas saiu da arte do card (agora fica em destaque no botão 💬 da comunidade)
  const key = [t, prem, lab, big, fav].join('|'); if (ART.has(key)) return ART.get(key);
  const ps = [...(prem || 'E')].filter((c) => PREM[c]); if (!ps.length) ps.push('E');
  const c1 = PREM[ps[0]][0], c2 = PREM[ps[1] || ps[0]][0], h = hsh(t);
  const label = PREM[ps[0]][1]; // sempre o tipo de premissa, para não entregar nada do filme
  const tilt = (h % 13) - 6, dx = ((h >>> 5) % 15) - 7, sc = (92 + ((h >>> 13) % 17)) / 100; // 10/12/2026 (refino C5): cada filme com o símbolo num ponto e tamanho um pouco diferentes; 29/12: só para os lados, na altura fica centralizado com o nome
  // 12/12/2026 (André): com 2 premissas, a faixa se divide nas duas cores e os dois símbolos se unem por um elo no meio
  if (ps[1] && ps[1] !== ps[0]) {
    const html2 = `<div class="fa dupla${fav ? ' fav' : ''}" style="--c1:${c1};--c2:${c2}" title="${esc(ps.slice(0, 2).map((c) => PREM[c][1]).join(' + '))}">`
      + `<span class="fwhy"><span class="w1">${esc(PREM[ps[0]][1])}</span><span class="w2"><em aria-hidden="true">+</em> ${esc(PREM[ps[1]][1])}</span></span>`
      + `<span class="fpair" aria-hidden="true"><svg class="fp1" viewBox="0 0 64 64" style="--c:var(--c1);translate:0 ${ICMEIO[ps[0]] || 0}%">${ICON[ps[0]]}</svg>`
      + '<svg class="felo" viewBox="0 0 28 18"><circle cx="10" cy="9" r="6.5" style="stroke:var(--c1)"/><circle cx="18" cy="9" r="6.5" style="stroke:var(--c2)"/></svg>'
      + `<svg class="fp2" viewBox="0 0 64 64" style="--c:var(--c2);translate:0 ${ICMEIO[ps[1]] || 0}%">${ICON[ps[1]]}</svg></span>`
      + (fav ? `<span class="fstar" title="Favorito do Público" aria-label="Favorito do Público">${STAR(18)}</span>` : '')
      + '</div>';
    ART.set(key, html2); return html2;
  }
  const html = `<div class="fa${fav ? ' fav' : ''}" style="--c1:${c1};--c2:${c2}" title="${esc(ps.map((c) => PREM[c][1]).join(' · '))}">`
    + `<span class="fwhy">${esc(label)}</span>` // 11/12/2026: a faixa mostra só o tipo de premissa, sem a frase de cima (pedido do André)
    + `<svg class="fic" viewBox="0 0 64 64" aria-hidden="true" style="--c:var(--c1);transform:translate(${dx}px,${ICMEIO[ps[0]] || 0}%) rotate(${tilt}deg) scale(${sc})">${ICON[ps[0]]}</svg>`
    + (ps[1] && ps[1] !== ps[0] ? `<svg class="fic2" viewBox="0 0 64 64" aria-hidden="true" style="--c:var(--c2)">${ICON[ps[1]]}</svg>` : '')
    + (fav ? `<span class="fstar" title="Favorito do Público" aria-label="Favorito do Público">${STAR(18)}</span>` : '')
    + '</div>';
  ART.set(key, html); return html;
}
// "Conheça a premissa": o e se…? de cada filme (só nos que já passaram pela curadoria)
// O card mostra sempre a sinopse; o tipo de premissa aparece na faixa de cima e nos filtros.
const synOrPrem = (d, tag) => d[7] ? `<${tag} class="sy">${esc(d[7])}</${tag}>` : '';
const premBtn = () => '', premHTML = () => '';
function showPick() {
  LS.set('fdc:pick', PICK); LS.set('fdc:prev', PREV);
  pickEl.classList.remove('lock');
  if (!FULL()) {
    // 12/12/2026 (André): a conta grátis não tem mais o sorteio de prévias bloqueadas (nem o botão "Sortear um filme")
    if (!SORTEIO_GRATIS) { pickEl.hidden = true; return; }
    const v = PREV; if (!v || !SESSION) { pickEl.hidden = true; return; }
    const DIS = (t) => `<button type="button" disabled aria-disabled="true" tabindex="-1">${t}</button>`;
    pickEl.classList.add('lock');
    pickEl.innerHTML = `${filmArt('prévia ' + v.n, v.p, null, '', true, false)}<button type="button" class="x" aria-label="Fechar">×</button>`
      + `<p class="lkt">🔒 Prévia bloqueada <em>Ingresso nº ${esc(v.n)}</em></p>`
      + '<div class="lkh"><span aria-hidden="true">🎬</span><span class="bl" role="img" aria-label="Título bloqueado"></span></div><div class="lks" aria-hidden="true"><i></i><i></i><i></i></div>'
      + `<div class="row" aria-label="Recursos liberados na assinatura">${DIS('Salvar')}${DIS('👍')}${DIS('👎')}${DIS('🎬 Bastidores')}</div>`
      + '<p class="lkn">Sorteie à vontade: as prévias são ilimitadas e não usam suas indicações. Título, ano, sinopse e detalhes ficam liberados na assinatura.</p>'
      + '<button type="button" class="lkc" data-paywall>⭐ Assinar para revelar tudo</button>';
    pickEl.hidden = false; track('paywall', 2); return;
  }
  const d = PICK; if (!d) { pickEl.hidden = true; return; }
  const g = PICKG ? 'jao' : ''; // 10/12/2026: o card do sorteio pelo gosto sempre com o feijão
  pickEl.classList.toggle('gosto', !!g); pickEl.classList.toggle('g-jao', g === 'jao');
  { const ps = premOf(d); pickEl.style.setProperty('--c1', PREM[ps[0] || 'E'][0]); pickEl.style.setProperty('--c2', PREM[ps[1] || ps[0] || 'E'][0]); } // 12/12/2026: mesmo design dos cards da lista
  pickEl.innerHTML = `${filmArt(d[0], d[13], d[4], d[14], true, FAV.has(d[0]))}<button type="button" class="x" aria-label="Fechar">×</button>${g ? '<div class="pgrow"><p class="pgb">✨ Sorteio personalizado</p><img class="pgm" src="/cena/curador-ingresso.webp?v=3" alt="" aria-hidden="true"></div>' : ''}<p class="k">Hoje você vai assistir…</p><h3>${dispH(d).replace(/<span class="tor">.*?<\/span>/, '')}${oscHTML(d)}</h3>${(() => { const o = (dispH(d).match(/<span class="tor">.*?<\/span>/) || [''])[0], g = grauHTML(d); return o || g ? `<div class="gfr">${o}${g}</div>` : ''; })()}${synOrPrem(d, 'p')}<p class="m">${ciHTML(d)}${esc(meta(d))}</p>${avisoHTML(d)}${litHTML(d[18])}${premBtn(d)}${premHTML(d)}${hasB(d) ? bastHTML(d[0], d[19], d[20]) : ''}<div class="acts pacts"><button type="button" class="ico" data-pv="bom" aria-pressed="${st(d) === 'bom'}" aria-label="Gostei">${THUMB}</button><button type="button" class="ico" data-pv="ruim" aria-pressed="${st(d) === 'ruim'}" aria-label="Não gostei">${THUMB.replace('aria-hidden="true"', 'aria-hidden="true" style="transform:scaleY(-1)"')}</button><button type="button" class="save sv" aria-pressed="${SV.has(d[0])}" aria-label="${SV.has(d[0]) ? 'Salvo na lista. Tocar para remover' : 'Salvar na lista'}">${SV.has(d[0]) ? TICK : 'Salvar'}</button><i class="brk"></i>${hasB(d) ? '<button type="button" class="bsb bs" aria-expanded="false" aria-label="Bastidores">🎬</button>' : ''}<i class="brk brk2"></i><a class="cmb" href="${fhash(d[0])}" aria-label="Resenhas">💬</a><button type="button" class="shb" data-share="${esc(d[0])}" aria-label="Compartilhar este filme">📤</button></div><p class="pcfsig" aria-hidden="true"><b>Pipoca com Feijão</b> · pipocacomfeijao.com.br</p>`; // 13/12/2026 (André): assinatura do site também no filme sorteado
  pickEl.hidden = false;
}
showPick();
// ---------- 📤 Compartilhar (11/12/2026, Ciclo 3): o assinante gera uma imagem para stories com o card do filme ----------
// Arte desenhada no próprio navegador (as cores e o símbolo da premissa, como no card; sem cartaz do filme).
// O texto leva o link de indicação da pessoa, quando ela tem; sem ele, o endereço do site.
let SHREF = null, REFI = null;
async function refInfo() {
  if (REFI) return REFI;
  try { const j = await api('/api/carteira?so=ref').then((r) => r.json()); if (j && j.ref && j.ref.link) { REFI = j.ref; SHREF = j.ref.link; } } catch (e) {}
  return REFI;
}
async function shLink() { if (!SHREF) await refInfo(); return SHREF || location.origin + '/'; }
function shWrap(c, txt, maxW, maxL) {
  const w = String(txt || '').split(/\s+/).filter(Boolean), out = []; let l = '';
  for (const x of w) { const t = l ? l + ' ' + x : x; if (c.measureText(t).width > maxW && l) { out.push(l); l = x; } else l = t; }
  if (l) out.push(l);
  if (out.length > maxL) { out.length = maxL; let z = out[maxL - 1]; while (z && c.measureText(z + '…').width > maxW) z = z.replace(/\s*\S+$/, ''); out[maxL - 1] = z + '…'; }
  return out;
}
const shImg = (svg) => new Promise((ok) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
// mistura de cores em sRGB (aproxima o color-mix do CSS do card)
const shMix = (a, b, t) => { const h = (x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16)); const A = h(a), B = h(b); return 'rgb(' + A.map((v, i) => Math.round(v * t + B[i] * (1 - t))).join(',') + ')'; };
function shRound(c, x, y, w, h, r) { c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); }
let SH_LAST = null;
// 14/12/2026 (André): a imagem é o MESMO card do site, no tema em que a pessoa está (claro ou escuro): faixa da premissa
// (com as duas cores, os dois símbolos e o elo quando há duas premissas), picote de bolinhas, cor caindo a partir do picote
// até ficar fraquinha embaixo, título, título original + Grau de Feijão, sinopse, dados, adaptação literária e a assinatura
// do site no pé do card. Sem os botões. Medidas tiradas do card do site (351 px de largura) e ampliadas.
const shRgba = (x, a) => { const h = (i) => parseInt(x.slice(i, i + 2), 16); return `rgba(${h(1)},${h(3)},${h(5)},${a})`; };
// gradiente linear com ângulo do CSS (ex.: 102deg) dentro de um retângulo
function shLin(c, x, y, w, h, deg) {
  const a = deg * Math.PI / 180, dx = Math.sin(a), dy = -Math.cos(a), L = Math.abs(w * dx) + Math.abs(h * dy), cx = x + w / 2, cy = y + h / 2;
  const g = c.createLinearGradient(cx - dx * L / 2, cy - dy * L / 2, cx + dx * L / 2, cy + dy * L / 2); g.L = L; return g;
}
// curva do fade do card do site (cor da premissa sobre o card), em fração do corpo abaixo do picote: 30% → 5%
const SH_FADE = [[0, 0.30], [0.17, 0.22], [0.42, 0.14], [0.62, 0.09], [0.8, 0.06], [1, 0.05]], SH_OV = [0.34, 0.5, 0.68, 0.8, 0.87, 0.89]; // SH_OV: duas premissas (cobertura da cor do card)
async function shImage(d, op = {}) {
  const dark = op.tema ? op.tema === 'dark' : temaAtual() === 'dark';
  const W = 1080, H = 1920, CW = 1000, k = CW / 351, S = 2.5, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d');
  const CARD = dark ? '#2a2622' : '#ffffff', INK = dark ? '#f3e7cf' : '#25221f', SOFT = dark ? '#b9ad9c' : '#6b6157', PAGE = dark ? '#1c1a17' : '#f7efe0',
    SERIF = 'Fraunces,Georgia,serif', COND = '"Barlow Condensed","Arial Narrow",sans-serif';
  try { await Promise.all(['600 60px Fraunces', '500 60px Fraunces', '800 40px "Barlow Condensed"', '700 40px "Barlow Condensed"', '400 40px Inter', '600 40px Inter', 'italic 500 40px Inter', 'italic 800 40px "Barlow Condensed"'].map((f) => document.fonts.load(f))); } catch (e) {}
  const ps = premOf(d); if (!ps.length) ps.push('E');
  const dupla = !!(ps[1] && ps[1] !== ps[0] && PREM[ps[1]]), c1 = PREM[ps[0]][0], c2 = dupla ? PREM[ps[1]][0] : c1;
  const ls = (v) => { try { c.letterSpacing = v; } catch (e) {} };
  const X = (W - CW) / 2, P = 13 * k, TW = CW - 2 * P, FA = (dupla ? 96 : 74) * k;
  const lab = (cc) => (dark ? shMix(cc, '#fff6e6', 0.42) : shMix(cc, '#1b1416', 0.72)); // .fa .fwhy
  // mede o conteúdo para centralizar o card
  const title = base(d[0]), orig = d[10] && !sameT(title, d[10]) ? d[10] : '';
  const TS = 17 * k, LH = 17 * 1.28 * k;
  c.font = `600 ${TS}px ${SERIF}`; const tl = shWrap(c, title + (d[4] ? ` (${d[4]})` : ''), TW, 3);
  c.font = `400 ${14 * k}px Inter,sans-serif`; const sl = d[7] ? shWrap(c, d[7], TW, 7) : [];
  c.font = `400 ${13 * k}px Inter,sans-serif`; const ml = shWrap(c, meta(d).replace(/ /g, ' '), TW, 2);
  const gr = +d[22] || 0, hasG = gr >= 1 && gr <= 10;
  const lit = Array.isArray(d[18]) && d[18][1] ? d[18] : null, LTAG = '📚 Adaptação literária';
  let litL = [], tagW = 0;
  if (lit) {
    c.font = `600 ${12 * k}px Inter,sans-serif`; tagW = c.measureText(LTAG).width + 14 * k;
    const tk = [...`Baseado ${LITP[lit[0]] || 'no livro'}`.split(/\s+/).map((w) => [w, 0]), ...String(lit[1]).split(/\s+/).map((w) => [w, 1]), ...`, de ${lit[2]}`.split(/\s+/).filter(Boolean).map((w) => [w, 0])];
    const fnt = (it) => `${it ? 'italic ' : ''}400 ${13 * k}px Inter,sans-serif`, wd = (w, it) => { c.font = fnt(it); return c.measureText(w).width; };
    c.font = fnt(0); const sp = c.measureText(' ').width; let line = [], lw = 0;
    for (const [w, it] of tk) { const ww = wd(w, it), lim = litL.length ? TW : TW - tagW - 6 * k, glue = w === ',' || w.startsWith(','), add = (line.length && !glue ? sp : 0) + ww;
      if (line.length && lw + add > lim) { litL.push(line); line = [[w, it, 0]]; lw = ww; } else { line.push([w, it, line.length && !glue ? sp : 0]); lw += add; } }
    if (line.length) litL.push(line); if (litL.length > 4) litL.length = 4;
  }
  const SY = 14 * 1.45 * k, MY = 19.5 * k, LY = 13 * 1.4 * k, AY = 12.5 * 1.35 * k;
  let avL = []; if (d[24]) { c.font = `400 ${12.5 * k}px Inter,sans-serif`; avL = shWrap(c, '⚠️ Conteúdo pesado: ' + d[24], TW - 18 * k, 3); }
  const CH = FA + 22 * k + tl.length * LH + (orig || hasG ? 30 * k : 0) + (sl.length ? 8 * k + sl.length * SY : 0) + 8 * k + ml.length * MY
    + (avL.length ? 10 * k + avL.length * AY + 10 * k : 0) + (lit ? 10 * k + Math.max(1, litL.length) * LY + 4 * k : 0) + 18 * k + 14 * k + 14 * k;
  const FOOT = 140, Y = Math.max(60, (H - FOOT - CH) / 2 - 30);
  SH_LAST = { X, Y, CW, CH }; // posição do card (usada por scripts/og-imagens.py para a prévia do link)
  // fundo da página
  const bg = c.createRadialGradient(W / 2, Y + CH / 2, 100, W / 2, Y + CH / 2, 1300);
  bg.addColorStop(0, dark ? '#26211c' : '#fdf8ee'); bg.addColorStop(1, dark ? '#121012' : '#f1e4cb'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
  // sombra + corpo do card
  c.save(); c.shadowColor = dark ? 'rgba(0,0,0,.55)' : 'rgba(90,50,20,.22)'; c.shadowBlur = 34 * S; c.shadowOffsetY = 12 * S; shRound(c, X, Y, CW, CH, 14 * k); c.fillStyle = CARD; c.fill(); c.restore();
  c.save(); shRound(c, X, Y, CW, CH, 14 * k); c.clip();
  if (dupla) {
    // as duas cores em diagonal (102deg) por todo o card; do picote para baixo, a cor do card cobre aos poucos (34% → 89%)
    const g = shLin(c, X, Y, CW, CH, 102);
    g.addColorStop(0, shMix(c1, CARD, 0.48)); g.addColorStop(0.58, shMix(c1, CARD, 0.40)); g.addColorStop(0.72, shMix(c2, CARD, 0.42)); g.addColorStop(1, shMix(c2, CARD, 0.50));
    c.fillStyle = g; c.fillRect(X, Y, CW, CH);
    const ov = c.createLinearGradient(0, Y, 0, Y + CH), at = (t) => (FA + 3 * k + t * (CH - FA - 3 * k)) / CH;
    ov.addColorStop((FA - k) / CH, shRgba(CARD, 0)); SH_FADE.forEach(([t], i) => ov.addColorStop(at(t), shRgba(CARD, SH_OV[i])));
    c.fillStyle = ov; c.fillRect(X, Y, CW, CH);
  } else {
    // uma cor: 48% na faixa; do picote para baixo cai de 30% até 5% no pé
    const g = c.createLinearGradient(0, Y, 0, Y + CH), at = (t) => (FA + 3 * k + t * (CH - FA - 3 * k)) / CH;
    g.addColorStop(0, shRgba(c1, 0.48)); g.addColorStop((FA - k) / CH, shRgba(c1, 0.48)); SH_FADE.forEach(([t, a]) => g.addColorStop(at(t), shRgba(c1, a)));
    c.fillStyle = g; c.fillRect(X, Y, CW, CH);
  }
  // brilho da faixa (radial no canto de cima à direita, na cor da 2ª premissa)
  { c.save(); c.beginPath(); c.rect(X, Y, CW, FA); c.clip(); const rx = CW * 0.9, ry = FA * 1.7; c.translate(X + CW, Y); c.scale(1, ry / rx);
    const r = c.createRadialGradient(0, 0, 0, 0, 0, rx); r.addColorStop(0, shRgba(c2, 0.42)); r.addColorStop(0.65, shRgba(c2, 0.1)); r.addColorStop(1, shRgba(c2, 0)); c.fillStyle = r; c.fillRect(-rx, 0, rx, rx); c.restore(); }
  if (dupla) { // risco diagonal que separa as duas cores na faixa
    const g = shLin(c, X, Y, CW, FA, 102), L = g.L, f = (px) => Math.min(1, Math.max(0, (L - px * k) / L));
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(f(59), 'rgba(0,0,0,0)'); g.addColorStop(f(58), shRgba(c1, 0.55)); g.addColorStop(f(56.5), shRgba(c2, 0.55)); g.addColorStop(f(55.5), 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g; c.fillRect(X, Y, CW, FA);
  }
  // símbolos da premissa (29/12/2026: desenho e nome na mesma linha do meio da faixa, PC, como no card do site)
  const PC = (FA / k - 9) / 2;
  const svgIc = (p, cc) => shImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512"><style>.ln{fill:none;stroke:${shMix(cc, INK, 0.85)};stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}.fl{fill:${shRgba(cc, 0.22)}}.ac{fill:${shMix(cc, INK, 0.85)}}</style>${ICON[p]}</svg>`);
  if (dupla) {
    const [a, b2, elo] = await Promise.all([svgIc(ps[0], c1), svgIc(ps[1], c2), shImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 18" width="280" height="180"><circle cx="10" cy="9" r="6.5" fill="none" stroke-width="2.6" stroke="${c1}"/><circle cx="18" cy="9" r="6.5" fill="none" stroke-width="2.6" stroke="${c2}"/></svg>`)]);
    if (a) c.drawImage(a, X + 241.6 * k, Y + (PC - 17 + 0.34 * (ICMEIO[ps[0]] || 0)) * k, 34 * k, 34 * k);
    if (elo) c.drawImage(elo, X + 279.6 * k, Y + (PC - 6.55) * k, 20.4 * k, 13.1 * k);
    if (b2) c.drawImage(b2, X + 302 * k, Y + (PC - 17 + 0.34 * (ICMEIO[ps[1]] || 0)) * k, 34 * k, 34 * k);
  } else {
    const h = hsh(d[0]), tilt = (h % 13) - 6, dx = ((h >>> 5) % 15) - 7, sc = (92 + ((h >>> 13) % 17)) / 100;
    const im = await svgIc(ps[0], c1);
    if (im) { const sz = 59 * k; c.save(); c.translate(X + (309 + dx) * k, Y + (PC + 0.59 * (ICMEIO[ps[0]] || 0)) * k); c.rotate(tilt * Math.PI / 180); c.scale(sc, sc); c.drawImage(im, -sz / 2, -sz / 2, sz, sz); c.restore(); }
  }
  // nome da premissa (e a segunda embaixo, "+ NOME", na cor dela)
  c.textBaseline = 'alphabetic';
  if (dupla) {
    c.font = `800 ${15 * k}px ${COND}`; ls(1.1 * k + 'px'); c.fillStyle = lab(c1); let t1 = PREM[ps[0]][1].toUpperCase(); while (t1.length > 4 && c.measureText(t1).width > 220 * k) t1 = t1.slice(0, -2).trimEnd() + '…'; c.fillText(t1, X + P, Y + (PC - 2.85) * k);
    c.font = `800 ${13.5 * k}px ${COND}`; c.fillStyle = lab(c2); let t2 = '+ ' + PREM[ps[1]][1].toUpperCase(); while (t2.length > 4 && c.measureText(t2).width > 220 * k) t2 = t2.slice(0, -2).trimEnd() + '…'; c.fillText(t2, X + P, Y + (PC + 13.1) * k);
  } else {
    c.font = `800 ${16 * k}px ${COND}`; ls(1.1 * k + 'px'); c.fillStyle = lab(c1); const lb = shWrap(c, PREM[ps[0]][1].toUpperCase(), CW - 110 * k, 2);
    lb.forEach((l, i) => c.fillText(l, X + P, Y + (PC + 5.8 + (i - (lb.length - 1) / 2) * 18.4) * k));
  }
  ls('0px');
  // picote de bolinhas (8 px entre elas) e os recortes de ingresso nas laterais
  { const py = Y + FA - 3.5 * k, ring = shMix(PAGE, '#000000', 0.7);
    c.fillStyle = 'rgba(0,0,0,.07)'; c.fillRect(X + 14 * k, py + 0.25 * k, CW - 28 * k, 0.6 * k);
    for (let x = X + 14 * k + 4 * k; x < X + CW - 14 * k; x += 8 * k) {
      c.beginPath(); c.arc(x, py, 2.6 * k, 0, Math.PI * 2); c.fillStyle = 'rgba(0,0,0,.10)'; c.fill();
      c.beginPath(); c.arc(x, py, 1.9 * k, 0, Math.PI * 2); c.fillStyle = ring; c.fill();
      c.beginPath(); c.arc(x, py, 1.55 * k, 0, Math.PI * 2); c.fillStyle = PAGE; c.fill(); }
  }
  c.restore();
  c.fillStyle = PAGE; [X, X + CW].forEach((x) => { c.beginPath(); c.arc(x, Y + FA - 3.5 * k, 9 * k, 0, Math.PI * 2); c.fill(); });
  // título (ano mais leve)
  let y = Y + FA + 22 * k;
  tl.forEach((l) => { y += LH; const m = d[4] ? l.lastIndexOf(` (${d[4]})`) : -1;
    if (m >= 0 && m + (` (${d[4]})`).length === l.length) { c.font = `600 ${TS}px ${SERIF}`; c.fillStyle = INK; const a = l.slice(0, m); c.fillText(a, X + P, y - 5 * k); const w = c.measureText(a + ' ').width; c.font = `500 ${TS}px ${SERIF}`; c.globalAlpha = 0.6; c.fillText(`(${d[4]})`, X + P + w, y - 5 * k); c.globalAlpha = 1; }
    else { c.font = `600 ${TS}px ${SERIF}`; c.fillStyle = INK; c.fillText(l, X + P, y - 5 * k); } });
  // título original à esquerda e Grau de Feijão à direita, na mesma linha
  const fadeA = (yy) => { const t = Math.min(1, Math.max(0, (yy - Y - FA) / (CH - FA))); let a0 = SH_FADE[0]; for (const b of SH_FADE) { if (t <= b[0]) return a0[1] + (b[1] - a0[1]) * (t - a0[0]) / Math.max(1e-6, b[0] - a0[0]); a0 = b; } return 0.05; };
  if (orig || hasG) {
    y += 30 * k; const gRow = y - 8 * k;
    let gx = X + P;
    if (hasG) {
      c.font = `700 ${22 * k}px ${COND}`; const nw = c.measureText(String(gr)).width; c.font = `700 ${11 * k}px ${COND}`; const dw = c.measureText('/10').width;
      const gw = 20 * k + 6 * k + nw + dw + 8 * k + 10 * 7.2 * k; gx = X + CW - P - gw;
      const bn = await shImg(BEAN.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="240" ')); if (bn) c.drawImage(bn, gx, gRow - 20 * k, 19 * k, 23 * k);
      const nx = gx + 25 * k; c.fillStyle = INK; c.font = `700 ${22 * k}px ${COND}`; c.fillText(String(gr), nx, gRow); c.font = `700 ${11 * k}px ${COND}`; c.fillText('/10', nx + nw + 1 * k, gRow);
      const bx = nx + nw + dw + 10 * k, by = gRow - 8 * k, cutC = dupla ? shMix(c2, CARD, fadeA(gRow) * 1.6) : shMix(c1, CARD, fadeA(gRow));
      for (let i = 0; i < 10; i++) { c.save(); c.translate(bx + i * 7.2 * k, by); c.rotate(-16 * Math.PI / 180); c.beginPath(); c.ellipse(0, 0, 2.9 * k, 4.2 * k, 0, 0, Math.PI * 2); c.fillStyle = i < gr ? '#e0a526' : (dark ? '#6b5d4c' : '#d9c7a8'); c.fill(); c.beginPath(); c.arc(3.75 * k, 0, 2.8 * k, 0, Math.PI * 2); c.fillStyle = cutC; c.fill(); c.restore(); }
    }
    if (orig) { c.font = `italic 400 ${14 * k}px Inter,sans-serif`; c.fillStyle = SOFT; let o = orig, lim = (hasG ? gx - X - P - 10 * k : TW); while (o.length > 4 && c.measureText(o).width > lim) o = o.slice(0, -2).trimEnd() + '…'; c.fillText(o, X + P, gRow - 2 * k); }
  }
  if (sl.length) { y += 8 * k; c.font = `400 ${14 * k}px Inter,sans-serif`; c.fillStyle = INK; sl.forEach((l) => { y += SY; c.fillText(l, X + P, y - 5 * k); }); }
  if (avL.length) { // aviso de conteúdo pesado (caixa vermelha, como no site)
    y += 10 * k; const bh = avL.length * AY + 10 * k; shRound(c, X + P, y, TW, bh, 8 * k); c.fillStyle = '#3a1416'; c.fill(); c.lineWidth = 1 * k; c.strokeStyle = '#b8323a'; c.stroke();
    avL.forEach((l, i) => { const ly = y + 5 * k + (i + 1) * AY - 4 * k; const pre = '⚠️ Conteúdo pesado:';
      if (!i && l.startsWith(pre)) { c.font = `700 ${12.5 * k}px Inter,sans-serif`; c.fillStyle = '#ffffff'; c.fillText(pre, X + P + 9 * k, ly); const pw = c.measureText(pre).width; c.font = `400 ${12.5 * k}px Inter,sans-serif`; c.fillStyle = '#ffd9d4'; c.fillText(l.slice(pre.length), X + P + 9 * k + pw, ly); }
      else { c.font = `400 ${12.5 * k}px Inter,sans-serif`; c.fillStyle = '#ffd9d4'; c.fillText(l, X + P + 9 * k, ly); } });
    y += bh;
  }
  y += 8 * k; c.font = `400 ${13 * k}px Inter,sans-serif`; c.fillStyle = SOFT; ml.forEach((l) => { y += MY; c.fillText(l, X + P, y - 5 * k); });
  if (lit) { // selo azul "📚 Adaptação literária" + de onde vem
    y += 10 * k; const ty = y + LY - 5 * k;
    shRound(c, X + P, ty - 13.5 * k, tagW, 19 * k, 9.5 * k); c.fillStyle = dark ? '#1f2a44' : '#e8eefc'; c.fill();
    c.font = `600 ${12 * k}px Inter,sans-serif`; c.fillStyle = dark ? '#a9c0ff' : '#22408a'; c.fillText(LTAG, X + P + 7 * k, ty);
    c.font = `400 ${13 * k}px Inter,sans-serif`; c.fillStyle = SOFT;
    litL.forEach((l, i) => { let lx = i ? X + P : X + P + tagW + 6 * k; l.forEach(([w, it, g]) => { lx += g; c.font = `${it ? 'italic ' : ''}400 ${13 * k}px Inter,sans-serif`; c.fillText(w, lx, ty + i * LY); lx += c.measureText(w).width; }); });
    y += Math.max(1, litL.length) * LY + 4 * k;
  }
  // assinatura do site no pé do card (como no site)
  { y += 18 * k; c.textAlign = 'left'; c.font = `800 ${11 * k}px ${COND}`; ls(1.4 * k + 'px'); const a = 'PIPOCA COM FEIJÃO'; const aw = c.measureText(a).width; ls('0px');
    c.font = `600 ${11 * k}px Inter,sans-serif`; ls(0.4 * k + 'px'); const b = ' · pipocacomfeijao.com.br', bw = c.measureText(b).width; ls('0px');
    const sx = X + (CW - aw - bw) / 2; c.font = `800 ${11 * k}px ${COND}`; ls(1.4 * k + 'px'); c.fillStyle = dark ? 'rgba(255,215,106,.5)' : 'rgba(122,13,30,.55)'; c.fillText(a, sx, y); ls('0px');
    c.font = `600 ${11 * k}px Inter,sans-serif`; ls(0.4 * k + 'px'); c.fillStyle = dark ? 'rgba(255,233,184,.38)' : 'rgba(90,20,10,.42)'; c.fillText(b, sx + aw, y); ls('0px'); }
  // abaixo do card: o Instagram em selo dourado
  const FY = Y + CH; c.textAlign = 'center';
  c.font = `700 36px ${COND}`; ls('1.5px'); const sg = 'SIGA @PIPOCACOMFEIJAO1', sw = c.measureText(sg).width + 64, sh = 62, sx = (W - sw) / 2, sy = FY + 48;
  shRound(c, sx, sy, sw, sh, sh / 2); c.fillStyle = 'rgba(201,154,28,.10)'; c.fill(); c.lineWidth = 2; c.strokeStyle = '#c99a1c'; c.stroke();
  c.fillStyle = dark ? '#ffd76a' : '#8a3a24'; c.fillText(sg, W / 2, sy + 43); ls('0px'); c.textAlign = 'left';
  return new Promise((ok) => cv.toBlob((b) => ok(b), 'image/png'));
}
function shAviso(btn, msg) {
  const el = document.createElement('p'); el.className = 'shav'; el.setAttribute('role', 'status'); el.textContent = msg;
  document.body.appendChild(el); setTimeout(() => el.remove(), 5000);
}
// 11/12/2026 (André): o WhatsApp do iPhone descarta o texto (e o link) quando recebe uma imagem junto. Agora o link
// leva à página do filme (/f/<código>, com prévia própria) e, no celular, a pessoa escolhe: enviar o link ou a imagem.
async function shFilmLink(t) {
  // 14/12/2026 (André): o link leva o tema de quem compartilhou (?tema=dark|light); quem recebe vê a indicação nesse tema
  const comTema = (u) => { try { const x = new URL(u, location.origin); if (/^\/f\//.test(x.pathname)) x.searchParams.set('tema', temaAtual()); return x.toString(); } catch (e) { return u; } };
  try { const j = await api('/api/carteira?so=ref&t=' + encodeURIComponent(t)).then((r) => r.json()); if (j && j.ref) { REFI = j.ref; SHREF = j.ref.link; } if (j && j.filme) return comTema(j.filme); } catch (e) {}
  return shLink();
}
function shEscolha(d, link, text, file, btn) {
  let dlg = $('dShare');
  if (!dlg) { dlg = document.createElement('dialog'); dlg.id = 'dShare'; dlg.className = 'md shd'; dlg.setAttribute('aria-label', 'Compartilhar filme'); document.body.appendChild(dlg); }
  dlg.innerHTML = `<button type="button" class="mdx" data-close aria-label="Fechar">×</button><p class="trk">Compartilhar</p><h3 class="trq">${esc(base(d[0]))}</h3>`
    + (file ? '<button type="button" class="shop" data-sh="img"><b>🖼️ Enviar a imagem</b><small>Stories e redes sociais</small></button>' : '')
    + '<button type="button" class="shop" data-sh="sessao"><b>👥 Convidar para a sessão</b><small>Para combinar o filme com quem vai assistir junto</small></button>';
  dlg.onclick = async (e) => {
    const b = e.target.closest('[data-sh],[data-close]'); if (!b) return;
    dlg.close(); if (b.hasAttribute('data-close')) return;
    const ind = REFI ? `Seu link de indicação foi junto. Se um amigo assinar por ele, você ganha +${REFI.reward} créditos.` : '';
    if (b.dataset.sh === 'sessao') { try { await navigator.share({ url: link }); /* 13/12/2026 (André): só o link, sem texto; a prévia já faz o convite */ track('compartilhar', 3, d[0]); } catch (er) {} return; }
    if (b.dataset.sh === 'link') { try { await navigator.share({ title: `${base(d[0])} · Pipoca com Feijão`, url: link }); /* 11/12/2026 (André): só o link; título e sinopse já vêm na prévia */ track('compartilhar', 2, d[0]); if (ind) shAviso(btn, ind); } catch (er) {} return; }
    try { await navigator.share({ files: [file] }); track('compartilhar', 0, d[0]); } catch (er) {} // 11/12/2026 (André): a imagem vai sozinha, sem texto nem link (o link é a outra opção)
  };
  openD(dlg);
}
async function shareFilm(t, btn) {
  const d = D.find((x) => x[0] === t) || QSH.get(t); if (!d || !(FULL() || d.qsh)) return; // 13/12/2026: também os ingressos da Maratona
  const old = btn && btn.textContent; if (btn) { btn.disabled = true; btn.textContent = '⏳'; }
  try {
    const [blob, link] = await Promise.all([shImage(d), shFilmLink(d[0])]);
    // 13/12/2026 (André): a mensagem não entrega o filme; é um convite para abrir o link
    const text = `🎟️ Seu ingresso para a próxima sessão está disponível. Uma indicação do Pipoca com Feijão: ${link}`;
    const file = blob && new File([blob], 'pipoca-com-feijao.png', { type: 'image/png' });
    if (navigator.share) {
      shEscolha(d, link, text, file && navigator.canShare && navigator.canShare({ files: [file] }) ? file : null, btn);
    } else if (blob) {
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'pipoca-com-feijao.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      try { await navigator.clipboard.writeText(text); } catch (e) {}
      shAviso(btn, 'Imagem baixada. O texto com o seu link de indicação foi copiado: é só colar na legenda.' + (REFI ? ` Se um amigo assinar por ele, você ganha +${REFI.reward} créditos.` : '')); track('compartilhar', 1, d[0]);
    }
  } finally { if (btn) { btn.disabled = false; btn.textContent = old; } }
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-share]'); if (!b) return; e.preventDefault(); e.stopPropagation(); shareFilm(b.dataset.share, b); }, true);
pickEl.addEventListener('click', (e) => {
  if (e.target.closest('.x')) { if (FULL()) { PICK = null; PICKG = null; LS.set('fdc:pickg', null); } else PREV = null; showPick(); return; }
  const pb = e.target.closest('.prb'); if (pb) { const box = pickEl.querySelector('.prm'); const open = box.hidden; box.hidden = !open; pb.setAttribute('aria-expanded', open); return; }
  const bb = e.target.closest('.bs'); if (bb) { const box = pickEl.querySelector('.bst'); const open = box.hidden; box.hidden = !open; bb.setAttribute('aria-expanded', open); return; }
  if (e.target.closest('.sv') && PICK && FULL()) { toggleSave(PICK[0], PICK); showPick(); showSaved(); render(); }
  const pv = e.target.closest('[data-pv]'); if (pv && PICK && FULL()) { rate(PICK[0], pv.dataset.pv); showPick(); render(); } // 13/12/2026: 👍 👎 também no card do sorteio
});
rollB.addEventListener('click', roll);
// 09/12/2026: "Sortear pelo meu gosto" (só assinantes, 1 crédito): a IA escolhe pelo perfil, conversas e avaliações.
// Funciona como o outro botão: aperta e sai a indicação, num card com o feijão (desde 10/12/2026, a única identidade visual).
rollG.addEventListener('click', async () => {
  if (!FULL() || rollG.disabled) return;
  rollG.disabled = true; rgMsg.hidden = true; track('sorteio_gosto', 1);
  try {
    const r = await api('/api/curador', { method: 'POST', body: JSON.stringify({ vistos: jaSaiu() }) }); let j = {}; try { j = await r.json(); } catch (e) {}
    if (j.chat != null && CH) { CH.chat = j.chat; try { chDraw(); } catch (e) {} }
    if (r.status === 402) { rgMsg.innerHTML = 'Seus créditos acabaram. <button type="button" data-wallet>Ver como ganhar mais</button>'; rgMsg.hidden = false; }
    else if (!r.ok || !j.t) { rgMsg.textContent = j.msg || 'Não consegui sortear agora. Tente de novo.'; rgMsg.hidden = false; }
    else {
      const d = D.find((x) => x[0] === j.t);
      if (d) { PICK = d; PICKG = 'jao'; LS.set('fdc:pickg', PICKG); track('sorteado', 0, d[0]); descAdd(d[0], 'gosto');
        rollG.classList.remove('spin'); void rollG.offsetWidth; rollG.classList.add('spin'); showPick(); pickEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
    }
  } catch (e) { rgMsg.textContent = 'Não consegui sortear agora. Tente de novo.'; rgMsg.hidden = false; }
  rollG.disabled = false;
});

// Lista salva no modo grátis
const savedEl = $('saved');
// 13/12/2026 (vídeo de teste): na conta grátis logada, "Como funciona" abre pelo menu (#como) e some de novo quando a pessoa
// volta para cima e a seção sai da tela (antes ficava presa no meio da página)
addEventListener('scroll', () => { if (location.hash !== '#como' || document.body.classList.contains('visitor')) return; const c = document.getElementById('como'); if (!c) return;
  if (c.getBoundingClientRect().top > innerHeight + 40) { try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} } }, { passive: true });
function showSaved() {
  // 13/12/2026 (André): conta grátis não vê "Seus filmes salvos" (os filmes dela estão nos ingressos da Maratona)
  if (FULL() || (SESSION && !ME.admin)) { savedEl.hidden = true; return; }
  const L = [...SV].map((t) => SVD[t]).filter(Boolean);
  savedEl.hidden = !L.length; if (!L.length) return;
  savedEl.innerHTML = '<h4>Seus filmes salvos</h4><ul>' + L.map((d) => `<li><span>${esc(base(d[0]))}${d[4] ? ` <small>(${esc(d[4])})</small>` : ''}</span><span><button type="button" data-rm="${esc(d[0])}" aria-label="Remover">×</button></span></li>`).join('') + '</ul>';
}
savedEl.addEventListener('click', (e) => { const b = e.target.closest('[data-rm]'); if (!b) return; toggleSave(b.dataset.rm); showSaved(); showPick(); });

// ---------- conta, login e assinatura ----------
const dLogin = $('dLogin'), dApoio = $('dApoio');
// ---------- Modo claro / escuro (10/12/2026) ----------
// Sem escolha, segue o aparelho. O botão ☀️/🌙 grava a escolha neste aparelho (pcf:tema) e vale nas próximas visitas.
const temaAtual = () => document.documentElement.dataset.theme || (matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
function mostrarTema() {
  const b = $('tema'); if (!b) return; const escuro = temaAtual() === 'dark', t = escuro ? 'Mudar para o modo claro' : 'Mudar para o modo escuro';
  b.innerHTML = (escuro ? '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M18.4 5.6L17 7M7 17l-1.4 1.4"/></svg>' : '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.2A8 8 0 0 1 9.800 4a8 8 0 1 0 10.200 10.200z"/></svg>') + '<span class="tl">Tema</span>'; b.setAttribute('aria-label', t); b.title = t;
}
// 30/12/2026 (André): a barra do navegador (topo e base da tela no iPhone) acompanha o modo escolhido, não o do aparelho.
// O Safari só relê a cor da página quando algo muda na borda da tela: por isso a faixa na base, por um instante, ao trocar.
function pintarBarra(troca) {
  const c = temaAtual() === 'dark' ? '#1c1a17' : '#eadcc2';
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => m.remove());
  const m = document.createElement('meta'); m.name = 'theme-color'; m.content = c; document.head.append(m);
  if (!troca) return;
  const f = document.createElement('div'); f.setAttribute('aria-hidden', 'true');
  f.style.cssText = `position:fixed;left:0;right:0;bottom:0;height:14px;z-index:9998;pointer-events:none;background-color:${c}`;
  document.body.append(f); setTimeout(() => f.remove(), 450);
}
if ($('tema')) {
  $('tema').addEventListener('click', () => {
    const novo = temaAtual() === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = novo; try { localStorage.setItem('pcf:tema', novo); } catch (e) {}
    mostrarTema(); pintarBarra(true);
  });
  mostrarTema(); pintarBarra();
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { mostrarTema(); pintarBarra(true); }); } catch (e) {}
}
const openD = (d) => { try { d.showModal(); } catch (e) { d.setAttribute('open', ''); } };
// ---------- Nome de usuário (10/12/2026) ----------
// Toda conta escolhe um nome único, usado em todo o site (topo, comunidade, resenhas, ranking, desafio). Na 1ª vez é obrigatório.
const dNome = $('dNome');
function pedirNome(obrigatorio) {
  if (!dNome || dNome.open) return;
  // obrigatorio: true = 1ª vez (com "Escolher depois"); 'escrever' = pedido ao escrever na comunidade; false = trocar o nome
  const esc1 = obrigatorio === 'escrever', ini = obrigatorio === true;
  dNome.dataset.obr = ini ? '1' : ''; dNome.querySelector('.mdx').hidden = ini;
  $('nmDepois').hidden = !ini; $('nmDepoisTx').hidden = !ini;
  $('nmTit').textContent = ini || esc1 ? 'Escolha seu nome de usuário' : 'Trocar nome de usuário';
  $('nmIn').value = ini || esc1 ? '' : (ME.nick || ''); $('nmMsg').textContent = ''; $('nmBtn').disabled = false;
  openD(dNome); setTimeout(() => $('nmIn').focus(), 50);
}
if (dNome) {
  dNome.addEventListener('cancel', (e) => { if (dNome.dataset.obr) e.preventDefault(); }); // na 1ª vez, Esc não fecha
  $('nmDepois').addEventListener('click', () => { LS.set('pcf:nomeDepois:' + String(ME.email || '').toLowerCase(), true); dNome.dataset.obr = ''; dNome.close(); });
  $('nmForm').addEventListener('submit', async (e) => {
    e.preventDefault(); const msg = $('nmMsg'), btn = $('nmBtn'), v = $('nmIn').value.trim();
    if (v.length < 3) { msg.textContent = 'Use de 3 a 24 caracteres.'; return; }
    btn.disabled = true; msg.textContent = 'Salvando…';
    let j = {}; try { const r = await api('/api/nome', { method: 'POST', body: JSON.stringify({ nick: v }) }); j = await r.json().catch(() => ({})); if (!r.ok) throw 0; } catch (er) { btn.disabled = false; msg.textContent = j.msg || 'Não consegui salvar agora. Tente de novo.'; return; }
    ME.nick = j.nick; LS.set('fdc:me', ME); dNome.dataset.obr = ''; dNome.close(); setMode(); try { ppMark('nome'); } catch (er) {}
    if (document.body.classList.contains('cmode')) { try { cRoute(); } catch (er) {} }
  });
}
document.addEventListener('click', (e) => { if (e.target.closest('[data-trocar-nome]')) { e.preventDefault(); pedirNome(false); } });
document.addEventListener('click', (e) => { if (e.target.closest('[data-escolher-nome]')) { e.preventDefault(); pedirNome('escrever'); } });
document.querySelectorAll('dialog [data-close]').forEach((b) => b.addEventListener('click', () => b.closest('dialog').close()));

let afterLogin = null;
function askLogin(then) { afterLogin = then || null; $('lgMsg').textContent = '';
  dLogin.querySelector('h3').textContent = then === 'criar' ? 'Criar uma conta' : 'Entrar';
  $('lgBtn').textContent = then === 'criar' ? 'Criar conta grátis' : 'Enviar link de acesso';
  $('lgTx').innerHTML = then === 'chat' ? 'O chat com o curador faz parte da assinatura. Já assina? Entre com o seu e-mail: enviamos um link de acesso, sem senha.'
    : then === 'promo' ? 'Entre com o e-mail em que você recebeu o presente para usar seu crédito de sorteio. Enviamos um link de acesso, sem senha.'
    : then === 'sugerir' ? 'Entre com seu e-mail para sugerir um filme ao acervo. Enviamos um link de acesso, sem senha. Depois do login, toque de novo em Sugerir um filme.'
    : then === 'criar' ? 'Crie sua conta grátis com seu e-mail, sem senha: enviamos um link de acesso. Você resgata <b>1 ingresso</b> e conhece <b>9 títulos</b> do acervo. <button type="button" class="lnk" data-trilha>Dica: comece pelas 7 perguntas</button>.'
    : GOOGLE ? 'Entre com a sua conta Google, num toque, ou com o seu e-mail (enviamos um link de acesso, sem senha).' : 'Digite seu e-mail. Enviamos um link de acesso, sem senha.'; openD(dLogin); setTimeout(() => $('lgEmail').focus(), 50); }
// ---------- sugerir um filme ----------
// Quem está logado manda nome, ano (opcional) e por quê (01/01/2027: saíram o Grau de Feijão e onde encontrou). O dono vê no Painel, gera o card com a IA e inclui no acervo.
const dSug = $('dSug');
async function sugMine() {
  const el = $('sgMine'); el.innerHTML = '';
  try {
    const j = await api('/api/sugestoes').then((r) => r.json());
    if (!j.items || !j.items.length) return;
    el.innerHTML = '<ul class="sgl" aria-label="Suas sugestões">' + j.items.slice(0, 5).map((x) => `<li><b>${esc(x.film || x.title + (x.year ? ' (' + x.year + ')' : ''))}</b></li>`).join('') + '</ul>';
  } catch (e) {}
}
function openSug(pre) {
  if (!ME.loggedIn) { askLogin('sugerir'); return; }
  $('sgForm').reset(); $('sgMsg').textContent = ''; $('sgY').max = new Date().getFullYear() + 1;
  if (pre) $('sgT').value = pre;
  openD(dSug); setTimeout(() => $(pre ? 'sgW' : 'sgT').focus(), 50); // 14/12/2026 (André): sem a lista das sugestões já enviadas embaixo do formulário
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-sugerir]'); if (!b) return; e.preventDefault(); openSug(b.dataset.sugerir || ''); });
$('sgForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const m = $('sgMsg'), btn = $('sgBtn'), title = $('sgT').value.trim(), year = $('sgY').value.trim();
  if (title.length < 2) { m.textContent = 'Escreva o nome do filme.'; $('sgT').focus(); return; }
  if (year && !/^\d{4}$/.test(year)) { m.textContent = 'Confira o ano de lançamento (ex.: 2013) ou deixe em branco.'; $('sgY').focus(); return; }
  if ($('sgW').value.trim().length < 3) { m.textContent = 'Conte por que você está sugerindo esse filme.'; $('sgW').focus(); return; }
  btn.disabled = true; m.textContent = 'Enviando…';
  try {
    const r = await api('/api/sugestoes', { method: 'POST', body: JSON.stringify({ title, year, motivo: $('sgW').value.trim() }) });
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { dSug.close(); askLogin('sugerir'); return; }
    if (j.ja) { m.innerHTML = `Boa escolha: esse já está no acervo, <b>${esc(j.ja)}</b>.${FULL() ? ` <button type="button" class="lnk" data-find="${esc(j.ja)}">Ver no acervo</button>` : ''}`; return; }
    if (j.repetida) { m.textContent = 'Você já tinha sugerido esse. Ele está na fila da curadoria.'; return; }
    if (j.ok) { $('sgForm').reset(); m.textContent = 'Recebemos! 🫘 A curadoria vai conferir se ele tem feijão.'; return; }
    m.textContent = j.error === 'limite' ? `Você já mandou ${j.limite || 5} sugestões hoje. Volte amanhã!` : j.error === 'ano' ? 'Confira o ano de lançamento.' : j.error === 'ano_obrigatorio' ? 'Por enquanto, informe também o ano de lançamento.' : j.error === 'motivo' ? 'Conte por que você está sugerindo esse filme.' : j.error === 'titulo' ? 'Escreva o nome do filme.' : 'Não consegui enviar agora. Tente de novo em instantes.';
  } catch (err) { m.textContent = 'Não consegui enviar agora. Tente de novo em instantes.'; }
  finally { btn.disabled = false; }
});
dSug.addEventListener('click', (e) => { if (e.target.closest('[data-find]')) dSug.close(); });
// ---------- fale conosco (30/12/2026, André): só assinante. Conversa com a equipe; o contexto é escolhido por botões ----------
// Nomes iguais aos de functions/_contato.js (ASSUNTOS). O dono lê e responde no Painel › Comunidade › Fale conosco.
const FL_CTX = { assinatura: ['Assinatura e pagamento', ['Cobrança', 'Trocar de plano', 'Cancelar', 'Reembolso']], problema: ['Problema no site', ['Entrar na conta', 'Filtros e busca', 'Sorteios', 'Chat com o curador', 'Resenhas', 'Outra parte']], filme: ['Filme do acervo', ['Informação errada', 'Dúvida sobre o filme']], ideia: ['Ideia ou elogio', []], outro: ['Outro assunto', []] };
const dFale = $('dFale'); let FL_A = '', FL_D = '';
function flCtx() {
  const chip = (k, v, n, on) => `<button type="button" data-${k}="${esc(v)}" aria-pressed="${on}">${esc(n)}</button>`;
  const sub = FL_A ? FL_CTX[FL_A][1] : [];
  $('flCtx').innerHTML = `<p>Sobre o que você quer falar?</p><div class="flchips">${Object.entries(FL_CTX).map(([k, a]) => chip('fla', k, a[0], k === FL_A)).join('')}</div>`
    + (sub.length ? `<p>Mais especificamente <small>(opcional)</small></p><div class="flchips">${sub.map((d) => chip('fld', d, d, d === FL_D)).join('')}</div>` : '');
}
function flDraw(L) {
  const el = $('flLog');
  el.innerHTML = L.map((x) => `<div class="flm${x.de === 'equipe' ? ' eq' : ''}"><p>${esc(x.msg)}</p><small>${x.de === 'equipe' ? 'Pipoca com Feijão' : esc((FL_CTX[x.assunto] || ['Mensagem'])[0] + (x.detalhe ? ' › ' + x.detalhe : ''))} · ${new Date(x.at).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}</small></div>`).join('');
  el.scrollTop = el.scrollHeight;
}
async function flLoad() {
  const r = await api('/api/contato'), j = await r.json().catch(() => ({}));
  if (!r.ok || !j.msgs) return false;
  flDraw(j.msgs); ME.fale = 0; $('faleN').hidden = true; return true;
}
function openFale() {
  if (!FULL()) return;
  $('flMsg').textContent = ''; flCtx(); openD(dFale); // o texto não enviado continua no campo se a pessoa fechar e abrir de novo
  flLoad().catch(() => false).then((ok) => { if (!ok) $('flMsg').textContent = 'Não consegui carregar suas mensagens anteriores agora.'; });
}
document.addEventListener('click', (e) => { if (e.target.closest('[data-fale]')) { e.preventDefault(); openFale(); } });
$('flCtx').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.fla) { FL_A = b.dataset.fla; FL_D = ''; } else FL_D = FL_D === b.dataset.fld ? '' : b.dataset.fld;
  const sel = b.dataset.fla ? `[data-fla="${b.dataset.fla}"]` : `[data-fld="${b.dataset.fld}"]`;
  $('flMsg').textContent = ''; flCtx(); const n = $('flCtx').querySelector(sel); if (n) n.focus();
});
$('flForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const m = $('flMsg'), btn = $('flBtn'), msg = $('flM').value.trim();
  if (btn.disabled) return;
  if (!FL_A) { m.textContent = 'Escolha o assunto da mensagem.'; return; }
  if (msg.length < 2) { m.textContent = 'Escreva sua mensagem.'; $('flM').focus(); return; }
  btn.disabled = true; m.textContent = 'Enviando…';
  try {
    const r = await api('/api/contato', { method: 'POST', body: JSON.stringify({ assunto: FL_A, detalhe: FL_D || undefined, msg }) });
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { dFale.close(); askLogin(); return; }
    if (j.ok) { $('flM').value = ''; m.textContent = 'Mensagem enviada!'; await flLoad().catch(() => {}); return; }
    m.textContent = j.error === 'limite' ? 'Você já mandou muitas mensagens hoje. Continue amanhã ou escreva para contato@pipocacomfeijao.com.br.' : j.error === 'assinante' ? 'O Fale conosco faz parte da assinatura. Escreva para contato@pipocacomfeijao.com.br.' : 'Não consegui enviar agora. Tente de novo ou escreva para contato@pipocacomfeijao.com.br.';
  } catch (err) { m.textContent = 'Não consegui enviar agora. Tente de novo ou escreva para contato@pipocacomfeijao.com.br.'; }
  finally { btn.disabled = false; }
});
// Entrar com Google: um toque, sem abrir o e-mail. A conta é a mesma do link por e-mail quando o e-mail é igual.
async function googleLogin(btn, redirect, mkt, msg) {
  if (!sb || !GOOGLE) return;
  btn.disabled = true; if (msg) msg.textContent = 'Abrindo o Google…';
  if (mkt) LS.set('fdc:mkt', Date.now()); // opt-in de novidades: gravado na conta quando ela volta do Google
  if (GCID) { // o Google mostra "pipocacomfeijao.com.br" (e não o endereço técnico do Supabase) e devolve o login direto aqui
    try {
      const nonce = rnd(), state = rnd();
      LS.set('fdc:gid', { nonce, state, at: Date.now() });
      const u = new URL('https://accounts.google.com/o/oauth2/v2/auth');
      u.search = new URLSearchParams({ client_id: GCID, redirect_uri: location.origin + '/', response_type: 'id_token', scope: 'openid email profile', nonce: await sha256hex(nonce), state, prompt: 'select_account' }).toString();
      window.fdcGo(u.toString()); return;
    } catch (e) { /* navegador sem crypto: usa o caminho padrão do Supabase */ }
  }
  const { error } = await sb.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: redirect, queryParams: { prompt: 'select_account' } } });
  if (error) { btn.disabled = false; if (msg) msg.textContent = 'Não consegui abrir o login do Google agora. Use o link por e-mail.'; }
}
const rnd = () => [...crypto.getRandomValues(new Uint8Array(16))].map((x) => x.toString(16).padStart(2, '0')).join('');
async function sha256hex(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join(''); }
window.fdcGo = (u) => location.assign(u);
// Volta do Google: o endereço traz #id_token=…&state=…; confere o state e entra no Supabase com o token (mesma conta do e-mail).
async function googleReturn() {
  const h = new URLSearchParams(location.hash.slice(1));
  if (!h.has('state') || !(h.has('id_token') || h.has('error'))) return;
  history.replaceState(null, '', location.pathname + location.search); // o token não fica no endereço
  const g = LS.get('fdc:gid', null); LS.set('fdc:gid', null);
  if (!g || h.get('state') !== g.state || Date.now() - (g.at || 0) > 30 * 60e3 || !h.get('id_token')) return; // cancelou ou não veio daqui
  let ok = false;
  try { const { data, error } = await sb.auth.signInWithIdToken({ provider: 'google', token: h.get('id_token'), nonce: g.nonce }); if (!error && data && data.session) { SESSION = data.session; ok = true; } } catch (e) {}
  if (!ok) { askLogin(); $('lgMsg').textContent = 'Não consegui entrar com o Google agora. Tente de novo ou receba o link por e-mail.'; }
}
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-google]'); if (!b) return;
  if (b.dataset.google === 'trilha') {
    track('trilha_email');
    const ans = trJoin(); LS.set('fdc:trilha', { ...(LS.get('fdc:trilha', null) || {}), a: ans, at: Date.now(), pv: TR.pv || null });
    googleLogin(b, trVolta(), $('trNews') && $('trNews').checked, $('trMsg'));
  } else {
    LS.set('filmes-apos-login', ['assinar', 'giros', 'girar', 'chat'].includes(afterLogin) ? afterLogin : '');
    googleLogin(b, location.origin + '/', $('lgNews').checked, $('lgMsg'));
  }
});
$('lgForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = $('lgEmail').value.trim(), msg = $('lgMsg'), btn = $('lgBtn');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { msg.textContent = 'Digite um e-mail válido.'; return; }
  btn.disabled = true; msg.textContent = 'Enviando…';
  LS.set('filmes-apos-login', ['assinar', 'giros', 'girar', 'chat'].includes(afterLogin) ? afterLogin : '');
  const { error } = await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + '/', data: { marketing: $('lgNews').checked, marketing_at: $('lgNews').checked ? new Date().toISOString() : null } } });
  btn.disabled = false;
  msg.innerHTML = error ? (error.status === 429 || /rate|second|segund/i.test(error.message || '') ? 'Acabamos de enviar um link para este e-mail. Confira a caixa de entrada (e o spam). Se não chegou, aguarde 1 minuto e peça de novo.' : 'Não consegui enviar agora. Tente de novo em alguns minutos.') : `Pronto! Enviamos um link de acesso para <b>${esc(email)}</b>. Abra o e-mail e toque no link (veja também o spam).`;
});

// Assinar não exige login: o visitante digita o e-mail e vai direto ao Mercado Pago.
// A conta é criada/ligada depois do pagamento (veja claimPurchase e /api/claim).
async function subscribe() {
  const btn = $('subBtn'), msg = $('subMsg');
  const body = {};
  if (!SESSION) {
    const email = $('subEmail').value.trim().toLowerCase();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email)) { msg.textContent = 'Digite o seu e-mail para continuar.'; $('subEmail').focus(); return; }
    body.email = email; body.marketing = $('subNews').checked;
  }
  { // e-mail da conta do Mercado Pago (o MP recusa o pagamento se for diferente do e-mail da assinatura)
    const mpe = $('subMpEmail').value.trim().toLowerCase();
    if (mpe && !/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(mpe)) { msg.textContent = 'Confira o e-mail da sua conta do Mercado Pago.'; $('subMpEmail').focus(); return; }
    if (mpe) body.mp_email = mpe;
  }
  body.plano = planoEscolhido(); // 'mensal' ou 'anual' (o servidor confere e define o valor)
  { const rf = LS.get('fdc:ref', null); if (rf && rf.c) body.ref = rf.c; } // veio pelo link de um amigo
  body.sid = MSID; body.src = MSRC; body.a = MATTR; // checkout iniciado e origem da 1ª visita (Fase 2 do painel)
  btn.classList.add('busy'); msg.textContent = 'Abrindo o Mercado Pago…';
  try {
    const r = await api('/api/subscribe', { method: 'POST', body: JSON.stringify(body) }); const t = await r.text(); let j = {}; try { j = JSON.parse(t); } catch (_) {}
    if (j.url) {
      if (j.claim) LS.set('fdc:claim', { c: j.claim, e: body.email, at: Date.now() });
      if (j.id) LS.set('fdc:checkout', { id: j.id, plano: j.plano, at: Date.now() }); // para a tela de volta saber o que aconteceu
      location.href = j.url; return;
    }
    msg.textContent = j.msg && ['email', 'ativa', 'limite', 'assinante', 'plano'].includes(j.error) ? j.msg : 'Não consegui abrir o pagamento agora. Tente de novo em instantes. (código ' + r.status + (j.msg ? ': ' + j.msg : j.error ? ': ' + j.error : '') + ')';
    if (j.error === 'ativa') { msg.innerHTML = esc(j.msg) + ' <button type="button" class="lnk" id="subLogin">Entrar</button>'; $('subLogin').onclick = () => { dApoio.close(); askLogin(); $('lgEmail').value = body.email; }; }
  } catch (e) { msg.textContent = 'Não consegui abrir o pagamento agora. Tente de novo em instantes. (' + String(e && e.message || e).slice(0, 120) + ')'; }
  btn.classList.remove('busy');
}
// Cartão dentro do site (01/01/2027, André). Número, validade e código são campos do próprio Mercado Pago (iframes dele):
// o site recebe só um token de uso único. Nome e CPF vão do navegador direto para o Mercado Pago, nunca para o nosso servidor.
// Liga quando o servidor manda a chave pública (/api/config para todos; /api/me só para o dono, no teste). Renovação de fundador segue no Mercado Pago.
const cartaoOn = () => (MIG ? null : (ME && ME.cartao) || CARTAO);
let CKF = [], CKMP = null, CKBAD = {}, CKN = 0, sdkP = null, CKPAG = false;
const sdkMP = () => (sdkP = sdkP || new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'https://sdk.mercadopago.com/js/v2'; s.onload = ok; s.onerror = () => { sdkP = null; s.remove(); no(new Error('sdk')); }; document.head.append(s); }));
const cpfOk = (c) => { if (!/^\d{11}$/.test(c) || /^(\d)\1+$/.test(c)) return false; const d = (n) => { let s = 0; for (let i = 0; i < n; i++) s += c[i] * (n + 1 - i); return ((s * 10) % 11) % 10; }; return d(9) === +c[9] && d(10) === +c[10]; };
function ckLimpa() { CKN++; CKF.forEach((f) => { try { f.unmount(); } catch (e) {} }); CKF = []; ['ckNum', 'ckVal', 'ckCvv'].forEach((i) => { $(i).innerHTML = ''; $(i).className = 'ckf'; }); }
// Volta para a escolha do plano (e devolve o campo de e-mail ao lugar dele)
function ckFecha() { ckLimpa(); dApoio.classList.remove('pg'); $('ckPay').hidden = $('ckErr').hidden = true; $('ckMsg').textContent = ''; document.querySelector('#dApoio .apgo').prepend($('subWho')); }
async function ckCampos() {
  ckLimpa(); const vez = CKN;
  await sdkMP(); if (vez !== CKN || $('ckPay').hidden) return;
  CKMP = CKMP || new window.MercadoPago(cartaoOn().pk, { locale: 'pt-BR' });
  const style = { color: getComputedStyle($('ckNome')).color, placeholderColor: '#6b6157', fontSize: '16px', fontFamily: 'Inter, Arial, sans-serif', height: '45px' };
  CKBAD = { cardNumber: 1, expirationDate: 1, securityCode: 1 };
  [['cardNumber', 'ckNum', '0000 0000 0000 0000', 'Número do cartão'], ['expirationDate', 'ckVal', 'MM/AA', 'Validade'], ['securityCode', 'ckCvv', '123', 'Código de segurança']].forEach(([tipo, id, placeholder, srLabel]) => {
    const f = CKMP.fields.create(tipo, { placeholder, style, srLabel, ariaRequired: true, ...(tipo === 'expirationDate' ? { mode: 'short' } : {}) }).mount(id);
    f.on('focus', () => $(id).classList.add('foc')); f.on('blur', () => $(id).classList.remove('foc'));
    f.on('validityChange', (e) => { CKBAD[tipo] = e.errorMessages && e.errorMessages.length ? 1 : 0; if (!CKBAD[tipo]) $(id).classList.remove('bad'); });
    CKF.push(f);
  });
}
const ckSemCampos = () => { $('ckMsg').textContent = 'Não consegui carregar os campos do cartão. Confira a internet ou pague pela sua conta do Mercado Pago, no link abaixo.'; };
function ckAbre() {
  const anual = planoEscolhido() === 'anual', v = anual ? 'R$ 119,90' : 'R$ 14,90';
  $('ckTit').textContent = 'Falta só o cartão'; $('ckMP').hidden = false; $('ckErr').hidden = true; $('ckMsg').textContent = '';
  $('ckPlano').textContent = 'Acervo Completo · ' + (anual ? 'Anual' : 'Mensal'); $('ckNota').textContent = anual ? 'à vista, renova a cada 12 meses' : 'renova todo mês'; $('ckValor').textContent = v;
  $('ckGoT').textContent = 'Pagar ' + v; $('ckGoS').textContent = 'Libera seu acesso na hora';
  $('ckWho').append($('subWho')); $('subWho').hidden = !!SESSION;
  const tst = !!(CARTAO && CARTAO.teste && !(ME && ME.cartao)); $('ckTeste').hidden = !tst; if (tst) $('ckMP').hidden = true; $('ckTesteV').textContent = v; const ja = tst && !CARTAO.teste.includes(planoEscolhido()); $('ckGo').disabled = ja; if (ja) $('ckMsg').textContent = `O ${anual ? 'Anual' : 'Mensal'} já foi testado por este link. Toque em "Trocar plano" e escolha o outro.`;
  $('ckPay').hidden = false; dApoio.classList.add('pg'); dApoio.scrollTop = 0;
  ckCampos().catch(ckSemCampos);
}
async function ckPagar(e) {
  e.preventDefault(); const btn = $('ckGo'), msg = $('ckMsg'); if (btn.disabled) return;
  const body = {}, nome = $('ckNome').value.trim(), cpf = $('ckCpf').value.replace(/\D/g, '');
  const falta = (t, el) => { msg.textContent = t; if (el) { if (el.classList.contains('ckf')) el.classList.add('bad'); if (el.tagName === 'INPUT') el.focus(); else el.scrollIntoView({ block: 'center' }); } };
  if (!SESSION) {
    const em = $('subEmail').value.trim().toLowerCase();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(em)) return falta('Digite o seu e-mail para continuar.', $('subEmail'));
    body.email = em; body.marketing = $('subNews').checked;
  }
  if (!CKF.length) return falta('Os campos do cartão ainda não carregaram. Espere alguns segundos.');
  for (const [t, id, m] of [['cardNumber', 'ckNum', 'Confira o número do cartão.'], ['expirationDate', 'ckVal', 'Confira a validade do cartão.'], ['securityCode', 'ckCvv', 'Confira o código de segurança.']]) if (CKBAD[t]) return falta(m, $(id));
  if (nome.split(/\s+/).length < 2) return falta('Digite o nome completo, como está no cartão.', $('ckNome'));
  if (!cpfOk(cpf)) return falta('Confira o CPF do titular do cartão.', $('ckCpf'));
  // Enquanto confirma, a janela não fecha (senão o resultado sumiria da tela).
  const trava = (on) => { CKPAG = on; btn.disabled = $('ckBack').disabled = $('ckMP').disabled = dApoio.querySelector('.mdx').disabled = on; };
  trava(true); msg.textContent = 'Confirmando o pagamento… não feche esta janela.'; $('ckErr').hidden = true;
  let tk = null, rede = !navigator.onLine;
  try { tk = await CKMP.fields.createCardToken({ cardholderName: nome, identificationType: 'CPF', identificationNumber: cpf }); } catch (x) { rede = rede || !navigator.onLine || /network|fetch/i.test(String((x && x.message) || x)); }
  if (!tk || !tk.id) { trava(false); return falta(rede ? 'A internet caiu antes do envio, e nada foi cobrado. Confira a conexão e tente de novo.' : 'O Mercado Pago não aceitou os dados do cartão. Confira o número, a validade e o código.'); }
  if (TESTE) body.teste = TESTE;
  body.plano = planoEscolhido(); body.cartao = { token: tk.id, device: window.MP_DEVICE_SESSION_ID || '' };
  { const rf = LS.get('fdc:ref', null); if (rf && rf.c) body.ref = rf.c; }
  body.sid = MSID; body.src = MSRC; body.a = MATTR;
  let j; try { j = await api('/api/subscribe', { method: 'POST', body: JSON.stringify(body) }).then((r) => r.json()); } catch (x) { j = { error: 'incerto', msg: 'A conexão caiu antes da resposta, e ainda não sabemos se a assinatura foi criada. Não tente de novo agora: se tiver dado certo, avisamos por e-mail.' }; }
  trava(false); msg.textContent = '';
  if (j.situacao) {
    if (j.claim) LS.set('fdc:claim', { c: j.claim, e: body.email, at: Date.now() });
    LS.set('fdc:checkout', { id: j.id, plano: j.plano, at: Date.now() });
    $('ckNome').value = $('ckCpf').value = ''; dApoio.close(); scrollTo({ top: 0 });
    if (j.claim) { claimPurchase.id = j.id; await claimPurchase(true); return; }
    const ok = $('okMsg'); ok.hidden = false; ok.textContent = '⏳ Confirmando sua assinatura…';
    for (let i = 0; i < 6; i++) { await refreshMe().catch(() => {}); if (ME.status === 'authorized') break; await new Promise((r) => setTimeout(r, 4000)); }
    if (ME.status === 'authorized') { ok.textContent = '🎉 Assinatura ativa! O acervo completo já está liberado.'; LS.set('fdc:checkout', null); } else await voltaCheckout(j.id);
    return;
  }
  ckCampos().catch(ckSemCampos); // o token do cartão é de uso único: para tentar de novo, campos novos
  if (j.error === 'recusado') {
    $('ckTit').textContent = 'Vamos tentar de novo'; $('ckGoT').textContent = 'Tentar de novo'; $('ckGoS').textContent = $('ckPlano').textContent.split(' · ')[1] + ' · ' + $('ckValor').textContent;
    $('ckErr').innerHTML = '<b>O pagamento não foi aprovado</b>O cartão não passou na conferência do Mercado Pago, e a assinatura não foi criada.<span>• Tente com outro cartão</span><span>• Ou pague pela sua conta do Mercado Pago, no link abaixo</span>';
    $('ckErr').hidden = false; dApoio.scrollTop = 0; return;
  }
  $('ckMP').hidden = ['incerto', 'andamento'].includes(j.error); // sem saber se o 1º deu certo, não oferece um segundo pagamento
  msg.textContent = j.msg || 'Não consegui concluir agora. Tente de novo em instantes.';
  if (j.error === 'ativa') { msg.innerHTML = esc(j.msg) + ' <button type="button" class="lnk" id="ckLogin">Entrar</button>'; $('ckLogin').onclick = () => { dApoio.close(); askLogin(); $('lgEmail').value = body.email; }; }
}
$('ckForm').addEventListener('submit', ckPagar);
$('ckBack').addEventListener('click', ckFecha);
$('ckMP').addEventListener('click', () => { ckFecha(); dApoio.classList.remove('ckt'); $('subWho').hidden = !!SESSION; $('subMsg').textContent = 'Toque em Assinar para continuar no Mercado Pago.'; $('subBtn').focus(); });
$('ckCpf').addEventListener('input', (e) => { const d = e.target.value.replace(/\D/g, '').slice(0, 11); e.target.value = [d.slice(0, 3), d.slice(3, 6), d.slice(6, 9)].filter(Boolean).join('.') + (d.length > 9 ? '-' + d.slice(9) : ''); e.target.classList.remove('bad'); });
$('ckNome').addEventListener('input', (e) => e.target.classList.remove('bad'));
dApoio.addEventListener('cancel', (e) => { if (CKPAG) e.preventDefault(); });
dApoio.addEventListener('close', ckFecha);
// Planos (dez/2026): mensal R$ 14,90 todo mês · anual R$ 119,90 cobrado de uma vez a cada 12 meses (≈ R$ 9,99/mês só para comparar).
const PLANO_TXT = {
  mensal: { nota: 'No cartão · R$ 14,90 cobrados todo mês · cancele quando quiser', btn: 'Mensal · R$ 14,90 por mês no cartão' },
  anual: { nota: 'No cartão · R$ 119,90 cobrados de uma vez agora e renovados a cada 12 meses · não é parcelado · cancele quando quiser', btn: 'Anual · R$ 119,90 por ano no cartão' },
  fundador: { nota: 'No cartão · R$ 9,99 cobrados todo mês, o seu preço de fundador · cancele quando quiser', btn: 'Fundador · R$ 9,99 por mês no cartão' },
};
const FUND_HTML = () => '<label class="pl pl-fund"><input type="radio" name="plano" value="fundador"><i class="plr" aria-hidden="true"></i><span class="pli"><span class="plk">Mensal de fundador <em class="plt">Seu preço de sempre</em></span><span class="pls">cobrado todo mês</span></span><span class="plp"><span class="plv"><b>R$ 9,99</b>/mês</span></span></label>';
const planoEscolhido = () => { const r = document.querySelector('#dApoio input[name="plano"]:checked'); return r && ['mensal', 'fundador'].includes(r.value) ? r.value : 'anual'; };
let MIG = null; // migração para a conta do CNPJ: { fundador, ate } (vem do /api/me)
// 10/12/2026 (Ciclo 1, checkout): resumo com o que é cobrado hoje e a data da renovação.
const dataBR = (d) => d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit', year: 'numeric' });
const maisMeses = (n) => { const d = new Date(); d.setMonth(d.getMonth() + n); return d; };
// 13/12/2026 (André): resumo enxuto (o valor e a forma de cobrança já estão no card do plano e no botão)
const RESUMO = { mensal: () => 'Renova todo mês · Cancele quando quiser', anual: () => 'Não é parcelado · Cancele quando quiser' };
function mostraPlano() { const k = planoEscolhido(), t = PLANO_TXT[k]; $('plNota').textContent = MIG ? t.nota.replace(' cobrados de uma vez agora e renovados', ' cobrados de uma vez na data acima e renovados').replace(' cobrados todo mês', ' cobrados todo mês a partir da data acima') : RESUMO[k] ? RESUMO[k]() : t.nota; $('subSmall').textContent = t.btn; $('subMsg').textContent = ''; if (linkMorto()) $('subMsg').textContent = LINK_MORTO; }
document.querySelector('#dApoio .planos').addEventListener('change', (e) => { if (e.target.name === 'plano') mostraPlano(); }); // delegado: a opção de fundador é criada depois
$('mpOutro').addEventListener('click', () => { $('subMp').hidden = false; $('mpOutro').hidden = true; $('mpOutro').setAttribute('aria-expanded', 'true'); const me = $('subMpEmail'); if (SESSION && me.value.trim().toLowerCase() === String(SESSION.user.email || '').toLowerCase()) me.select(); me.focus(); });
function openApoio(paywall, mig) { track('assinar'); $('subMsg').textContent = ''; $('subWho').hidden = !!SESSION;
  { const n = $('dia1Nota'); if (n) { const h = mig ? '' : dia1HTML(); n.innerHTML = h; n.hidden = !h; } }
  // Migração (fundadores): Anual ou Mensal de fundador (preço de sempre); nada é cobrado agora, a nova começa quando a atual renovaria.
  MIG = mig || null; ckFecha(); dApoio.classList.toggle('ckt', !!cartaoOn());
  // 11/12/2026 (Plano do funil, seção 8): nada de fundador na página nem no código da janela; a opção só é criada
  // para o próprio fundador, na renovação dele (tratado de forma pessoal e à parte).
  if (MIG && MIG.fundador && !document.querySelector('#dApoio .pl-fund')) document.querySelector('#dApoio .pl-mensal').insertAdjacentHTML('beforebegin', FUND_HTML());
  { const fund = !!(MIG && MIG.fundador), pf = document.querySelector('#dApoio .pl-fund'); if (pf) pf.hidden = !fund; document.querySelector('#dApoio .pl-mensal').hidden = fund;
    const n = $('migNota'); n.hidden = !MIG;
    if (MIG) { const d = MIG.ate ? new Date(new Date(MIG.ate).getTime() - 3 * 864e5) : null; const quando = d && d > Date.now() ? d.toLocaleDateString('pt-BR') : 'hoje';
      n.innerHTML = `🔄 <b>Renovação da sua assinatura</b> (o Pipoca com Feijão agora recebe pela conta da empresa). <b>Nada é cobrado agora:</b> a nova assinatura começa em <b>${esc(quando)}</b>, quando a atual renovaria, e a atual é cancelada sozinha. Seu acesso continua igual.`; }
    // 13/12/2026 (André): o +5 do Anual só vale assinando em até 24 h depois do ingresso (sem exceções).
    // 30/12/2026 (André): o bônus aparece na oferta também para quem ainda não resgatou o ingresso (com a regra) e para o dono.
    // Quem já perdeu o prazo, quem já assina e quem está renovando não veem: para eles o bônus não vale.
    { const ate = MIG ? 0 : anualAte(), pode = !MIG && (ME.admin || (!FULL() && !PK().trilha_done)), n = RWD.anual || 5;
      const pg = document.querySelector('#dApoio .pl-anual .plg'), ab = $('anualBon'); pg.textContent = `🎁 +${n} créditos`; pg.hidden = ab.hidden = !(ate || pode);
      ab.innerHTML = ate ? `🎁 Assine o Anual até <b>${ateTxt(ate)}</b> e ganhe <b>+${n} créditos</b> para usar no chat` : `🎁 No Anual, <b>+${n} créditos</b> para usar no chat, assinando em até ${ANUAL_H} h depois de resgatar seu ingresso grátis`; } }
  { const an = document.querySelector('#dApoio input[name="plano"][value="anual"]'); if (an) { an.checked = true; mostraPlano(); } } // abre sempre com o Anual marcado
  if (!MIG && CARTAO && CARTAO.teste && !CARTAO.teste.includes('anual')) { document.querySelector('#dApoio input[name="plano"][value="mensal"]').checked = true; mostraPlano(); } // link de teste: abre no plano que falta testar
  { const me = $('subMpEmail'); if (!me.value && SESSION && SESSION.user && SESSION.user.email) me.value = SESSION.user.email; me.placeholder = SESSION ? 'E-mail da sua conta do Mercado Pago' : 'E-mail da sua conta do Mercado Pago';
    // O campo do e-mail do Mercado Pago fica recolhido: só aparece para quem toca em "usa outro e-mail?" (ou já tinha trocado antes).
    const mine = SESSION && SESSION.user ? String(SESSION.user.email || '').toLowerCase() : '';
    const aberto = !!me.value.trim() && me.value.trim().toLowerCase() !== mine; $('subMp').hidden = !aberto; $('mpOutro').hidden = aberto; $('mpOutro').setAttribute('aria-expanded', String(aberto)); }
  $('payHead').hidden = $('payEnd').hidden = !paywall; openD(dApoio); } // o cartão com o preço aparece sempre (6E)
// Paywall: depois das 3 indicações grátis (ou ao tocar num recurso bloqueado).
// 10/12/2026 (Ciclo 1): botões dos planos da página de vendas (/assinatura e home): abrem a janela de assinatura com o plano marcado.
function abrirPlano(p) {
  if (FULL() && !ME.admin) { const j = $('asJa'); if (j) { j.hidden = false; j.scrollIntoView({ behavior: 'smooth', block: 'center' }); } return; }
  openApoio(false);
  const r = document.querySelector(`#dApoio input[name="plano"][value="${p}"]`); if (r && !r.closest('[hidden]')) { r.checked = true; mostraPlano(); }
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-plano]'); if (b) { e.preventDefault(); abrirPlano(b.dataset.plano); } });
if (document.body.classList.contains('salespage')) track('assinar');
// 13/12/2026 (André): Voltar na página de planos vai sempre para a página inicial (onde ficam os 3 ingressos); o link é o próprio href="/"
// 12/12/2026 (vídeo de teste): o cabeçalho "Você já descobriu três filmes…" só com a Maratona completa (antes aparecia com 1 de 3,
// porque os ingressos guardados já contam como usados) e nunca quando a pessoa vem da própria conclusão, que já diz isso.
const openPaywall = (src) => { document.querySelectorAll('dialog[open]').forEach((d) => d.id !== 'dApoio' && d.close()); const P = PK(); openApoio(!!(P.ready && !P.left && !P.pend && P.trilha_done) && !(src && src.closest && src.closest('.mfim2'))); };
document.addEventListener('click', (e) => {
  if (e.target.closest('[data-paywall]')) { e.preventDefault(); openPaywall(e.target); }
  if (e.target.closest('[data-trilha]')) { e.preventDefault(); if (e.target.closest('#hero')) track('cta'); if (dLogin.open) dLogin.close(); openTrilha(); }
});
// Volta do Mercado Pago de quem assinou sem login: entra na conta sem precisar abrir o e-mail.
// poll = voltou agora do Mercado Pago (mostra o aviso e tenta por ~40 s). Sem poll: uma conferência silenciosa.
// 10/12/2026 (Ciclo 1, checkout): a volta do Mercado Pago explica o que aconteceu, consultando a situação da assinatura
// (/api/checkout, só leitura). O acesso continua dependendo do aviso do Mercado Pago, nunca desta consulta.
const CK_MSG = {
  aprovada: '✅ O Mercado Pago aprovou o pagamento. Estamos liberando o seu acesso: pode levar alguns minutos, e avisamos por e-mail.',
  pendente: '⏳ A assinatura ainda não foi concluída no Mercado Pago. Se você terminou o pagamento, a confirmação chega em alguns minutos (avisamos por e-mail).',
  nao_concluida: '⚠️ O pagamento não foi concluído no Mercado Pago, então a assinatura não foi criada.',
  desconhecida: 'Ainda não recebemos a confirmação do Mercado Pago. Se você concluiu o pagamento, a liberação chega em alguns minutos: avisamos por e-mail.',
};
async function voltaCheckout(id) {
  const ck = LS.get('fdc:checkout', null); id = id || (ck && Date.now() - (ck.at || 0) < 864e5 ? ck.id : '');
  let s = 'desconhecida';
  if (id) { try { const j = await fetch('/api/checkout?id=' + encodeURIComponent(id)).then((r) => r.json()); if (CK_MSG[j.situacao]) s = j.situacao; } catch (e) {} }
  const ok = $('okMsg'); ok.hidden = false;
  ok.innerHTML = esc(CK_MSG[s]) + (s === 'pendente' || s === 'nao_concluida' ? ' <button type="button" class="lnk" data-paywall>Tentar de novo</button>' : '');
  if (s === 'nao_concluida') LS.set('fdc:checkout', null);
  return s;
}
async function claimPurchase(poll) {
  const cl = LS.get('fdc:claim', null); if (!cl || !cl.c) return false;
  if (Date.now() - (cl.at || 0) > 7 * 864e5) { LS.set('fdc:claim', null); return false; }
  const ok = $('okMsg'); if (poll) { ok.hidden = false; ok.textContent = '⏳ Confirmando sua assinatura…'; }
  for (let i = 0; i < (poll ? 10 : 1); i++) {
    let j = {}; try { j = await fetch('/api/claim', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ claim: cl.c }) }).then((r) => r.json()); } catch (e) {}
    if (j.status === 'ok') {
      LS.set('fdc:claim', null);
      const { error } = await sb.auth.verifyOtp({ token_hash: j.token_hash, type: j.type });
      ok.hidden = false;
      if (!error) { const { data } = await sb.auth.getSession(); SESSION = data.session; await refreshMe(); ok.innerHTML = '🎉 Assinatura ativa! Você já está dentro do acervo completo. Enviamos um e-mail para confirmar o seu endereço.'; return true; }
      ok.innerHTML = `🎉 Assinatura ativa! Enviamos o link de acesso para <b>${esc(j.email)}</b>.`; return true;
    }
    if (j.status === 'email') { LS.set('fdc:claim', null); ok.hidden = false; ok.innerHTML = `🎉 Assinatura ativa! Como <b>${esc(j.email || cl.e || 'este e-mail')}</b> já tinha conta, enviamos um link de acesso para esse e-mail.`; return true; }
    if (j.status === 'usado' || j.status === 'expirado' || j.error) { LS.set('fdc:claim', null); if (poll) ok.hidden = true; return false; }
    if (poll) await new Promise((r) => setTimeout(r, 4000)); // pagamento ainda sendo aprovado
  }
  if (poll) await voltaCheckout(claimPurchase.id || '');
  return false;
}
// Conta criada pela assinatura sem login: ao entrar pelo link do e-mail, derruba as outras sessões
// (protege contra quem pagou digitando o e-mail de outra pessoa) e confirma o e-mail se houver código (?v=).
async function claimGuard() {
  if (!SESSION) return;
  const am = (SESSION.user && SESSION.user.app_metadata) || {};
  const v = LS.get('fdc:v', '');
  if (am.claim_unverified && URL_LOGIN) await sb.auth.signOut({ scope: 'others' }).catch(() => {});
  if (v) { try { await api('/api/claim-verify', { method: 'POST', body: JSON.stringify({ v }) }); } catch (e) {} LS.set('fdc:v', ''); }
}
$('subBtn').addEventListener('click', () => linkMorto() ? ($('subMsg').textContent = LINK_MORTO) : (dApoio.classList.contains('ckt') ? ckAbre() : subscribe()));
$('apoiar').addEventListener('click', () => openApoio());
$('entrar').addEventListener('click', async () => {
  if (SESSION) { try { ['fdc:me', 'fdc:cat', 'fdc:chat', 'fdc:conv', 'fdc:prev', 'fdc:trilha', 'pcf:painel2fa'].forEach((k) => localStorage.removeItem(k)); } catch (e) {} CHM = []; CH = { chat: null, on: true }; CONV = newConv(); PREV = null; await sb.auth.signOut({ scope: 'local' }).catch(() => {}); /* sai só deste aparelho */ SESSION = null; D = []; ME = { loggedIn: false }; tab = 'all'; setMode(); return; }
  askLogin();
});

// ---------- Pix (pacotes do chat dos assinantes; a compra de indicações foi encerrada na Etapa 1) ----------
const dGiros = $('dGiros');
const brl = (v) => 'R$ ' + v.toFixed(2).replace('.', ',');
let gTimer = null;
// 11/12/2026 (André): sem Pix enquanto MEI. Créditos só no cartão (Checkout do Mercado Pago).
dGiros.addEventListener('close', () => clearInterval(gTimer));
// Gera um Pix (indicações ou pacote do chat) e acompanha até ser pago.
async function startPix(body, onPaid) {
  const msg = $('gMsg'); msg.textContent = 'Preparando o pagamento…'; $('gTit').textContent = 'Pagamento';
  const r = await api('/api/giros', { method: 'POST', body: JSON.stringify(body) }); const txt = await r.text(); let j = {};
  try { j = JSON.parse(txt); } catch (e) { throw new Error(`Não consegui gerar o Pix agora (erro ${r.status}). Tente de novo em instantes.`); }
  if (r.ok && j.url) { // cartão: vai para o Checkout do Mercado Pago e volta em /?creditos=<pedido>
    LS.set('pcf:compra', { oid: j.oid, qty: j.qty, at: Date.now() }); msg.textContent = 'Abrindo o pagamento no Mercado Pago…'; location.href = j.url; return;
  }
  throw new Error(j.msg || 'Não consegui abrir o pagamento agora. Tente de novo em instantes.'); // sem Pix (MEI): só o Checkout no cartão
}


// ---------- chat de indicação personalizada ----------
const dChat = $('dChat'), chLog = $('chLog'), chIn = $('chIn');
const md = (t) => esc(t).replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\*/g, '');
let CH = { chat: null, on: true }, CHM = LS.get('fdc:chat', []) || [], CHF = {}, CHQ = false;
// 30/12/2026: de quem são as conversas guardadas neste aparelho (uma conta nunca vê nem herda a conversa de outra)
let CHDE = LS.get('pcf:chatde', '') || (LS.get('fdc:me', null) || {}).email || '';
// Conversas de antes do conserto (30/12, 18h30) não foram guardadas na conta: o que restou no aparelho é enviado uma vez.
async function chRecupera() {
  const eu = (SESSION && SESSION.user && SESSION.user.email) || ''; if (!eu) return;
  if (CHDE.toLowerCase() !== eu.toLowerCase()) { CHM = []; LS.set('fdc:chat', []); }
  CHDE = eu; LS.set('pcf:chatde', eu);
  const feito = LS.get('pcf:chatrec', []) || []; if (feito.includes(eu)) return;
  const msgs = CHM.filter((m) => m.at && Date.parse(m.at) < Date.parse('2026-12-30T21:30:00Z')).slice(-30).map((m) => ({ role: m.role, content: m.content, at: m.at, conv: m.conv, films: (m.films || []).map((f) => f.t || f) }));
  if (msgs.length) { const r = await api('/api/chat-recuperar', { method: 'POST', body: JSON.stringify({ msgs }) }).catch(() => null); if (!r || !r.ok) return; }
  LS.set('pcf:chatrec', [...feito, eu].slice(-10));
}
// Conversa atual. Na conta grátis, cada conversa que entrega um filme usa 1 indicação; dúvidas depois dela não gastam.
const newConv = () => { const c = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now()).replace(/[^A-Za-z0-9]/g, '').slice(0, 24); LS.set('fdc:conv', c); return c; };
let CONV = LS.get('fdc:conv', '') || newConv();
const FREECHAT = () => CH.mode === 'picks';
// 29/12/2026 (André): na conta grátis o chat é só a seção de dúvidas, com perguntas em botões e respostas fixas (functions/_duvidas.js), sem
// campo para digitar e sem IA. Exceção: quem comprou indicações antes ainda conversa enquanto tiver saldo.
const DUVCHAT = () => !!SESSION && !!ME.loggedIn && !FULL() && !ME.admin && !MCHAT && !(CH.mode === 'picks' && CH.chat > 0);
let DUVC = 0, DUVQ = [];
const duvResp = (R, pl) => R.map((b) => (Array.isArray(b) ? `<ul>${b.map((x) => `<li>${md(x)}</li>`).join('')}</ul>` : `<p>${md(b)}</p>`)).join('') + (pl ? '<button type="button" class="ok" data-paywall>Conhecer os planos</button>' : '');
function duvDraw() {
  const S = CH.duv || LS.get('pcf:duv', null), box = $('chDuv'); if (!S) { box.innerHTML = '<p class="msg">Carregando as perguntas…</p>'; return; }
  if (!S[DUVC]) DUVC = 0;
  box.innerHTML = `<div class="chcats" role="tablist" aria-label="Assuntos">${S.map(([t], i) => `<button type="button" role="tab" aria-selected="${i === DUVC}" class="${i === DUVC ? 'on' : ''}" data-dc="${i}">${esc(t)}</button>`).join('')}</div><div class="chqs">${S[DUVC][1].map(([q], i) => `<button type="button" data-dq="${i}"${DUVQ.includes(q) ? ' class="lida"' : ''}>${esc(q)}</button>`).join('')}</div><button type="button" class="chmais" data-dmais>Ver outras perguntas</button>`;
  const on = box.querySelector('.chcats .on'), C = box.querySelector('.chcats'); if (on) C.scrollLeft = Math.max(0, on.offsetLeft - C.offsetLeft - 24);
}
function duvLog() { chLog.innerHTML = ''; DUVQ = []; $('chDuv').classList.remove('fechado'); chSay('a', '<b>Tire suas dúvidas</b><br>Escolha um assunto e toque na pergunta.', 'duvi'); }
const convMsgs = () => CHM.filter((m) => m.conv === CONV);
// Assinante: depois de 3 horas parado, a conversa recomeça do zero: a IA esquece as mensagens anteriores
// (que continuam na tela, acima de "Nova conversa", e guardadas na conta).
const CHAT_TTL = 3 * 3600e3;
const chFresh = () => { if (FREECHAT()) return false; /* conta grátis: a conversa é a da indicação (dúvidas sobre o filme seguem sem gastar) */ const last = CHM[CHM.length - 1], t = last && Date.parse(last.at || ''); if (Number.isFinite(t) && Date.now() - t > CHAT_TTL) { CONV = newConv(); return true; } return false; };
// 12/12/2026 (André): assinante: cada filme indicado usa 1 crédito. Antes de cada pedido a pessoa escolhe o caminho:
// "Quero logo a indicação" (1 filme · 1 crédito) ou "Quero especificar mais" (perguntas grátis e depois 2 filmes · 2 créditos).
// Depois de uma indicação, também "É só uma dúvida" (não gasta). A escolha vale até o próximo filme chegar.
let CHE = LS.get('fdc:che', null), CHPEND = '', CHLAST = '';
const cheAtual = () => (CHE && CHE.c === CONV ? CHE.e : null);
const cheSet = (e) => { CHE = e ? { c: CONV, e } : null; LS.set('fdc:che', CHE); };
const chPrecisaEscolher = () => !FREECHAT() && !cheAtual();
function chEscolha(t) {
  CHPEND = t; chIn.value = '';
  chLog.querySelectorAll('.chesc').forEach((x) => x.remove());
  const n = CH.chat, depois = convMsgs().some((m) => m.role === 'assistant' && m.films && m.films.length);
  const dois = ME.admin || !(n < 2);
  const box = document.createElement('div'); box.className = 'chesc';
  box.innerHTML = `<p>Como você prefere?</p><div class="chq"><button type="button" data-e="logo">🎯 Quero logo a indicação<small>1 filme · 1 crédito</small></button><button type="button" data-e="conversa">💬 Quero especificar mais<small>${dois ? 'perguntas grátis + 2 filmes · 2 créditos' : 'perguntas grátis + 1 filme · 1 crédito (seu saldo)'}</small></button>${depois ? '<button type="button" data-e="duvida">❓ É só uma dúvida<small>não gasta crédito</small></button>' : ''}<button type="button" data-e="papo" class="chpapo">🎙️ Não quero indicação, quero conversar sobre filmes<small>cada mensagem · 1 crédito · aprofunda a análise do seu perfil</small></button></div>`;
  box.addEventListener('click', (e) => { const b = e.target.closest('button[data-e]'); if (!b || $('chSend').disabled) return;
    box.remove(); cheSet(b.dataset.e); chIn.value = CHPEND; CHPEND = ''; $('chForm').requestSubmit(); });
  chSay('u', esc(t)).classList.add('chpend'); chLog.append(box); chScroll(box);
  $('chMsg').textContent = 'Cada filme indicado usa 1 crédito. Perguntas e dúvidas não gastam.';
}
const convFilm = () => { const m = convMsgs().find((x) => x.role === 'assistant' && x.films && x.films.length); return m ? m.films[0] : null; };
// 6F: a rolagem acontece só dentro da conversa (chLog), nunca na página.
const chScroll = (el) => { const top = el ? el.offsetTop - chLog.offsetTop - 6 : chLog.scrollHeight; try { chLog.scrollTo({ top, behavior: 'smooth' }); } catch (e) { chLog.scrollTop = top; } };
const chSay = (role, html, cls = '') => { const el = document.createElement('div'); el.className = 'chm ' + role + (cls ? ' ' + cls : ''); el.innerHTML = html; chLog.append(el); chLog.scrollTop = chLog.scrollHeight; return el; };
const chFilm = (f) => { const el = document.createElement('div'); el.className = 'chf';
  const d = [f.t, '', 0, '', f.y]; const m = [f.c, f.g, f.m ? (f.m >= 60 ? Math.floor(f.m / 60) + 'h' + (f.m % 60 ? String(f.m % 60).padStart(2, '0') + 'min' : '') : f.m + 'min') : '', f.r != null ? 'IMDb ' + String(f.r).replace('.', ',') : ''].filter(Boolean).join(' · ');
  const v = CHF[f.t] || '';
  el.innerHTML = `<b>${esc(f.t)}</b><p>${esc(f.s || '')}</p><small>${esc(m)}</small>${litHTML(f.a)}`
    + `<div class="chact"><button type="button" class="chsv${SV.has(f.t) ? ' on' : ''}">${SV.has(f.t) ? '✓ Na sua lista' : '＋ Salvar na lista'}</button>`
    + `<span>Gostou da indicação?</span><button type="button" class="chv${v === 'bom' ? ' on' : ''}" data-v="bom" aria-label="Boa indicação">👍</button><button type="button" class="chv${v === 'ruim' ? ' on' : ''}" data-v="ruim" aria-label="Indicação ruim">👎</button></div>`;
  el.querySelector('.chsv').addEventListener('click', (e) => {
    const row = [f.t, '', 0, '', f.y, f.c, '', f.s, f.g, f.r, f.o, f.m, ''];
    toggleSave(f.t, row); const on = SV.has(f.t);
    document.querySelectorAll('.chf').forEach((x) => { if (x.dataset.t === f.t) { const b = x.querySelector('.chsv'); b.classList.toggle('on', on); b.textContent = on ? '✓ Na sua lista' : '＋ Salvar na lista'; } });
  });
  el.querySelectorAll('.chv').forEach((b) => b.addEventListener('click', () => {
    const nv = CHF[f.t] === b.dataset.v ? '' : b.dataset.v; if (nv) CHF[f.t] = nv; else delete CHF[f.t];
    document.querySelectorAll('.chf').forEach((x) => { if (x.dataset.t === f.t) x.querySelectorAll('.chv').forEach((y) => y.classList.toggle('on', y.dataset.v === nv)); });
    api('/api/chat-feedback', { method: 'POST', body: JSON.stringify({ title: f.t, vote: nv }) }).catch(() => {});
    if (nv) $('chMsg').textContent = nv === 'bom' ? 'Valeu! Vamos indicar mais filmes nessa linha.' : 'Anotado! Vamos acertar mais na próxima.';
  }));
  el.insertAdjacentHTML('afterbegin', filmArt(f.t, f.p, f.y, f.l)); el.dataset.t = f.t; chLog.append(el); };
// 11/12/2026 (Ciclo 2): primeira conversa do assinante com o curador: como funciona e o custo, em poucas linhas.
const CH_INTRO = () => `<b>Seu curador está pronto 🎬</b><br>A cada pedido, você escolhe: a indicação na hora (1 filme) ou especificar mais o que deseja (o curador faz até 2 perguntas e indica 2 filmes).<br><small>Cada filme indicado usa 1 crédito${CH.chat != null ? ` (você tem ${CH.chat})` : ''}. Perguntas e dúvidas não gastam.</small>`;
function chDrawLog() {
  if (dChat.classList.contains('duv') && DUVCHAT()) { duvLog(); return; }
  chLog.innerHTML = ''; $('chClr').hidden = !CHM.length;
  if (FULL() && !ME.admin && !CHM.some((m) => m.role === 'user')) chSay('a', CH_INTRO(), 'intro');
  let last;
  CHM.forEach((m, i) => {
    if (i && (m.conv || null) !== last && (m.conv || last)) chSay('a', 'Nova conversa', 'sep');
    last = m.conv || null;
    chSay(m.role === 'user' ? 'u' : 'a', m.role === 'user' ? esc(m.content) : md(String(m.content || '').replace(/\n?[ \t]*\**ESCLARECER\**:[^\n]*/gi, '').replace(/^[ \t]*\**(?:pipoca com feij[ãa]o|pipoca|feij[ãa]o|j[ãa]o|pcf|curador(?:a)?|assistente)\**[ \t]*:\**[ \t]*/gim, '').trim())); (m.films || []).forEach(chFilm); // 12/12/2026: conversas antigas sem a linha de controle
  });
  if (CHM.length && !convMsgs().length) chSay('a', 'Nova conversa', 'sep');
  $('chSug').hidden = convMsgs().length > 0;
}
function chDraw() {
  const duv = DUVCHAT(); if (duv !== dChat.classList.contains('duv')) { dChat.classList.toggle('duv', duv); if (duv) duvLog(); else chDrawLog(); }
  $('chDuv').hidden = !duv; if (duv) duvDraw();
  const n = CH.chat, free = FREECHAT(), done = free && convFilm();
  // Conta grátis: pode conversar se ainda tem indicação ou se esta conversa já trouxe o filme (dúvidas não gastam).
  const can = free ? !!done || n > 0 : n > 0;
  $('chBal').textContent = n == null ? '' : free ? (n > 0 ? `🎟️ ${n} ${pl(n, 'indicação disponível', 'indicações disponíveis')} pelo chat` : '') : n > 0 ? `💬 Você tem ${n} ${pl(n, 'crédito', 'créditos')}` : '🔒 Você não tem créditos disponíveis';
  $('chWal').hidden = !!MCHAT || !WAL_OK; // carteira também dentro do chat, ao lado do saldo
  $('chDone').hidden = !done;
  if (done) $('chDone').innerHTML = `🎟️ Esta conversa já trouxe sua indicação: <b>${esc(done.t)}</b>. Tire dúvidas sobre ela à vontade, sem gastar nada${n > 0 ? ', ou toque em <b>Nova indicação</b>' : ''}.`;
  $('chNew').hidden = !convMsgs().length; $('chNew').textContent = free ? '＋ Nova indicação' : '＋ Nova conversa';
  $('chWal').hidden = free;
  const pay = free && !can && CH.on, buy = !free && n === 0 && CH.on;
  $('chPay').hidden = !pay; $('chBuy').hidden = !buy; if (pay) $('chPay').innerHTML = chPayHTML();
  $('chSug').hidden = convMsgs().length > 0 || buy || pay; document.querySelector('.chrule').hidden = buy || pay || !CH.on; $('chForm').hidden = buy || pay || !CH.on;
  $('chBuyTx').textContent = CHM.length ? 'Seus créditos acabaram. Compre 5 créditos por R$ 9,90 ou 10 por R$ 12,90 no cartão, ou ganhe participando:' : 'Cada filme indicado pelo chat usa 1 crédito. Compre um pacote no cartão ou ganhe participando:';
  $('chSubB').parentElement.hidden = FULL();
  $('chatFab').dataset.modo = getModo();
  mcChrome();
  $('chatFab').innerHTML = `<img src="${FAB_IMG()}" alt="" width="40" height="40" draggable="false">` + `<span class="ft">${duv ? 'Tire suas dúvidas' : 'Não sei o que assistir'}</span>` + (!duv && (n === 0 || !SESSION) ? ' <span class="lk" aria-hidden="true">🔒</span>' : '');
}
function emOculto() { try { return localStorage.getItem('pcf:ocultarEmail') === '1'; } catch (e) { return false; } }
const OLHO = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
const OLHO_FECHADO = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M3 3l18 18M10.6 5.1A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4M6.6 6.6C3.9 8.4 2 12 2 12s3.6 7 10 7a9.7 9.7 0 0 0 5.4-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
document.addEventListener('click', (e) => {
  if (!e.target.closest('[data-ocultar-email]')) return;
  try { localStorage.setItem('pcf:ocultarEmail', emOculto() ? '0' : '1'); } catch (er) {}
  setMode();
});
// 10/12/2026 (André): só o feijão como identidade visual; sem a escolha "modo pipoca / modo feijão". O desenho do chat é sempre o feijão.
function getModo() { return 'jao'; }
function FAB_IMG() { return '/cena/fab-curador.webp?v=3'; } // 13/12/2026 (André): novo curador (versão com balão) no botão do chat
function fabModo() { const src = FAB_IMG(); document.querySelectorAll('#chatFab img, #chatShow img').forEach((i) => { if (!i.src.endsWith(src)) i.src = src; }); $('chatFab').dataset.modo = 'jao'; }
fabModo();
$('chNew').addEventListener('click', () => { CONV = newConv(); CHQ = false; cheSet(null); chIn.placeholder = 'Ex.: vi Borgman e não paro de pensar nele'; $('chMsg').textContent = FREECHAT() ? '' : 'Conversa nova: o curador começa do zero, mas continua lembrando do seu gosto.'; chDrawLog(); chDraw(); if (CH.chat > 0) setTimeout(() => chIn.focus({ preventScroll: true }), 60); });
async function chLoad() {
  if (!SESSION || !SESSION.access_token) { chDraw(); return; }
  try { await chRecupera(); } catch (e) {}
  try { const j = await api('/api/chat').then((x) => x.json()); if (j && 'chat' in j) { CH = j; if (j.duv) LS.set('pcf:duv', j.duv); if (j.picks) { ME.picks = j.picks; showQuota(); }
      if (j.feedback) CHF = j.feedback;
      if (Array.isArray(j.history) && (j.history.length || !CHM.length)) { // servidor sem histórico não apaga o que está no aparelho
         CHM = j.history; LS.set('fdc:chat', CHM.slice(-30)); chDrawLog(); try { if (FULL()) { stats(); if (tab === 'desc') render(); } } catch (e) {} } // descobertas do curador
      if (j.gift) $('chMsg').innerHTML = '🎁 Presente de assinante: <b>5 créditos</b> liberados para você!';
      else if (j.newCredits > 0) $('chMsg').innerHTML = `🪙 Você ganhou <b>${j.newCredits} ${pl(j.newCredits, 'crédito', 'créditos')}</b>! <button type="button" class="lnk" data-wallet>Ver na carteira</button>`; } } catch (e) {}
  chSugDraw(); chDraw();
}
// 6F: com o chat aberto, a página de trás fica travada no lugar (no celular ela "pulava" ao enviar mensagem ou abrir o teclado).
const PLOCK = { on: false, y: 0 };
// 08/12/2026: o body travado fica do TAMANHO DA TELA (top 0 · bottom 0 · overflow hidden) e a posição vai em body.scrollTop.
// Antes ele ia inteiro para cima (top: -Y) com a altura da página toda (508 cards): no iPhone isso virava uma camada gigante
// e o Safari caía ("Um problema ocorreu repetidamente") ao mexer no chat.
const PLOCK_CSS = ['position', 'top', 'left', 'right', 'bottom', 'width', 'overflow'];
function lockPage() { if (PLOCK.on) return; PLOCK.on = true; PLOCK.y = scrollY;
  Object.assign(document.body.style, { position: 'fixed', top: '0', left: '0', right: '0', bottom: '0', width: '100%', overflow: 'hidden' });
  document.body.scrollTop = PLOCK.y;
  // a página de trás não é recalculada enquanto o chat está aberto (o toque no chat responde na hora); guarda a altura dela
  for (const el of [list, $('cview')]) if (el) el.style.containIntrinsicSize = el.offsetHeight + 'px';
  document.body.classList.add('chatopen'); }
function unlockPage() { if (!PLOCK.on) return; PLOCK.on = false; document.body.classList.remove('chatopen'); for (const k of PLOCK_CSS) document.body.style[k] = '';
  try { scrollTo({ top: PLOCK.y, behavior: 'instant' }); } catch (e) { scrollTo(0, PLOCK.y); } }
dChat.addEventListener('close', () => { unlockPage(); fabModo(); if (dChat.classList.contains('duv')) duvLog(); });
$('chDuv').addEventListener('click', (e) => { const c = e.target.closest('[data-dc]'), b = e.target.closest('[data-dq]'), S = CH.duv || LS.get('pcf:duv', null); if (!S) return;
  const abre = () => { $('chDuv').classList.remove('fechado'); chLog.scrollTop = chLog.scrollHeight; };
  if (e.target.closest('[data-dmais]')) { abre(); return; }
  if (c) { DUVC = +c.dataset.dc; duvDraw(); abre(); return; } if (!b) return;
  const [q, R, pl] = S[DUVC][1][+b.dataset.dq]; if (!DUVQ.includes(q)) DUVQ.push(q); b.classList.add('lida');
  $('chDuv').classList.add('fechado'); // no celular, as perguntas recolhem para a resposta caber
  const u = chSay('u', esc(q)); chSay('a', duvResp(R, pl), 'resp'); chScroll(u); });
// Aviso do chat na conta grátis sem indicação pelo chat: depende de onde a pessoa está na Maratona.
function chPayHTML() {
  return '<p><b>🔒 O chat é exclusivo da assinatura.</b> Conversar com o curador sempre que quiser faz parte do Acervo Completo, com o catálogo inteiro e os filtros especiais.</p><button type="button" class="ok wide" data-paywall>✨ Descobertas ilimitadas</button>';
}
document.addEventListener('click', (e) => { if (e.target.closest('[data-mfgo]')) { e.preventDefault(); if (dChat.open) dChat.close(); maraVer(); setTimeout(() => mfStart(), 300); } });
async function openChat() {
  if (!SESSION) { askLogin('chat'); return; }
  // 12/12/2026 (vídeo de teste): na conta grátis, o chat só existe dentro da Maratona. Com o 2º ingresso pendente, o botão
  // do chat abre o modo Maratona (ingresso 02); sem trilha, abre a trilha; nos outros casos, o aviso certo (chPayHTML).
  // 28/12/2026 (André): na conta grátis o chat fica fechado (só quem comprou indicações antes ainda conversa).
  if (SESSION && !SESSION.access_token) await READY;
  // 13/12/2026 (vídeo de teste): conta grátis com a Maratona completa não tem indicação no chat; não mostrar o número guardado antes de carregar
  if (!FULL() && !ME.admin) { CH.chat = extraPicks(); CH.mode = 'picks'; }
  $('chMsg').textContent = ''; chDrawLog(); chDraw(); openD(dChat); lockPage(); await chLoad();
  if (DUVCHAT()) { if (!CH.duv && !LS.get('pcf:duv', null)) $('chDuv').innerHTML = '<p class="msg">As perguntas não carregaram agora. Feche e abra de novo.</p>'; return; }
  if (!CH.on) $('chMsg').textContent = 'O chat está em manutenção. Volte daqui a pouco.';
  else if (CH.chat > 0 || (FREECHAT() && convFilm())) setTimeout(() => chIn.focus({ preventScroll: true }), 60);
  if (FREECHAT() && !convMsgs().length && CH.chat > 0) $('chMsg').textContent = 'Cada conversa traz 1 indicação. Perguntas para entender o seu pedido e dúvidas depois dela não gastam nada.';
}
// No celular o botão do chat vira um widget redondo que dá para arrastar; a posição fica guardada.
// 6F: arrasto suave (um quadro por vez), sem confundir com a rolagem da página e sempre dentro da tela.
(function fabDrag() {
  const fab = $('chatFab'), mob = matchMedia('(max-width:899px)');
  let st = null, moved = false, raf = 0, nx = 0, ny = 0;
  const clamp = (v, a, b) => Math.min(Math.max(a, b), Math.max(a, v));
  const vw = () => (window.visualViewport ? visualViewport.width : innerWidth), vh = () => (window.visualViewport ? visualViewport.height : innerHeight);
  const place = (x, y) => { const w = fab.offsetWidth || 72, h = fab.offsetHeight || 72;
    fab.style.left = clamp(x, 8, vw() - w - 8) + 'px'; fab.style.top = clamp(y, 8, vh() - h - 8) + 'px'; fab.style.right = 'auto'; fab.style.bottom = 'auto'; };
  const restore = () => { if (!mob.matches) { fab.removeAttribute('style'); return; } const p = LS.get('fdc:fab', null); if (p) place(p.x * vw(), p.y * vh()); else fab.removeAttribute('style'); };
  fab.addEventListener('pointerdown', (e) => { if (!mob.matches || (e.pointerType === 'mouse' && e.button !== 0)) return; const r = fab.getBoundingClientRect(); st = { dx: e.clientX - r.left, dy: e.clientY - r.top, x0: e.clientX, y0: e.clientY, id: e.pointerId }; moved = false; try { fab.setPointerCapture(e.pointerId); } catch (x) {} });
  fab.addEventListener('pointermove', (e) => { if (!st || e.pointerId !== st.id) return; if (!moved && Math.hypot(e.clientX - st.x0, e.clientY - st.y0) < 6) return;
    if (!moved) { moved = true; fab.classList.add('drag'); }
    e.preventDefault(); nx = e.clientX - st.dx; ny = e.clientY - st.dy;
    if (!raf) raf = requestAnimationFrame(() => { raf = 0; place(nx, ny); }); });
  // iOS: enquanto o dedo arrasta o botão, a página não rola
  fab.addEventListener('touchmove', (e) => { if (st) e.preventDefault(); }, { passive: false });
  const end = () => { if (!st) return; st = null; if (raf) { cancelAnimationFrame(raf); raf = 0; place(nx, ny); } fab.classList.remove('drag'); if (!moved) return;
    // gruda na lateral mais próxima, para não ficar em cima dos cards
    const r = fab.getBoundingClientRect(); const x = r.left + r.width / 2 < vw() / 2 ? 8 : vw() - r.width - 8;
    fab.classList.add('snap'); place(x, r.top); setTimeout(() => fab.classList.remove('snap'), 260);
    LS.set('fdc:fab', { x: x / vw(), y: clamp(r.top, 8, vh() - r.height - 8) / vh() }); };
  fab.addEventListener('pointerup', end); fab.addEventListener('pointercancel', end); fab.addEventListener('lostpointercapture', end);
  fab.addEventListener('click', (e) => { if (moved) { e.preventDefault(); e.stopImmediatePropagation(); moved = false; return; } openChat(); });
  addEventListener('resize', restore); mob.addEventListener('change', restore); if (window.visualViewport) visualViewport.addEventListener('resize', restore); restore();
})();
// 13/12/2026 (vídeo de teste): no celular, o feijão do chat sai de cima do conteúdo enquanto a pessoa rola e volta quando ela para;
// perto do fim da página (onde ficam os botões finais) ele fica recolhido.
(function fabRola() {
  const fab = $('chatFab'), mob = matchMedia('(max-width:899px)'); let t = 0;
  const fim = () => innerHeight + scrollY >= document.documentElement.scrollHeight - 260;
  addEventListener('scroll', () => { if (!mob.matches) return; fab.classList.add('rolando'); clearTimeout(t);
    t = setTimeout(() => { fab.classList.toggle('rolando', fim()); }, 900); }, { passive: true });
})();
// Esconder o chat da tela: um "×" no botão do chat; escondido, fica só uma abinha 💬 na lateral para trazer de volta.
// 14/12/2026 (André): botão na área do usuário para ocultar o chat (o curador do canto some e a tela fica mais limpa
// durante a navegação). Fica guardado no aparelho; tocar de novo mostra o chat. Não afeta a Maratona (o chat dela abre sozinho).
var CHTOG_SYNC = null;
(function chatTog() {
  const b = $('chTog'); if (!b) return;
  const on = () => !!LS.get('pcf:chatoculto', false);
  const sync = () => { const o = on(); document.body.classList.toggle('chatoff', o); b.setAttribute('aria-pressed', String(o)); b.classList.toggle('off', o);
    const t = o ? 'Mostrar o chat' : 'Ocultar o chat'; b.setAttribute('aria-label', t); b.title = t; b.hidden = !SESSION || !CH.on; };
  b.addEventListener('click', () => { LS.set('pcf:chatoculto', !on()); sync(); });
  sync(); CHTOG_SYNC = sync;
})();
(function chatHide() {
  const fab = $('chatFab'), hb = $('chatHide'), sb2 = $('chatShow');
  // 08/12/2026 (pedido do André): no celular o chat fica SEMPRE na forma pequena (o mascote no canto); tocar já abre o chat
  // e, ao fechar, volta para ela. Sem o botão grande arrastável e sem o "×". No computador continua como antes.
  const mobC = matchMedia('(max-width:899px)');
  const off = () => mobC.matches || !!LS.get('fdc:chathide', false);
  const sync = () => {
    const can = !fab.hidden || document.body.classList.contains('nochat') && CH.on; // o chat existe nesta página
    document.body.classList.toggle('nochat', off());
    sb2.hidden = !(off() && CH.on);
    hb.hidden = off() || fab.hidden || !can;
    if (!hb.hidden) { const r = fab.getBoundingClientRect(); hb.style.left = Math.round(r.right - 20) + 'px'; hb.style.top = Math.round(r.top - 6) + 'px'; }
  };
  hb.addEventListener('click', () => { LS.set('fdc:chathide', true); sync(); });
  sb2.addEventListener('click', () => { if (mobC.matches) { openChat(); return; } LS.set('fdc:chathide', false); sync(); });
  mobC.addEventListener('change', sync);
  new MutationObserver(sync).observe(fab, { attributes: true, attributeFilter: ['style', 'hidden', 'class'] });
  addEventListener('resize', sync); addEventListener('scroll', sync, { passive: true }); setTimeout(sync, 300);
})();
$('chClr').addEventListener('click', async () => {
  if (!CHM.length) return;
  const b = $('chClr'); if (!b.dataset.sure) { b.dataset.sure = '1'; b.textContent = 'Toque de novo para apagar'; setTimeout(() => { delete b.dataset.sure; b.textContent = 'Apagar histórico'; }, 4000); return; }
  delete b.dataset.sure; b.textContent = 'Apagar histórico';
  await api('/api/chat', { method: 'DELETE' }).catch(() => {});
  CHM = []; CHQ = false; LS.set('fdc:chat', []); chDrawLog(); chDraw(); $('chMsg').textContent = 'Histórico apagado.';
});
// Pontos de partida enxutos (6C): o 1º assunto da lista do servidor (functions/_fdc.js) + "Me surpreenda!".
// Os outros assuntos (dúvidas sobre o PCF) ficam recolhidos em "Dúvidas sobre o Pipoca com Feijão".
// Tocar numa pergunta já envia; as que terminam em "…" só preenchem a caixa para a pessoa completar.
const SUGF = [['🎬 Encontre seu próximo filme', ['Um filme parecido com um que eu amei: …', 'Quero algo para hoje à noite, a dois ou em grupo', 'Quero algo diferente de tudo que já vi']]];
let CHCAT = 1;
// 14/12/2026 (André): na tela inicial do chat os pontos de partida aparecem com texto curto (grade de 2 colunas);
// o pedido enviado continua o texto completo (data-q)
const SUG_CURTO = { 'Um filme parecido com um que eu amei: …': '💛 Parecido com um que eu amei', 'Quero algo para hoje à noite, a dois ou em grupo': '🌙 Para hoje à noite, a dois ou em grupo', 'Quero algo diferente de tudo que já vi': '🌀 Diferente de tudo que já vi' };
const sugBtn = (q, curto) => `<button type="button" data-q="${esc(q)}"${/…$/.test(q) ? ' class="fill"' : ''}>${esc(curto && SUG_CURTO[q] ? SUG_CURTO[q] : q)}</button>`;
function chSugDraw() {
  const S = (CH.sug && CH.sug.length ? CH.sug : SUGF), H = S.slice(1); if (CHCAT < 1 || CHCAT >= S.length) CHCAT = 1;
  // 14/12/2026 (André): 2 colunas (pontos de partida + conversar sem indicação) e o "Me surpreenda!" amarelo embaixo, largo
  // 14/12/2026 (André, 3º ajuste): o destaque amarelo embaixo é o "Só conversar, sem indicação"; o "Me surpreenda!" entra na grade
  // (na conta grátis, sem o modo conversa, o "Me surpreenda!" continua sendo o destaque)
  const pap = !FREECHAT();
  $('chQs').innerHTML = (pap ? '<button type="button" class="surp2" data-surp>🎲 Me surpreenda!</button>' : '') + S[0][1].slice(0, 3).map((q) => sugBtn(q, true)).join('')
    + (pap ? '<button type="button" class="chpapo" data-papo>🎙️ Só conversar, sem indicação<small>1 crédito por mensagem</small></button>' : '<button type="button" class="surp" data-surp>🎲 Me surpreenda!</button>');
  $('chMore').hidden = !H.length;
  $('chCats').innerHTML = H.map(([t], i) => `<button type="button" role="tab" aria-selected="${i + 1 === CHCAT}" class="${i + 1 === CHCAT ? 'on' : ''}" data-cat="${i + 1}">${esc(t)}</button>`).join('');
  $('chHq').innerHTML = H.length ? S[CHCAT][1].map(sugBtn).join('') : '';
}
chSugDraw();
const chAsk = (q) => { if (!q) return; if (/…$/.test(q)) { chIn.value = q.replace(/\s*…$/, ' '); chIn.focus({ preventScroll: true }); chIn.setSelectionRange(chIn.value.length, chIn.value.length); return; } chIn.value = q; $('chForm').requestSubmit(); };
$('chMore').addEventListener('click', () => { const h = $('chHelp'); h.hidden = !h.hidden; $('chMore').setAttribute('aria-expanded', String(!h.hidden)); });
$('chSug').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b || b.id === 'chMore') return;
  if (b.hasAttribute('data-cat')) { CHCAT = +b.dataset.cat; chSugDraw(); return; }
  if (b.hasAttribute('data-surp')) { surprise(); return; }
  if (b.hasAttribute('data-papo')) { chPapo(); return; }
  if (b.closest('#chHelp') && !FREECHAT()) cheSet('duvida'); // dúvida sobre o Pipoca com Feijão: sem escolha, não gasta
  chAsk(b.dataset.q || b.textContent); });
// 13/12/2026 (André): "só conversar" direto da tela inicial: entra no estilo papo e a pessoa escreve do jeito dela.
function chPapo() {
  if (!(CH.chat > 0)) { chDraw(); return; }
  if (chFresh()) chDrawLog();
  cheSet('papo'); $('chSug').hidden = true;
  chSay('a', '🎙️ <b>Bora conversar sobre cinema.</b> Sem indicação: me conte um filme que marcou você, um que te irritou, um final que não sai da cabeça… Cada mensagem respondida usa 1 crédito e ajuda o curador a conhecer melhor o seu gosto.', 'papoin');
  $('chMsg').textContent = 'Modo conversa: sem indicação. Para pedir um filme, toque em Nova conversa.';
  chIn.placeholder = 'Ex.: o final de Vivarium me deixou mal';
  setTimeout(() => chIn.focus({ preventScroll: true }), 60);
}
// Sugestões para continuar, logo abaixo da última resposta.
function chNext(list) {
  chLog.querySelectorAll('.chnext').forEach((x) => x.remove());
  if (!list || !list.length) return;
  const box = document.createElement('div'); box.className = 'chnext';
  box.innerHTML = list.map((q) => `<button type="button">${esc(q)}</button>`).join('');
  box.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && !$('chSend').disabled) { box.remove(); if (!FREECHAT() && !cheAtual() && CHLAST === 'duvida') cheSet('duvida'); /* sugestão depois de uma dúvida segue como dúvida */ chAsk(b.textContent); } });
  chLog.append(box); chLog.scrollTop = chLog.scrollHeight;
}
// "Me surpreenda!": perguntas rápidas de múltipla escolha (grátis) e, no fim, uma única pergunta à IA (1 crédito).
const SURP = [
  ['Como você está se sentindo hoje?', ['Animado', 'Tranquilo', 'Meio pra baixo', 'Entediado', 'Curioso']],
  ['Vai assistir com quem?', ['Sozinho', 'A dois', 'Com amigos', 'Em família']],
  ['Quanto tempo você tem?', ['Até 1h30', 'Até 2h', 'A noite toda']],
  ['Que experiência você quer?', ['Rir muito', 'Me emocionar', 'Levar uns sustos', 'Ficar pensando depois', 'Algo bem estranho']],
  ['Pode ser pesado?', ['Leve, por favor', 'Um pouco de tensão', 'Pode pegar pesado']],
];
function surprise(step = 0, ans = []) {
  if (!(CH.chat > 0)) { chDraw(); return; }
  if (step === 0 && ((FREECHAT() && convMsgs().length) || chFresh())) { if (FREECHAT()) CONV = newConv(); chDrawLog(); }
  if (step === 0) { $('chSug').hidden = true; $('chMsg').textContent = ''; chSay('u', '🎲 Me surpreenda!'); }
  if (step === SURP.length) {
    const txt = `Me surpreenda! Hoje estou ${ans[0].toLowerCase()}, vou assistir ${ans[1].toLowerCase()}, tenho ${ans[2].toLowerCase()}, quero ${ans[3].toLowerCase()} e, sobre ser pesado: ${ans[4].toLowerCase()}. Escolha o filme ideal para mim.`;
    if (!FREECHAT()) cheSet('logo'); chIn.value = txt; $('chForm').requestSubmit(); return;
  }
  const [q, opts] = SURP[step];
  chSay('a', `${esc(q)} <small style="opacity:.6">(${step + 1}/${SURP.length})</small>`);
  const box = document.createElement('div'); box.className = 'chq';
  box.innerHTML = opts.map((o) => `<button type="button">${esc(o)}</button>`).join('');
  box.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return;
    box.querySelectorAll('button').forEach((x) => (x.disabled = true)); b.classList.add('on');
    surprise(step + 1, ans.concat(b.textContent)); });
  chLog.append(box); chLog.scrollTop = chLog.scrollHeight;
  if (step === 0) $('chMsg').textContent = FREECHAT() ? 'Responda 5 perguntinhas. Só o filme indicado no fim usa 1 indicação.' : 'Responda 5 perguntinhas. Só a indicação final usa 1 crédito.';
}
chIn.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('chForm').requestSubmit(); } });
$('chForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const t = chIn.value.trim(); if (!t) return;
  if (MCHAT) { if (MCHAT.step === 0 && t.length >= 2) { chIn.value = ''; mcLer(t); } else if (MCHAT.step === 2 && t.length >= 2) { chIn.value = ''; mcEscolhe('x', t, true); } return; } // 2º ingresso da Maratona: sem IA
  if (!(CH.chat > 0) && !(FREECHAT() && convFilm())) { chDraw(); return; }
  if (chFresh()) chDrawLog();
  if (chPrecisaEscolher()) { chEscolha(t); return; }
  chLog.querySelectorAll('.chpend,.chesc').forEach((x) => x.remove());
  const conv = CONV, estilo = cheAtual() || 'conversa'; CHLAST = estilo;
  CHM.push({ role: 'user', content: t, conv, at: new Date().toISOString() }); ppMark('curador'); chIn.value = ''; $('chSug').hidden = true; chLog.querySelectorAll('.chnext').forEach((x) => x.remove()); chSay('u', esc(t));
  const wait = chSay('a', 'O curador está pensando…', 'w'); $('chSend').disabled = true; $('chMsg').textContent = '';
  try {
    const hist = CHM.filter((m) => m.conv === conv); // só a conversa atual (Nova indicação ou 3 h parado começam outra)
    if (FULL()) track('uso');
    const r = await api('/api/chat', { method: 'POST', body: JSON.stringify({ messages: hist.slice(-10).map(({ role, content, k }) => (role === 'assistant' ? { role, content, k: k || '' } : { role, content })), lastClarify: CHQ, conv, modo: getModo(), vistos: jaSaiu(), ...(FREECHAT() ? {} : { estilo }) }) });
    const j = await r.json().catch(() => ({}));
    wait.remove();
    if ('chat' in j) CH.chat = j.chat;
    if (j.picks) { CH.picks = ME.picks = j.picks; LS.set('fdc:me', ME); showQuota(); }
    if (!r.ok) {
      CHM.pop();
      const LIM = { limite_conversa: 'Esta conversa chegou ao limite de mensagens. Toque em Nova indicação para começar outra.', limite_dia: 'Você chegou ao limite de mensagens de hoje. Volte amanhã!', limite_total: 'Você usou todas as mensagens do chat da conta grátis. Assine o Acervo Completo para continuar conversando com o curador.', teto: 'O chat da conta grátis fez uma pausa por hoje. Volte amanhã!' };
      $('chMsg').textContent = j.error === 'repetido' ? 'Só encontrei filmes que você já recebeu ou avaliou para esse pedido. Nada foi descontado: tente pedir de outro jeito.' : r.status === 402 ? '' : r.status === 429 ? (LIM[j.error] || '⏸️ O chat foi pausado por 24 horas por mensagens fora das regras. Volte amanhã para pedir suas indicações.') : FREECHAT() ? 'Não consegui responder agora. Nenhuma indicação foi gasta; tente de novo.' : 'Não consegui responder agora. Seu crédito não foi descontado; tente de novo.';
      chDrawLog(); chIn.value = t;
    } else {
      CHM.push({ role: 'assistant', content: j.reply || '', films: j.films || [], k: j.k != null ? j.k : (j.films || []).length ? 'r' : j.clarify ? 'q' : '', conv, at: new Date().toISOString() });
      const rEl = chSay('a', md(j.reply || '')); (j.films || []).forEach(chFilm); chNext(j.next); chScroll(rEl); // mostra o começo da resposta
      CHQ = !!j.clarify; $('chClr').hidden = false;
      if (!FREECHAT() && ((j.films || []).length || estilo === 'duvida' || estilo === 'logo')) cheSet(null); // o próximo pedido pergunta de novo
      CHM = CHM.slice(-60); LS.set('fdc:chat', CHM.slice(-30));
      if (j.clarify && FREECHAT()) $('chMsg').textContent = 'Essa pergunta para entender seu pedido não gasta indicação.';
      else if (!FREECHAT() && estilo === 'papo') $('chMsg').textContent = j.usados ? '🎙️ 1 crédito usado · esta conversa fortalece a análise do seu perfil. Para pedir um filme, toque em Nova conversa.' : 'Para pedir um filme, toque em Nova conversa.';
      else if (!FREECHAT() && j.usados > 0) $('chMsg').textContent = `🎬 ${j.usados} ${pl(j.usados, 'filme indicado', 'filmes indicados')} · ${j.usados} ${pl(j.usados, 'crédito usado', 'créditos usados')}.`;
      else if (!FREECHAT() && j.clarify) $('chMsg').textContent = 'Perguntas para entender seu pedido não gastam crédito.';
      else if (!FREECHAT()) $('chMsg').textContent = 'Perguntas e dúvidas não gastam crédito.';
      if (j.picked) $('chMsg').textContent = '🎟️ Indicação registrada. Pode tirar dúvidas sobre o filme nesta conversa, sem gastar nada.';
      if (j.warn) $('chMsg').textContent = j.warn >= 3 ? '⏸️ O chat foi pausado por 24 horas por mensagens fora das regras.' : `⚠️ Aviso ${j.warn} de 3.`;
    }
  } catch (err) { wait.remove(); CHM.pop(); chIn.value = t; $('chMsg').textContent = 'Sem conexão. Tente de novo.'; }
  $('chSend').disabled = false; chDraw();
});
// ---------- carteira de créditos (Etapa 3B) ----------
// Link de indicação: ?ref=código fica guardado até a pessoa entrar (ou assinar sem login).
{ const r0 = new URLSearchParams(location.search).get('ref'); if (r0 && /^[a-z0-9]{6,12}$/i.test(r0)) { LS.set('fdc:ref', { c: r0.toLowerCase(), at: Date.now() }); const u = new URL(location.href); u.searchParams.delete('ref'); history.replaceState(null, '', u.pathname + u.search + u.hash); } }
// Volta do pagamento no cartão (/?creditos=<pedido>): confere e mostra quando os créditos entrarem
async function voltaCompra() {
  const u = new URL(location.href), oid = u.searchParams.get('creditos'); if (!oid || !/^c-[0-9a-f-]{36}$/.test(oid)) return;
  const falhou = u.searchParams.has('falhou'); u.searchParams.delete('creditos'); u.searchParams.delete('falhou');
  ['collection_id', 'collection_status', 'payment_id', 'status', 'external_reference', 'payment_type', 'merchant_order_id', 'preference_id', 'site_id', 'processing_mode', 'merchant_account_id'].forEach((k) => u.searchParams.delete(k));
  history.replaceState(null, '', u.pathname + u.search + u.hash);
  const d = $('dGiros'); $('gStep1').hidden = true; $('gTit').textContent = 'Pagamento no cartão'; const m = $('gMsg'); openD(d);
  m.textContent = '⏳ Confirmando seu pagamento…';
  const t0 = Date.now();
  const tick = async () => {
    let st = null; try { st = await api('/api/giros?id=' + oid).then((x) => x.json()); } catch (e) {}
    if (st && st.credited) { m.innerHTML = `✅ <b>Pagamento confirmado!</b> ${st.qty} créditos já estão na sua carteira.`; if (st.chat != null) { CH.chat = st.chat; try { chDraw(); } catch (e) {} } LS.set('pcf:compra', null); return; }
    if (st && ['rejected', 'cancelled'].includes(st.status)) { m.textContent = 'O pagamento não foi aprovado e nada foi cobrado. Você pode tentar de novo pela carteira, com outro cartão.'; return; }
    if (Date.now() - t0 > 120e3) { m.textContent = st && st.status === 'in_process' ? 'O Mercado Pago está analisando o pagamento. Os créditos entram sozinhos assim que for aprovado; você recebe o aviso na carteira.' : falhou ? 'O pagamento não foi concluído e nada foi cobrado.' : 'Ainda não recebemos a confirmação. Se você concluiu o pagamento, os créditos entram sozinhos em instantes.'; return; }
    setTimeout(tick, 3000);
  };
  tick();
}
async function bindRef() {
  const rf = LS.get('fdc:ref', null); if (!rf || !rf.c || !SESSION || !SESSION.access_token) return;
  try { const r = await api('/api/carteira', { method: 'POST', body: JSON.stringify({ action: 'ref', code: rf.c }) }); if (r.status !== 503) localStorage.removeItem('fdc:ref'); } catch (e) {}
}
const dWal = $('dWal');
const WST = { pendente: '⏳ aguardando assinatura', recompensada: '✅ créditos recebidos', recusada: '— não aprovada' };
async function openWallet() {
  if (!SESSION) { askLogin(); return; }
  $('wBody').innerHTML = '<p class="msg">Carregando…</p>'; openD(dWal);
  let j = null; try { j = await api('/api/carteira').then((r) => r.json()); } catch (e) {}
  if (!j || !j.ready) { $('wBody').innerHTML = '<p class="msg">A carteira não carregou agora. Tente de novo em instantes.</p>'; return; }
  if ((ME.novosCred || []).length) { ME.novosCred = []; LS.set('fdc:me', ME); showQuota(); } // a Carteira mostra e o servidor marca como vistos
  const d = (t) => new Date(t).toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' });
  const sign = (v) => (v > 0 ? '+' : '−') + Math.abs(v);
  let h = j.notices.length ? `<div class="wnew">🎉 ${j.notices.map((x) => `<b>${sign(x.delta)} ${pl(Math.abs(x.delta), 'crédito', 'créditos')}</b> · ${esc(x.note || '')}`).join('<br>')}</div>` : '';
  h += `<div class="wtot"><div><b>${j.balance}</b><span>saldo</span></div><div><b>${j.earned}</b><span>ganhos</span></div><div><b>${j.spent}</b><span>usados</span></div></div>`;
  // 12/12/2026 (André): os créditos do mês valem até o fim do mês (não acumulam); os outros não expiram
  if (j.doMes > 0 && j.mes) { const [yy, mm] = j.mes.split('-').map(Number), ult = new Date(Date.UTC(yy, mm, 0)).getUTCDate(); h += `<p class="msg wmes">📆 ${j.doMes} ${j.doMes === 1 ? 'crédito do mês vale' : 'créditos do mês valem'} até ${ult}/${String(mm).padStart(2, '0')} (são usados primeiro). Os outros não expiram.</p>`; }
  h += `<p class="msg" style="margin:0">Seus créditos são conquistados aqui dentro${(j.packs || []).length ? ' (e, se tiver pressa, dá para comprar um pacote)' : ''}. Cada filme indicado pelo chat usa 1 crédito; perguntas e dúvidas não gastam. Os créditos do mês valem até o fim do mês; os outros não expiram.</p>`;
  if (!j.sub) h += `<div class="wref"><p><b>Ganhar créditos é um benefício de assinante.</b> Assinando, você recebe ${RWD.mensal || 3} créditos todo mês e passa a ganhar mais participando.</p><button type="button" class="ok wide" data-paywall>⭐ Conhecer a assinatura</button></div>`;
  h += `<h4>Como ganhar créditos</h4><ul class="wrules">${j.rules.map((r) => r.v ? `<li title="${esc(r.t)}"><i aria-hidden="true">${r.i || ''}</i><b>+${r.v}</b><span>${esc(r.s)}</span></li>` : `<li class="wrt"><span>${esc(r.t)}</span></li>`).join('')}<li class="wsoon"><i aria-hidden="true">✨</i><b>Em breve</b><span>novas formas de ganhar</span></li></ul>`;
  h += `<p class="msg wmuda" style="margin:6px 0 0;font-size:12.5px">ℹ️ As regras e os valores para ganhar créditos podem mudar. Créditos que você já ganhou continuam na sua carteira.</p>`;
  if (j.ref) {
    h += `<h4>🤝 Indique um amigo</h4><div class="wref"><p>Mande seu link. Quando o amigo assinar e o 1º pagamento for confirmado, você ganha <b>+${j.ref.reward} créditos</b>.</p>
      <div class="wlink"><input id="wLink" readonly value="${esc(j.ref.link)}" aria-label="Seu link de indicação"><button type="button" class="ok" id="wCopy">Copiar</button>${navigator.share ? '<button type="button" class="ok" id="wShare">Compartilhar</button>' : ''}</div></div>`;
    h += j.ref.friends.length ? `<ul>${j.ref.friends.map((f) => `<li><span>${esc(f.who)}<small>${d(f.at)}</small></span><span class="wst">${WST[f.status] || f.status}</span></li>`).join('')}</ul>` : '<p class="msg">Nenhum amigo indicado ainda.</p>';
  }
  if ((j.packs || []).length) { // 09/12/2026: venda de créditos no Pix, como atalho (só assinantes)
    const maior = j.packs.reduce((a, p) => (p.qty > a.qty ? p : a)), base = j.packs.reduce((a, p) => (p.qty < a.qty ? p : a));
    const desc = Math.round((1 - (maior.valor / maior.qty) / (base.valor / base.qty)) * 100);
    h += `<h4>⚡ Quer agilizar?</h4><div class="wbuy"><p>Se você é um cinéfilo contumaz e não quer esperar o próximo mês, compre um pacote:</p><div class="wpk">${j.packs.map((p) => `<button type="button" class="wpkb${p === maior ? ' best' : ''}" data-buy="${esc(p.id)}" aria-pressed="false">${p === maior && desc > 0 ? `<em>${desc}% mais barato</em>` : ''}<b>${p.qty} créditos</b><span>${brl(p.valor)}</span></button>`).join('')}</div><button type="button" class="ok wide wbuygo" id="wBuyGo" hidden>Confirmar</button>${j.meio === 'cartao' ? '<p class="msg" style="margin:8px 0 0;text-align:center">💳 Pagamento à vista no cartão, pelo Mercado Pago. Os créditos entram assim que o pagamento é aprovado.</p>' : ''}</div>`;
  }
  // 09/12/2026: a carteira não mostra mais o histórico (pedido do André); saldo, ganhos e usados continuam no topo.
  $('wBody').innerHTML = h;
  const pw = $('wBody').querySelector('[data-paywall]'); if (pw) pw.addEventListener('click', () => dWal.close());
  // 09/12/2026: tocar no pacote só seleciona; o Pix é gerado no botão de confirmar
  const okb = $('wBuyGo');
  $('wBody').querySelectorAll('[data-buy]').forEach((b) => { b.onclick = () => {
    $('wBody').querySelectorAll('[data-buy]').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    const p = (j.packs || []).find((x) => x.id === b.dataset.buy);
    if (okb && p) { okb.hidden = false; okb.dataset.buy = p.id; okb.innerHTML = j.meio === 'cartao' ? `Pagar <b>${brl(p.valor)}</b> no cartão · ${p.qty} créditos` : `Gerar Pix de <b>${brl(p.valor)}</b> · ${p.qty} créditos`; }
  }; });
  if (okb) okb.onclick = () => { if (okb.dataset.buy) buyCredits(okb.dataset.buy); };
  const cp = $('wCopy'); if (cp) cp.onclick = async () => { try { await navigator.clipboard.writeText(j.ref.link); cp.textContent = 'Copiado!'; } catch (e) { $('wLink').select(); } };
  const sh = $('wShare'); if (sh) sh.onclick = () => navigator.share({ title: 'Pipoca com Feijão', text: 'Descubra filmes com premissas fora do comum. Entra pelo meu link:', url: j.ref.link }).catch(() => {});
  if (j.notices.length && CH.chat != null) { CH.chat = j.balance; chDraw(); }
}
document.addEventListener('click', (e) => { if (e.target.closest('[data-wallet]')) { e.preventDefault(); openWallet(); } });
// Compra de um pacote de créditos (cartão, Checkout do Mercado Pago; sem Pix enquanto MEI).
async function buyCredits(pacote) {
  try { dWal.close(); } catch (e) {}
  $('gStep1').hidden = true; $('gMsg').textContent = ''; openD(dGiros);
  try {
    await startPix({ kind: 'chat', pacote }, (st, j) => {
      $('gMsg').innerHTML = `✅ <b>Pagamento confirmado!</b> ${j.qty} créditos já estão na sua carteira.`;
      if (st && st.chat != null) { CH.chat = st.chat; try { chDraw(); } catch (e) {} }
    });
  } catch (e) { $('gMsg').textContent = e.message && e.message !== 'pix' ? e.message : 'Não consegui abrir o pagamento agora. Tente de novo em instantes.'; }
}
// ---------- Meu Perfil Cinematográfico (Etapa 6D) ----------
// Área privada: a IA resume o gosto da pessoa a partir das conversas, avaliações, lista e resenhas. Não gasta créditos.
// A pessoa confirma, corrige ou descarta cada percepção e pode acrescentar nuances; o perfil e o chat passam a usar isso.
const dPerf = $('dPerf');
const PF_CATS = [['emocao', '🎭 Experiências que você procura'], ['premissa', '💡 Premissas e ideias que te fisgam'], ['estilo', '🎞️ Narrativa e estética'], ['gosta', '👍 Afinidades'], ['evita', '🚫 O que você prefere evitar']];
const PF_TIPO = { busca: 'você procura', apreciou: 'você curtiu em filmes', conversou: 'apareceu nas conversas' };
let PF = null, PFEDIT = null;
const pfWhen = (t) => new Date(t).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
function pfItem(i) {
  const st = i.s === 'ok' ? `<p class="pfs">✓ Você confirmou. <button type="button" data-pf="" data-id="${esc(i.id)}">desfazer</button></p>`
    : i.s === 'fix' ? `<p class="pfs">✎ Sua correção: “${esc(i.txt || '')}” <button type="button" data-pf="" data-id="${esc(i.id)}">desfazer</button></p>` : '';
  const edit = PFEDIT === i.id ? `<textarea id="pfFix" maxlength="300" placeholder="Como você descreveria isso? Ex.: não é o desconforto em si, é a sensação de que ninguém percebe o absurdo"></textarea><div class="pfa"><button type="button" data-pfsave="${esc(i.id)}">Salvar correção</button><button type="button" data-pfcancel>Cancelar</button></div>`
    : i.s ? '' : `<div class="pfa"><button type="button" data-pf="ok" data-id="${esc(i.id)}">✓ É isso</button><button type="button" data-pfedit="${esc(i.id)}">✎ Corrigir</button><button type="button" data-pf="no" data-id="${esc(i.id)}">✕ Não sou eu</button></div>`;
  return `<div class="pfi${i.s ? ' pf-' + i.s : ''}"><b>${esc(i.t)}</b>${i.tipo ? `<span class="pft">${PF_TIPO[i.tipo] || ''}</span>` : ''}<span class="pff" title="força do sinal">${'●'.repeat(i.forca || 1)}${'○'.repeat(3 - (i.forca || 1))}</span>
    ${i.d ? `<p>${esc(i.d)}</p>` : ''}${(i.filmes || []).length ? `<div class="pfm">${i.filmes.map((f) => `<span>🎬 ${esc(f)}</span>`).join('')}</div>` : ''}${st}${edit}</div>`;
}
// 11/12/2026 (Ciclo 2): perfil ainda sem dados: mostra o caminho (uma das duas trilhas basta), com o progresso e um atalho para cada.
function pfFalta(f) {
  f = f || { m: 0, msgs: 2, av: 0, avs: 3 };
  const lin = (ok, ic, t, n, de, btn) => `<li class="${ok ? 'ok' : ''}"><span class="ppi" aria-hidden="true">${ok ? '✓' : ic}</span><span class="ppt">${t} <small>${Math.min(n, de)} de ${de}</small></span>${ok ? '' : btn}</li>`;
  const avBtn = FULL() ? '<button type="button" class="ppb" data-pfcat>Avaliar filmes</button>' : PK().trilha_done ? '<button type="button" class="ppb" data-pfticket>Avaliar meu ingresso</button>' : '';
  return '<p class="msg">Seu perfil ganha forma assim que você fizer <b>uma</b> destas coisas:</p><ol class="ppl pffal">'
    + (FULL() ? '' : lin(false, '🎟️', 'Resgate seu ingresso (7 perguntas)', 0, 1, '<button type="button" class="ppb" data-trilha>Começar</button>'))
    + (!FULL() ? '' : lin(f.m >= f.msgs, '💬', 'Converse com o curador', f.m, f.msgs, '<button type="button" class="ppb" data-pfchat>Conversar</button>'))
    + lin(f.av >= f.avs, '👍', 'Avalie filmes com 👍 ou 👎', f.av, f.avs, avBtn)
    + '</ol>'; // o topo da janela já diz "Só você vê · não gasta créditos"
}
// ---- 13/12/2026 (André): Perfil como resumo visual, com os nomes e ícones oficiais (lidos dos filtros da própria página) ----
let PFADJ = false;
const pfOpts = (id) => { const m = {}; const el = $(id); if (el) [...el.options].forEach((o) => { if (o.value) m[o.value] = o.textContent.trim().replace(/\s*\(\d+\)$/, ''); }); return m; };
const PF_EVITA = { t: 'Sem terror', v: 'Sem violência pesada', l: 'Sem ritmo lento', h: 'Sem animação', o: 'Sem filmes antigos' };
function pfResumo(P) {
  const PRM = pfOpts('prem'), EMO = pfOpts('sent'), FJ = pfOpts('feij');
  // filmes que contam a favor (👍 vale 2, salvo vale 1, 👎 tira 1), do acervo ou dos ingressos da conta grátis
  const rows = new Map(); (D || []).concat(GRT.films || []).forEach((d) => rows.set(d[0], d)); (LS.get(QIND_K(), null) || []).forEach((f) => { if (f && f.t && !rows.has(f.t)) rows.set(f.t, qRow(f)); });
  const peso = new Map(); Object.keys(MK || {}).forEach((t) => peso.set(t, (peso.get(t) || 0) + (MK[t] === 'bom' ? 2 : MK[t] === 'ruim' ? -1 : 0)));
  [...(SV || [])].forEach((t) => peso.set(t, (peso.get(t) || 0) + 1));
  (LS.get(QIND_K(), null) || []).forEach((f) => f && f.t && peso.set(f.t, (peso.get(f.t) || 0) + 1));
  (P.referencias || []).forEach((r) => { if (r && r.t) peso.set(r.t, (peso.get(r.t) || 0) + 1); }); // os filmes que explicam o perfil também contam
  const pc = {}, ec = {}; let gs = 0, gn = 0;
  for (const [t, w] of peso) { const d = rows.get(t); if (!d || w <= 0) continue;
    [...String(d[13] || '')].forEach((c) => { if (PRM[c]) pc[c] = (pc[c] || 0) + w; });
    [...String(d[12] || '')].forEach((c) => { if (EMO[c]) ec[c] = (ec[c] || 0) + w; });
    const g = +d[22] || 0; if (g) { gs += g * w; gn += w; } }
  // sem filmes avaliados: usa o que a leitura do perfil encontrou, quando bate com um nome oficial
  const acha = (txt, M) => Object.keys(M).find((k) => norm(M[k].replace(/^\S+\s/, '')).split(' ').filter((w) => w.length > 3).some((w) => norm(txt).includes(w)));
  if (!Object.keys(pc).length) P.itens.filter((i) => i.cat === 'premissa' && i.s !== 'no').forEach((i) => { const k = acha(i.t + ' ' + (i.d || ''), PRM); if (k) pc[k] = (pc[k] || 0) + (i.forca || 1); });
  if (!Object.keys(ec).length) P.itens.filter((i) => i.cat === 'emocao' && i.s !== 'no').forEach((i) => { const k = acha(i.t + ' ' + (i.d || ''), EMO); if (k) ec[k] = (ec[k] || 0) + (i.forca || 1); });
  const top = (o, n) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, n);
  const em = top(ec, 3), mx = em.length ? em[0][1] : 1;
  const g = gn ? gs / gn : 0, gk = !g ? '' : g < 3.5 ? '1' : g < 6.5 ? '4' : g < 8.5 ? '7' : '9';
  const ev = []; const tr = trParse((LS.get('fdc:trilha', null) || {}).a); if (tr) [...(tr[3] || '')].forEach((c) => PF_EVITA[c] && ev.push(PF_EVITA[c]));
  P.itens.filter((i) => i.cat === 'evita' && i.s !== 'no').forEach((i) => { const t = String(i.t || '').trim(); if (t && t.length <= 32 && !ev.some((x) => norm(x).includes(norm(t)))) ev.push(/^sem\b/i.test(t) ? t : 'Sem ' + t.charAt(0).toLowerCase() + t.slice(1)); });
  let fs = (P.referencias || []).map((r) => r.t).filter(Boolean);
  if (!fs.length) fs = [...peso].filter(([, w]) => w > 0).sort((a, b) => b[1] - a[1]).map(([t]) => t);
  return { nick: (ME && ME.nick) || String((SESSION && SESSION.user && SESSION.user.email) || 'cinefilo').split('@')[0], resumo: String(P.resumo || '').trim(),
    prem: top(pc, 2).map(([k]) => PRM[k]), premK: top(pc, 3).map(([k]) => k), gnum: g, emo: em.map(([k, v]) => [EMO[k], Math.max(1, Math.round((v / mx) * 3))]), grau: gk ? FJ[gk] : '', evita: ev.slice(0, 4), filmes: fs.map((t) => base(t)) };
}
let PFMAIS = false;
function pfResumoHTML(R) {
  const sec = (k, body) => body ? `<div class="pfsec"><p class="pfsk">${k}</p><div class="pfchips">${body}</div></div>` : '';
  const chip = (t, x = '') => `<span class="pfchip">${esc(t)}${x}</span>`;
  const fl = R.filmes, vis = PFMAIS ? fl : fl.slice(0, 3);
  return '<div class="pfvis">'
    + sec('Premissas favoritas', R.prem.map((t) => chip(t)).join(''))
    + sec('Emoções principais', R.emo.map(([t, n]) => chip(t, `<i class="pfint3" aria-label="intensidade ${n} de 3">${'•'.repeat(n)}<s>${'•'.repeat(3 - n)}</s></i>`)).join(''))
    + sec('Seu Grau de Feijão', R.grau ? `<span class="pfchip pfgrau">${esc(R.grau)}</span>` : '')
    + sec('O que você evita', R.evita.map((t) => `<span class="pftag">${esc(t)}</span>`).join(''))
    + sec('Filmes que definem seu gosto', vis.map((t) => `<span class="pfpil">🎬 ${esc(t)}</span>`).join('') + (fl.length > 3 ? `<button type="button" class="pfmais" data-pfmais>${PFMAIS ? 'ver menos' : '+ ver mais'}</button>` : ''))
    + '</div>';
}
// Imagem para compartilhar (13/12/2026, André): no molde dos cards do Pipoca com Feijão: faixa da premissa com a cor dela, picote
// com chanfros, @nome, análise em 2 linhas, Grau de Feijão com a fileira de feijões, emoções, o que evita e filmes. Personalizável:
// premissa da faixa, tema claro ou escuro e o que aparece. 4:5 (feed/WhatsApp) ou 9:16 (Stories), PNG 1080 px.
async function pfImagem(R, fmt, o = {}) {
  const W = 1080, H = fmt === 'story' ? 1920 : 1350, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  try { await document.fonts.ready; } catch (e) {}
  const SER = "'Fraunces', Georgia, serif", SAN = "Inter, system-ui, sans-serif", CON = "'Barlow Condensed', 'Arial Narrow', sans-serif";
  const esc0 = o.tema === 'escuro', BG = esc0 ? '#1c1917' : '#F7F3EA', CARD = esc0 ? '#2a2420' : '#FFFDF9', INK = esc0 ? '#f3e7cf' : '#2a1216', SOFT = esc0 ? '#cdbfa8' : '#6b5d52', LINE = esc0 ? '#4a4036' : '#ecdcbf';
  const pk = o.prem || R.premK[0] || 'E', cor = (PREM[pk] || PREM.E)[0], PRM = pfOpts('prem');
  const mix = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  x.fillStyle = BG; x.fillRect(0, 0, W, H);
  const M = 70, CW = W - M * 2, top0 = fmt === 'story' ? 190 : 60, CH = H - top0 * 2; let BAND = fmt === 'story' ? 330 : 270;
  const rr = (X, Y, w, h, r) => { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); };
  // 14/12/2026 (André): a faixa e o corpo seguem o MESMO desenho dos cards de filme do assinante (como em shImage):
  // duas premissas = as duas cores em diagonal, os dois símbolos com o elo e o risco diagonal; uma = cor única e o símbolo
  // grande; picote de bolinhas, recortes nas laterais e a cor caindo a partir do picote até ficar fraquinha embaixo.
  const ks = [pk, ...R.premK.filter((z) => z !== pk)].filter((z) => PREM[z]).slice(0, 2); if (!ks.length) ks.push('E');
  const dupla = ks.length > 1, c1 = PREM[ks[0]][0], c2 = dupla ? PREM[ks[1]][0] : c1, kk = CW / 351;
  BAND = (dupla ? 96 : 74) * kk + (fmt === 'story' ? 24 : 0);
  const CARD2 = esc0 ? '#2a2622' : '#ffffff', INK2 = esc0 ? '#f3e7cf' : '#25221f', lab = (cc) => (esc0 ? shMix(cc, '#fff6e6', 0.42) : shMix(cc, '#1b1416', 0.72));
  x.save(); x.shadowColor = 'rgba(40,6,8,.25)'; x.shadowBlur = 50; x.shadowOffsetY = 18; rr(M, top0, CW, CH, 14 * kk); x.fillStyle = CARD2; x.fill(); x.restore();
  x.save(); rr(M, top0, CW, CH, 14 * kk); x.clip();
  const at = (t) => (BAND + 3 * kk + t * (CH - BAND - 3 * kk)) / CH;
  if (dupla) {
    const g = shLin(x, M, top0, CW, CH, 102);
    g.addColorStop(0, shMix(c1, CARD2, 0.48)); g.addColorStop(0.58, shMix(c1, CARD2, 0.40)); g.addColorStop(0.72, shMix(c2, CARD2, 0.42)); g.addColorStop(1, shMix(c2, CARD2, 0.50));
    x.fillStyle = g; x.fillRect(M, top0, CW, CH);
    const ov = x.createLinearGradient(0, top0, 0, top0 + CH); ov.addColorStop((BAND - kk) / CH, shRgba(CARD2, 0)); SH_FADE.forEach(([t], i2) => ov.addColorStop(at(t), shRgba(CARD2, SH_OV[i2])));
    x.fillStyle = ov; x.fillRect(M, top0, CW, CH);
  } else {
    const g = x.createLinearGradient(0, top0, 0, top0 + CH); g.addColorStop(0, shRgba(c1, 0.48)); g.addColorStop((BAND - kk) / CH, shRgba(c1, 0.48)); SH_FADE.forEach(([t, a]) => g.addColorStop(at(t), shRgba(c1, a)));
    x.fillStyle = g; x.fillRect(M, top0, CW, CH);
  }
  { x.save(); x.beginPath(); x.rect(M, top0, CW, BAND); x.clip(); const rx = CW * 0.9, ry = BAND * 1.7; x.translate(M + CW, top0); x.scale(1, ry / rx);
    const r = x.createRadialGradient(0, 0, 0, 0, 0, rx); r.addColorStop(0, shRgba(c2, 0.42)); r.addColorStop(0.65, shRgba(c2, 0.1)); r.addColorStop(1, shRgba(c2, 0)); x.fillStyle = r; x.fillRect(-rx, 0, rx, rx); x.restore(); }
  if (dupla) { const g = shLin(x, M, top0, CW, BAND, 102), L = g.L, f = (px) => Math.min(1, Math.max(0, (L - px * kk) / L));
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(f(59), 'rgba(0,0,0,0)'); g.addColorStop(f(58), shRgba(c1, 0.55)); g.addColorStop(f(56.5), shRgba(c2, 0.55)); g.addColorStop(f(55.5), 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g; x.fillRect(M, top0, CW, BAND); }
  { const svgIc = (p2, cc) => shImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512"><style>.ln{fill:none;stroke:${shMix(cc, INK2, 0.85)};stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}.fl{fill:${shRgba(cc, 0.22)}}.ac{fill:${shMix(cc, INK2, 0.85)}}</style>${ICON[p2]}</svg>`);
    if (dupla) {
      const [a, b2, elo] = await Promise.all([svgIc(ks[0], c1), svgIc(ks[1], c2), shImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 18" width="280" height="180"><circle cx="10" cy="9" r="6.5" fill="none" stroke-width="2.6" stroke="${c1}"/><circle cx="18" cy="9" r="6.5" fill="none" stroke-width="2.6" stroke="${c2}"/></svg>`)]);
      if (a) x.drawImage(a, M + 241.6 * kk, top0 + 7 * kk, 34 * kk, 34 * kk);
      if (elo) x.drawImage(elo, M + 279.6 * kk, top0 + 17.45 * kk, 20.4 * kk, 13.1 * kk);
      if (b2) x.drawImage(b2, M + 302 * kk, top0 + 7 * kk, 34 * kk, 34 * kk);
    } else { const im = await svgIc(ks[0], c1); if (im) { const sz = 59 * kk; x.save(); x.translate(M + 309 * kk, top0 + 38 * kk); x.rotate(-4 * Math.PI / 180); x.drawImage(im, -sz / 2, -sz / 2, sz, sz); x.restore(); } }
  }
  // picote de bolinhas (na cor do fundo) a 3,5 px da borda da faixa
  { const pyy = top0 + BAND - 3.5 * kk, ring = shMix(esc0 ? '#1c1917' : '#F7F3EA', '#000000', 0.7);
    x.fillStyle = 'rgba(0,0,0,.07)'; x.fillRect(M + 14 * kk, pyy + 0.25 * kk, CW - 28 * kk, 0.6 * kk);
    for (let q = M + 18 * kk; q < M + CW - 14 * kk; q += 8 * kk) { x.beginPath(); x.arc(q, pyy, 2.6 * kk, 0, 7); x.fillStyle = 'rgba(0,0,0,.10)'; x.fill(); x.beginPath(); x.arc(q, pyy, 1.9 * kk, 0, 7); x.fillStyle = ring; x.fill(); x.beginPath(); x.arc(q, pyy, 1.55 * kk, 0, 7); x.fillStyle = BG; x.fill(); } }
  x.restore();
  const py = top0 + BAND; x.fillStyle = BG; x.beginPath(); x.arc(M, py - 3.5 * kk, 9 * kk, 0, 7); x.fill(); x.beginPath(); x.arc(M + CW, py - 3.5 * kk, 9 * kk, 0, 7); x.fill();
  const P0 = M + 13 * kk, PW0 = CW - 26 * kk;
  // nomes das premissas na faixa (como no card: a 2ª embaixo, "+ NOME", na cor dela)
  { const lim = CW - 130 * kk; x.textBaseline = 'alphabetic'; try { x.letterSpacing = 1.1 * kk + 'px'; } catch (e) {}
    const fit = (t, fz) => { x.font = `800 ${fz}px ${CON}`; while (t.length > 4 && x.measureText(t).width > lim) t = t.slice(0, -2).trimEnd() + '…'; return t; };
    if (dupla) { x.fillStyle = lab(c1); x.fillText(fit(PREM[ks[0]][1].toUpperCase(), 15 * kk), P0, py - 36.5 * kk); x.fillStyle = lab(c2); x.fillText(fit('+ ' + PREM[ks[1]][1].toUpperCase(), 13.5 * kk), P0, py - 20 * kk); }
    else { x.fillStyle = lab(c1); x.fillText(fit(PREM[ks[0]][1].toUpperCase(), 16 * kk), P0, py - 21 * kk); }
    try { x.letterSpacing = '0px'; } catch (e) {} }
  const fyLim = top0 + CH - 150;
  const corpo = (S, desenha) => {
    x.save(); x.translate(P0, py + 60); x.scale(S, S); const P = 0, PW = PW0 / S; let y = 0;
    const real = x.fillText.bind(x), rf = x.fill.bind(x), rs = x.stroke.bind(x), rd = x.drawImage.bind(x);
    if (!desenha) { x.fillText = () => {}; x.fill = () => {}; x.stroke = () => {}; x.drawImage = () => {}; }
    const wrap = (txt, font, max, lines) => { x.font = font; const ws = String(txt).split(/\s+/); const out = []; let l = ''; for (const w of ws) { const t = l ? l + ' ' + w : w; if (x.measureText(t).width > max && l) { out.push(l); l = w; } else l = t; } if (l) out.push(l); if (out.length > lines) { out.length = lines; out[lines - 1] = out[lines - 1].replace(/\s*\S*$/, '') + '…'; } return out; };
    // 13/12/2026 (André): espaçamento único entre os blocos (GAP) e só o primeiro nome ("André,") antes do resumo
    const GAP = 36;
    const n0 = String(o.nome || '').trim(), nome = (n0 ? (n0.startsWith('@') ? n0 : n0.split(/\s+/)[0]) : '@' + R.nick).replace(/[,\s]+$/, '');
    let nf = 64; x.font = `italic 700 ${nf}px ${SER}`; while (x.measureText('Meu Perfil Cinematográfico').width > PW && nf > 40) { nf -= 2; x.font = `italic 700 ${nf}px ${SER}`; }
    y += nf * .8; x.fillStyle = esc0 ? '#ffd76a' : '#7a0d1e'; x.fillText('Meu Perfil Cinematográfico', P, y);
    y += GAP + 26; x.fillStyle = INK; x.font = `700 36px ${SER}`; x.fillText(nome + ',', P, y);
    // 13/12/2026 (André): o texto do curador vai completo, sem reticências (o corpo encolhe para caber)
    if (R.resumo && o.resumo !== false) { wrap(R.resumo.replace(/^(Você|Voce|Estamos|Seu|Sua|Seus|Suas)(?=\s)/, (m) => m.toLowerCase()), `italic 400 32px ${SER}`, PW, 99).forEach((l) => { y += 44; x.fillStyle = SOFT; x.font = `italic 400 32px ${SER}`; x.fillText(l, P, y); }); }
    if (R.gnum) { y += GAP; const g = Math.round(R.gnum); if (PFBEAN) x.drawImage(PFBEAN, P, y - 2, 40, 48);
      x.fillStyle = INK; x.font = `800 52px ${CON}`; x.fillText(String(g), P + 56, y + 40); const wN = x.measureText(String(g)).width; x.font = `800 28px ${CON}`; x.fillText('/10', P + 58 + wN, y + 40);
      const bx = P + 58 + wN + x.measureText('/10').width + 22; for (let k = 0; k < 10; k++) { x.save(); x.translate(bx + k * 25, y + 26); x.rotate(-.28); x.beginPath(); x.ellipse(0, 0, 8.5, 12.5, 0, 0, 7); x.fillStyle = k < g ? '#f0c43c' : (esc0 ? '#4a4036' : '#e8d9bd'); x.fill(); x.restore(); }
      x.fillStyle = SOFT; x.font = `600 23px ${SAN}`; x.fillText((R.grau || '').replace(/^\S+\s/, ''), P + 56, y + 74); y += 74; }
    const chips = (label, items, kind) => {
      if (!items.length) return; y += GAP + 14; x.fillStyle = esc0 ? '#ff9a85' : '#a93424'; x.font = `800 24px ${CON}`; x.fillText(label.toUpperCase(), P, y); y += 14;
      const h = kind === 'tag' ? 46 : 54; let cx = P, cy = y;
      for (const it of items) { const t = Array.isArray(it) ? it[0] : it, n = Array.isArray(it) ? it[1] : 0;
        const f = kind === 'tag' ? `500 24px ${SAN}` : `600 26px ${SAN}`; x.font = f; const w = x.measureText(t).width + (n ? x.measureText('  •••').width : 0) + 40;
        if (cx + w > P + PW) { cx = P; cy += h + 10; }
        rr(cx, cy, w, h, h / 2);
        if (kind === 'tag') { x.fillStyle = esc0 ? '#3a332c' : '#f3ebdd'; x.fill(); x.fillStyle = SOFT; }
        else if (kind === 'film') { x.fillStyle = esc0 ? '#3a2a12' : '#fff3d6'; x.fill(); x.strokeStyle = esc0 ? '#6b5420' : '#ecc766'; x.lineWidth = 2; x.stroke(); x.fillStyle = INK; }
        else { x.fillStyle = esc0 ? '#221e1b' : '#ffffff'; x.fill(); x.strokeStyle = esc0 ? '#4a4036' : '#e5d3b3'; x.lineWidth = 2; x.stroke(); x.fillStyle = INK; }
        x.font = f; x.fillText(t, cx + 20, cy + h / 2 + 9);
        if (n) { const dx = cx + 20 + x.measureText(t + '  ').width; x.fillStyle = '#c99a1c'; x.fillText('•'.repeat(n), dx, cy + h / 2 + 9); x.fillStyle = esc0 ? '#4a4036' : '#e8d9bd'; x.fillText('•'.repeat(3 - n), dx + x.measureText('•'.repeat(n)).width, cy + h / 2 + 9); }
        cx += w + 10; }
      y = cy + h; };
    chips('Emoções principais', R.emo, 'chip');
    if (o.evita !== false) chips('O que eu evito', R.evita, 'tag');
    if (o.filmes !== false) chips('Filmes que definem meu gosto', R.filmes.slice(0, 3).map((t) => '🎬 ' + t), 'film');
    x.fillText = real; x.fill = rf; x.stroke = rs; x.drawImage = rd; x.restore();
    return py + 60 + y * S;
  };
  let S = fmt === 'story' ? 1.3 : 1; while (S > 0.6 && corpo(S, false) > fyLim) S -= 0.04;
  corpo(S, true);
  // rodapé editorial
  const fy = top0 + CH - 70; x.strokeStyle = LINE; x.lineWidth = 2; x.beginPath(); x.moveTo(P0, fy - 48); x.lineTo(P0 + PW0, fy - 48); x.stroke();
  if (PFBEAN) x.drawImage(PFBEAN, P0, fy - 34, 34, 41);
  // rodapé: feijãozinho + "Siga @pipocacomfeijao1" (e o site embaixo)
  x.fillStyle = SOFT; x.font = `500 26px ${SAN}`; x.fillText('Siga', P0 + 48, fy - 6); const ws = x.measureText('Siga ').width;
  x.fillStyle = esc0 ? '#ffd76a' : '#7a0d1e'; x.font = `700 28px ${SAN}`; x.fillText('@pipocacomfeijao1', P0 + 48 + ws, fy - 6);
  x.textAlign = 'right'; x.fillStyle = SOFT; x.font = `500 24px ${SAN}`; x.fillText('pipocacomfeijao.com.br', P0 + PW0, fy - 6); x.textAlign = 'left';
  return new Promise((ok) => c.toBlob((b) => ok(b), 'image/png'));
}
let PFBEAN = null;
const pfBean = async () => { if (PFBEAN) return; try { const im = new Image(); im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(BEAN.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="96" ')); await im.decode(); PFBEAN = im; } catch (e) {} };
let PFOPT = { tema: 'claro', evita: true, filmes: true, prem: '', nome: LS.get('pcf:pfnome', '') };
// 13/12/2026 (André): análise detalhada do curador: texto mais completo (gerado junto com o perfil, sem gastar créditos) e os
// sinais que sustentam a leitura, para a pessoa ver a profundidade da análise. No fim, o aviso de que ela melhora com o uso.
function pfDetOpen() {
  const P = PF && PF.perfil; if (!P) return;
  let d = $('dPfDet'); if (!d) { d = document.createElement('dialog'); d.id = 'dPfDet'; d.className = 'md pfdetd'; document.body.append(d);
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-x]')) d.close(); }); }
  // 28/12/2026 (André): leitura leve e do tamanho do que a pessoa já contou (o servidor manda o nível e corta o texto).
  const V = P.nivel || { n: 4, de: 4, nome: 'Retrato completo', sinais: 18, pct: 100 };
  const par = String(P.detalhe || '').split(/\n\s*\n/).filter(Boolean);
  const txt = par.length ? par.map((x) => { const m = x.match(/^\[([^\]]{2,60})\]\s*/); return (m ? `<h4>${esc(m[1])}</h4>` : '') + `<p>${esc(m ? x.slice(m[0].length) : x)}</p>`; }).join('')
    : `${P.resumo ? `<p>${esc(P.resumo)}</p>` : ''}<p class="pfdpend">O texto da análise fica pronto na próxima atualização do seu perfil.</p>`;
  const forca = (n) => `<span class="pfdf" role="img" aria-label="sinal ${n === 3 ? 'forte' : n === 2 ? 'médio' : 'fraco'}">${'●'.repeat(n)}${'○'.repeat(3 - n)}</span>`;
  const IT = [...(P.itens || [])].sort((a, b) => ((b.s === 'ok') - (a.s === 'ok')) || (b.forca || 1) - (a.forca || 1)).slice(0, V.sinais);
  const cats = PF_CATS.map(([c, lb]) => { const it = IT.filter((i) => i.cat === c); if (!it.length) return '';
    return `<h5>${esc(lb)}</h5><ul>${it.map((i) => `<li><b>${esc(i.t)}</b> ${forca(i.forca || 1)}${i.d ? `<span>${esc(i.d)}</span>` : ''}${i.filmes && i.filmes.length ? `<small>🎬 ${i.filmes.map(esc).join(' · ')}</small>` : ''}</li>`).join('')}</ul>`; }).join('');
  const RF = V.n > 1 ? (P.referencias || []).slice(0, V.n + 2) : [];
  const refs = RF.length ? `<ul>${RF.map((r) => `<li><b>${esc(r.t)}</b>${r.por ? `<span>${esc(r.por)}</span>` : ''}</li>`).join('')}</ul>` : '';
  const abre = (t, n, h) => (h ? `<details class="pfdsin"><summary>${t} <em>${n}</em></summary>${h}</details>` : '');
  const cresce = FULL() ? 'Avalie filmes, escreva resenhas ou converse com o curador: cada novidade faz esta análise crescer.' : 'Marque 👍 ou 👎 nos filmes que já viu ou acrescente uma nuance ao seu perfil: cada novidade faz esta análise crescer.';
  d.innerHTML = '<button type="button" class="mdx" data-x aria-label="Fechar">×</button><p class="pfk">🎬 Análise do curador</p><h3>Análise detalhada do seu perfil</h3>'
    + `<div class="pfdniv"><div aria-hidden="true">${Array.from({ length: V.de }, (_, k) => `<i><b style="width:${k + 1 < V.n ? 100 : k + 1 === V.n ? Math.max(V.pct, 12) : 0}%"></b></i>`).join('')}</div><p><b>${esc(V.nome)}</b> · etapa ${V.n} de ${V.de}</p></div>`
    + `<div class="pfdtxt">${txt}</div>`
    + abre('Os sinais que o curador leu', IT.length, cats) + abre('Filmes que revelam o seu gosto', RF.length, refs)
    + `<p class="pfdav">${V.n < V.de ? `<b>${V.n === 1 ? 'Ainda é um começo.' : 'Sua análise está crescendo.'}</b> ${cresce}` : '<b>Este é o seu retrato completo.</b> Ele continua mudando com o que você avalia e conta ao curador.'}</p>`;
  openD(d); track('perfil_detalhe', 1);
}
function pfShareOpen() {
  // 13/12/2026 (André): a premissa da faixa não é escolhida pela pessoa: vai sempre a que o curador analisou no perfil
  const R = pfResumo(PF.perfil); PFOPT.prem = R.premK[0] || 'E';
  let d = $('dPfSh'); if (!d) { d = document.createElement('dialog'); d.id = 'dPfSh'; d.className = 'md pfshd'; document.body.append(d);
    d.addEventListener('click', async (e) => { if (e.target === d || e.target.closest('[data-x]')) { d.close(); return; }
      const f = e.target.closest('[data-fmt]'); if (f) { PFSH.fmt = f.dataset.fmt; pfShUI(); pfShPrev(); return; }
      const te = e.target.closest('[data-tema]'); if (te) { PFOPT.tema = te.dataset.tema; pfShUI(); pfShPrev(); return; }
      if (e.target.closest('[data-dl]')) { const bl = PFSH.blob; if (!bl) return; const a = document.createElement('a'); a.href = URL.createObjectURL(bl); a.download = `meu-perfil-cinematografico-${PFSH.fmt === 'story' ? 'stories' : 'feed'}.png`; document.body.append(a); a.click(); a.remove(); track('perfil_share', 1); return; }
      if (e.target.closest('[data-sh]')) { const bl = PFSH.blob; if (!bl) return; const fl = new File([bl], 'meu-perfil-cinematografico.png', { type: 'image/png' });
        try { await navigator.share({ files: [fl], title: 'Meu Perfil Cinematográfico', text: 'Meu Perfil Cinematográfico no Pipoca com Feijão 🎬 pipocacomfeijao.com.br' }); track('perfil_share', 2); } catch (er) {} } });
    let tn = 0; d.addEventListener('input', (e) => { const n = e.target.closest('[data-pfnome]'); if (!n) return; PFOPT.nome = n.value.slice(0, 40); LS.set('pcf:pfnome', PFOPT.nome); clearTimeout(tn); tn = setTimeout(pfShPrev, 350); });
    d.addEventListener('change', (e) => { const c = e.target.closest('[data-opt]'); if (c) { PFOPT[c.dataset.opt] = c.checked; pfShPrev(); } }); }
  const podeShare = !!(navigator.canShare && navigator.canShare({ files: [new File([''], 'x.png', { type: 'image/png' })] }));
  d.innerHTML = '<button type="button" class="mdx" data-x aria-label="Fechar">×</button><p class="pfk">📤 Compartilhar meu perfil</p><h3>Monte o seu card</h3>'
    + '<div class="pfprev"><p class="msg">Montando a imagem…</p></div>'
    + `<p class="pfsk">Seu nome no card</p><input type="text" class="pfnome" data-pfnome maxlength="40" autocomplete="name" placeholder="@${esc(R.nick)}" value="${esc(PFOPT.nome || '')}" aria-label="Seu nome no card"><p class="pfdica">Use o seu nome de verdade, se quiser. Em branco, vai o @ do site.</p>`
    + '<p class="pfsk">Formato</p><div class="pfseg"><button type="button" data-fmt="feed">Feed / WhatsApp · 4:5</button><button type="button" data-fmt="story">Stories · 9:16</button></div>'
    + '<p class="pfsk">Tema</p><div class="pfseg"><button type="button" data-tema="claro">☀️ Claro</button><button type="button" data-tema="escuro">🌙 Escuro</button></div>'
    + `<div class="pfopts"><label><input type="checkbox" data-opt="evita"${PFOPT.evita ? ' checked' : ''}> Mostrar o que eu evito</label><label><input type="checkbox" data-opt="filmes"${PFOPT.filmes ? ' checked' : ''}> Mostrar meus filmes</label></div>`
    + `<div class="pfa2">${podeShare ? '<button type="button" class="ok" data-sh>Compartilhar</button>' : ''}<button type="button" class="ok${podeShare ? ' pfsec2' : ''}" data-dl>Baixar PNG</button></div>`;
  openD(d); pfShUI(); pfShPrev();
}
let PFSH = { fmt: 'feed', blob: null, n: 0 };
function pfShUI() { const d = $('dPfSh'); if (!d) return; d.querySelectorAll('[data-fmt]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.fmt === PFSH.fmt))); d.querySelectorAll('[data-tema]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.tema === PFOPT.tema))); }
async function pfShPrev() {
  const d = $('dPfSh'); if (!d || !PF || !PF.perfil) return; const n = ++PFSH.n; PFSH.blob = null; await pfBean();
  const bl = await pfImagem(pfResumo(PF.perfil), PFSH.fmt, PFOPT); if (n !== PFSH.n) return; PFSH.blob = bl;
  const box = d.querySelector('.pfprev'); if (box) box.innerHTML = `<img alt="Prévia do seu card de perfil" src="${URL.createObjectURL(bl)}">`;
}
function pfDraw(msg = '') {
  const b = $('pfBody'), j = PF;
  if (!j) { b.innerHTML = '<p class="msg">Não consegui carregar agora. Tente de novo em instantes.</p>'; return; }
  if (!j.ready) { b.innerHTML = '<p class="msg">O Meu Perfil Cinematográfico está sendo ligado. Volte em breve!</p>'; return; }
  const P = j.perfil;
  if (!P) {
    b.innerHTML = `<p class="pfint">Aqui vai aparecer um retrato do seu gosto cinematográfico, construído a partir ${FULL() ? 'das suas conversas no <b>Consulte o PCF</b>, das suas avaliações e da sua lista' : 'do seu ingresso e do que você marca nos títulos que conheceu'}.</p>`
      + (j.pouco ? pfFalta(j.falta) : `<p class="msg">${j.motivo === 'limite' ? 'Seu perfil já foi atualizado hoje. Amanhã ele se atualiza de novo.' : 'Não consegui montar o seu perfil agora. Tente de novo em instantes.'}</p>`
      + `<div class="pfa">${FULL() ? '<button type="button" data-pfchat>💬 Conversar com o curador</button>' : ''}<button type="button" data-pfup>🔄 Tentar de novo</button></div>`) + PFIND(); pfIndFill(); return;
  }
  // 13/12/2026 (André): página curta e visual: o resumo em chips e, no máximo, UM texto de análise do curador, que a pessoa
  // aprova, recusa, melhora ou completa com nuances. As hipóteses item a item saíram da tela (continuam guardadas).
  const R = pfResumo(P), RN = P.resumoNota;
  let h = `<p class="pfnick">@${esc(R.nick)}</p>` + pfResumoHTML(R);
  if (P.resumo) {
    // 13/12/2026 (André): depois da escolha, um selo claro do que foi decidido (no lugar da frase solta) e o "desfazer" discreto
    const UNDO = '<button type="button" class="pfundo" data-pfr="">Desfazer</button>';
    const st = RN ? (RN.s === 'ok' ? `<div class="pfst2 pfyes"><span class="pfstamp">✓ Aprovado por você</span>${UNDO}</div><p class="pfstx">O curador usa este texto como retrato do seu gosto.</p>`
      : RN.s === 'no' ? `<div class="pfst2 pfnao"><span class="pfstamp">✕ Recusado</span>${UNDO}</div><p class="pfstx">O curador escreve outro texto na próxima atualização.</p>`
      : `<div class="pfst2 pffix"><span class="pfstamp">✎ Sua versão</span>${UNDO}</div><p class="pfstx pfmine">“${esc(RN.txt)}”</p>`) : '';
    const ed = PFEDIT === 'resumo' ? '<textarea id="pfFix" maxlength="300" placeholder="Como você descreveria o seu gosto? Ex.: gosto do absurdo levado a sério, sem violência gráfica"></textarea><div class="pfa"><button type="button" data-pfrsave>Salvar</button><button type="button" data-pfcancel>Cancelar</button></div>'
      : PFEDIT === 'nuance' ? '<textarea id="pfNu" maxlength="300" placeholder="Ex.: gosto de estranheza, mas não de violência gráfica"></textarea><div class="pfa"><button type="button" data-pfnu>Salvar nuance</button><button type="button" data-pfcancel>Cancelar</button></div>'
      : `<div class="pfa pfact">${RN ? '' : '<button type="button" data-pfr="ok">✓ Aprovar</button><button type="button" data-pfedit="resumo">✎ Melhorar</button><button type="button" data-pfr="no">✕ Recusar</button>'}<button type="button" data-pfedit="nuance">＋ Adicionar nuance</button></div>`;
    h += `<div class="pfcur"><p class="pfsk">🎬 Análise do curador</p><p class="pfres3">${esc(P.resumo)}</p>${P.nuances.length ? `<p class="pfnus">${P.nuances.slice(-3).map((n) => `<span>“${esc(n.txt)}”</span>`).join('')}</p>` : ''}${st}${ed}</div>`.replace('<div class="pfcur">', `<div class="pfcur${RN ? ' pfdone pfd-' + RN.s : ''}">`);
  }
  h += '<div class="pfdetb"><button type="button" data-pfdet>🔎 Análise detalhada do curador</button></div>'; // 13/12/2026 (André)
  h += '<div class="pfsh"><button type="button" class="ok" data-pfshare>📤 Compartilhar meu perfil</button></div>';
  h += `<p class="pfft2">Atualizado em ${pfWhen(j.updated_at)}${j.pendente ? ' · suas respostas entram na próxima atualização' : ''} · <button type="button" data-pfup>Atualizar</button> · <button type="button" class="pfdel" data-pfdel>Apagar</button></p>`;
  if (msg) h += `<p class="msg" role="status">${esc(msg)}</p>`;
  b.innerHTML = h + PFIND(); pfIndFill();
}
// 11/12/2026 (Ciclo 3): "Indique um amigo" no fim do Perfil do assinante (mesmas regras e valor da carteira).
const PFIND = () => (FULL() && !ME.admin ? '<div class="pfind" id="pfInd"><h4>🤝 Indique um amigo</h4><p class="msg">Carregando seu link…</p></div>' : '');
async function pfIndFill() {
  const el = $('pfInd'); if (!el) return;
  const r = await refInfo(); const box = $('pfInd'); if (!box) return;
  if (!r) { box.remove(); return; }
  box.innerHTML = `<h4>🤝 Indique um amigo</h4><p>Quando um amigo assinar pelo seu link e o 1º pagamento for confirmado, você ganha <b>+${r.reward} créditos</b>.${r.amigos ? ` Até agora, ${r.amigos} ${r.amigos === 1 ? 'amigo assinou' : 'amigos assinaram'} pelo seu link.` : ''}</p>`
    + `<div class="wlink"><input readonly value="${esc(r.link)}" aria-label="Seu link de indicação" id="pfIndL"><button type="button" class="ok" data-pfindc>Copiar</button>${navigator.share ? '<button type="button" class="ok" data-pfinds>Compartilhar</button>' : ''}</div>`;
}
async function pfLoad(force = false) {
  try { const r = await api('/api/perfil' + (force ? '?force=1' : '')); PF = r.ok ? await r.json() : null; } catch (e) { PF = null; }
}
async function openPerfil() {
  if (!SESSION) { askLogin(); return; }
  if (SESSION && !SESSION.access_token) await READY;
  PFEDIT = null; PFADJ = false; PFMAIS = false; $('pfBody').innerHTML = '<p class="msg">Montando o seu perfil… (pode levar alguns segundos)</p>';
  $('pfConta').innerHTML = (FULL() && !ME.admin && ME.until ? `${ME.status === 'cancelled' ? 'Assinatura cancelada: acesso' : 'Assinatura ativa'} até <b>${new Date(ME.until).toLocaleDateString('pt-BR')}</b>` : '') + (['authorized', 'paused'].includes(ME.status) ? '<button type="button" data-cancelar>Cancelar assinatura</button>' : '') + `<button type="button" data-trocar-nome>${ME.nick ? 'Trocar' : 'Escolher'} nome de usuário</button>`; // 30/12/2026 (André)
  openD(dPerf); ppMark('perfil');
  await pfLoad(); pfDraw();
}
// Cancelar pelo site (01/01/2027, André): com confirmação; o acesso pago continua até o fim do período.
const dCanc = $('dCanc');
document.addEventListener('click', (e) => { if (!e.target.closest('[data-cancelar]')) return; const q = ME.until ? new Date(ME.until).toLocaleDateString('pt-BR') : '';
  $('cnTit').textContent = 'Cancelar a assinatura?'; $('cnTxt').innerHTML = `A próxima renovação não será cobrada${q ? `, e o seu acesso continua até <b>${esc(q)}</b>` : ''}. Assinou há menos de 7 dias e quer o valor de volta? Escreva para <b>contato@pipocacomfeijao.com.br</b>.`;
  $('cnMsg').textContent = ''; $('cnSim').hidden = $('cnSim').disabled = false; $('cnNao').textContent = 'Continuar assinando'; openD(dCanc); });
$('cnSim').addEventListener('click', async () => { const b = $('cnSim'), m = $('cnMsg'); b.disabled = true; m.textContent = 'Cancelando…';
  let j = {}; try { j = await api('/api/cancelar', { method: 'POST', body: '{"confirmo":true}' }).then((r) => r.json()); } catch (x) {}
  if (!j.ok) { b.disabled = false; m.textContent = j.msg || 'Não consegui cancelar agora. Tente de novo em instantes.'; return; }
  b.hidden = $('okMsg').hidden = true; $('cnTit').textContent = 'Assinatura cancelada'; $('cnNao').textContent = 'Fechar'; $('cnTxt').innerHTML = j.until ? `O seu acesso continua até <b>${esc(new Date(j.until).toLocaleDateString('pt-BR'))}</b>.` : ''; m.textContent = '✅ Não haverá novas cobranças.'; if (dPerf.open) dPerf.close(); await refreshMe().catch(() => {}); });
document.addEventListener('click', (e) => { if (e.target.closest('[data-perfil]')) { e.preventDefault(); openPerfil(); } });
const pfPost = async (body) => { try { const r = await api('/api/perfil', { method: 'POST', body: JSON.stringify(body) }); if (r.ok) { const j = await r.json(); PF = { ...PF, ...j }; return true; } } catch (e) {} return false; };
$('pfBody').addEventListener('click', async (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.hasAttribute('data-pfchat')) { dPerf.close(); openChat(); return; }
  if (b.hasAttribute('data-pfr')) { b.disabled = true; const s0 = b.dataset.pfr; const ok = await pfPost({ action: 'resumo', s: s0 }); pfDraw(!ok ? 'Não consegui salvar. Tente de novo.' : ''); /* 13/12/2026: o selo no card já mostra a escolha */ return; }
  if (b.hasAttribute('data-pfrsave')) { const t = $('pfFix').value.trim(); if (t.length < 3) { $('pfFix').focus(); return; } b.disabled = true; const ok = await pfPost({ action: 'resumo', s: 'fix', txt: t }); PFEDIT = null; pfDraw(ok ? 'Sua versão foi anotada. Ela já vale para o chat e entra na próxima atualização.' : 'Não consegui salvar. Tente de novo.'); return; }
  if (b.hasAttribute('data-pfadj')) { PFADJ = !PFADJ; pfDraw(); if (PFADJ) { const x = document.querySelector('.pfadjbox'); if (x) x.scrollIntoView({ behavior: 'smooth', block: 'start' }); } return; }
  if (b.hasAttribute('data-pfmais')) { PFMAIS = !PFMAIS; pfDraw(); return; }
  if (b.hasAttribute('data-pfdet')) { pfDetOpen(); return; }
  if (b.hasAttribute('data-pfshare')) { pfShareOpen(); return; }
  if (b.hasAttribute('data-pfindc')) { try { await navigator.clipboard.writeText(REFI.link); b.textContent = 'Copiado!'; } catch (er) { $('pfIndL').select(); } return; }
  if (b.hasAttribute('data-pfinds')) { navigator.share({ title: 'Pipoca com Feijão', text: 'Descubra filmes que fogem do óbvio. Entra pelo meu link:', url: REFI.link }).catch(() => {}); return; }
  if (b.hasAttribute('data-pfcat')) { dPerf.close(); const bar = $('bar'); if (bar) bar.scrollIntoView({ behavior: 'smooth' }); return; }
  if (b.hasAttribute('data-pfticket')) { dPerf.close(); openTrilha(); return; }
  if (b.hasAttribute('data-trilha')) { dPerf.close(); return; } // a trilha abre pelo atalho geral
  if (b.hasAttribute('data-pfedit')) { PFEDIT = b.dataset.pfedit; pfDraw(); const t = $('pfFix') || $('pfNu'); if (t) t.focus(); return; }
  if (b.hasAttribute('data-pfcancel')) { PFEDIT = null; pfDraw(); return; }
  if (b.hasAttribute('data-pfsave')) { const t = $('pfFix').value.trim(); if (t.length < 3) { $('pfFix').focus(); return; } b.disabled = true; const ok = await pfPost({ action: 'item', id: b.dataset.pfsave, s: 'fix', txt: t }); PFEDIT = null; pfDraw(ok ? 'Correção anotada. Ela entra na próxima atualização do perfil e já vale para o chat.' : 'Não consegui salvar. Tente de novo.'); return; }
  if (b.hasAttribute('data-pf')) { b.disabled = true; const s0 = b.dataset.pf; const ok = await pfPost({ action: 'item', id: b.dataset.id, s: s0 }); pfDraw(!ok ? 'Não consegui salvar. Tente de novo.' : s0 === 'ok' ? 'Anotado: isso fica no seu perfil.' : s0 === 'no' ? 'Descartado: não vamos mais usar essa leitura.' : 'Desfeito.'); return; }
  if (b.hasAttribute('data-pfnu')) { const t = $('pfNu').value.trim(); if (t.length < 3) { $('pfNu').focus(); return; } b.disabled = true; const ok = await pfPost({ action: 'nuance', txt: t }); PFEDIT = null; pfDraw(ok ? 'Nuance anotada. Ela já vale para o chat e entra na próxima atualização.' : 'Não consegui salvar. Tente de novo.'); return; }
  if (b.hasAttribute('data-pfup')) { b.disabled = true; b.textContent = 'Atualizando…'; const before = PF && PF.updated_at; await pfLoad(true);
    pfDraw(PF && PF.gerado ? 'Perfil atualizado.' : PF && PF.motivo === 'limite' ? 'Seu perfil já foi atualizado hoje. Volte amanhã para uma nova atualização!' : PF && PF.motivo === 'igual' ? 'Nada novo desde a última atualização: converse mais com o curador ou responda ao perfil.' : before ? 'Não consegui atualizar agora. Tente de novo.' : ''); return; }
  if (b.hasAttribute('data-pfdel')) { if (!b.dataset.sure) { b.dataset.sure = '1'; b.textContent = 'Toque de novo para apagar'; return; }
    await api('/api/perfil', { method: 'DELETE' }).catch(() => {}); PF = { ready: true, perfil: null, pouco: true }; $('pfBody').innerHTML = '<p class="msg">Seu perfil e suas respostas foram apagados. Se você quiser, ele é montado de novo da próxima vez que você abrir esta área.</p>'; }
});
$('chSubB').addEventListener('click', () => { dChat.close(); openApoio(); });

// ---------- Comunidade PCF (assinantes) ----------
// Duas áreas: "Resenhas" (textos sobre um filme do catálogo) e "Discussões e pontos de vista" (fórum).
// Rotas: #comunidade · #comunidade/discussoes[/<filme>] · #comunidade/topico/<id> · #comunidade/filme/<título> · #comunidade/autor/<apelido>
// A conta grátis só vê a vitrine bloqueada.
// 13/12/2026 (André): filtro das resenhas: Em destaque · Recentes · Por filme (só os filmes que já têm resenha)
let CFILT = '';
function cResFiltro(j) {
  const fm = new Map(); [...(j.relevant || []), ...(j.recent || [])].forEach((p) => { if (p.film && !fm.has(p.id + '')) { fm.set(p.id + '', p.film); } });
  const cont = new Map(); [...fm.values()].forEach((f) => cont.set(f, (cont.get(f) || 0) + 1));
  (j.top || []).forEach((x) => { if (x.film && x.reviews) cont.set(x.film, Math.max(cont.get(x.film) || 0, x.reviews)); });
  (j.films || []).forEach((x) => { if (x.film && x.n) cont.set(x.film, Math.max(cont.get(x.film) || 0, x.n)); }); // lista completa do servidor
  const filmes = [...cont].sort((a, b) => b[1] - a[1] || ctitle(a[0]).localeCompare(ctitle(b[0])));
  if (!CFILT) CFILT = 'rec'; // 29/12/2026: abre em Recentes. "Em destaque" só tem resenha com HYPAR, e a recém-publicada ficava escondida
  if (CFILT === 'dest' && !j.relevant.length) CFILT = 'rec';
  const tab = (k, l, n) => `<button type="button" data-cfilt="${k}" aria-pressed="${CFILT === k}"${n === 0 ? ' disabled' : ''}>${l}</button>`;
  let h = `<div class="cfilt" role="group" aria-label="Filtrar resenhas">${tab('dest', '🔥 Em destaque', j.relevant.length)}${tab('rec', '🕒 Recentes', j.recent.length)}${tab('film', '🎬 Por filme', filmes.length)}</div>`;
  if (CFILT === 'film') h += `<section class="cbox"><h3>🎬 Filmes com resenha</h3>${filmes.length ? `<ul class="cfilms">${filmes.map(([f, n]) => `<li><a href="${fhash(f)}"><b>${esc(ctitle(f))}</b><small>${n} ${pl(n, 'resenha', 'resenhas')}</small><em aria-hidden="true">›</em></a></li>`).join('')}</ul>` : '<p class="cwait">Ainda não há filmes com resenha.</p>'}</section>`;
  else if (CFILT === 'dest') h += `<section class="cbox"><h3>🔥 Resenhas em destaque</h3>${SPOILER_NOTE}${j.relevant.map((p) => postHTML(p, { film: true, cut: true })).join('')}</section>`;
  else h += `<section class="cbox"><h3>🕒 Resenhas recentes</h3>${j.recent.length ? SPOILER_NOTE + j.recent.map((p) => postHTML(p, { film: true, cut: true })).join('') : '<p class="cwait">Ainda não há resenhas. A primeira pode ser a sua!</p>'}</section>`;
  return h;
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-cfilt]'); if (!b || b.disabled) return; CFILT = b.dataset.cfilt; const sec = b.closest(".cfilt"), top0 = sec ? sec.getBoundingClientRect().top : 0; try { cDraw(); } catch (er) {} const s2 = document.querySelector(".cfilt"); if (s2) scrollBy(0, s2.getBoundingClientRect().top - top0); });
const cview = $('cview');
// 13/12/2026 (André): a escrita da resenha fica no fim da página; o atalho do topo leva até ela
document.addEventListener('click', (e) => { if (!e.target.closest('[data-cwrite]')) return; const w = document.querySelector('.cwrite'); if (w) { w.scrollIntoView({ behavior: 'smooth', block: 'start' }); const f = w.querySelector('input,textarea'); if (f) setTimeout(() => f.focus({ preventScroll: true }), 500); } });
const CREASONS = ['Spoiler sem aviso', 'Ofensa ou preconceito', 'Spam ou propaganda', 'Conteúdo impróprio', 'Outro motivo'];
let CM = null, CROUTE = null;
const when = (iso) => { const t = new Date(iso), m = (Date.now() - t) / 60e3; return m < 1 ? 'agora' : m < 60 ? `há ${Math.floor(m)} min` : m < 1440 ? `há ${Math.floor(m / 60)} h` : t.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short', year: t.getFullYear() === new Date().getFullYear() ? undefined : 'numeric' }); };
const fhash = (t) => '#comunidade/filme/' + encodeURIComponent(t);
const ahash = (n) => '#comunidade/autor/' + encodeURIComponent(n);
const thash = (id) => '#comunidade/topico/' + id;
const dhash = (t) => '#comunidade/discussoes' + (t ? '/' + encodeURIComponent(t) : '');
const ctitle = (t) => { const d = (D || []).find((x) => x[0] === t); return d ? disp(d) : base(t); };
const filmFromInput = (v) => { v = String(v || '').trim(); if (!v) return null; return (D.find((x) => disp(x) === v || x[0] === v) || D.find((x) => v.length > 2 && norm(disp(x)).startsWith(norm(v))) || [null])[0]; };
const SPOILER_NOTE = '<p class="cspn" role="note">⚠️ <b>Atenção:</b> as resenhas são escritas pelos membros e podem conter spoilers. Os autores devem marcar quando contam segredos da trama, mas leia com cuidado se ainda não viu o filme.</p>';
const FORUM_NOTE = '<p class="cspn" role="note">⚠️ As conversas podem conter spoilers. Quem escreve deve marcar, mas fique atento se ainda não viu o filme.</p>';
const filmList = () => `<datalist id="cFilms">${D.map((d) => `<option value="${esc(disp(d))}">`).join('')}</datalist>`;
function bodyHTML(p, cut) {
  const long = cut && p.body.length > 420;
  const txt = esc(long ? p.body.slice(0, 400).replace(/\s+\S*$/, '') + '…' : p.body);
  return p.spoiler && !p.mine ? `<details class="cspo"><summary>⚠️ Contém spoiler · toque para ler</summary><p class="cb">${txt}</p></details>` : `<p class="cb">${p.spoiler ? '<span class="ctag">spoiler</span> ' : ''}${txt}</p>`;
}
function postHTML(p, o = {}) {
  if (p.kind === 'review') return reviewHTML(p, o);
  const long = o.cut && p.body.length > 420;
  const film = o.film && p.film ? `<a class="cfl" href="${fhash(p.film)}">${esc(ctitle(p.film))}</a>` : '';
  const acts = [
    long ? `<a class="cbt" href="${fhash(p.film)}">Ler completa</a>` : '',
    CONVERSA && o.reply ? `<button type="button" class="cbt" data-reply="${p.id}">💬 Responder</button>` : '',
    p.mine ? `<button type="button" class="cbt" data-edit="${p.id}">Editar</button><button type="button" class="cbt" data-del="${p.id}">Excluir</button>` : `<button type="button" class="cbt cdn" data-rep="${p.id}">Denunciar</button>`,
  ].join('');
  return `<article class="cpost ${p.kind}" data-id="${p.id}">${film}<p class="cby"><a href="${ahash(p.nick)}">@${esc(p.nick)}</a> · ${when(p.at)}${p.edited ? ' · editado' : ''}</p>${bodyHTML(p, o.cut)}<div class="cacts">${acts}</div>`
    + (o.answers && o.answers.length ? `<div class="cans">${o.answers.map((a) => postHTML(a)).join('')}</div>` : '') + '</article>';
}
// Resenha (08/12/2026): quem escreveu em destaque e o texto já aberto para ler. Um toque no card abre o texto inteiro
// (e revela o spoiler, quando o autor marcou). Sem "Ler completa".
function reviewHTML(p, o = {}) {
  // 08/12/2026: "Contém spoiler" é uma etiqueta logo abaixo do apelido (o texto fica aberto); só a resenha longa fica recolhida até o toque
  const longo = p.body.length > 520, fecha = longo;
  // 10/12/2026 (André): o filme da resenha ganha destaque próprio, acima do texto
  const film = '', filmBox = o.film && p.film ? `<a class="crfilm" href="${fhash(p.film)}"><i aria-hidden="true">🎬</i><span><small>Resenha sobre</small><b>${esc(ctitle(p.film))}</b></span><em aria-hidden="true">›</em></a>` : '';
  const hy = `<button type="button" class="chy${p.hyped ? ' on' : ''}" data-hype="${p.id}" ${p.mine ? 'disabled title="Sua resenha"' : ''} aria-pressed="${p.hyped}">🔥 HYPAR <b>${p.hypes}</b></button>`;
  const acts = [hy,
    CONVERSA && o.film ? `<a class="cbt" href="${fhash(p.film)}">💬 ${p.replies ? p.replies + ' ' + pl(p.replies, 'resposta', 'respostas') : 'Responder'}</a>` : '',
    CONVERSA && o.reply ? `<button type="button" class="cbt" data-reply="${p.id}">💬 Responder</button>` : '',
    p.mine ? `<button type="button" class="cbt" data-edit="${p.id}">Editar</button><button type="button" class="cbt" data-del="${p.id}">Excluir</button>` : `<button type="button" class="cbt cdn" data-rep="${p.id}">Denunciar</button>`,
  ].join('');
  const ini = esc(String(p.nick || '?').charAt(0).toUpperCase());
  const tags = (p.spoiler ? '<span class="crtag spo">⚠️ Contém spoiler</span>' : '') + (p.mine ? '<span class="crtag eu">Sua resenha</span>' : '');
  return `<article class="cpost review cr${fecha ? ' cr-fecha cr-longo' : ''}${p.spoiler ? ' cr-spo' : ''}" data-id="${p.id}">`
    + `<div class="crau"><a class="cav" href="${ahash(p.nick)}" aria-hidden="true" tabindex="-1">${ini}</a><div class="crw2"><a class="cnick" href="${ahash(p.nick)}">@${esc(p.nick)}</a>${tags ? `<p class="crtags">${tags}</p>` : ''}<p class="crm">✍️ resenha${film} · ${when(p.at)}${p.edited ? ' · editado' : ''}</p></div></div>`
    + filmBox
    + `<div class="crb"><p class="cb">${esc(p.body)}</p>`
    + (fecha ? '<button type="button" class="crx" data-cropen aria-expanded="false">Toque no card para ler tudo ▾</button>' : '') + '</div>'
    + `<div class="cacts">${acts}</div>`
    + (o.answers && o.answers.length ? `<div class="cans">${o.answers.map((a) => postHTML(a)).join('')}</div>` : '') + '</article>';
}
// toque em qualquer parte da resenha (fora de botões, links e formulários) abre o texto inteiro
document.addEventListener('click', (e) => {
  const art = e.target.closest('.cpost.cr-fecha'); if (!art) return;
  if (e.target.closest('a, button:not([data-cropen]), form, input, textarea, select, .cans')) return;
  art.classList.remove('cr-fecha'); art.classList.add('cr-aberta');
  const x = art.querySelector('.crx'); if (x) x.remove();
});
const topicRow = (t, showFilm = true) => `<li class="ctop"><a class="ctt" href="${thash(t.id)}">${esc(t.title || 'Discussão')}</a><p class="ctm"><a href="${ahash(t.nick)}">@${esc(t.nick)}</a>${showFilm && t.film ? ` · <a class="cftag" href="${fhash(t.film)}">🎬 ${esc(ctitle(t.film))}</a>` : ''} · 💬 ${t.replies} ${pl(t.replies, 'resposta', 'respostas')} · ${when(t.last || t.at)}</p>${t.spoiler ? '<p class="ctx"><span class="ctag">spoiler</span> conteúdo escondido</p>' : `<p class="ctx">${esc(t.body)}${t.body.length >= 220 ? '…' : ''}</p>`}</li>`;
// Formulário de escrita. kind: review | topic | comment. o.pick = escolher o filme no próprio formulário.
function editorHTML(kind, o = {}) {
  const big = kind === 'review' || kind === 'topic';
  return `<form class="ced${big ? ' big' : ''}" data-kind="${kind}"${o.parent ? ` data-parent="${o.parent}"` : ''}${o.id ? ` data-id="${o.id}"` : ''}${o.film ? ` data-film="${esc(o.film)}"` : ''}>`
    + (o.pick ? `<label class="clb">${kind === 'review' ? 'Filme do catálogo' : 'Filme (opcional)'}<input name="film" list="cFilms" placeholder="${kind === 'review' ? 'Busque o filme que você quer resenhar…' : 'Deixe em branco para falar de cinema em geral'}" autocomplete="off"></label>` : '')
    + (kind === 'topic' ? `<label class="clb">Título<input name="title" maxlength="100" placeholder="Ex.: Qual final te deixou mais tempo pensando?" value="${esc(o.title || '')}" autocomplete="off"></label>` : '')
    + `${big ? `<label class="clb">${kind === 'review' ? 'Sua resenha' : 'Seu ponto de vista'}</label>` : ''}<textarea maxlength="${kind === 'review' ? 4000 : kind === 'topic' ? 3000 : 1500}" rows="${kind === 'review' ? 9 : kind === 'topic' ? 6 : 3}" placeholder="${esc(o.ph || '')}" aria-label="${esc(o.ph || 'Texto')}">${esc(o.body || '')}</textarea>`
    + (kind === 'review' && !o.id ? (RWD.firstReview ? `<p class="crw">🪙 Sua primeira resenha, com no mínimo ${RWD.firstLines || 7} linhas, vale <b>+${RWD.firstReview} créditos</b> para o chat (entram depois de 24 horas publicada).</p>` : '') : '')
    + (kind === 'topic' && !o.id ? `<p class="crw">🪙 Quando <b>${RWD.discussionPeople || 3} pessoas diferentes</b> comentarem a sua discussão, você ganha <b>+${RWD.discussion || 5} créditos</b> para o chat.</p>` : '')
    + `<div class="cedb"><label><input type="checkbox" name="sp"${o.spoiler ? ' checked' : ''}> Contém spoiler</label>${kind === 'review' && !o.id ? '<span class="ccount" aria-live="polite"></span>' : ''}<button type="submit" class="ok">${o.id ? 'Salvar' : kind === 'review' ? 'Publicar resenha' : kind === 'topic' ? 'Abrir discussão' : 'Responder'}</button>${o.id || o.cancel ? '<button type="button" class="cbt" data-cancel>Cancelar</button>' : ''}</div><p class="cmsg" role="status"></p></form>`;
}
const rulesHTML = (r) => `<details class="crules"><summary>Regras de convivência</summary><ul>${r.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></details>`;
const canWrite = (j) => j.me.nick && j.me.regras !== false && !j.me.banned;
function onboardHTML(j) {
  if (j.me.banned) return '<div class="cme ban">Sua participação na comunidade está suspensa. Você ainda pode ler. Dúvidas: contato@pipocacomfeijao.com.br.</div>';
  if (j.me.nick && j.me.regras !== false) return '';
  if (j.me.nick) return `<form class="cme onb" id="cNick"><h3>Entre na comunidade</h3><p>Você vai participar como <b>${esc(j.me.nick)}</b>, o seu nome de usuário. Antes, leia as regras de convivência:</p><input type="hidden" name="nick" value="${esc(j.me.nick)}"><ul>${j.rules.map((x) => `<li>${esc(x)}</li>`).join('')}</ul><label class="optin"><input type="checkbox" name="rules"> <span>Li e aceito as regras de convivência</span></label><button type="submit" class="ok">Entrar na comunidade</button><p class="cmsg" role="status"></p></form>`;
  // 10/12/2026: quem deixou o nome para depois escolhe agora, na mesma janela do início
  return `<div class="cme onb"><h3>Escolha seu nome de usuário</h3><p>Para escrever resenhas e dar HYPAR, escolha primeiro o seu nome de usuário. É com ele que você aparece na comunidade; seu e-mail nunca é mostrado.</p><button type="button" class="ok nmpede" data-escolher-nome>Escolher meu nome</button></div>`;
}
function rankBox(title, list, empty, row, note = '') {
  return `<section class="cbox"><h3>${title}</h3>${list ? `<ol class="crank">${list.map(row).join('')}</ol>${note}` : `<p class="cwait">⏳ ${empty}</p>`}</section>`;
}
const tabsHTML = (on) => !CONVERSA ? '' : `<nav class="ctabs" aria-label="Áreas da comunidade"><a href="#comunidade" class="${on === 'res' ? 'on' : ''}"${on === 'res' ? ' aria-current="page"' : ''}>✍️ Resenhas</a><a href="${dhash()}" class="${on === 'dis' ? 'on' : ''}"${on === 'dis' ? ' aria-current="page"' : ''}>💬 Discussões e pontos de vista</a></nav>`;
async function cLoad(q) {
  const r = await api('/api/comunidade' + q); const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error('c'), { s: r.status, j });
  return j;
}
let C_BOOT = location.hash.startsWith('#comunidade'); // só a 1ª rota de quem abriu a página já na comunidade
async function cRoute() {
  const h = location.hash;
  if (!h.startsWith('#comunidade')) { if (document.body.classList.contains('cmode')) { document.body.classList.remove('cmode'); cview.hidden = true; render(); } return; }
  if (!FULL()) { // conta grátis e visitante: só a vitrine
    track('comunidade', 0);
    document.body.classList.remove('cmode'); cview.hidden = true;
    const v = $('comu'); if (v) v.scrollIntoView({ behavior: 'smooth' }); return;
  }
  document.body.classList.add('cmode'); cview.hidden = false; stats(); track('comunidade', 1);
  if (!CONVERSA && /^#comunidade\/(discussoes|topico)/.test(h)) { history.replaceState(null, '', '#comunidade'); return cRoute(); }
  const [, kind, arg] = h.slice(1).split('/'); CROUTE = { kind: kind || 'home', arg: arg ? decodeURIComponent(arg) : '' };
  cview.innerHTML = '<p class="cwait">Carregando a comunidade…</p>';
  try {
    const q = { filme: '?film=' + encodeURIComponent(CROUTE.arg), autor: '?autor=' + encodeURIComponent(CROUTE.arg), discussoes: '?forum=1' + (CROUTE.arg ? '&film=' + encodeURIComponent(CROUTE.arg) : ''), topico: '?topic=' + encodeURIComponent(CROUTE.arg) }[CROUTE.kind] || '';
    CM = await cLoad(q);
    cDraw();
  } catch (e) {
    cview.innerHTML = `<div class="chead"><a href="#comunidade" class="cbk">← Comunidade</a></div><p class="cwait">${e.s === 404 ? 'Não encontramos esta página.' : e.s === 403 ? 'A comunidade é exclusiva para assinantes.' : 'A comunidade não carregou agora. Tente de novo em instantes.'}</p>`;
  }
  // 13/12/2026 (André): ao carregar/recarregar a página, ela sempre começa do topo (antes pulava para a comunidade, no fim)
  if (C_BOOT) { C_BOOT = false; scrollTo(0, 0); return; }
  if (cview.getBoundingClientRect().top < 0 || cview.getBoundingClientRect().top > innerHeight) cview.scrollIntoView();
}
function cDraw() {
  const j = CM, k = CROUTE.kind, out = '<a href="#" class="cbk" data-out>← Catálogo</a>';
  if (k === 'filme') {
    const f = j.film, d = [f.t, '', 0, '', f.y], m = [f.c, f.g, f.r != null ? 'IMDb ' + Number(f.r).toFixed(1).replace('.', ',') : ''].filter(Boolean).join(' · ');
    const mine = j.reviews.find((r) => r.mine);
    cview.innerHTML = `<div class="chead">${out}<a href="#comunidade" class="cbk">Comunidade</a></div>`
      + `<div class="cfilm">${filmArt(f.t, f.p, f.y, f.l, false, FAV.has(f.t))}<h2>${esc(ctitle(f.t))}</h2><p class="m">${esc(m)}</p>${litHTML(f.a)}<p class="sy">${esc(f.s || '')}</p>${(() => { const x = (D || []).find((y) => y[0] === f.t); return hasB(x) ? bastHTML(f.t, x[19], x[20]) : f.b ? bastHTML(f.t, f.b) : ''; })().replace('<div class="bst" hidden>', '<div class="bst">')}</div>`
      + onboardHTML(j)
      + `<section class="cbox"><h3>✍️ Resenhas <span class="cn">${j.reviews.length}</span></h3><div class="rvcount${j.reviews.length ? '' : ' zero'}">${j.reviews.length ? `⭐ ${j.reviews.length} ${pl(j.reviews.length, 'resenha', 'resenhas')} sobre este filme!` : '⭐ Nenhuma resenha ainda. A primeira pode ser a sua!'}</div>${j.reviews.length ? SPOILER_NOTE : ''}`
      + (j.reviews.length ? j.reviews.map((r) => postHTML(r, { reply: canWrite(j), answers: r.answers })).join('') : '') + '</section>'
      + (!CONVERSA ? '' : `<section class="cbox"><h3>💬 Discussões sobre este filme <span class="cn">${j.topics.length}</span></h3>`
      + (canWrite(j) ? `<button type="button" class="cbt cnewt" data-newtopic>＋ Abrir discussão sobre este filme</button><div class="cnewbox" hidden>${editorHTML('topic', { film: f.t, cancel: true, ph: 'Uma teoria, uma pergunta, um ponto de vista…' })}</div>` : '')
      + (j.topics.length ? `<ul class="ctops">${j.topics.map((t) => topicRow(t, false)).join('')}</ul>` : '<p class="cwait">Nenhuma discussão sobre este filme ainda.</p>') + '</section>')
      + (canWrite(j) && !mine ? `<section class="cbox">${editorHTML('review', { film: f.t, ph: 'O que o filme despertou em você? Interpretações, sensações, cenas marcantes. Marque spoiler se contar segredos da trama.' })}</section>` : '') // a participação vem antes do formulário
      + rulesHTML(j.rules);
    return;
  }
  if (k === 'autor') {
    cview.innerHTML = `<div class="chead">${out}<a href="#comunidade" class="cbk">Comunidade</a></div><div class="chero"><h2>@${esc(j.nick)}</h2><p>${j.stats.reviews} ${pl(j.stats.reviews, 'resenha', 'resenhas')} · 🔥 ${j.stats.hypes} HYPAR ${pl(j.stats.hypes, 'recebido', 'recebidos')} · ${j.stats.films} ${pl(j.stats.films, 'filme', 'filmes')}</p></div>`
      + `<section class="cbox">${j.reviews.length ? SPOILER_NOTE + j.reviews.map((r) => postHTML(r, { film: true, cut: true })).join('') : '<p class="cwait">Sem resenhas publicadas.</p>'}</section>`;
    return;
  }
  if (k === 'topico') {
    const t = j.topic;
    const head = `<article class="cpost topic big" data-id="${t.id}"><h2 class="cth">${esc(t.title || 'Discussão')}</h2><p class="cby"><a href="${ahash(t.nick)}">@${esc(t.nick)}</a> · ${when(t.at)}${t.edited ? ' · editado' : ''}${t.film ? ` · <a class="cftag" href="${fhash(t.film)}">🎬 ${esc(ctitle(t.film))}</a>` : ''}</p>${bodyHTML(t)}<div class="cacts">${t.mine ? `<button type="button" class="cbt" data-edit="${t.id}">Editar</button><button type="button" class="cbt" data-del="${t.id}">Excluir</button>` : `<button type="button" class="cbt cdn" data-rep="${t.id}">Denunciar</button>`}</div></article>`;
    cview.innerHTML = `<div class="chead">${out}<a href="${dhash()}" class="cbk">💬 Discussões</a></div>${head}`
      + `<section class="cbox"><h3>Respostas <span class="cn">${j.answers.length}</span></h3>${j.answers.length ? j.answers.map((a) => postHTML(a)).join('') : '<p class="cwait">Ninguém respondeu ainda. Comece a conversa.</p>'}`
      + (canWrite(j) ? editorHTML('comment', { parent: t.id, ph: 'Responda com o seu ponto de vista…' }) : onboardHTML(j)) + `</section>${rulesHTML(j.rules)}`;
    return;
  }
  if (k === 'discussoes') {
    cview.innerHTML = `<div class="chead">${out}</div><div class="chero"><h2>Comunidade PCF</h2></div>${tabsHTML('dis')}`
      + '<p class="cintro">O fórum da comunidade: teorias, perguntas, listas, interpretações e opiniões. Pode ser sobre um filme do catálogo ou sobre cinema em geral. Responda, concorde, discorde com respeito.</p>'
      + onboardHTML(j)
      + (j.film ? `<p class="cfilter">Mostrando discussões sobre <a href="${fhash(j.film)}">${esc(ctitle(j.film))}</a> · <a href="${dhash()}">ver todas</a></p>` : '')
      + (canWrite(j) ? `<button type="button" class="ok cnewt" data-newtopic>＋ Abrir uma discussão</button><div class="cnewbox" hidden>${editorHTML('topic', { pick: !j.film, film: j.film || '', cancel: true, ph: 'Conte o que você quer discutir…' })}${filmList()}</div>` : '')
      + FORUM_NOTE
      + (j.topics.length ? `<ul class="ctops">${j.topics.map((t) => topicRow(t, !j.film)).join('')}</ul>` : '<p class="cwait">Nenhuma discussão ainda. Que tal abrir a primeira?</p>') + rulesHTML(j.rules);
    return;
  }
  // Área de Resenhas (página inicial da comunidade)
  const filmRow = (x, extra) => `<li><a href="${fhash(x.film)}">${esc(ctitle(x.film))}</a><small>${extra(x)}</small></li>`;
  cview.innerHTML = `<div class="chead">${out}</div><div class="chero"><h2>Comunidade PCF</h2><p>A experiência continua depois dos créditos.</p>`
    // 13/12/2026 (André): quem participa, organizado: inicial, @nome e os números (resenhas · HYPAR recebidos) em blocos
    + (j.me.nick ? `<div class="cme2"><a class="cav" href="${ahash(j.me.nick)}" aria-hidden="true" tabindex="-1">${esc(String(j.me.nick).charAt(0).toUpperCase())}</a><div class="cme2n"><small>Você participa como</small><a href="${ahash(j.me.nick)}">@${esc(j.me.nick)}</a></div><div class="cme2s"><span><b>${j.me.reviews}</b>${pl(j.me.reviews, 'resenha', 'resenhas')}</span><span><b>🔥 ${j.me.hypes}</b>HYPAR ${pl(j.me.hypes, 'recebido', 'recebidos')}</span></div></div>` : '') + '</div>'
    + tabsHTML('res') + '<div id="cDes"></div>' + onboardHTML(j)
    + (canWrite(j) ? '<p class="cjump"><button type="button" class="cbt" data-cwrite>✍️ Escrever uma resenha</button></p>' : '')
    + cResFiltro(j)
    + '<div class="cgrid">'
    + rankBox('🏆 Top 10 filmes da comunidade', j.top, 'O Top 10 aparece quando houver conversa de verdade em pelo menos 3 filmes.', (x) => filmRow(x, (y) => `${y.people} ${pl(y.people, 'pessoa', 'pessoas')} · ${y.reviews} ${pl(y.reviews, 'resenha', 'resenhas')}`), '<p class="cnote">Mede a participação da comunidade, não é uma lista dos melhores filmes.</p>')
    + rankBox('💬 Filmes mais comentados', j.commented, 'Aparece quando 3 filmes tiverem conversa entre duas ou mais pessoas no último mês.', (x) => filmRow(x, (y) => `${y.posts} ${pl(y.posts, 'publicação', 'publicações')} · ${y.people} pessoas`))
    + rankBox('🏅 Ranking da comunidade · este mês', j.ranking, 'O ranking do mês começa quando 3 pessoas ganharem créditos participando.', (x) => `<li><a href="${ahash(x.nick)}">@${esc(x.nick)}</a><small>+${x.credits} ${pl(x.credits, 'crédito', 'créditos')} ganhos participando</small></li>`, '<p class="cnote">Conta só os créditos ganhos com atividades na comunidade: resenhas, discussões movimentadas e amigos indicados. Créditos comprados e presentes de assinatura não entram.</p><p class="cnote cprem">🏆 Em breve, prêmios a serem divulgados para os primeiros colocados do mês.</p>')
    + '</div>'
    + (j.topics && j.topics.length ? `<section class="cbox"><h3>💬 Em discussão agora</h3><ul class="ctops">${j.topics.slice(0, 3).map((t) => topicRow(t)).join('')}</ul><a class="cbt" href="${dhash()}">Ver todas as discussões ›</a></section>` : '')
    + (canWrite(j) ? `<section class="cbox cwrite"><h3>✍️ Escreva sua resenha</h3><p class="cnote">Escolha um filme do catálogo e conte o que ele despertou em você: interpretações, sensações, cenas marcantes. Mínimo de ${j.cfg.REVIEW_MIN || 80} caracteres.</p>${editorHTML('review', { pick: true, ph: 'Comece sua resenha aqui…' })}${filmList()}</section>` : '')
    + rulesHTML(j.rules);
  drawDesafio();
}
// 🎬 Desafio do mês (09/12/2026): 3 filmes, quiz de 5 perguntas por filme (+1 crédito por acerto, −1 por erro).
let DES = null;
async function drawDesafio() {
  const el = $('cDes'); if (!el) return;
  let j = null; try { j = await api('/api/desafio').then((r) => (r.ok ? r.json() : null)); } catch (e) {}
  if (!$('cDes')) return;
  // 10/12/2026 (André): sem desafio no ar, aviso em destaque "Desafio do Mês · Em breve"
  // 10/12/2026 (André, D7): sem desafio no ar, nada aparece (antes: aviso "Em breve")
  if (!j || !j.desafio) { el.innerHTML = ''; return; }
  DES = j; const d = j.desafio, fim = new Date(d.fim).toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
  const tile = (f) => { const r = j.feitos[f];
    return `<li class="dsf"><a class="dsn" href="${fhash(f)}">${esc(ctitle(f))}</a>${r ? `<span class="dsr">✅ ${r.acertos}/${r.acertos + r.erros} · ${r.creditos >= 0 ? '+' : '−'}${Math.abs(r.creditos)} ${pl(Math.abs(r.creditos), 'crédito', 'créditos')}</span><a class="dsb ghost" href="${fhash(f)}">✍️ Resenha vale 2</a>`
      : j.participando ? `<button type="button" class="dsb" data-quiz="${esc(f)}">Fazer o quiz</button>` : ''}</li>`; };
  el.innerHTML = `<section class="cbox desf"><div class="dsh"><span class="dsk">🎬 Desafio do mês · até ${fim}</span><h3>${esc(d.titulo)}</h3>
    <p class="cnote">Assista aos 3 filmes e responda o quiz de cada um quando quiser: <b>+${j.regras.hit} crédito por acerto, −${j.regras.miss} por erro</b>.</p></div>
    <ol class="dsl">${d.filmes.map(tile).join('')}</ol>
    ${j.participando ? '' : '<button type="button" class="ok dsgo" id="desIn">🎬 Quero participar: vou assistir aos 3 filmes</button>'}
    ${j.placar.length ? `<div class="dsp"><b>🏆 Placar</b><ol>${j.placar.map((x) => `<li><a href="${ahash(x.nick)}">@${esc(x.nick)}</a> <small>${x.pontos} ${pl(Math.abs(x.pontos), 'ponto', 'pontos')}</small></li>`).join('')}</ol>${j.meu ? `<p class="cnote">Você: ${j.meu.pos}º lugar · ${j.meu.pontos} ${pl(Math.abs(j.meu.pontos), 'ponto', 'pontos')}</p>` : ''}</div>` : ''}
    <p class="cnote dsps">🏆 Em breve, os pontos poderão ser trocados por prêmios.</p></section>`;
  const b = $('desIn'); if (b) b.onclick = async () => { b.disabled = true; const r = await api('/api/desafio', { method: 'POST', body: JSON.stringify({ acao: 'participar' }) }).catch(() => null); if (r && r.ok) drawDesafio(); else { b.disabled = false; b.textContent = 'Não deu certo agora. Tente de novo.'; } };
  el.querySelectorAll('[data-quiz]').forEach((x) => { x.onclick = () => abrirQuiz(x.dataset.quiz); });
}
function abrirQuiz(film) {
  const P = (DES && DES.desafio.perguntas[film]) || []; if (!P.length) return;
  const dq = $('dQuiz'), body = $('qzBody'), R = []; let i = 0;
  const passo = () => {
    if (i < P.length) {
      const p = P[i];
      body.innerHTML = `<p class="qzk">${esc(ctitle(film))} · pergunta ${i + 1} de ${P.length}</p><h4 class="qzq">${esc(p.q)}</h4><div class="qzo">${p.o.map((o, k) => `<button type="button" data-k="${k}">${esc(o)}</button>`).join('')}</div><p class="cnote">Responde uma vez só. Acerto +1 crédito, erro −1.</p>`;
      body.querySelectorAll('[data-k]').forEach((bt) => { bt.onclick = () => { R[i] = Number(bt.dataset.k); i++; passo(); }; });
      return;
    }
    body.innerHTML = '<p class="msg">Corrigindo…</p>';
    api('/api/desafio', { method: 'POST', body: JSON.stringify({ acao: 'quiz', film, respostas: R }) }).then(async (r) => {
      const j = await r.json().catch(() => ({}));
      if (!r.ok) { body.innerHTML = `<p class="msg">${esc(j.msg || 'Não consegui corrigir agora. Tente de novo.')}</p>`; return; }
      body.innerHTML = `<h4 class="qzq">${j.acertos} de ${P.length} ${j.acertos >= 4 ? '🎉' : j.acertos >= 2 ? '👏' : '🎬'}</h4>
        <p class="qzres">${j.creditos >= 0 ? '+' : '−'}${Math.abs(j.creditos)} ${pl(Math.abs(j.creditos), 'crédito', 'créditos')} · saldo ${j.saldo}</p>
        <ol class="qzg">${P.map((p, k) => `<li class="${j.gabarito[k].ok ? 'qok' : 'qno'}">${j.gabarito[k].ok ? '✅' : '❌'} ${esc(p.q)}<small>${esc(p.o[j.gabarito[k].c])}</small></li>`).join('')}</ol>
        <div class="qzc"><a class="ok" href="${fhash(film)}" >✍️ Escrever resenha (vale 2 créditos)</a>${CONVERSA ? `<a class="ghost" href="${dhash(film)}">💬 Abrir uma discussão</a>` : ''}</div>`;
      body.querySelectorAll('.qzc a').forEach((a) => { a.onclick = () => dq.close(); });
      if (CH) { CH.chat = j.saldo; }
      drawDesafio();
    }).catch(() => { body.innerHTML = '<p class="msg">Sem conexão agora. Tente de novo.</p>'; });
  };
  passo(); openD(dq);
}

async function cSend(body) { const r = await api('/api/comunidade', { method: 'POST', body: JSON.stringify(body) }); return { r, j: await r.json().catch(() => ({})) }; }
const findPost = (id, j = CM || {}) => { const all = [j.topic, ...(j.answers || []), ...(j.reviews || []), ...(j.reviews || []).flatMap((r) => r.answers || []), ...(j.recent || []), ...(j.relevant || [])].filter(Boolean); return all.find((p) => p.id === id); };
// Os mesmos controles (HYPAR, responder, editar, excluir, denunciar, publicar) valem na página da comunidade e no painel
// de resenhas aberto embaixo do card do catálogo. ctx diz de onde vêm os dados e como redesenhar/recarregar.
const CX_VIEW = { data: () => CM, redraw: () => cDraw(), reload: () => cRoute(), isFilm: () => CROUTE && CROUTE.kind === 'filme', topicId: () => CROUTE && CROUTE.kind === 'topico' && CM.topic ? CM.topic.id : null };
cview.addEventListener('click', (e) => {
  if (e.target.closest('[data-out]')) { e.preventDefault(); history.pushState(null, '', location.pathname + location.search); cRoute(); return; }
  cClick(e, CX_VIEW);
});
async function cClick(e, ctx) {
  const b = e.target.closest('button'); if (!b) return;
  const art = b.closest('.cpost');
  if (b.hasAttribute('data-newtopic')) { const box = b.nextElementSibling; box.hidden = false; b.hidden = true; const f = box.querySelector('input[name=title]'); if (f) f.focus(); return; }
  if (b.dataset.hype) {
    // 08/12/2026: resposta na hora (otimista): acende e conta no toque; o servidor confirma em segundo plano e, se recusar, volta atrás
    if (b.dataset.busy) return;
    const was = b.classList.contains('on'), nb = b.querySelector('b'), n0 = +nb.textContent || 0;
    const set = (on, n) => { b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); nb.textContent = n; };
    const old = art && art.querySelector(':scope > .chmsg'); if (old) old.remove();
    set(!was, Math.max(0, n0 + (was ? -1 : 1))); b.classList.remove('pop'); void b.offsetWidth; if (!was) b.classList.add('pop');
    b.dataset.busy = '1';
    let r, j; try { ({ r, j } = await cSend({ action: 'hype', id: +b.dataset.hype })); } catch (err) { r = { ok: false, status: 0 }; j = {}; }
    delete b.dataset.busy;
    if (r.ok) { if (typeof j.hyped === 'boolean' && Number.isFinite(+j.hypes)) set(j.hyped, +j.hypes); return; }
    set(was, n0); // não passou: volta como estava e explica o porquê logo abaixo dos botões
    const d = ctx.data() || {};
    const why = r.status === 401 ? 'Entre na sua conta para dar HYPAR.' : r.status === 403 && !j.msg ? 'O HYPAR é exclusivo para assinantes.' : r.status === 0 ? 'Sem conexão. Tente de novo em instantes.' : j.msg || 'Não consegui registrar o HYPAR agora. Tente de novo em instantes.';
    const nick = j.error === 'perfil' && d.rules ? onboardHTML({ me: { nick: '', banned: false }, rules: d.rules }) : '';
    if (art) art.querySelector('.cacts').insertAdjacentHTML('afterend', `<div class="chmsg" role="status"><p>🔥 ${esc(why)}</p>${nick}</div>`);
    return;
  }
  if (b.dataset.reply) { if (art.querySelector(':scope > .ced')) return; art.querySelector('.cacts').insertAdjacentHTML('afterend', editorHTML('comment', { parent: b.dataset.reply, ph: 'Responda a esta resenha…' })); art.querySelector('.ced textarea').focus(); return; }
  if (b.dataset.edit) { const p = findPost(+b.dataset.edit, ctx.data() || {}); if (!p) return; art.querySelector('.cb, .cspo').outerHTML = editorHTML(p.kind, { id: p.id, body: p.body, spoiler: p.spoiler, title: p.title }); art.querySelector('.cacts').hidden = true; const h = art.querySelector('.cth'); if (h) h.hidden = true; return; }
  if (b.hasAttribute('data-cancel')) { ctx.redraw(); return; }
  if (b.dataset.del) {
    if (!b.dataset.sure) { b.dataset.sure = '1'; b.textContent = 'Toque de novo para excluir'; setTimeout(() => { if (b.isConnected) { delete b.dataset.sure; b.textContent = 'Excluir'; } }, 4000); return; }
    const { r } = await cSend({ action: 'delete', id: +b.dataset.del });
    if (r.ok) { if (ctx.topicId() && +b.dataset.del === ctx.topicId()) location.hash = dhash(); else ctx.reload(); }
    return;
  }
  if (b.dataset.rep) {
    if (art.querySelector('.crep')) return;
    art.querySelector('.cacts').insertAdjacentHTML('afterend', `<div class="crep"><p>Por que denunciar?</p>${CREASONS.map((x) => `<button type="button" class="cbt" data-why="${esc(x)}">${esc(x)}</button>`).join('')}<button type="button" class="cbt" data-cancel-rep>Cancelar</button></div>`); return;
  }
  if (b.hasAttribute('data-cancel-rep')) { b.closest('.crep').remove(); return; }
  if (b.dataset.why) { const box = b.closest('.crep'); const { r } = await cSend({ action: 'report', id: +art.dataset.id, reason: b.dataset.why }); box.innerHTML = `<p>${r.ok ? '✅ Denúncia registrada. Obrigado por ajudar a cuidar da comunidade.' : 'Não consegui registrar agora.'}</p>`; return; }
}
cview.addEventListener('input', (e) => cInput(e, CX_VIEW));
function cInput(e, ctx) { // contador da resenha
  const f = e.target.closest('.ced[data-kind=review]'); if (!f || e.target.tagName !== 'TEXTAREA') return;
  const c = f.querySelector('.ccount'); if (!c) return; const D0 = ctx.data(), n = e.target.value.trim().length, min = (D0 && D0.cfg && D0.cfg.REVIEW_MIN) || 80;
  c.textContent = n < min ? `faltam ${min - n} caracteres` : `${n} caracteres`;
}
cview.addEventListener('submit', (e) => cSubmit(e, CX_VIEW));
async function cSubmit(e, ctx) {
  const f = e.target; if (!f.classList.contains('ced') && f.id !== 'cNick') return; e.preventDefault();
  const msg = f.querySelector('.cmsg'), btn = f.querySelector('button[type=submit]');
  if (f.id === 'cNick') {
    btn.disabled = true; const { r, j } = await cSend({ action: 'nick', nick: f.nick.value, rules: f.rules.checked }); btn.disabled = false;
    if (r.ok) ctx.reload(); else msg.textContent = j.msg || 'Não consegui salvar agora.'; return;
  }
  if (!f.classList.contains('ced')) return;
  const kind = f.dataset.kind, body = { body: f.querySelector('textarea').value, spoiler: f.elements.namedItem('sp').checked };
  const tf = f.elements.namedItem('title'); if (tf) body.title = tf.value; // (form.title é o atributo do form, não o campo)
  if (f.dataset.id) Object.assign(body, { action: 'edit', id: +f.dataset.id });
  else {
    let film = f.dataset.film || null;
    const ff = f.elements.namedItem('film');
    if (ff) { film = filmFromInput(ff.value); if (ff.value.trim() && !film) { msg.textContent = 'Escolha um filme da lista do catálogo.'; return; } if (kind === 'review' && !film) { msg.textContent = 'Escolha o filme da sua resenha.'; return; } }
    Object.assign(body, { action: 'post', kind, film, parent: f.dataset.parent ? +f.dataset.parent : null });
  }
  btn.disabled = true; msg.textContent = 'Publicando…'; const { r, j } = await cSend(body); btn.disabled = false;
  if (r.ok) {
    if (!f.dataset.id && kind === 'review' && !ctx.isFilm()) { location.hash = fhash(body.film); return; }
    if (!f.dataset.id && kind === 'topic' && j.id) { location.hash = thash(j.id); return; }
    ctx.reload(); return;
  }
  if (j.error === 'ja_resenhou') { msg.innerHTML = `Você já tem uma resenha deste filme. <a href="${fhash(body.film)}">Abrir para editar</a>`; return; }
  msg.textContent = j.msg || 'Não consegui publicar agora. Tente de novo.';
}
addEventListener('hashchange', cRoute);
// 02/01/2027 (André): A Árvore das Descobertas (#arvore, #arvore/<vídeo>), só para assinantes. O desenho fica em /arvore.js, baixado só aqui.
let ARV = null;
async function avRota() {
  if (!location.hash.startsWith('#arvore')) { if (ARV) ARV.then((a) => a.rota(location.hash)).catch(() => {}); return; }
  await READY;
  if (!location.hash.startsWith('#arvore')) return;
  if (!FULL()) { try { sessionStorage.setItem('pcf:arv', location.hash); } catch (e) {} history.replaceState(null, '', location.pathname + location.search); if (SESSION) openApoio(); else $('entrar').click(); return; }
  for (let i = 0; i < 60 && !D.length; i++) await new Promise((r) => setTimeout(r, 150)); // o acervo vem junto com a conta
  if (!D.length) { history.replaceState(null, '', location.pathname + location.search); return; }
  if (!ARV) ARV = import('/arvore.js?v=20270102f').then((m) => m.criaArvore({
    api, esc, track, rate, salva: (t) => { toggleSave(t); render(); }, filme: (t) => D.find((d) => d[0] === t), card: (d) => item(d, true), cor: (d) => PREM[premOf(d)[0] || 'E'][0],
    citado: (n) => CITADOS.find((c) => c[0] === n), visto: (t) => !!MK[t] || SV.has(t) || descMap().has(t), descobre: (t) => { descAdd(t, 'arvore'); stats(); },
    sai: () => { history.pushState(null, '', location.pathname + location.search); avRota(); } }));
  try { (await ARV).rota(location.hash); } catch (e) { ARV = null; history.replaceState(null, '', location.pathname + location.search); }
}
addEventListener('hashchange', avRota); addEventListener('popstate', avRota);
// 6F: no celular, dentro da comunidade, o botão da Comunidade vira "VOLTAR AO CATÁLOGO" e leva direto ao catálogo.
$('comuBtn').addEventListener('click', (e) => {
  if (!document.body.classList.contains('cmode') || !matchMedia('(max-width:899px)').matches) return;
  e.preventDefault(); history.pushState(null, '', location.pathname + location.search); cRoute();
  requestAnimationFrame(() => { const b = $('bar'); if (b) b.scrollIntoView({ block: 'start' }); });
});

// ---------- resenhas embaixo do card do catálogo (sem sair da página) ----------
// O 💬 do card abre, logo abaixo dele, as resenhas e discussões do filme; o card fica compacto. Mesmos dados da página do filme na comunidade.
let RV = null; // RV: painel aberto { t, j, loading, err } · RVC (no início do arquivo): resenhas/discussões por filme
const CX_RV = { data: () => RV && RV.j, redraw: () => rvPaint(), reload: () => RV && rvLoad(RV.t), isFilm: () => true, topicId: () => null };
function rvBtn(t, link = false) {
  const n = (RVC[t] || {}).r || 0, open = !!(RV && RV.t === t);
  // 08/12/2026: com resenha, o botão vira um destaque (💬 + número + "resenha(s)"); sem resenha, continua só o balão
  const inner = n ? `<i aria-hidden="true">💬</i><b>${n}</b><span>${pl(n, 'resenha', 'resenhas')}</span>` : '💬';
  if (link) return `<a class="cmb${n ? ' has' : ''}" href="${fhash(t)}" aria-label="Resenhas${n ? ': ' + n + ' ' + pl(n, 'resenha', 'resenhas') : ''}">${inner}</a>`;
  return `<button type="button" class="cmb${n ? ' has' : ''}" data-v="rv" aria-expanded="${open}" aria-label="Resenhas${n ? ': ' + n + ' ' + pl(n, 'resenha', 'resenhas') : ''}" title="Resenhas">${inner}</button>`;
}
function rvInner() {
  if (!RV || RV.loading) return '<p class="cwait">Abrindo as resenhas…</p>';
  if (RV.err) return `<p class="cwait">${RV.err}</p><div class="rvft"><button type="button" class="cbt" data-rvx>Fechar</button></div>`;
  const j = RV.j, t = RV.t, n = j.reviews.length, mine = j.reviews.find((r) => r.mine);
  const hy = j.reviews.reduce((a, r) => a + (r.hypes || 0), 0), ans = j.reviews.reduce((a, r) => a + (r.answers || []).length, 0);
  return `<div class="rvcount${n ? '' : ' zero'}" aria-live="polite">${n ? `⭐ ${n} ${pl(n, 'resenha', 'resenhas')} sobre este filme!` : '⭐ Nenhuma resenha ainda. A primeira pode ser a sua!'}</div>`
    + `<p class="rvstats"><span>✍️ <b>${n}</b> ${pl(n, 'resenha', 'resenhas')}</span><span>🔥 <b>${hy}</b> HYPAR</span>${CONVERSA ? `<span>💬 <b>${ans + j.topics.length}</b> ${pl(ans + j.topics.length, 'conversa', 'conversas')}</span>` : ''}</p>`
    + (n ? SPOILER_NOTE + j.reviews.map((r) => postHTML(r, { reply: canWrite(j), answers: r.answers })).join('') : '')
    + (!CONVERSA ? '' : `<section class="rvsec"><h4>💬 Discussões sobre este filme</h4>`
    + (j.topics.length ? `<ul class="ctops">${j.topics.map((x) => topicRow(x, false)).join('')}</ul>` : '<p class="cwait">Nenhuma discussão ainda.</p>')
    + (canWrite(j) ? `<button type="button" class="cbt cnewt" data-newtopic>＋ Abrir discussão sobre este filme</button><div class="cnewbox" hidden>${editorHTML('topic', { film: t, cancel: true, ph: 'Uma teoria, uma pergunta, um ponto de vista…' })}</div>` : '') + '</section>')
    + onboardHTML(j)
    + (canWrite(j) && !mine ? `<section class="rvsec rvme">${editorHTML('review', { film: t, ph: 'O que o filme despertou em você? Interpretações, sensações, cenas marcantes. Marque spoiler se contar segredos da trama.' })}</section>` : '')
    + `<div class="rvft"><a class="cbt" href="${fhash(t)}">Abrir na comunidade ›</a><button type="button" class="cbt" data-rvx>Fechar resenhas</button></div>`;
}
function rvPaint() { const box = list.querySelector('li.rvopen > .rvx'); if (box) box.innerHTML = rvInner(); }
function rvClose() {
  const li = list.querySelector('li.rvopen'); RV = null;
  if (!li) return;
  li.classList.remove('rvopen'); const x = li.querySelector('.rvx'); if (x) x.remove();
  const b = li.querySelector('.cmb'); if (b) { b.setAttribute('aria-expanded', 'false'); b.focus({ preventScroll: true }); }
  li.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
function rvToggle(t, li) {
  if (RV && RV.t === t) { rvClose(); return; }
  if (RV) rvClose();
  RV = { t, loading: true };
  li.classList.add('rvopen'); li.insertAdjacentHTML('beforeend', `<div class="rvx">${rvInner()}</div>`);
  const b = li.querySelector('.cmb'); if (b) b.setAttribute('aria-expanded', 'true');
  requestAnimationFrame(() => li.scrollIntoView({ behavior: 'smooth', block: 'start' }));
  track('comunidade', 1); rvLoad(t);
}
async function rvLoad(t) {
  try {
    const j = await cLoad('?film=' + encodeURIComponent(t));
    if (!RV || RV.t !== t) return;
    RV.j = j; RV.loading = false; RV.err = '';
    RVC[t] = { r: j.reviews.length, d: j.topics.length }; // a contagem do 💬 acompanha o que acabou de ser publicado
    const li = list.querySelector('li.rvopen'), b = li && li.querySelector('.cmb'); if (b) b.outerHTML = rvBtn(t);
  } catch (e) {
    if (!RV || RV.t !== t) return;
    RV.loading = false; RV.err = e.s === 403 ? 'As resenhas são exclusivas para assinantes.' : 'As resenhas não carregaram agora. Tente de novo em instantes.';
  }
  rvPaint();
}
// 29/12/2026: resenha publicada por outra pessoa aparece no card sem recarregar: a contagem é refeita ao voltar para a aba ou da Comunidade
// (no máximo 1 vez por minuto) e só os botões que mudaram são trocados, sem redesenhar a lista nem mexer na rolagem.
let RVC_AT = Date.now();
async function rvCountsLeve() {
  if (!FULL() || document.hidden || Date.now() - RVC_AT < 60e3) return; RVC_AT = Date.now();
  try {
    const r = await api('/api/comunidade?counts=1'); if (!r.ok) return; const novo = (await r.json()).counts || {}, antes = RVC, n = (o, t) => (o[t] || {}).r || 0; RVC = novo;
    document.querySelectorAll('.acts[data-t]').forEach((a) => { const t = a.dataset.t; if (n(novo, t) === n(antes, t)) return; const b = a.querySelector('.cmb'); if (b) b.outerHTML = rvBtn(t, b.tagName === 'A'); });
  } catch (e) {}
}
document.addEventListener('visibilitychange', rvCountsLeve);
addEventListener('hashchange', () => { if (!location.hash.startsWith('#comunidade')) rvCountsLeve(); });
async function rvCounts() {
  if (!FULL()) return;
  try { const r = await api('/api/comunidade?counts=1'); if (!r.ok) return; RVC = (await r.json()).counts || {}; try { render(); if (PICK) showPick(); } catch (e) {} list.querySelectorAll('.acts[data-t]').forEach((a) => { const b = a.querySelector('.cmb'); if (b) b.outerHTML = rvBtn(a.dataset.t, b.tagName === 'A'); }); } catch (e) {}
}
list.addEventListener('submit', (e) => { if (e.target.closest('.rvx')) cSubmit(e, CX_RV); });
list.addEventListener('input', (e) => { if (e.target.closest('.rvx')) cInput(e, CX_RV); });

// ---------- trilha "Sétima Arte": 7 perguntas, 7 benefícios e a 1ª indicação em um ingresso ----------
// As letras de cada resposta são as mesmas de functions/_trilha.js (é o servidor que escolhe o filme).
const TQ = [
  { k: 'Sensação', q: 'Que sensação você quer levar do filme?', multi: 4, dica: 'Escolha até 4', o: [['r', '😂', 'Dar boas risadas'], ['e', '🥹', 'Me emocionar'], ['b', '🤯', 'Ficar de boca aberta'], ['p', '🧠', 'Pensar na vida'], ['a', '💘', 'Me apaixonar'], ['g', '😬', 'Roer as unhas']],
    br: (l) => `${l}. Anotado.`, b: { k: 'Descoberta personalizada', h: 'Chega de perder tempo navegando sem conseguir decidir', p: 'Começamos pelo que você quer sentir. Aqui, a indicação parte do seu gosto, das suas sensações e do que você espera do filme.' } },
  { k: 'A ideia', q: 'Que tipo de ideia te fisga?', multi: 7, so: '*', dica: 'Marque quantas quiser', o: [['E', '📦', 'E se…?', 'uma pergunta improvável vira filme'], ['T', '⏳', 'Tempo fora de ordem'], ['R', '🚪', 'Realidades alternativas'], ['M', '⛵', 'Mundos imaginários'], ['I', '🎭', 'Jogos de identidade'], ['X', '🎈', 'O impossível acontece'], ['S', '🧪', 'Experimentos psicológicos'], ['*', '🎲', 'Me surpreenda']],
    br: (l) => (l === 'Me surpreenda' ? 'Surpresa é com a gente.' : `${l}: ótima escolha.`), b: { k: 'Curadoria fora do óbvio', h: 'Buscamos filmes que não chegariam até você', p: 'Nossa curadoria vai além dos filmes populares para encontrar histórias que talvez nunca aparecessem na sua busca convencional.', v: '<span>📦 mais de 500 filmes</span> · <span>🌍 mais de 40 países</span> · <span>🧭 9 tipos de premissa</span>' } },
  // 11/12/2026 (briefing, seção 3): convencional × experimental, pelo Grau de Feijão (antes: "Quanta tensão você topa hoje?")
  { k: 'Grau de Feijão', q: 'Qual Grau de Feijão você quer hoje?', dica: 'Quanto maior o Grau de Feijão, mais fora do comum', o: [['c', '🥄', 'Grau de Feijão baixo', 'algo mais perto do que você conhece'], ['e', '🫘', 'Na medida', 'um pouco fora do comum'], ['x', '🌶️', 'Grau de Feijão alto', 'o mais estranho possível']],
    br: () => 'Cada um tem seu limite, e a gente respeita.', b: { k: 'Conheça o acervo', h: '9 títulos abertos para você explorar', p: 'Junto com o seu ingresso, a conta grátis abre 9 filmes do acervo. Você usa os nossos filtros, da premissa ao Grau de Feijão, e descobre quais são.', v: '🎟️ <b>1 ingresso</b> · 🎬 <b>9 títulos</b>' } },
  // 11/12/2026 (briefing do funil): no lugar de "Com quem você vai assistir?", as restrições (várias respostas; letras de functions/_trilha.js)
  { k: 'Evitar', q: 'Tem algo que você prefere evitar?', multi: 5, so: 'n', dica: 'Marque quantas quiser', o: [['t', '😱', 'Sustos e terror'], ['v', '🩸', 'Violência pesada'], ['l', '🐢', 'Ritmo lento'], ['h', '🎨', 'Animação'], ['o', '📼', 'Filmes antigos', 'antes de 1970'], ['n', '✅', 'Topo tudo']],
    br: () => 'Anotado. A curadoria respeita.', b: { k: 'Meu Perfil Cinematográfico', h: 'O seu gosto vira um retrato', p: 'Suas respostas, o seu ingresso e o que você marca com 👍 ou 👎 formam o seu perfil: premissas, emoções e o quanto de estranheza você topa.', v: '<span>📦 Premissas</span> · <span>🎭 Emoções</span> · <span>🫘 Grau de Feijão</span>' } },
  { k: 'Época', q: 'Clássicos ou novidades?', o: [['c', '🎞️', 'Clássicos', 'antes de 2000'], ['m', '📀', 'Dos anos 2000 a 2015'], ['n', '✨', 'Recentes', 'de 2016 para cá'], ['x', '🎬', 'Tanto faz']],
    br: () => 'Toda época tem suas histórias.', b: { k: 'Resenhas · Comunidade', h: 'Passou o dia refletindo sobre um filme?', p: 'Escreva resenhas sobre os filmes do catálogo e conheça os pontos de vista de outros usuários.', v: '✍️ <b>Resenhas</b> · diferentes perspectivas sobre cada filme' } },
  { k: 'Origem', q: 'De onde vem seu próximo filme?', o: [['b', '🌎', 'Brasil e América Latina'], ['u', '🇺🇸', 'Estados Unidos'], ['o', '🌍', 'Outros países'], ['x', '🗺️', 'Tanto faz']],
    br: () => 'Cada país tem um jeito de contar uma história.', b: { k: 'Bastidores', h: 'Toda história tem outra por trás', p: 'Cada filme do catálogo guarda uma curiosidade de bastidor, sempre sem spoiler.', v: '🎬 <b>Bastidores</b> · uma curiosidade por filme' } },
  { k: 'Tempo', q: 'Quanto tempo você tem?', o: [['c', '⏱️', 'Até 1h30'], ['m', '🕑', 'Até 2h'], ['l', '🌙', 'A noite toda']],
    br: () => 'Pronto: agora é com a curadoria.', b: { k: 'Um universo para explorar', h: 'A sua economia de tempo está prestes a começar', p: 'Com o Pipoca com Feijão, você não corre mais o risco de levar mais tempo escolhendo o que assistir do que de fato aproveitando o cinema.', v: '🎟️ Seu ingresso sai agora, escolhido pelas suas respostas' } },
];
// 13/12/2026 (André): na pergunta do Grau de Feijão, cada opção mostra o contador de feijões preenchido até o topo da faixa (3 · 6 · 10)
const TR_FX = { c: [1, 3], e: [4, 6], x: [7, 10] };
const trFeij = (c) => { const f = TR_FX[c]; if (!f) return ''; return `<span class="trfj" aria-label="Grau de Feijão de ${f[0]} a ${f[1]}">${Array.from({ length: 10 }, (_, k) => `<i class="${k + 1 <= f[1] ? 'on' : ''}" style="--k:${k}"></i>`).join('')}<b>${f[0]} a ${f[1]}</b></span>`; };
const dTrilha = $('dTrilha'), trBody = $('trBody');
// 11/12/2026 (Plano de execução do funil, 5.2): microtexto de progresso em cada pergunta.
// Plano V5 (11/12/2026): o microtexto mostra a convergência acontecendo (Emoção na 1ª, Premissa na 2ª, Feijão na 3ª).
const TRMIC = ['', 'Mapeando a emoção que você quer sentir agora…', 'Cruzando premissas como E se…?, Experimentos psicológicos e Realidades alternativas no acervo curado…', 'Calibrando seu Grau de Feijão, do baixo ao extremo…', 'Respeitando o que você prefere evitar…', 'Afinando a época e a origem do seu filme…', 'Convergindo Premissa, Emoção e Grau de Feijão para extrair a indicação mais próxima de você…'];
// Os três eixos acendem conforme as perguntas 1 (Emoção), 2 (Premissa) e 3 (Feijão) são respondidas.
const trEixos = () => `<p class="trax" aria-label="Eixos da curadoria">${[['Emoção', 0], ['Premissa', 1], ['Grau de Feijão', 2]].map(([l, i]) => `<span class="${TR.a[i] && (TR.ph !== 'q' || i < TR.i) ? 'on' : ''}">${TR.a[i] && (TR.ph !== 'q' || i < TR.i) ? '✓ ' : ''}${l}</span>`).join('<i>+</i>')}</p>`;
// Curadoria, não streaming (alinhar a expectativa junto dos ingressos).
const TRNOTE = '<p class="trnote">🎬 Somos uma curadoria: indicamos histórias fora do óbvio. Não exibimos os filmes aqui.</p>';
// Respostas: uma parte por pergunta ("re-T-l-tv-c-x-m"); a pergunta 1 aceita até 2 e a 4, várias. As 7 letras antigas continuam valendo.
const LEG4 = { s: 'n', d: 'n', a: 'n', f: 'tv' };
// pergunta 3 antiga (tensão: l m f) vira "Na medida"; "Leve, por favor" passa a evitar sustos e terror (mesma regra de functions/_trilha.js)
const leg3 = (ps) => { if (ps && 'lmf'.includes(ps[2]) && ps[3]) { const leve = ps[2] === 'l'; ps[2] = 'e'; if (leve && !ps[3].includes('t')) ps[3] = ps[3] === 'n' ? 't' : ps[3] + 't'; } return ps; };
const trOk = (p, i) => { const Q = TQ[i], ks = Q.o.map((o) => o[0]); return !!p && p.length <= (Q.multi || 1) && new Set(p).size === p.length && [...p].every((c) => ks.includes(c)) && !(Q.so && p.includes(Q.so) && p.length > 1); };
function trParse(a) {
  if (typeof a !== 'string') return null;
  const ps = a.includes('-') ? a.split('-') : a.length === 7 ? [...a].map((c, i) => (i === 3 && LEG4[c] ? LEG4[c] : c)) : null;
  if (ps && ps.length === 7) leg3(ps);
  return ps && ps.length === 7 && ps.every(trOk) ? ps : null;
}
const TRV = (a) => !!trParse(a);
const trJoin = () => TR.a.join('-');
let TR = { i: 0, ph: 'q', a: [] };
const trLabel = (i) => { const l = [...(TR.a[i] || '')].map((c) => (TQ[i].o.find((x) => x[0] === c) || [])[2]).filter(Boolean); return i === 3 ? l.join(', ') : l.length > 1 ? l.slice(0, -1).join(', ') + ' e ' + l[l.length - 1] : l.join(''); };
function trProgress() {
  const done = TR.ph === 'q' ? TR.i : TR.i + 1, all = ['mail', 'previa', 'plat', 'resgate', 'sent', 'load', 'open', 'ticket', 'err', 'load2'].includes(TR.ph);
  if (TR.ph === 'amigo') { $('trProg').innerHTML = ''; $('trBack').classList.add('off'); return; } // filme compartilhado: a trilha ainda não começou
  $('trProg').innerHTML = TQ.map((_, i) => `<i class="${all || i < done ? 'on' : i === TR.i ? 'cur' : ''}"></i>`).join('');
  const back = (['q', 'b'].includes(TR.ph) && (TR.i > 0 || TR.ph === 'b')) || ['mail', 'plat', 'resgate'].includes(TR.ph);
  $('trBack').classList.toggle('off', !back); $('trBack').tabIndex = back ? 0 : -1;
}
function trDraw() {
  trProgress();
  const Q = TQ[TR.i];
  let h = '';
  if (TR.ph === 'q') {
    const novo = TR.qv !== TR.i + ':' + TR.ph; h = `<div class="trqz${novo ? ' novo' : ''}" data-q="${TR.i}"><p class="trk"><span class="trclap" aria-hidden="true"></span>Pergunta ${TR.i + 1} de 7 · ${esc(Q.k)}</p>${trEixos()}${TR.i ? `<p class="trmic">${TRMIC[TR.i]}</p>` : ''}${TR.i === 0 ? '<p class="trbr">O cinema é a sétima arte. Sua descoberta começa com sete perguntas.</p>' : ''}<h3 class="trq">${esc(Q.q)}</h3>${Q.dica ? `<p class="trdica">${esc(Q.dica)}</p>` : ''}<div class="tro">`
      + Q.o.map(([c, e, l, sm], k) => `<button type="button" data-a="${c}" style="--i:${k}" aria-pressed="${(TR.a[TR.i] || '').includes(c)}"><span class="e" aria-hidden="true">${e}</span><span class="tl">${esc(l)}${sm ? `<small>${esc(sm)}</small>` : ''}${TR.i === 2 ? trFeij(c) : ''}</span><i class="tck" aria-hidden="true">✓</i></button>`).join('') + '</div>'
      + `<button type="button" class="trgo" data-cont${TR.a[TR.i] ? '' : ' disabled'}>Continuar ›</button>` + '</div>';
  } else if (TR.ph === 'b') {
    const B = Q.b;
    // 13/12/2026 (André): tela entre perguntas modernizada: a resposta "carimbada" em chips, o benefício como um ingresso
    // (faixa, picote e chanfros) e o quanto falta, com entrada animada
    const esc2 = [...(TR.a[TR.i] || '')].map((c) => Q.o.find((o) => o[0] === c)).filter(Boolean);
    const falta = 6 - TR.i;
    h = `<div class="trbz"><div class="trans"><span class="trstamp">✓ Anotado</span><div class="trch">${esc2.map((o) => `<span><i aria-hidden="true">${o[1]}</i>${esc(o[2])}</span>`).join('')}</div><p class="trbr">${esc(Q.br(trLabel(TR.i)))}</p></div>`
      + `<div class="trben trtk">${B.soon ? '<span class="soon">em breve</span>' : ''}<div class="trtkh"><p class="bk">${esc(B.k)}</p><span class="trtkn" aria-hidden="true">${String(TR.i + 1).padStart(2, '0')}/07</span></div><h3>${esc(B.h)}</h3><p>${esc(B.p)}</p>${B.v ? `<div class="bv">${B.v}</div>` : ''}</div>`
      + `<p class="trfalta">${falta ? `${TR.i + 1} de 7 respondidas · ${falta === 1 ? 'falta só 1' : `faltam ${falta}`}` : 'Todas respondidas: agora é com a curadoria'}</p>`
      + `<button type="button" class="trgo gold" data-next>${TR.i === 6 ? '🎟️ Revelar meu filme' : 'Próxima pergunta ›'}</button></div>`;
  } else if (TR.ph === 'mail') {
    // 12/12/2026 (André, funil da Maratona): texto do documento. Sem senha: o link do e-mail cria a conta grátis e revela o filme.
    h = `<p class="trk">Seu ingresso 🎟️</p><h3 class="trq">Seu filme está quase pronto!</h3><p class="trbr">Deixe seu e-mail para resgatar o ingresso. Com ele, você também abre 9 títulos do acervo para conhecer a curadoria.</p>${trResumo()}`
      + trMailForm('Resgatar meu ingresso');
  } else if (TR.ph === 'amigo') {
    h = amigoHTML(TR.film);
  } else if (TR.ph === 'previa') {
    // 11/12/2026 (André): 1º o ingresso; depois uma página explicando a plataforma; depois como resgatar os outros 2.
    // Plano V5: depois do 1º, a leitura do critério e a ponte para o 2º (que sai na conversa com o curador, depois do cadastro).
    h = `<p class="trk">Ingresso 1 de 3 resgatado 🎟️</p><h3 class="trq">Escolhemos este filme pelas suas respostas</h3>${ticketHTML(TR.film, TR.why, false, 'previa', 1)}`
      + '<div class="trponte"><p>Você ainda tem <b>2 ingressos gratuitos</b>: o 2º sai numa conversa no Chat e o 3º pelos Filtros.</p></div><button type="button" class="trgo gold" data-prv="resgate">💬 Resgatar meu 2º ingresso no chat</button>'
      + '<button type="button" class="lnk trcomo" data-prv="plat">Como o Pipoca com Feijão funciona</button>';
  } else if (TR.ph === 'plat') {
    h = '<p class="trk">Antes dos outros 2 ingressos</p><h3 class="trq">Como o Pipoca com Feijão funciona</h3><ul class="trplat">'
      + '<li><i aria-hidden="true">🎬</i><span><b>Curadoria fora do óbvio</b>Mais de 500 filmes de mais de 40 países, escolhidos a dedo. Não é lista de populares.</span></li>'
      + '<li><i aria-hidden="true">🫘</i><span><b>Grau de Feijão</b>De 1 a 10, o quanto cada filme foge do convencional. Não é nota de qualidade.</span></li>'
      + '<li><i aria-hidden="true">🎬</i><span><b>Somos uma curadoria</b>Indicamos as histórias. Não exibimos os filmes aqui.</span></li>'
      + '<li><i aria-hidden="true">⭐</i><span><b>E para quem assina</b>O catálogo completo, um curador no chat e o seu Perfil Cinematográfico.</span></li></ul>'
      + '<button type="button" class="trgo gold" data-prv="resgate">Resgatar os outros 2 ingressos ›</button>';
  } else if (TR.ph === 'resgate') {
    h = '<p class="trk">Faltam 2 ingressos 🎟️🎟️</p><h3 class="trq">Como resgatar os outros 2</h3><ol class="trres3">'
      + `<li><b>${GOOGLE ? 'Entre com o Google ou informe seu e-mail' : 'Informe seu e-mail'}</b>É assim que criamos a sua conta grátis.</li>`
      + '<li><b>Abra o link que enviamos</b>Sem senha. Ele já leva você de volta para cá.</li>'
      + '<li><b>Continue a Maratona</b>O 2º ingresso sai numa conversa rápida no Chat e o 3º pelos Filtros.</li></ol>'
      + trMailForm('Resgatar meus outros 2 ingressos');
  } else if (TR.ph === 'sent') {
    h = `<p class="trk">Quase lá ✉️</p><h3 class="trq">Abra o link que enviamos para ${esc(TR.email || 'o seu e-mail')}</h3><p class="trbr">Toque no link do e-mail (veja também o spam): ele cria a sua conta grátis e revela o seu filme. Pode fechar esta janela: suas respostas ficam guardadas.</p><button type="button" class="trgo" data-close-tr>Entendi</button>`;
  } else if (TR.ph === 'load') {
    h = trPrepHTML();
  } else if (TR.ph === 'open') {
    h = '<p class="trk">Abrindo…</p><h3 class="trq">Buscando seu ingresso 🎟️</h3>';
  } else if (TR.ph === 'err') {
    h = `<p class="trk">Ops</p><h3 class="trq">${esc(TR.err || 'Não consegui revelar agora.')}</h3>${TR.pay ? paywallHTML() : '<button type="button" class="trgo" data-retry>Tentar de novo</button>'}`;
  } else if (TR.ph === 'load2') {
    h = `<p class="trk">Ingresso ${TR.nres} de 3 · ${TR.nres === 3 ? 'Filtros' : 'Chat'}</p><h3 class="trq">${TR.nres === 3 ? 'Revelando o seu ingresso' : 'Encontrando o seu próximo filme'}</h3>${TR.nres === 2 ? trMinis() : ''}<div class="cvb cur typing" aria-label="Escolhendo"><i></i><i></i><i></i></div><p class="trsub">${TR.nres === 3 ? 'Abrindo o card que você escolheu…' : 'Cruzando o que você contou com Premissa, Emoção e Grau de Feijão no acervo…'}</p>`;
  } else if (TR.ph === 'ticket' && !TR.full && TR.pend) {
    if (!LS.get('pcf:trilhaAt', 0)) LS.set('pcf:trilhaAt', Date.now());
    h = trProgHTML();
  } else if (TR.ph === 'ticket' && !TR.full && (TR.films || []).length >= 3 && TR.v5) {
    h = trProgHTML();
  } else if (TR.ph === 'ticket') {
    const fs = TR.films && TR.films.length ? TR.films : [{ ...TR.film, why: TR.why }];
    if (!TR.full && !LS.get('pcf:trilhaAt', 0)) LS.set('pcf:trilhaAt', Date.now()); // aviso do bônus de 1º dia (o servidor usa o horário real)
    h = (fs.length > 1 ? `<p class="trk">${TR.full ? 'Pelas suas respostas' : 'Suas 3 indicações grátis'} 🎟️</p><h3 class="trq">Três filmes que talvez você nunca encontrasse sozinho</h3>` : '')
      + fs.map((f, i) => ticketHTML(f, f.why, TR.full, false, fs.length > 1 ? i + 1 : 0)).join('') + TRNOTE + trNextHTML(fs.length);
  }
  const mesma = TR.qv === TR.i + ':' + TR.ph; TR.qv = TR.i + ':' + TR.ph;
  dTrilha.classList.toggle('tramigo', TR.ph === 'amigo'); trBody.innerHTML = `<div class="trfade${mesma ? ' fica' : ''}">${h}</div>`;
  if (TR.ph === 'amigo') tkvCabe();
  if (TR.ph === 'load') trPrepRun();
  if (TR.ph === 'mail') setTimeout(() => $('trEmail') && $('trEmail').focus(), 60);
  if (TR.ph === 'previa') { LS.set('pcf:resgatou', Date.now()); document.body.classList.remove('entrada', 'igmode'); } // depois do 1º ingresso, a página atrás volta a ser a completa
}
// 10/12/2026 (André): avaliação da indicação da trilha, para medir se as 3 indicações grátis acertam o gosto.
// Grava como as avaliações do catálogo (MK: entra no perfil de gosto do chat) + evento trilha_aval (1 combina · 2 não combina).
const tkfbHTML = (t) => { const v = MK[t]; return `<div class="tkfb" data-t="${esc(t)}"><span>Essa indicação combina com você?</span><button type="button" data-tkfb="1" aria-pressed="${v === 'bom'}">👍 Combina</button><button type="button" data-tkfb="2" aria-pressed="${v === 'ruim'}">👎 Não combina</button>${v ? '<p class="tkok">Obrigado! Isso ajuda a curadoria a acertar o seu gosto.</p>' : ''}</div>`; };
// 10/12/2026 (André, D1/D5): card de demonstração da página inicial e de /assinatura = o ingresso de um filme que a trilha já entrega
// (O Anjo Exterminador, escolhido por ele). Sem botões nem avaliação; não é outra fonte de indicações grátis.
const DEMO = { f: {"t": "O Anjo Exterminador (1962)", "o": "El ángel exterminador", "y": 1962, "c": "México", "g": "Drama, Comédia", "m": 95, "r": 8, "s": "Depois de um jantar chique, os convidados simplesmente não conseguem sair da sala, sem nenhum motivo aparente.", "p": "ES", "l": "", "a": null, "b": null, "fe": 9, "ex": "b", "pm": "E"}, why: ["Experimento psicológico", "um clássico", "cinema latino-americano"] };
// Plano V5 (11/12/2026): bloco de convergência no ingresso: Premissa · Emoção · Feijão (faixas de functions/_trilha.js FAIXA).
const FAIXA = (g) => (!g ? '' : g <= 3 ? 'Grau de Feijão baixo' : g <= 6 ? 'Grau de Feijão médio' : g <= 8 ? 'Grau de Feijão alto' : 'Grau de Feijão extremo'); // 11/12/2026 (André): sempre "Grau de Feijão"
const cvLbl = (f) => ({ pm: f.pm && PREM[f.pm] ? PREM[f.pm][1] : '', ex: f.ex && EXPN[f.ex] ? EXPN[f.ex] : '', fx: FAIXA(+f.fe || 0) });
function cvHTML(f) {
  const L = cvLbl(f); if (!L.pm && !L.ex && !L.fx) return '';
  return `<div class="tkcv" aria-label="Por que este filme: premissa, emoção e Grau de Feijão"><span><small>Premissa</small>${esc(L.pm || '—')}</span><span><small>Emoção</small>${esc(L.ex || '—')}</span><span><small>Grau de Feijão</small>${L.fx ? `${esc(L.fx.replace('Grau de Feijão ', '').replace(/^./, (c) => c.toUpperCase()))} · ${+f.fe}` : '—'}</span></div>`;
}
// 13/12/2026 (André): o ingresso de indicação (link /f/ que um amigo mandou) é especial: um ingresso na vertical, com a
// mesma lógica do card do site (faixa da premissa, título, título original + Grau de Feijão, sinopse, ficha) e que cabe
// inteiro na tela, sem rolar. O canhoto de baixo leva ao quiz (ou ao acervo, para quem assina).
// o ingresso cabe na tela: se passar da altura, a sinopse perde linhas (no mínimo 3, com reticências)
function tkvCabe() {
  const tk = trBody.querySelector('.tkvb'), sy = tk && tk.querySelector('.sy'); if (!sy) return;
  // 13/12/2026 (André): o "Por que indicamos" aparece sempre na íntegra; quem cede espaço é a sinopse (até 3 linhas), depois a faixa
  const tv = tk.closest('.tkv'), over = () => tk.scrollHeight > tk.clientHeight + 1, fit = () => {
    tv.classList.remove('aperta', 'aperta2'); let n = 8; sy.style.setProperty('--sl', n);
    while (n > 3 && over()) sy.style.setProperty('--sl', --n);
    if (over()) { tv.classList.add('aperta'); n = 8; sy.style.setProperty('--sl', n); while (n > 3 && over()) sy.style.setProperty('--sl', --n); }
    if (over()) tv.classList.add('aperta2');
  };
  fit(); requestAnimationFrame(fit); setTimeout(fit, 350); try { document.fonts.ready.then(fit); } catch (e) {} if (!window.__tkvR) { window.__tkvR = 1; addEventListener('resize', () => { if (dTrilha.classList.contains('tramigo')) tkvCabe(); }); }
}
function amigoHTML(f) {
  // 17/12/2026 (André): quem recebe o card também tem Bastidores e Compartilhar; o botão de baixo leva a conhecer
  // o acervo (janela da assinatura do Acervo Completo), não mais aos 3 ingressos. Para quem já assina, fecha e volta ao catálogo.
  const pe = FULL() ? '<p>Ele está no acervo completo: procure pelo nome no catálogo.</p><button type="button" class="trgo gold" data-close-tr>Explorar o acervo</button>'
    : '<p>Ele e mais de 500 filmes fora do óbvio estão no <b>Acervo Completo</b>.</p><button type="button" class="trgo gold" data-acervo>Explorar o acervo</button>';
  const d = qRow(f); // registra o filme para o Compartilhar (mesma regra dos ingressos da Maratona)
  const acts = `<div class="tkva">${f.b ? '<button type="button" class="tkvbs" aria-expanded="false">🎬 Bastidores</button>' : ''}<button type="button" class="shb" data-share="${esc(f.t)}">📤 Compartilhar</button></div>${f.b ? bastHTML(f.t, f.b).replace('<div class="bst"', '<div class="bst tkvbst"') : ''}`;
  // 13/12/2026 (André): na horizontal, como os ingressos do site (canhoto à direita), com assinatura própria: canhoto dourado,
  // selo "Para você" e o carimbo de quem indica (a curadoria do Pipoca com Feijão)
  return `<p class="tkvq">Um filme que foge do óbvio</p>` // 13/12/2026 (André): sem o "Te mandaram uma indicação"
    + tkvTicket(f, 'Indicação especial', ' pop-in')
    + acts
    + `<div class="tkvs">${pe}</div>`;
}
// 13/12/2026 (André): o ingresso horizontal (canhoto dourado à direita) serve à indicação recebida e aos 3 ingressos da Maratona
function tkvTicket(f, stub, cls = '') {
  const n = String(hsh(f.t) % 900000 + 100000), ps = [...(f.p || 'E')].filter((c) => PREM[c]); if (!ps.length) ps.push('E');
  const c1 = PREM[ps[0]][0], c2 = PREM[ps[1] || ps[0]][0], gd = []; gd[22] = f.fe; const g = grauHTML(gd);
  const m = [f.c, f.g, f.m ? durTxt([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, f.m]) : '', f.r != null ? 'IMDb ' + Number(f.r).toFixed(1).replace('.', ',') : ''].filter(Boolean).join(' · ');
  const o = f.o && !sameT(base(f.t), f.o) ? `<span class="tor">${esc(f.o)}</span>` : '';
  return `<div class="tkv${cls}" style="--c1:${c1};--c2:${c2}"><div class="tkvm">${filmArt(f.t, f.p, f.y, f.l, false, false)}<div class="tkvb"><p class="tkk">Uma indicação do Pipoca com Feijão</p><h4>${esc(base(f.t))}${f.y ? ` <small>(${f.y})</small>` : ''}</h4>${o || g ? `<div class="gfr">${o}${g}</div>` : ''}<p class="sy">${esc(f.s || '')}</p>${f.cu ? `<p class="cu"><b>Por que indicamos:</b> ${esc(f.cu)}</p>` : ''}<p class="m">${esc(m)}</p>${stub === 'Indicação especial' ? '<a class="tkvig" href="https://www.instagram.com/pipocacomfeijao1" target="_blank" rel="noopener">Siga <b>@pipocacomfeijao1</b> no Instagram</a>' : ''}</div></div>` // 17/12/2026 (André): marca d'água do Instagram no card compartilhado
    + `<div class="tkvs2" aria-hidden="true"><span class="tkvselo"><i>Para</i>você</span><b>${esc(stub)}</b><small>Nº ${n}</small></div></div>`;
}
function ticketHTML(f, why, full, demo, k) {
  const d = [f.t, '', 0, '', f.y], n = String(hsh(f.t) % 900000 + 100000);
  const m = [f.c, f.g, f.m ? durTxt([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, f.m]) : '', f.r != null ? 'IMDb ' + Number(f.r).toFixed(1).replace('.', ',') : ''].filter(Boolean).join(' · ');
  const amigo = demo === 'amigo', pre = demo === 'previa' || amigo; if (pre) demo = false;
  const kk = amigo ? 'Uma indicação do Pipoca com Feijão' : pre ? 'Indicação grátis 1 de 3' : demo ? '' : // 12/12/2026 (André): no exemplo, o rótulo fica só acima do card ("Exemplo do seu ingresso")
     k ? (full ? `Indicação ${k}` : `Indicação grátis ${k} de 3`) : full ? 'Sua indicação' : 'Sua 1ª indicação grátis';
  return `<div class="tkc pop-in"${k ? ` style="animation-delay:${(k - 1) * 0.12}s"` : ''}><div class="tkm">${filmArt(f.t, f.p, f.y, f.l, false, false)}${kk ? `<p class="tkk">${kk}</p>` : ''}<h4>${esc(base(f.t))}${f.y ? ` <small>(${f.y})</small>` : ''}</h4><p class="m">${esc(m)}</p>${f.di ? `<p class="m tkdi">Direção: ${esc(f.di)}</p>` : ''}${(() => { const gd = []; gd[22] = f.fe; return grauHTML(gd); })()}`
    + (why && why.length ? `<div class="why">${why.map((w) => `<span>✓ ${esc(String(w).charAt(0).toUpperCase() + String(w).slice(1))}</span>`).join('')}</div>` : '')
    + `${litHTML(f.a)}<p class="sy">${esc(f.s || '')}</p>${cvHTML(f)}${f.cu ? `<div class="tkcu"><b>Por que indicamos</b><p>${esc(f.cu)}</p></div>` : ''}${f.b ? bastHTML(f.t, f.b) : ''}${demo || pre ? '' : `<div class="row" data-t="${esc(f.t)}"><button type="button" class="sv" aria-pressed="${SV.has(f.t)}">${SV.has(f.t) ? '✓ Na sua lista' : 'Salvar na lista'}</button>${f.b ? '<button type="button" class="bs" aria-expanded="false">🎬 Bastidores</button>' : ''}</div>${tkfbHTML(f.t)}`}</div>`
    + `<div class="tks" aria-hidden="true"><small>🫘</small><b>${full || amigo ? 'Indicação' : `Indicação ${k || 1} de 3`}</b><small>Nº ${n}</small></div></div>`;
}
// 11/12/2026: página /f/<código> (filme compartilhado por um assinante): abre o card com o convite para a trilha.
if (window.__FILME && window.__FILME.t) {
  setTimeout(() => { try { TR = { i: 0, ph: 'amigo', a: [], film: window.__FILME }; openD(dTrilha); trDraw(); track('filme_link', 0, window.__FILME.t); } catch (e) {} }, 0);
  try { history.replaceState(null, '', '/' + location.search + location.hash); } catch (e) {}
}
// 13/12/2026 (André): o exemplo da página inicial segue a regra geral dos ingressos (horizontal, canhoto "Maratona PCF")
document.querySelectorAll('[data-demo]').forEach((el) => { try { el.innerHTML = tkvTicket({ ...DEMO.f, cu: 'Experimento psicológico, um clássico e cinema latino-americano.' }, 'Meu ingresso', ' tkdemo'); } catch (e) {} });
// 11/12/2026 (Plano do funil, seção 8): prova social REAL (trechos de resenhas da comunidade, functions/_provas.js).
// Sem resenhas suficientes, a seção continua escondida. Assinantes não veem (CSS: body:not(.guest)).
(async () => {
  if (!document.querySelector('[data-provas]')) return; // 11/12/2026 (André): resenhas fora da página por enquanto
  try {
    const j = await fetch('/api/provas').then((r) => r.json()); const P = j && Array.isArray(j.provas) ? j.provas : [];
    if (P.length < 3) return;
    const h = P.map((x) => `<blockquote class="pvq"><p>“${esc(x.texto)}”</p><cite>${esc(x.nick)}${x.hypes ? `<span>🔥 ${x.hypes} HYPAR</span>` : ''}</cite></blockquote>`).join('');
    document.querySelectorAll('[data-provas]').forEach((el) => { el.innerHTML = h; });
    ['provas', 'provasAp'].forEach((id) => { const el = $(id); if (el) el.hidden = false; });
  } catch (e) {}
})();
// 11/12/2026 (briefing do funil): resumo das respostas e preparação ligada ao pedido real ao servidor (sem barra falsa).
const trResumo = () => `<div class="trres">${TQ.map((Q, i) => trLabel(i) ? `<span><small>${esc(Q.k)}</small>${esc(trLabel(i))}</span>` : '').join('')}</div>`;
const PREP = ['Interpretando suas preferências', 'Identificando estilos cinematográficos', 'Selecionando filmes compatíveis no acervo', 'Preparando seu ingresso'];
function trPrepHTML() {
  const det = [[0, 2].map(trLabel).filter(Boolean).join(' · '), [1, 4, 5].map(trLabel).filter(Boolean).join(' · '), '', ''];
  return `<p class="trk">Com base nas suas respostas</p><h3 class="trq">Estamos preparando sua próxima descoberta</h3><p class="trsub">Cruzando Premissa, Emoção e Grau de Feijão no acervo para encontrar o encaixe mais próximo do seu momento…</p><ol class="trprep">${PREP.map((t, i) => `<li data-i="${i}"><b>${t}</b>${det[i] ? `<small>${esc(det[i])}</small>` : ''}</li>`).join('')}</ol>`;
}
// Os 2 primeiros passos só leem as respostas (acontecem de fato no navegador); o 3º fica aberto até o servidor responder.
function trPrepRun() {
  const li = [...trBody.querySelectorAll('.trprep li')];
  li.forEach((el, i) => { if (i < 2) setTimeout(() => el.classList.add('on'), 250 * (i + 1)); else if (i === 2) setTimeout(() => el.classList.add('cur'), 600); });
}
async function trPrepDone() {
  const li = [...trBody.querySelectorAll('.trprep li')];
  if (!li.length) return;
  li.forEach((el, i) => { if (i < 3) { el.classList.remove('cur'); el.classList.add('on'); } });
  li[3].classList.add('on');
  await new Promise((r) => setTimeout(r, 350));
}
const trMailForm = (btn) => `<div class="gsi" data-gsi${GOOGLE ? '' : ' hidden'}><button type="button" class="gbtn" data-google="trilha">${GSVG}<span>Continuar com Google</span></button><p class="gor"><span>ou receba um link no seu e-mail</span></p></div>`
  + (IN_APP ? '<p class="inapp">📱 O link de acesso abre no seu navegador (Safari ou Chrome). Suas respostas e o filme que você já viu ficam guardados.</p>' : '')
  + `<form class="trmail" id="trMail"><label class="trlbl" for="trEmail">Seu e-mail</label><input id="trEmail" type="email" autocomplete="email" inputmode="email" placeholder="Digite seu melhor e-mail" required><label class="optin"><input type="checkbox" id="trNews"><span>Quero receber novidades e indicações por e-mail</span></label><button type="submit" class="trgo gold">${btn}</button></form>`
  + '<p class="legal">Ao criar a conta, você concorda com os <a href="/termos.html" target="_blank">Termos de Uso e a Política de Privacidade</a>. Já tem conta? Use o mesmo e-mail.</p><p class="trmsg" id="trMsg" role="status"></p>';
// Endereço de volta do login: respostas + filme já visto (assinado pelo servidor), para funcionar em outro aparelho.
const trVolta = () => location.origin + '/?trilha=' + trJoin() + (TR.pv ? '&pv=' + encodeURIComponent(TR.pv) : '');
// 11/12/2026 (André): visitante vê a 1ª indicação sem e-mail. Se o servidor não mostrar (limite da rede, falha), pede o e-mail como antes.
async function trPrevia() {
  TR.ph = 'load'; trDraw();
  const t0 = Date.now();
  try {
    const r = await fetch('/api/trilha', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ answers: trJoin(), vid: MSID, previa: true }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.film && j.pv) {
      if (Date.now() - t0 < 900) await new Promise((ok) => setTimeout(ok, 900 - (Date.now() - t0)));
      await trPrepDone();
      TR = { ...TR, ph: 'previa', film: j.film, why: j.why || [], pv: j.pv };
      LS.set('fdc:trilha', { a: trJoin(), at: Date.now(), pv: j.pv, film: j.film, why: j.why || [] });
      track('trilha_previa'); trDraw(); return;
    }
  } catch (e) {}
  TR.ph = 'mail'; trDraw();
}
function trNextHTML(nf = 1) {
  if (TR.full) return '<div class="trnext">Você tem o acervo completo: sorteie, filtre e converse com o chat à vontade.<button type="button" class="ok" data-close-tr>Explorar o acervo</button></div>';
  const P = PK(), n = (P.chat_left || 0) + extraPicks();
  if (nf > 1 && !P.chat_left) return `<div class="trnext trpay">${paywallHTML()}</div>`;
  return n ? `<div class="trnext">Você ainda tem <b>${n} ${pl(n, 'indicação', 'indicações')}</b> pelo chat: conte o que está a fim de ver e receba uma indicação sob medida.<button type="button" class="ok" data-tr-chat>💬 Pedir minha próxima indicação</button></div>`
    : ''; // 13/12/2026 (André): sem o "Conhecer a assinatura" depois do 1º ingresso (a Maratona conduz ao próximo)
}
// ---------- 12/12/2026 (André, funil da Maratona): cada ingresso por uma ferramenta ----------
// 1º pelo Quiz (trilha de 7 perguntas) → 2º pelo Chat (conversa em 2 seções: entender o momento e refinar) →
// 3º pelos Filtros (Premissa · Emoção · Grau de Feijão; seleção com cards borrados, a pessoa revela um) → conclusão e assinatura.
// A escolha é sempre do servidor (sem IA). Documento: docs/funil-maratona.md.
const trF = () => TR.films || [];
const trMinis = (fs = trF()) => `<div class="trminis">${fs.map((f, i) => { const L = cvLbl(f); return `<div class="trmini"><small>🎟️ ${i + 1}º ingresso · ${MTOOL[i] || ''}</small><b>${esc(base(f.t))}${f.y ? ` <i>(${f.y})</i>` : ''}</b><span>${[L.pm, L.ex, L.fx && `${L.fx} · ${+f.fe}`].filter(Boolean).map(esc).join(' · ')}</span></div>`; }).join('')}</div>`;
const C2_ATALHOS = ['Algo para dar boas risadas', 'Um filme que me faça pensar na vida', 'Um suspense de roer as unhas', 'Algo bem estranho, fora do comum', 'Um romance diferente'];
// Resposta do curador sobre a escolha (só o que foi pedido de fato).
function trAjTxt(f) {
  const a = f && f.aj; if (!a) return '';
  if (a.k === 'manter') return 'Mantive a sua linha e busquei outro título que conversa com o 1º.';
  if (a.k === 'feijao') return 'Ajustei o Grau de Feijão como você pediu.';
  if (a.k === 'emocao') return 'Troquei a emoção e busquei uma premissa diferente da do 1º.';
  if (a.k === 'livre' || a.k === 'chat') return a.entendi && a.entendi.length ? `Encontrei pelo que você contou: ${a.entendi.join(' · ')}.` : 'Encontrei um título na linha do que você contou, sem repetir o 1º.';
  if (a.k === 'contraste') return 'Escolhi um contraste com os dois primeiros, para a maratona ter início, meio e virada.';
  if (a.k === 'filtros') return a.exato ? 'Este filme reúne as três características que você escolheu.' : ''; // 14/12/2026 (André): sem falar em "duas delas"
  return '';
}
// 12/12/2026 (diretrizes visuais da Maratona): o 1º ingresso revelado no modal da trilha aparece no CARD ORIGINAL do filme,
// dentro da moldura do ingresso (01 · QUIZ · Em descoberta). "Resgatar meu ingresso" carimba e leva o ingresso até a sua vaga.
function trProgHTML() {
  const fs = trF(), n = fs.length, f = fs[n - 1] || TR.film;
  if (INI()) { // 16/12/2026: mesma tela, com a linguagem da iniciação do assinante
    if (n >= 3) return `<p class="trk">Tudo pronto</p><h3 class="trq">Suas primeiras descobertas estão prontas</h3><button type="button" class="trgo gold" data-mara>Ver minhas descobertas</button>`;
    return `<p class="trk">Quiz</p><h3 class="trq">Sua primeira descoberta</h3><div class="qind mtkwrap mrev">${mtkHTML(n - 1 < 0 ? 0 : n - 1, f, 'desc')}</div>${TRNOTE}<p class="trbr">As próximas vêm pela conversa com o curador e pelos filtros.</p><button type="button" class="trgo gold mgold" data-mara><span class="mgsh" aria-hidden="true"></span>Continuar</button>`;
  }
  // 28/12/2026 (André): 1 ingresso só, com 👍/👎 (e nova rodada), o caminho para os 9 títulos e o botão da assinatura
  const g = fs[0] || TR.film;
  return `<p class="trk">Seu ingresso 🎟️</p><h3 class="trq">Sua primeira descoberta</h3><div class="gring">${tkvTicket(g, 'Meu ingresso')}${gratVoto(g)}</div>${TRNOTE}<button type="button" class="trgo gold mgold" data-mara><span class="mgsh" aria-hidden="true"></span>🎬 Guardar e abrir meus 9 títulos</button><button type="button" class="grilim" data-paywall>✨ Descobertas ilimitadas</button>`;
}
function trFimHTML() { return trProgHTML(); }
// 14/12/2026 (André, vídeo de teste): a pessoa via o 1º ingresso e esquecia de tocar em "Resgatar meu ingresso". Depois de um
// instante para olhar o card, a janela desce até o botão e ele ganha brilho.
let TR_CHAMA = 0;
function trChama() {
  clearTimeout(TR_CHAMA); const rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  TR_CHAMA = setTimeout(() => { if (!dTrilha.open || !TR || TR.ph !== 'ticket') return; const b = trBody.querySelector('[data-mara]'); if (!b) return;
    b.classList.add('mchama'); try { b.scrollIntoView({ behavior: rm ? 'auto' : 'smooth', block: 'end' }); } catch (e) {} }, rm ? 300 : 1600);
}
async function trSubmit() {
  TR.ph = 'load'; trDraw();
  const t0 = Date.now();
  try {
    const ini = INI() && INI_OPEN; // 16/12/2026: "Comece por aqui"
    const r = await api('/api/trilha', { method: 'POST', body: JSON.stringify({ answers: trJoin(), ...(TR.pv ? { previa: TR.pv } : {}), ...(ini ? { inicio: 1 } : {}) }) }); const j = await r.json().catch(() => ({}));
    if (ini && j.inicio === 'cheio') { LS.set(INI_K(), 'cheio'); INI_OPEN = 0; }
    if (j.picks) { ME.picks = j.picks; LS.set('fdc:me', ME); showQuota(); }
    if (r.ok && j.film) {
      const fs = j.films && j.films.length ? j.films : [{ ...j.film, why: j.why || [] }];
      fs.forEach((f) => descAdd(f.t, 'trilha'));
      if (Date.now() - t0 < 900) await new Promise((ok) => setTimeout(ok, 900 - (Date.now() - t0))); // deixa ler os passos já feitos
      await trPrepDone();
      if (!j.full) LS.set(QIND_K(), fs.slice(0, 3));
      if (!FULL() && !j.full && !j.again) { ME.anualAte = new Date(Date.now() + ANUAL_H * 3600e3).toISOString(); LS.set('fdc:me', ME); }
      TR = { ...TR, ph: 'ticket', film: j.film, why: j.why || [], films: fs, full: !!j.full, pend: j.pend || 0, v5: 'pend' in j, c2: null, rev3: false }; LS.set('fdc:trilha', null); trDraw(); trChama(); return;
    }
    LS.set('fdc:trilha', null);
    TR.ph = 'err'; TR.pay = r.status === 402; if (TR.pay) { track('limite'); track('paywall', 1); } TR.err = r.status === 402 ? 'Suas indicações grátis já foram usadas.' : r.status === 401 ? 'Entre na sua conta para revelar o filme.' : 'Não consegui revelar agora. Nenhuma indicação foi gasta.';
  } catch (e) { TR.ph = 'err'; TR.pay = false; TR.err = 'Sem conexão. Nenhuma indicação foi gasta.'; }
  trDraw();
}
async function openTrilha() {
  if (SESSION && !SESSION.access_token) await READY;
  // 12/12/2026 (diretrizes da Maratona): com a trilha feita, cada etapa abre na ferramenta ORIGINAL: o 2º no chat e o 3º na barra de filtros.
  if (SESSION && PK().trilha_done && INI() && PK().pend) { INI_OPEN = 1; maraProx(); return; }
  if (SESSION && PK().trilha_done && !FULL()) { maraVer(); return; }
  // Já revelou: mostra o ingresso de novo (sem gastar nada).
  if (SESSION && PK().trilha_done && !FULL()) {
    TR = { i: 6, ph: 'open', a: [] }; openD(dTrilha); trDraw();
    try { const j = await api('/api/trilha').then((r) => r.json()); if (j.film) {
      TR = { i: 6, ph: 'ticket', a: [], film: j.film, why: j.why || [], films: j.films || null, full: false, pend: j.pend || 0, v5: 'pend' in j };
      if (j.films && j.films.length) LS.set(QIND_K(), j.films.slice(0, 3));
      trDraw(); return; } } catch (e) {}
    TR.ph = 'err'; TR.err = 'Não consegui abrir seu ingresso agora.'; trDraw(); return;
  }
  const saved = LS.get('fdc:trilha', null);
  if (!SESSION && saved && TRV(saved.a)) { TR = { i: 6, ph: 'mail', a: trParse(saved.a), pv: saved.pv || null }; openD(dTrilha); trDraw(); return; } // respondeu e não entrou: volta ao pedido de e-mail
  TR = { i: 0, ph: 'q', a: saved && Array.isArray(saved.p) ? saved.p.slice(0, 7) : [] };
  openD(dTrilha); trDraw(); track('trilha_inicio');
}
trBody.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.prv) { TR.ph = b.dataset.prv; track('trilha_passo', b.dataset.prv === 'plat' ? 1 : 2); trDraw(); trBody.scrollTop = 0; return; }
  if (b.dataset.a) {
    const Q = TQ[TR.i], c = b.dataset.a;
    if (Q.multi) { // várias respostas: marca/desmarca; "Topo tudo" sozinho; no máximo Q.multi (a mais antiga sai)
      let cur = TR.a[TR.i] || '';
      if (cur.includes(c)) cur = cur.replace(c, '');
      else if (Q.so && c === Q.so) cur = c;
      else { cur = cur.replace(Q.so || '#', '') + c; if (cur.length > Q.multi) cur = cur.slice(1); }
      TR.a[TR.i] = [...cur].sort((x, y) => Q.o.findIndex((o) => o[0] === x) - Q.o.findIndex((o) => o[0] === y)).join('');
      TR.a.length = Math.max(TR.a.length, TR.i + 1); LS.set('fdc:trilha', { p: TR.a, at: Date.now() }); try { if (navigator.vibrate) navigator.vibrate(8); } catch (x) {} trDraw(); { const nb = trBody.querySelector(`[data-a="${c}"]`); if (nb && nb.getAttribute('aria-pressed') === 'true') nb.classList.add('just'); } return;
    }
    // 13/12/2026 (André): resposta única também marca e espera o "Continuar" (dá para mudar de ideia antes de confirmar);
    // nos testes (jsdom) segue direto, como antes
    TR.a[TR.i] = c; TR.a.length = Math.max(TR.a.length, TR.i + 1); LS.set('fdc:trilha', { p: TR.a, at: Date.now() });
    if (/jsdom/i.test(navigator.userAgent)) { track('trilha_q', TR.i + 1); TR.ph = 'b'; trDraw(); return; }
    try { if (navigator.vibrate) navigator.vibrate(10); } catch (x) {}
    trDraw(); { const nb = trBody.querySelector(`[data-a="${c}"]`); if (nb) nb.classList.add('just'); } return;
  }
  if (b.hasAttribute('data-cont')) { if (!TR.a[TR.i]) return; track('trilha_q', TR.i + 1); TR.ph = 'b'; trDraw(); return; }
  if (b.hasAttribute('data-next')) {
    if (TR.i < 6) { TR.i++; TR.ph = 'q'; trDraw(); return; }
    if (!TRV(trJoin())) { TR.i = TQ.findIndex((_, i) => !trOk(TR.a[i], i)); if (TR.i < 0) TR.i = 0; TR.ph = 'q'; trDraw(); return; }
    LS.set('fdc:trilha', { a: trJoin(), at: Date.now() });
    // 11/12/2026 (André): o visitante informa o e-mail para revelar o 1º ingresso (sem prévia: a aba anônima burlava as indicações)
    if (SESSION) trSubmit(); else { TR.ph = 'mail'; trDraw(); }
    return;
  }
  if (b.hasAttribute('data-retry')) { trSubmit(); return; }
  if (b.hasAttribute('data-conv')) { dTrilha.close(); maraProx(); return; }
  if (b.hasAttribute('data-mara')) { // confirma o resgate: carimba, fecha e leva o ingresso até a vaga 01 da Maratona
    const fr = trBody.querySelector('.mtk'), rect = fr ? fr.getBoundingClientRect() : null;
    if (fr) fr.classList.add('stamp');
    setTimeout(() => { dTrilha.close(); MDESC = -1; showQuota(); if (rect && trF().length < 3) mFly(rect, Math.max(0, trF().length - 1)); else maraVer(); }, rect ? 380 : 0);
    return;
  }
  if (b.hasAttribute('data-trall')) { const box = trBody.querySelector('.trall'); if (box) { box.hidden = !box.hidden; b.setAttribute('aria-expanded', !box.hidden); } return; }
  if (b.hasAttribute('data-trstart')) { TR = { i: 0, ph: 'q', a: [] }; trDraw(); track('trilha_inicio'); return; }
  if (b.hasAttribute('data-close-tr')) { dTrilha.close(); return; }
  if (b.hasAttribute('data-acervo')) { track('filme_link', 1, TR.film && TR.film.t); dTrilha.close(); openApoio(false); return; } // 17/12/2026 (André)
  if (b.classList.contains('tkvbs')) { const box = trBody.querySelector('.tkvbst'); if (box) { box.hidden = !box.hidden; b.setAttribute('aria-expanded', !box.hidden); tkvCabe(); } return; }
  if (b.hasAttribute('data-tr-chat')) { dTrilha.close(); CONV = newConv(); openChat(); return; }
  if (b.dataset.tkfb && TR.film) { const t = b.closest('.tkfb').dataset.t, v = b.dataset.tkfb === '1' ? 'bom' : 'ruim'; if (MK[t] !== v) { rate(t, v); track('trilha_aval', v === 'bom' ? 1 : 2, t); } const box = b.closest('.tkfb'); if (box) box.outerHTML = tkfbHTML(t); return; }
  const row = b.closest('.row[data-t]');
  if (row && b.classList.contains('sv') && TR.film) { const f = (TR.films || []).find((x) => x.t === row.dataset.t) || TR.film; toggleSave(f.t, [f.t, '', 0, '', f.y, f.c, '', f.s, f.g, f.r, f.o, f.m, '']); b.setAttribute('aria-pressed', SV.has(f.t)); b.textContent = SV.has(f.t) ? '✓ Na sua lista' : 'Salvar na lista'; showSaved(); render(); return; }
  if (row && b.classList.contains('bs')) { const box = b.closest('.tkc').querySelector('.bst'); const open = box.hidden; box.hidden = !open; b.setAttribute('aria-expanded', open); }
});
trBody.addEventListener('submit', async (e) => {
  if (e.target.id !== 'trMail') return;
  e.preventDefault();
  const email = $('trEmail').value.trim(), msg = $('trMsg');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email)) { msg.textContent = 'Digite um e-mail válido.'; return; }
  const btn = e.target.querySelector('button'); btn.disabled = true; msg.textContent = 'Enviando…';
  const ans = trJoin();
  LS.set('fdc:trilha', { ...(LS.get('fdc:trilha', null) || {}), a: ans, at: Date.now(), pv: TR.pv || null });
  // As respostas vão também no endereço do link: assim o filme é revelado mesmo se o e-mail for aberto em outro aparelho.
  const { error } = await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: trVolta(), data: { marketing: $('trNews').checked, marketing_at: $('trNews').checked ? new Date().toISOString() : null, origem: 'trilha' } } });
  btn.disabled = false;
  if (error) { msg.textContent = error.status === 429 || /rate|second|segund/i.test(error.message || '') ? 'Acabamos de enviar um link para este e-mail. Confira a caixa de entrada (e o spam). Se não chegou, aguarde 1 minuto e peça de novo.' : 'Não consegui enviar agora. Tente de novo em alguns minutos.'; return; }
  TR.email = email; TR.ph = 'sent'; trDraw(); track('trilha_email');
});
$('trBack').addEventListener('click', () => {
  if (TR.ph === 'resgate' || TR.ph === 'plat') TR.ph = 'previa'; else if (TR.ph === 'mail') { TR.i = 6; TR.ph = 'b'; } else if (TR.ph === 'b') TR.ph = 'q'; else if (TR.ph === 'q' && TR.i > 0) { TR.i--; TR.ph = 'q'; }
  trDraw();
});

function setMode() {
  try { if (CHTOG_SYNC) CHTOG_SYNC(); } catch (e) {} // 14/12/2026: botão de ocultar o chat aparece ao entrar
  document.body.classList.remove('pre'); // estado de login já aplicado (ver script no início do index.html)
  const full = FULL();
  document.body.classList.toggle('guest', !full);
  document.body.classList.toggle('admin', !!ME.admin);
  document.body.classList.toggle('visitor', !SESSION);
  $('hero').hidden = !!SESSION;
  $('entrar').textContent = SESSION ? 'Sair' : 'Entrar';
  const em = SESSION ? (ME.email || SESSION.user.email || '') : '';
  const tag = ME.admin ? 'Desenvolvedor' : ME.active ? '⭐ Assinante' : 'Conta grátis';
  // 11/12/2026 (André): pontos conquistados participando, ao lado do nome (créditos ganhos com resenhas, HYPAR, amigos e Desafio do Mês)
  const ptsHTML = () => (typeof ME.pontos === 'number' ? `<span class="apts" title="Pontos conquistados participando: resenhas, HYPAR, amigos indicados e Desafio do Mês">🏆 ${ME.pontos} ${ME.pontos === 1 ? 'ponto' : 'pontos'}</span>` : '');
  // 08/12/2026: botão de ocultar o e-mail (para mostrar a tela, gravar ou tirar print); a escolha fica no aparelho
  const oc = emOculto();
  // 10/12/2026: com nome de usuário, o topo mostra o nome (não o e-mail) e o lápis troca o nome
  const nk = SESSION && ME.nick ? ME.nick : '';
  $('acct').innerHTML = !em ? '' : nk
    ? `<span class="who"><span class="emr"><span class="em">${esc(nk)}</span><button type="button" class="emh" data-trocar-nome aria-label="Trocar nome de usuário" title="Trocar nome de usuário">✏️</button>${ptsHTML()}</span><span class="atag">${tag}${typeof ME.pontos === 'number' ? `<span class="ptm"> · ${ME.pontos} ${ME.pontos === 1 ? 'ponto' : 'pontos'}</span>` : ''}</span></span>`
    : `<span class="who"><span class="emr"><span class="em">${oc ? esc(String(em).replace(/^(.{1,2})[^@]*(@.*)$/, '$1•••$2')) : esc(em)}</span><button type="button" class="emh" data-ocultar-email aria-pressed="${oc}" aria-label="${oc ? 'Mostrar e-mail' : 'Ocultar e-mail'}" title="${oc ? 'Mostrar e-mail' : 'Ocultar e-mail'}">${oc ? OLHO_FECHADO : OLHO}</button></span><span class="atag">${tag}</span></span>`;
  $('acct').closest('.acctbar').classList.toggle('on', !!em);
  $('acct').hidden = !SESSION;
  // 29/12/2026 (André): a carteira volta para a área do usuário, ao lado do "Meu perfil", e continua no chat (WAL_OK diz quem tem carteira)
  WAL_OK = !!SESSION && (full || !!extraPicks()); $('walBtn').hidden = !WAL_OK; // 12/12/2026: conta grátis não tem créditos (só quem ainda tem saldo comprado antes vê a carteira)
  $('sgrTop').hidden = !SESSION || !full; // 13/12/2026 (André): conta grátis não vê o "Sugira um filme" // 12/12/2026 (André): logado, o "Sugira um filme" vai para baixo do painel do usuário // carteira de créditos, ao lado do e-mail e do Sair
  { const dm = $('desMini'); if (dm) dm.hidden = true; } // 10/12/2026 (André, D7): sem "Desafio do Mês · Em breve"; o desafio só aparece quando estiver no ar
  $('pfBtn').hidden = !SESSION; // Meu Perfil Cinematográfico (6D). 28/12/2026 (André): também na conta grátis
  $('faleBtn').hidden = !full; // 30/12/2026 (André): "Fale conosco" só na área do assinante
  { const n = full ? ME.fale || 0 : 0, b = $('faleN'); b.textContent = n; b.hidden = !n; $('faleBtn').setAttribute('aria-label', n ? `Fale conosco: ${n} ${n === 1 ? 'resposta nova' : 'respostas novas'}` : 'Fale conosco'); }
  // link do e-mail de resposta (/?fale=1) abre a conversa (com a sessão já carregada)
  try { const q = new URLSearchParams(location.search); if (q.get('fale') && full && SESSION.access_token && !setMode.fale) { setMode.fale = 1; q.delete('fale'); history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); setTimeout(openFale, 300); } } catch (e) {}
  { const cp = $('chPf'); if (cp) cp.hidden = !full; }
  $('apoiar').hidden = full;
  $('teaser').hidden = full;
  $('adminLink').hidden = !ME.admin;
  { const j = $('asJa'); if (j) j.hidden = !(FULL() && !ME.admin); } // 10/12/2026: em /assinatura, assinante vê que já assina
  if (!FAV.size && tab === 'fav') tab = 'all';
  showQuota(); showSaved(); showPick(); render();
  if (location.hash.startsWith('#comunidade') || document.body.classList.contains('cmode')) cRoute();
  // quem abriu o link da árvore sem ter entrado volta para o mesmo fruto depois do login
  try { const h = sessionStorage.getItem('pcf:arv'); if (h && FULL()) { sessionStorage.removeItem('pcf:arv'); setMode.arv = 0; if (!location.hash) history.replaceState(null, '', location.pathname + location.search + h); } } catch (e) {}
  if (location.hash.startsWith('#arvore') && !setMode.arv) { setMode.arv = 1; avRota(); } // link direto
  // 11/12/2026: link dos e-mails (/assinatura?plano=anual) abre a janela de assinatura com o plano marcado
  try { const q = new URLSearchParams(location.search), pl = q.get('plano'); if (pl && /^(anual|mensal)$/.test(pl) && SESSION !== undefined && !setMode.plano) { setMode.plano = 1; q.delete('plano'); history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); if (!FULL()) setTimeout(() => abrirPlano(pl), 300); } } catch (e) {}
  // 10/12/2026: link do e-mail de lembrete (/?renovar=1) abre a renovação direto
  try { const q = new URLSearchParams(location.search); if (q.get('renovar') && ME.migrar && !setMode.renov) { setMode.renov = 1; q.delete('renovar'); history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); setTimeout(() => openApoio(false, ME.migrar), 300); } } catch (e) {}
}

// 11/12/2026 (André): sem botões no topo do visitante; "Entrar" fica no rodapé.
document.addEventListener('click', (e) => { if (e.target.closest('[data-entrar]')) { e.preventDefault(); $('entrar').click(); } });
// 11/12/2026 (André): sem a faixa "abra no Safari ou no Chrome" na entrada. Dentro do Instagram/Facebook, o aviso aparece só na hora do cadastro.
if (IN_APP) document.querySelectorAll('[data-inapp]').forEach((p) => { p.hidden = false; });

// ---------- início ----------
// Mostra na hora o último estado de login salvo neste aparelho, enquanto confere com o servidor.
let CACHED_CAT = false;
let READY_OK; const READY = new Promise((r) => (READY_OK = r));
(() => {
  let hasToken = false, uid = null;
  try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^sb-.*-auth-token$/.test(k)) { hasToken = true; const t = LS.get(k, null); uid = (t && t.user && t.user.id) || (t && t.currentSession && t.currentSession.user && t.currentSession.user.id) || uid; } } } catch (e) {}
  const me = hasToken ? LS.get('fdc:me', null) : null;
  if (!me || !me.loggedIn) return;
  // 13/12/2026 (André): com o id da conta já no início, os ingressos guardados no aparelho aparecem na moldura na hora
  // (antes a moldura ficava vazia por alguns segundos, até a sessão carregar)
  ME = me; SESSION = { access_token: '', user: { id: uid, email: me.email } };
  // Cópia do catálogo guardada no aparelho: só serve se já tiver todos os campos atuais (27, com o Oscar e Cannes; 18/12/2026);
  // cópia antiga é descartada e o catálogo vem do servidor (10/12/2026).
  if (FULL()) { const cat = LS.get('fdc:cat', null); if (Array.isArray(cat) && cat.length && !(Array.isArray(cat[0]) && cat[0].length >= 30)) { try { localStorage.removeItem('fdc:cat'); } catch (e) {} } else if (Array.isArray(cat) && cat.length) { D = cat; CACHED_CAT = true; try { initFilters(); } catch (e) {} } }
})();
(async () => {
  setMode();
  loadFavs();
  try { await initSupabase(); } catch (e) { READY_OK(); return; }
  await googleReturn();
  await refreshMe(); READY_OK(); chLoad();
  track('visita'); if (SESSION && SESSION.access_token) track('ativo');
  // Voltou do Google e tinha marcado "Quero receber novidades": grava na conta (como no link por e-mail).
  { const mk = LS.get('fdc:mkt', null); if (mk) { LS.set('fdc:mkt', null); if (SESSION && Date.now() - mk < 3600e3) { try { await sb.auth.updateUser({ data: { marketing: true, marketing_at: new Date().toISOString() } }); } catch (e) {} } } }
  const qs = new URLSearchParams(location.search);
  await claimGuard();
  if (!SESSION && LS.get('fdc:claim', null)) { const back = qs.get('assinatura') === 'ok'; claimPurchase.id = qs.get('preapproval_id') || ''; if (back) history.replaceState(null, '', '/'); await claimPurchase(back); }
  else if (qs.get('assinatura') === 'ok') {
    const qsId = qs.get('preapproval_id') || '';
    history.replaceState(null, '', '/');
    $('okMsg').hidden = false;
    // O aviso do Mercado Pago pode levar alguns segundos: confere de novo.
    for (let i = 0; i < 6 && !FULL(); i++) { await new Promise((r) => setTimeout(r, 4000)); await refreshMe(); }
    if (FULL()) { $('okMsg').textContent = '🎉 Assinatura ativa! O acervo completo já está liberado.'; LS.set('fdc:checkout', null); }
    else await voltaCheckout(qsId);
  }
  const after = SESSION ? LS.get('filmes-apos-login', '') : '';
  if (after) LS.set('filmes-apos-login', '');
  if (after === 'assinar' && !FULL()) openApoio();
  if (after === 'chat') openChat();
  // Voltou do link do e-mail com a trilha respondida: revela o ingresso (o servidor nunca gasta duas vezes).
  const tp = LS.get('fdc:trilha', null);
  if (SESSION && tp && TRV(tp.a) && Date.now() - (tp.at || 0) < 7 * 864e5) { TR = { i: 6, ph: 'load', a: trParse(tp.a), pv: tp.pv || null }; openD(dTrilha); trSubmit(); }
})();
