// 02/01/2027 (André): A Árvore das Descobertas, só para assinantes
import fs from 'node:fs';
const R = new URL('../functions', import.meta.url).pathname, P = new URL('../public', import.meta.url).pathname;
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const { GALHOS, VIDEOS } = await import(R + '/_arvore.js'), CATALOG = (await import(R + '/_catalog.js')).default, INSTA = (await import(R + '/_insta.js')).default;
const app = fs.readFileSync(P + '/app.js', 'utf8'), idx = fs.readFileSync(P + '/index.html', 'utf8'), av = fs.readFileSync(P + '/arvore.js', 'utf8');
const T = new Set(CATALOG.map((d) => d[0])), CIT = eval(/const CITADOS = (\[[\s\S]*?\n\]);/.exec(app)[1]).map((c) => c[0]), ids = Object.keys(VIDEOS).map(Number);
ok(ids.every((n) => VIDEOS[n].f.length && VIDEOS[n].f.every((x) => T.has(x[0]) && x[1] && x[2])), 'todo filme da árvore existe no catálogo e tem as duas frases');
ok(Object.entries(INSTA).every(([t, n]) => VIDEOS[n] && VIDEOS[n].f.some((x) => x[0] === t)), 'todo filme de _insta.js está na família do vídeo certo');
ok(ids.every((n) => (VIDEOS[n].cit || []).every((c) => CIT.includes(c))) && CIT.every((c) => ids.some((n) => (VIDEOS[n].cit || []).includes(c))), 'todo citado tem ficha e todo filme com ficha está em algum vídeo');
ok(GALHOS.flatMap((g) => g[1]).sort((a, b) => a - b).join() === ids.join(), 'cada vídeo está em um galho, e só em um');
ok(ids.every((n) => fs.existsSync(`${P}/arvore/f${n}.webp`) && fs.existsSync(`${P}/arvore/a${n}.webp`)) && ids.flatMap((n) => VIDEOS[n].lados || []).every((l) => fs.existsSync(`${P}/arvore/${l[0]}.webp`) && l[3].every((t) => ids.some((n) => VIDEOS[n].f.some((x) => x[0] === t)))), 'toda arte existe e os lados só usam filmes da família');
const L9 = VIDEOS[9]; ok(L9.f.every((x) => L9.lados.some((l) => l[3].includes(x[0]))), 'nos vídeos com lados, nenhum filme fica sem lado');
// acesso
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 's', ADMIN_EMAIL: 'dono@ex.com' };
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } });
const QUEM = { gratis: 'gratis@ex.com', ativo: 'ativo@ex.com', venceu: 'venceu@ex.com', dono: 'dono@ex.com' };
globalThis.fetch = async (url, init = {}) => { const u = new URL(url);
  if (u.pathname === '/auth/v1/user') { const k = String(init.headers.authorization || init.headers.Authorization || '').slice(7); return QUEM[k] ? J({ id: k, email: QUEM[k] }) : J({}, 401); }
  if (u.pathname === '/rest/v1/subscriptions') { const q = decodeURIComponent(u.search); if (q.includes('ativo@')) return J([{ email: QUEM.ativo, status: 'authorized', until: new Date(Date.now() + 9e8).toISOString() }]); if (q.includes('venceu@')) return J([{ email: QUEM.venceu, status: 'cancelled', until: new Date(Date.now() - 9e8).toISOString() }]); return J([]); }
  return J([]); };
const { onRequestGet } = await import(R + '/api/arvore.js');
const pede = async (k) => { const r = await onRequestGet({ request: new Request('https://s/api/arvore', { headers: k ? { authorization: 'Bearer ' + k } : {} }), env }); return [r.status, await r.json()]; };
ok((await pede())[0] === 401, 'sem login: 401');
const g = await pede('gratis'), v = await pede('venceu');
ok(g[0] === 403 && !g[1].videos && v[0] === 403 && !v[1].videos, 'conta grátis e assinatura vencida: 403, sem nenhum dado');
const a = await pede('ativo'), d = await pede('dono'); ok(a[0] === 200 && a[1].videos[6] && d[0] === 200, 'assinante e dono recebem a árvore');
// o público nunca recebe qual é o filme em mistério de cada vídeo
const mist = ids.flatMap((n) => VIDEOS[n].f.filter((x) => x[3]).map((x) => x[0].replace(/ \(.*/, '')));
ok(mist.length && !mist.some((t) => (av + app + idx).includes(t)) && !/O Truman de verdade|all in/.test(av + app), 'app.js, index.html e arvore.js não citam filme em mistério; nada público liga vídeo a filme em mistério');
ok(/id="arvBtn" href="#arvore"/.test(idx) && /body\.guest \.arvb/.test(idx) && /if \(!FULL\(\)\)[^\n]*openApoio/.test(app.slice(app.indexOf('async function avRota'))), 'entrada só aparece para assinante; quem não assina vai para os planos');
ok(/arvore: 99/.test(fs.readFileSync(R + '/_metricas.js', 'utf8')), 'métrica registrada');
console.log(f ? f + ' falha(s)' : 'tudo ok'); if (f) process.exit(1);
