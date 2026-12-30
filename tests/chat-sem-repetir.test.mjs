// 30/12/2026 (André): o chat nunca repete filme já indicado ou avaliado. O Supabase simulado recusa, como o de verdade,
// um lote com campos diferentes entre as linhas (era por isso que nenhuma conversa ficava guardada).
import fs from 'fs';
const R = new URL('../functions', import.meta.url).pathname;
const C = (await import(R + '/_catalog.js')).default;
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 's', ANTHROPIC_API_KEY: 'k', ADMIN_EMAIL: 'dono@ex.com' };
const E = 'sub@ex.com', T = { subscriptions: [{ email: E, status: 'authorized', until: new Date(Date.now() + 9e8).toISOString() }], chat_credits: [{ email: E, balance: 50, gift_given: true }] };
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
const parse = (q) => [...new URLSearchParams(q)].filter(([k]) => !['select', 'order', 'limit', 'on_conflict'].includes(k)).map(([k, v]) => { const i = v.indexOf('.'); return [k, v.slice(0, i), v.slice(i + 1)]; });
const match = (r, f) => f.every(([k, op, v]) => op === 'eq' ? String(r[k]) === v : op === 'like' ? String(r[k] || '').startsWith(v.replace(/\*$/, '')) : op === 'gte' ? String(r[k]) >= v : true);
let AI = [], calls = 0, LAST = null, quebra = () => false;
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), body = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') return J({ id: 's', email: E });
  if (u.pathname === '/rest/v1/rpc/use_chat_credit') { const c = T.chat_credits[0]; if (c.balance <= 0) return J(-1); return J(--c.balance); }
  if (u.pathname.startsWith('/rest/v1/rpc/')) return J(false);
  if (u.pathname.startsWith('/rest/v1/')) {
    const t = u.pathname.slice(9); T[t] ||= []; if (quebra(m, t, u.search, body)) return J({ message: 'fora' }, 500);
    if (m === 'GET') return J(T[t].filter((r) => match(r, parse(u.search.slice(1)))));
    if (m === 'POST') { if (new Set(body.map((r) => Object.keys(r).sort().join())).size > 1) return J({ code: 'PGRST102', message: 'All object keys must match' }, 400); T[t].push(...body.map((r) => ({ created_at: new Date().toISOString(), ...r }))); return J(body, 201); }
    if (m === 'DELETE') { T[t] = T[t].filter((r) => !match(r, parse(u.search.slice(1)))); return J([]); }
    return J([]);
  }
  if (u.host === 'api.anthropic.com') { calls++; LAST = body; return J({ content: [{ type: 'text', text: AI.length > 1 ? AI.shift() : AI[0] }], usage: {} }); }
  return J({});
};
const chat = await import(R + '/api/chat.js'), curador = await import(R + '/api/curador.js');
const post = async (h, b) => { const r = await h.onRequestPost({ request: new Request('https://site.test/x', { method: 'POST', headers: { 'content-type': 'application/json', authorization: 'Bearer t' }, body: JSON.stringify(b) }), env }); return { s: r.status, j: await r.json() }; };
const pede = (txt, x = {}) => post(chat, { messages: [{ role: 'user', content: txt }], conv: 'convteste0001', estilo: 'logo', ...x });
const bal = () => T.chat_credits[0].balance, f = (n) => 'Veja este.\nFILMES: ' + n;
let fail = 0; const ok = (c, n) => { if (!c) fail++; console.log(c ? '✅' : '❌', n); };

AI = [f(5)]; let r = await pede('me indica algo');
ok(r.s === 200 && r.j.films[0].t === C[5][0] && bal() === 49, 'indica e cobra 1 crédito');
ok((T.chat_messages || []).length === 2 && T.chat_messages[1].films[0] === C[5][0], 'a conversa fica guardada (campos iguais nas duas linhas)');
ok(T.events.some((e) => e.kind === 'chat_indicado' && e.detail === E + '|' + C[5][0]), 'indicação catalogada no registro permanente');

T.chat_messages = []; calls = 0; AI = [f(5), f(6)]; r = await pede('mais um');
ok(r.j.films[0].t === C[6][0] && calls === 2 && bal() === 48, 'histórico apagado: ainda assim não repete');
ok(/PROIBIDO INDICAR[^\n]*\b5\b/.test(LAST.system.map((b) => b.text).join('\n')), 'a IA recebe a lista do que não pode indicar');

T.chat_feedback = [{ email: E, title: C[7][0], vote: 'bom' }]; AI = [f(7), f(5), f(8)]; calls = 0; r = await pede('outro');
ok(r.j.films[0].t === C[8][0] && calls === 3, 'avaliado no chat não volta, e a 2ª resposta da IA também é conferida');

T.user_state = [{ user_id: 's', marks: { [C[9][0]]: 'ruim' }, lista: [C[10][0]] }]; T.free_picks = [{ email: E, title: C[11][0] }]; T.events.push({ kind: 'sorteio_gosto', detail: E + '|' + C[12][0] });
for (const [n, nome] of [[9, 'marcado no catálogo'], [10, 'na lista'], [11, 'do quiz/ingresso'], [12, 'do sorteio'], [13, 'já mostrado neste aparelho']]) {
  AI = [f(n)]; const b = bal(); r = await pede('outro', { vistos: [C[13][0]] });
  ok(r.s === 502 && r.j.error === 'repetido' && !r.j.films && bal() === b, `filme ${nome}: não aparece nem cobra, mesmo com a IA insistindo`);
}
const b1 = bal(); AI = [f(20)];
quebra = (m, t) => m === 'GET' && t === 'chat_feedback'; r = await pede('outro'); ok(r.s === 502 && bal() === b1, 'sem conseguir ler as avaliações: não indica nem cobra');
quebra = (m, t, q, b) => m === 'POST' && t === 'events' && b[0].kind === 'chat_indicado'; r = await pede('outro'); ok(r.s === 502 && !r.j.films && bal() === b1, 'sem conseguir registrar: não mostra nem cobra');
quebra = () => false;
AI = ['FILMES: 8']; r = await post(curador, { modo: 'poca' }); ok(r.j.t !== C[8][0], 'o sorteio pelo gosto não repete o que o chat indicou');
const APP = fs.readFileSync(new URL('../public/app.js', import.meta.url), 'utf8');
ok(/modo: getModo\(\), vistos: jaSaiu\(\)/.test(APP) && /'repetido'/.test(APP), 'o aparelho manda o que já mostrou e explica quando não há filme novo');
console.log(fail ? fail + ' falha(s)' : 'tudo certo'); process.exit(fail ? 1 : 0);
