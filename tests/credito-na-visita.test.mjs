// 30/12/2026 (André): o crédito da 1ª resenha entra na visita (GET /api/me), depois de 24 h no ar, sem abrir a Carteira
let ok = 0, bad = 0; const t = (c, m) => { c ? ok++ : bad++; console.log((c ? '✅ ' : '❌ ') + m); };
const { onRequestGet } = await import('../functions/api/me.js');
const { REWARDS } = await import('../functions/_creditos.js');
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 's', ADMIN_EMAIL: 'dono@x.com' };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });
let eu, sub, horas, led, cai;
globalThis.fetch = async (url, o = {}) => {
  const u = new URL(String(url.url || url)), b = o.body ? JSON.parse(o.body) : null;
  if (u.pathname.endsWith('/auth/v1/user')) return J({ id: 'u', email: eu });
  if (u.pathname.endsWith('/rpc/grant_credits')) { if (led.some((r) => r.key === b.p_key)) return J(-1); led.push({ key: b.p_key, kind: b.p_kind, delta: b.p_qty, note: b.p_note, seen: false }); return J(5); }
  if (u.pathname.endsWith('/subscriptions')) return J(sub ? [{ email: eu, status: 'authorized', until: new Date(Date.now() + 9e8).toISOString() }] : []);
  if (u.pathname.endsWith('/posts')) { if (cai) return J({}, 500); const at = new Date(Date.now() - horas * 3600e3).toISOString(), lte = (u.searchParams.get('created_at') || '').slice(4); return J(u.searchParams.has('hypes') || (lte && at > lte) ? [] : [{ id: 1, film: 'Corra! (2017)', body: 'x'.repeat(900), created_at: at }]); }
  if (u.pathname.endsWith('/credit_ledger')) return J(u.searchParams.get('seen') ? led.filter((r) => !r.seen) : led);
  return J([]);
};
const me = async () => (await onRequestGet({ env, request: new Request('https://x/api/me', { headers: { authorization: 'Bearer t' } }) })).json();
const zera = (h, s = true, e = 'ana@x.com') => { eu = e; sub = s; horas = h; led = []; cai = false; };
zera(23); let j = await me(); t(!led.length && j.active, 'antes de 24 h: nada entra');
zera(25); j = await me(); t(led.length === 1 && led[0].kind === 'resenha' && led[0].delta === REWARDS.FIRST_REVIEW, 'depois de 24 h: entra ao abrir o site');
t(j.pontos === REWARDS.FIRST_REVIEW, 'os pontos ao lado do nome já vêm com o crédito');
t(j.novosCred.length === 1 && j.novosCred[0].v === REWARDS.FIRST_REVIEW && /Corra!/.test(j.novosCred[0].n), 'aviso de crédito novo, com o motivo');
led[0].seen = true; j = await me(); t(!j.novosCred.length, 'depois de aberta a Carteira, o aviso some'); await me(); t(led.length === 1, 'novas visitas não pagam de novo');
zera(25, false); await me(); t(!led.length, 'sem assinatura ativa: não entra');
zera(25, true, 'dono@x.com'); await me(); t(!led.length, 'dono: não entra');
zera(25); cai = true; j = await me(); t(j.loggedIn && j.active, 'falha na conferência não derruba o login');
zera(25, true, 'dono@x.com'); const G = await import('../functions/api/admin/chatgift.js');
const dar = () => G.onRequestPost({ env, request: new Request('https://x/g', { method: 'POST', headers: { authorization: 'Bearer t' }, body: JSON.stringify({ email: 'ana@x.com', qty: 3 }) }) });
await dar(); await dar(); t(led.length === 2 && led.every((r) => r.kind === 'dono' && r.delta === 3 && !r.seen), 'cortesia do Painel: entra sempre e gera aviso');
console.log(`\n${ok} ok, ${bad} falharam`); if (bad) process.exit(1);
