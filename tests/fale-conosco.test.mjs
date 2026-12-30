// 30/12/2026 (André): "Fale conosco": conversa do assinante com a equipe, lida e respondida no Painel
import fs from 'fs';
let ok = 0, bad = 0; const t = (c, m) => { c ? ok++ : bad++; console.log((c ? '✅ ' : '❌ ') + m); };
const C = await import('../functions/_contato.js'), S = await import('../functions/api/contato.js'), P = await import('../functions/api/admin/contato.js'), AV = await import('../functions/_avisos.js');
const rd = (p) => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
t(C.validarContato({ assunto: 'toString', msg: 'mensagem' }).error === 'assunto' && C.validarContato({ assunto: 'outro', msg: ' ' }).error === 'mensagem', 'assunto fora da lista e mensagem vazia são recusados');
t(C.validarContato({ assunto: 'assinatura', detalhe: 'Cobrança', msg: 'a'.repeat(9000) }).msg.length === 2000 && C.validarContato({ assunto: 'ideia', detalhe: 'Cobrança', msg: 'oi' }).detalhe === null, 'mensagem longa cortada; contexto só do próprio assunto');
const env = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 's', RESEND_API_KEY: 'r', ADMIN_EMAIL: 'dono@x.com' };
let sub, T, mails, mailOk, eu, caiu;
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });
const filtra = (q) => T.filter((r) => [...q].every(([k, v]) => { if (['select', 'order', 'limit'].includes(k)) return true; const [op, ...x] = v.split('.'), y = x.join('.'); return op === 'eq' ? String(r[k]) === y : op === 'lte' ? r[k] <= +y : op === 'gte' ? r[k] >= y : op === 'is' ? r[k] == null : false; }));
globalThis.fetch = async (u, o = {}) => {
  u = new URL(String(u.url || u));
  if (u.pathname.endsWith('/auth/v1/user')) return eu ? J({ id: 'u', email: eu }) : J({}, 401);
  if (u.host === 'api.resend.com') { mails.push(JSON.parse(o.body)); return J({}, mailOk ? 200 : 500); }
  if (u.pathname.endsWith('/subscriptions')) return J(sub ? [sub] : []);
  if (u.pathname.endsWith('/contact_messages')) {
    if (caiu) return J({ message: 'x' }, 500);
    if (o.method === 'POST') { for (const r of JSON.parse(o.body)) T.push({ id: T.length + 1, created_at: new Date(Date.now() + T.length).toISOString(), status: 'nova', lida_at: null, ...r }); return J([], 201); }
    const L = filtra(u.searchParams);
    if (o.method === 'PATCH') { L.forEach((r) => Object.assign(r, JSON.parse(o.body))); return J([]); }
    if (/desc/.test(u.searchParams.get('order') || '')) L.reverse();
    return J(L.slice(0, +(u.searchParams.get('limit') || 1000)));
  }
  return J([]);
};
const req = (b) => new Request('https://x/api', { method: b ? 'POST' : 'GET', headers: { authorization: 'Bearer tok' }, body: b ? JSON.stringify(b) : undefined });
const zera = () => { sub = { email: 'ana@x.com', status: 'authorized', until: new Date(Date.now() + 9e8).toISOString() }; T = []; mails = []; mailOk = true; caiu = false; eu = 'Ana@x.com'; };
const post = (b) => S.onRequestPost({ env, request: req(b) }), get = async () => (await S.onRequestGet({ env, request: req() })).json();
const pget = async () => (await P.onRequestGet({ env, request: req() })).json(), ppost = (b) => P.onRequestPost({ env, request: req(b) });
const B = { assunto: 'problema', detalhe: 'Sorteios', msg: 'Não abre <b>nada</b>' };
zera(); let r = await post(B);
t(r.status === 200 && T.length === 1 && T[0].email === 'ana@x.com' && T[0].detalhe === 'Sorteios', 'mensagem guardada com o contexto');
t(mails.length === 1 && mails[0].to[0] === 'dono@x.com' && /Problema no site › Sorteios/.test(mails[0].subject) && mails[0].html.includes('&lt;b&gt;') && /admin\.html#fale/.test(mails[0].html), 'aviso por e-mail ao dono, com o assunto e o link do Painel, sem HTML da pessoa');
r = await P.onRequestGet({ env, request: req() }); t(r.status === 403 && (await ppost({ email: 'ana@x.com', acao: 'resolver', ate: 1 })).status === 403, 'assinante não lê nem responde pelo Painel');
eu = 'dono@x.com'; let j = await pget();
t(j.ready && j.conversas.length === 1 && j.conversas[0].novas === 1 && j.conversas[0].assuntos[0] === 'problema' && j.assuntos.problema.onde === '#saude', 'Painel: conversa esperando resposta, com assunto e seção que resolve');
eu = 'Ana@x.com'; await post({ assunto: 'assinatura', msg: 'Outra coisa' }); eu = 'dono@x.com';
r = await (await ppost({ email: 'ana@x.com', acao: 'responder', msg: 'Já arrumamos!', ate: 1 })).json();
t(r.ok && r.mail && T[0].status === 'respondida' && T[1].status === 'nova', 'resposta fecha só o que o dono já tinha visto; mensagem nova continua esperando');
t(mails.at(-1).to[0] === 'ana@x.com' && mails.at(-1).text.includes('Já arrumamos!'), 'resposta também vai por e-mail ao assinante');
j = await pget(); t(j.conversas[0].novas === 1 && j.conversas[0].assuntos.join() === 'assinatura', 'assunto da conversa = o que ainda espera resposta');
eu = 'Ana@x.com'; const antes = T.filter((x) => x.de === 'equipe' && !x.lida_at).length; j = await get();
t(antes === 1 && j.msgs.length === 3 && j.msgs.some((m) => m.de === 'equipe') && !T.some((x) => x.de === 'equipe' && !x.lida_at), 'assinante vê a resposta e ela fica como lida');
t(!('email' in j.msgs[0]), 'a conversa não expõe e-mail');
zera(); for (let i = 0; i < 20; i++) await post(B); r = await post(B); t(r.status === 429 && T.length === 20, 'no máximo 20 por dia');
zera(); sub = null; r = await post(B); t(r.status === 403 && !T.length, 'conta grátis não envia');
zera(); eu = ''; r = await post(B); t(r.status === 401 && !T.length, 'sem login não envia');
zera(); mailOk = false; r = await post(B); t(r.status === 200 && T.length === 1, 'e-mail fora do ar: a mensagem está no Painel mesmo assim');
zera(); caiu = true; r = await post(B); t(r.status === 503 && !mails.length, 'banco fora do ar: aparece erro, não "enviada"');
const av = AV.montarAvisos({ contato: 2, contatoAssuntos: ['Problema no site'], env: {}, sql: {} });
t(av.some((a) => a.id === 'contato' && a.onde === '#fale' && /Problema no site/.test(a.texto)) && AV.SQLS.some((x) => x[0] === 'etapa20'), 'aviso no Painel e SQL na aba Supabase');
const A = rd('public/app.js'), I = rd('public/index.html');
const FL = new Function('return ' + A.match(/const FL_CTX = (\{.*\});/)[1])();
t(JSON.stringify(FL) === JSON.stringify(Object.fromEntries(Object.entries(C.ASSUNTOS).map(([k, a]) => [k, [a[0], a[1]]]))), 'botões do site iguais aos assuntos do servidor');
t(/id="faleBtn" data-fale hidden/.test(I) && /\$\('faleBtn'\)\.hidden = !full/.test(A), 'botão escondido para quem não assina');
t(/enable row level security/.test(rd('supabase/etapa20.sql')) && /revoke all .* from anon, authenticated/.test(rd('supabase/etapa20.sql')), 'tabela fechada ao público');
console.log(`\n${ok} ok, ${bad} falharam`); if (bad) process.exit(1);
