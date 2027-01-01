// 01/01/2027: palavra comentada no Instagram → endereço curto → página do filme certo.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
let f = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) f++; };
const env = { SUPABASE_SERVICE_KEY: 'svc' };
const MW = await import(ROOT + '/functions/_middleware.js'), { PALAVRAS } = await import(ROOT + '/functions/_palavras.js');
const CATALOG = (await import(ROOT + '/functions/_catalog.js')).default;
const HTML = fs.readFileSync(ROOT + '/public/index.html', 'utf8');
const assets = { fetch: async () => new Response(HTML, { headers: { 'content-type': 'text/html; charset=utf-8' } }) };
const go = (p, o = {}) => MW.onRequest({ request: new Request((o.h || 'https://pipocacomfeijao.com.br') + p, { method: o.m || 'GET' }), next: async () => new Response('next'), env: { ...env, ASSETS: assets } });
for (const [k, { t, v }] of Object.entries(PALAVRAS)) {
  ok(CATALOG.some((d) => d[0] === t), `${k}: o filme está no catálogo`);
  const r = await go('/' + k), l = r.headers.get('location');
  ok(r.status === 302 && /^\/f\/[0-9a-z]{1,4}-[0-9a-f]{16}\?/.test(l) && l.endsWith(`utm_source=instagram&utm_medium=direct&utm_campaign=video${v}`), `/${k} leva à página do filme, com a origem marcada`);
  const q = await go(l), h = await q.text(), c = JSON.parse(/window\.__FILME=(\{.*?\});<\/script>/.exec(h)[1]);
  ok(q.status === 200 && c.t === t, `/${k} abre ${t}`);
  const base = t.replace(/\s*\(.*$/, ''), og = (h.match(/<meta property="og:(title|description)"[^>]*>/g) || []).join('');
  ok(!og.includes(base), `/${k}: a prévia do link não escreve o nome do filme`);
}
const a = (await go('/palhaco')).headers.get('location');
for (const p of ['/PALHAÇO', '/Palhaço', '/palha%C3%A7o/', '/Palhaco']) ok((await go(p)).headers.get('location') === a, p + ' também funciona');
for (const p of ['/', '/termos.html', '/app.js', '/constructor', '/corr', '/%E0%A4%A']) ok(await (await go(p)).text() === 'next', p + ' segue normal');
ok(await (await go('/palhaco', { m: 'POST' })).text() === 'next', 'só GET/HEAD');
ok((await go('/cor', { h: 'https://www.pipocacomfeijao.com.br' })).headers.get('location') === 'https://pipocacomfeijao.com.br/cor', 'endereço com www vai para o novo no mesmo caminho');
ok(!fs.readdirSync(ROOT + '/public').some((x) => x.replace(/\..*$/, '') in PALAVRAS), 'nenhum arquivo do site usa esses nomes');
console.log(f ? `\n${f} falha(s)` : '\nTudo certo'); process.exit(f ? 1 : 0);
