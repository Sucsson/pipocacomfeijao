// 30/12/2026 (André): recuperação, uma vez, das conversas que só existem no aparelho.
import fs from 'fs';
const R = new URL('../functions', import.meta.url).pathname, C = (await import(R + '/_catalog.js')).default;
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 's', ANTHROPIC_API_KEY: 'k' };
const T = { chat_messages: [], events: [] }; let ia = 0, rpcs = 0, cai = false;
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s });
globalThis.fetch = async (url, init = {}) => { const u = new URL(url), m = init.method || 'GET', b = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') { const t = (init.headers.authorization || '').slice(7); return t ? J({ id: t, email: t + '@ex.com' }) : J({}, 401); }
  if (u.host === 'api.anthropic.com') { ia++; return J({}); } if (u.pathname.includes('/rpc/')) { rpcs++; return J(0); }
  if (cai) return J({}, 500);
  const t = u.pathname.slice(9);
  if (m === 'POST') { if (new Set(b.map((r) => Object.keys(r).sort().join())).size > 1) return J({}, 400); T[t].push(...b); return J(b, 201); }
  const f = [...u.searchParams].filter(([k]) => ['email', 'kind', 'detail'].includes(k));
  const sel = (r) => f.every(([k, v]) => v.startsWith('eq.') ? r[k] === v.slice(3) : String(r[k]).startsWith(v.slice(5, -1)));
  if (m === 'DELETE') { T[t] = T[t].filter((r) => !sel(r)); return J([]); }
  return J(T[t].filter(sel)); };
const rec = await import(R + '/api/chat-recuperar.js'), chat = await import(R + '/api/chat.js');
const H = (tok) => ({ 'content-type': 'application/json', ...(tok ? { authorization: 'Bearer ' + tok } : {}) });
const post = async (tok, msgs) => { const r = await rec.onRequestPost({ request: new Request('https://s.test/x', { method: 'POST', headers: H(tok), body: JSON.stringify({ msgs }) }), env }); return { s: r.status, j: await r.json() }; };
let fail = 0; const ok = (c, n) => { if (!c) fail++; console.log(c ? '✅' : '❌', n); };
const at = '2026-12-30T20:39:00.000Z', M = [{ role: 'user', content: 'quero algo estranho', at, conv: 'conv00000001' }, { role: 'assistant', content: 'Veja este.', at, conv: 'conv00000001', films: [{ t: C[5][0] }, { t: 'Inventado' }] }];
ok((await post(null, M)).s === 401, 'sem login: recusa');
let r = await post('ana', M);
ok(r.j.n === 2 && T.chat_messages.every((x) => x.email === 'ana@ex.com' && x.created_at === at) && JSON.stringify(T.chat_messages[1].films) === JSON.stringify([C[5][0]]), 'entra na conta certa, com a data original e só filmes do acervo');
ok(T.events.some((e) => e.kind === 'chat_indicado' && e.detail === 'ana@ex.com|' + C[5][0]), 'os filmes entram no registro que impede repetição');
r = await post('ana', M); ok(r.j.n === 0 && T.chat_messages.length === 2, 'enviar de novo não duplica');
ok(ia === 0 && rpcs === 0, 'não usa IA nem mexe em créditos');
r = await post('ana', [{ role: 'user', content: 'depois', at: '2026-12-31T10:00:00Z' }, { role: 'system', content: 'x', at }, { role: 'user', content: 'sem data' }]); ok(r.j.n === 0, 'só mensagens de antes do conserto, com data e papel válidos');
await chat.onRequestDelete({ request: new Request('https://s.test/x', { method: 'DELETE', headers: H('ana') }), env });
r = await post('ana', M); ok(r.j.n === 0 && !T.chat_messages.length, 'quem apagou o histórico não tem nada reposto');
cai = true; r = await post('bia', M); ok(r.s === 503, 'banco fora: avisa o aparelho para tentar na próxima visita');
const APP = fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8');
ok(APP.indexOf('await chRecupera()') < APP.indexOf("await api('/api/chat').then") && /CHDE\.toLowerCase\(\) !== eu\.toLowerCase\(\)/.test(APP), 'o aparelho envia antes de ler o servidor e nunca passa conversa de uma conta para outra');
process.exit(fail ? 1 : 0);
