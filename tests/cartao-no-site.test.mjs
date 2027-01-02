// Cartão dentro do site e cancelamento pelo site (01/01/2027), com Supabase, Mercado Pago e Resend simulados.
import fs from 'fs';
const ROOT = new URL('..', import.meta.url).pathname, F = ROOT + 'functions';
let bad = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) bad++; };
const base = { SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'a', SUPABASE_SERVICE_KEY: 'segredo-de-servico-bem-longo', MP_ACCESS_TOKEN: 'mp', SITE_URL: 'https://site.test', ADMIN_EMAIL: 'dono@site.test', MP_PUBLIC_KEY: 'APP_USR-pub' };
const T = {}; const MPLOG = []; let pre = {}, n = 0, modo = 'ok', falhaPut = '', falhaDb = 0, falhaPatch = false, falhaGet = '';
const J = (b, s = 200) => new Response(JSON.stringify(b), { status: s });
const filtro = (q) => [...new URLSearchParams(q)].filter(([k]) => !['select', 'on_conflict', 'order', 'limit'].includes(k)).map(([k, v]) => { const i = v.indexOf('.'); return [k, v.slice(0, i), v.slice(i + 1)]; });
const bate = (r, f) => f.every(([k, o, v]) => (o === 'eq' ? String(r[k]) === v : o === 'gt' ? String(r[k]) > v : o === 'like' ? new RegExp('^' + v.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/_/g, '.').replace(/\*/g, '.*') + '$').test(String(r[k] || '')) : o === 'lt' ? String(r[k]) < v : o === 'neq' ? String(r[k]) !== v : o === 'in' ? v.slice(1, -1).split(',').includes(String(r[k])) : o === 'is' && v === 'true' ? r[k] === true : o === 'is' ? r[k] == null : true));
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), m = (init.method || 'GET').toUpperCase(), b = init.body ? JSON.parse(init.body) : null;
  if (u.pathname === '/auth/v1/user') { const e = (init.headers.authorization || '').slice(7); return e ? J({ id: 'id-' + e.split('@')[0], email: e }) : J({}, 401); }
  if (u.pathname.startsWith('/rest/v1/rpc/')) return J(-1);
  if (u.pathname.startsWith('/rest/v1/')) {
    const t = u.pathname.slice(9), f = filtro(u.search); T[t] ||= [];
    if (m === 'GET' && t === 'subscriptions' && falhaDb && --falhaDb === 0) return J({ message: 'banco fora' }, 500);
    if (m === 'DELETE') { T[t] = T[t].filter((r) => !bate(r, f)); return J([]); }
    if (m === 'GET') return J(T[t].filter((r) => bate(r, f)));
    if (m === 'POST' && t === 'cartao_pedidos') { if (T[t].some((x) => x.email === b[0].email && x.status === 'aberto')) return J({ code: '23505' }, 409); T[t].push({ created_at: new Date().toISOString(), status: 'aberto', ...b[0] }); return J(b); }
    if (m === 'POST') { const c = u.searchParams.get('on_conflict'); for (const r of b) { const x = c && !c.includes(',') && T[t].find((y) => y[c] === r[c]); if (x) Object.assign(x, r); else T[t].push({ created_at: new Date().toISOString(), ...r }); } return J(b); }
    if (m === 'PATCH' && t === 'cartao_pedidos' && falhaPatch) return J({}, 500);
    if (m === 'PATCH') { const L = T[t].filter((r) => bate(r, f)); L.forEach((r) => Object.assign(r, b)); return J(L); }
  }
  if (u.host === 'api.mercadopago.com') {
    MPLOG.push({ m, p: u.pathname, b, h: init.headers });
    if (u.pathname === '/preapproval' && m === 'POST') {
      if (modo === 'recusa') return J({ message: 'CC_VAL_433 Credit card validation has failed', status: 400 }, 400);
      if (modo === 'outro') return J({ message: 'Invalid card_token_id', status: 400 }, 400);
      if (modo === 'cai') throw new Error('timeout');
      await new Promise((r) => setTimeout(r, 15));
      const id = 'pre' + (++n); pre[id] = { id, status: b.status, auto_recurring: b.auto_recurring, next_payment_date: new Date().toISOString(), date_created: new Date().toISOString(), payer_email: '', external_reference: b.external_reference, init_point: 'https://mp.test/' + id }; if (modo === 'perde') throw new Error('timeout'); if (modo === 'valor') return J({ ...pre[id], auto_recurring: { transaction_amount: 1, frequency: 1 } }); return J(pre[id]);
    }
    if (u.pathname === '/preapproval/search') return J({ results: Object.values(pre) });
    if (u.pathname.startsWith('/preapproval/')) { const p = pre[u.pathname.split('/').pop()]; if (!p) return J({}, 404); if (m === 'GET' && (falhaGet === p.id || falhaGet === '*')) return J({}, 500); if (m === 'PUT') { if (falhaPut === p.id) return J({ message: 'erro' }, 500); if (falhaPut === 'mudo') return J(p); p.status = b.status; } return J(p); }
    if (u.pathname.startsWith('/v1/payments/')) return J({ id: 77, operation_type: 'card_validation', status: 'approved', transaction_amount: 1 });
  }
  throw new Error('não simulado: ' + m + ' ' + url);
};
const S = await import(F + '/api/subscribe.js'), C = await import(F + '/api/cancelar.js'), K = await import(F + '/_cartao.js'), W = await import(F + '/api/mp-webhook.js');
const chama = async (mod, body, quem, env = base, ip = '1.1.1.1') => { const r = await mod.onRequestPost({ env, request: new Request('https://site.test/x', { method: 'POST', headers: { 'cf-connecting-ip': ip, ...(quem ? { authorization: 'Bearer ' + quem } : {}) }, body: JSON.stringify(body) }) }); return { s: r.status, j: await r.json() }; };
const cartao = { token: 'a'.repeat(32), device: 'armor.abc123/x+y=' }, todos = { ...base, CARTAO_MODO: 'todos' };
const sub = (e) => (T.subscriptions || []).find((x) => x.email === e);

ok(K.cartaoPublico({ ...base, CARTAO_MODO: 'desligado' }, { email: 'dono@site.test' }) === null, 'desligado por variável: nem o dono vê');
if (K.MODO === 'dono') ok(K.cartaoPublico(base, { email: 'x@y.com' }) === null && K.cartaoPublico(base, null) === null && K.cartaoPublico(base, { email: 'dono@site.test' }).pk === 'APP_USR-pub', 'no teste, só o dono recebe a chave e vê o formulário');
let r = await chama(S, { plano: 'mensal', cartao }, 'x@y.com', { ...base, CARTAO_MODO: 'dono' }); ok(r.s === 403 && !MPLOG.length, 'quem não é o dono não consegue usar o cartão durante o teste');
r = await chama(S, { plano: 'mensal', cartao }, 'dono@site.test', { ...base, CARTAO_MODO: 'dono' });
const env1 = MPLOG.find((x) => x.m === 'POST');
ok(r.j.situacao === 'aprovada' && env1.b.status === 'authorized' && env1.b.card_token_id === cartao.token && env1.b.auto_recurring.transaction_amount === 14.9, 'cartão aprovado: assinatura autorizada, com o valor definido no servidor');
ok(env1.h['X-meli-session-id'] === cartao.device && env1.h['X-Device-Session-Id'] === cartao.device, 'a identificação do aparelho vai para o antifraude');
ok(sub('dono@site.test').status === 'authorized' && new Date(sub('dono@site.test').until) > new Date(), 'acesso liberado na hora');
r = await chama(S, { plano: 'anual', email: 'nova@ex.com', mp_email: 'outro@ex.com', cartao }, null, todos);
ok(r.j.situacao === 'aprovada' && r.j.claim && sub('nova@ex.com').status === 'authorized', 'visitante sem login assina e recebe o código de entrada (mesmo sem o Mercado Pago devolver o e-mail)');
ok(MPLOG.filter((x) => x.m === 'POST').pop().b.payer_email === 'nova@ex.com', 'no cartão, o pagador é o e-mail da própria pessoa');
r = await chama(S, { plano: 'anual', email: 'nova@ex.com', cartao }, null, todos); ok(r.s === 409, 'quem já assina não é cobrado de novo');
modo = 'recusa'; r = await chama(S, { plano: 'anual', email: 'rec@ex.com', cartao }, null, todos, '2.2.2.2');
ok(r.j.error === 'recusado' && !sub('rec@ex.com') && !T.sub_claims.some((c) => c.email === 'rec@ex.com'), 'cartão recusado: nenhuma assinatura criada, com erro próprio');
ok(T.events.some((e) => e.kind === 'cobranca_recusada' && /rec@ex\.com/.test(e.detail)), 'a recusa aparece nos avisos do dono');
modo = 'outro'; r = await chama(S, { plano: 'anual', email: 'tok@ex.com', cartao }, null, todos, '2.2.2.3'); ok(r.j.error === 'mp', 'outro erro do Mercado Pago não vira "cartão recusado"');
modo = 'cai'; r = await chama(S, { plano: 'anual', email: 'cai@ex.com', cartao }, null, todos, '2.2.2.4'); ok(r.j.error === 'incerto' && !/nada foi cobrado/i.test(r.j.msg), 'sem resposta: pede para esperar e não afirma que nada foi cobrado');
modo = 'ok'; r = await chama(S, { plano: 'anual', email: 'z@ex.com', cartao: { token: '4111 1111 1111 1111' } }, null, todos, '2.2.2.5'); ok(r.s === 400, 'só aceita token, nunca número de cartão');
ok(!JSON.stringify(T).includes(cartao.token), 'o token do cartão não é guardado no banco');
modo = 'recusa'; let ult; for (let i = 0; i < 6; i++) ult = await chama(S, { plano: 'mensal', email: `t${i}@ex.com`, cartao }, null, todos, '9.9.9.9'); ok(ult.s === 429, 'mais de 5 tentativas por hora na mesma conexão: bloqueado');
ok(!JSON.stringify(T.events.filter((e) => e.kind === 'cartao_tentativa')).match(/9\.9\.9\.9|@/), 'a trava guarda só hash, sem IP nem e-mail'); modo = 'ok';
// assinatura anterior vencida mas ainda autorizada: a nova substitui e a antiga é cancelada
pre.velha = { id: 'velha', status: 'authorized' }; T.subscriptions.push({ email: 'volta@ex.com', user_id: 'id-volta@ex.com', preapproval_id: 'velha', status: 'authorized', until: '2026-01-01T00:00:00Z' });
r = await chama(S, { plano: 'mensal', cartao }, 'volta@ex.com', todos, '3.3.3.3'); ok(r.j.situacao === 'aprovada' && pre.velha.status === 'cancelled' && sub('volta@ex.com').preapproval_id === r.j.id, 'assinar de novo cancela a anterior (sem cobrança dupla)');
r = await chama(S, { plano: 'mensal' }, 'normal@ex.com', todos); ok(r.j.url && pre[r.j.id].status === 'pending', 'sem cartão no pedido, o caminho pelo Mercado Pago continua igual');
// resposta perdida: a assinatura foi criada, mas o site não soube
modo = 'perde'; r = await chama(S, { plano: 'anual', email: 'perdeu@ex.com', cartao }, null, todos, '4.4.4.1'); modo = 'ok'; const orfa = Object.values(pre).pop();
ok(r.j.error === 'incerto' && orfa.status === 'authorized' && !sub('perdeu@ex.com') && T.events.some((e) => e.kind === 'cartao_incerto'), 'resposta perdida: avisa a pessoa e o dono');
r = await chama(S, { plano: 'anual', email: 'perdeu@ex.com', cartao }, null, todos, '4.4.4.1'); ok(r.s === 409 && Object.values(pre).pop() === orfa, 'tentar logo em seguida não cria a segunda assinatura');
const L = await import(F + '/_lib.js'); await L.syncPreapproval(base, orfa.id);
ok(sub('perdeu@ex.com') && sub('perdeu@ex.com').status === 'authorized' && T.cartao_pedidos.find((x) => x.email === 'perdeu@ex.com').status === 'aprovado', 'o aviso do Mercado Pago acha a dona pela referência e libera o acesso');
modo = 'perde'; await chama(S, { plano: 'mensal', email: 'p2@ex.com', cartao }, null, todos, '4.4.4.2'); modo = 'ok'; const o2 = Object.values(pre).pop(); T.cartao_pedidos.find((x) => x.email === 'p2@ex.com').created_at = new Date(Date.now() - 120e3).toISOString();
r = await chama(S, { plano: 'mensal', email: 'p2@ex.com', cartao }, null, todos, '4.4.4.2'); ok(r.j.error === 'assinante' && /já foi aprovada/.test(r.j.msg) && sub('p2@ex.com').status === 'authorized' && Object.values(pre).pop() === o2, 'sem o aviso, a nova tentativa encontra a assinatura que já existe em vez de criar outra');
modo = 'cai'; await chama(S, { plano: 'mensal', email: 'p3@ex.com', cartao }, null, todos, '4.4.4.3'); modo = 'ok'; T.cartao_pedidos.find((x) => x.email === 'p3@ex.com').created_at = new Date(Date.now() - 16 * 60e3).toISOString();
r = await chama(S, { plano: 'mensal', email: 'p3@ex.com', cartao }, null, todos, '4.4.4.3'); ok(r.j.situacao === 'aprovada', 'se nada foi criado, depois de 15 minutos a pessoa pode tentar de novo');
// resposta perdida e, em seguida, o caminho pelo Mercado Pago
modo = 'perde'; await chama(S, { plano: 'anual', email: 'p4@ex.com', cartao }, null, todos, '4.4.4.4'); modo = 'ok'; let n0 = n;
r = await chama(S, { plano: 'anual', email: 'p4@ex.com' }, null, todos); ok(!r.j.url && r.s === 409 && n === n0, 'com um cartão sem resposta, o caminho pelo Mercado Pago também espera');
T.cartao_pedidos.find((x) => x.email === 'p4@ex.com').created_at = new Date(Date.now() - 120e3).toISOString();
r = await chama(S, { plano: 'anual', email: 'p4@ex.com' }, null, todos); ok(!r.j.url && n === n0 && sub('p4@ex.com').status === 'authorized', 'e, achando a assinatura aprovada, libera o acesso em vez de abrir outro pagamento');
// aprovado, mas a leitura seguinte no Mercado Pago falhou: o banco ficou 'pending'
falhaGet = '*'; r = await chama(S, { plano: 'anual', email: 'p5@ex.com', cartao }, null, todos, '4.4.4.5'); ok(r.j.situacao === 'pendente' && sub('p5@ex.com').status === 'pending', '(cenário) aprovada, mas ainda pendente no banco'); n0 = n;
r = await chama(S, { plano: 'anual', email: 'p5@ex.com', cartao }, null, todos, '4.4.4.5'); ok(r.s === 503 && n === n0, 'sem conseguir conferir a anterior, não cria outra');
falhaGet = ''; r = await chama(S, { plano: 'anual', email: 'p5@ex.com', cartao }, null, todos, '4.4.4.5'); ok(r.s === 409 && n === n0 && sub('p5@ex.com').status === 'authorized' && Object.values(pre).pop().status === 'authorized', 'nova tentativa reconhece a aprovada, não cria nem cancela nada');
// banco falha entre anotar o pedido e enviar
falhaDb = 2; n0 = n; r = await chama(S, { plano: 'anual', email: 'p6@ex.com', cartao }, null, todos, '4.4.4.6'); ok(n === n0 && !/db |eq\./.test(r.j.msg) && !T.cartao_pedidos.some((x) => x.email === 'p6@ex.com' && x.status === 'aberto'), 'falha antes do envio: mensagem clara e pedido liberado'); falhaDb = 0;
r = await chama(S, { plano: 'anual', email: 'p6@ex.com', cartao }, null, todos, '4.4.4.6'); ok(r.j.situacao === 'aprovada', 'e a tentativa seguinte funciona');
// duas abas
const antes = n, duas = await Promise.all([1, 2].map(() => chama(S, { plano: 'anual', email: 'abas@ex.com', cartao }, null, todos, '5.5.5.5')));
ok(n === antes + 1 && duas.filter((x) => x.j.situacao === 'aprovada').length === 1, 'duas abas ao mesmo tempo: só uma assinatura');
ok(!!MPLOG.filter((x) => x.m === 'POST').pop().h['X-Idempotency-Key'], 'cada pedido leva chave contra repetição');
modo = 'valor'; r = await chama(S, { plano: 'anual', email: 'valor@ex.com', cartao }, null, todos, '5.5.5.6'); ok(Object.values(pre).pop().status === 'cancelled' && !/nada foi cobrado/i.test(r.j.msg), 'valor diferente do plano: desfaz e não promete o que não sabe');
falhaPut = 'pre' + (n + 1); r = await chama(S, { plano: 'anual', email: 'valor2@ex.com', cartao }, null, todos, '5.5.5.7'); ok(/Não tente de novo/.test(r.j.msg) && T.events.some((e) => e.kind === 'assinatura_divergente'), 'se não conseguir desfazer, avisa a pessoa e o dono'); falhaPut = ''; modo = 'ok'; n0 = n; r = await chama(S, { plano: 'anual', email: 'valor2@ex.com', cartao }, null, todos, '5.5.5.7'); ok(r.s === 409 && n === n0, 'e segura outra tentativa enquanto a errada existir'); modo = 'outro';
r = await chama(S, { plano: 'anual', email: 'cru@ex.com', cartao }, null, todos, '5.5.5.8'); ok(!/card_token|Invalid/.test(r.j.msg), 'nenhum texto técnico do Mercado Pago aparece para a pessoa'); modo = 'ok';
// vencida, mas ainda autorizada, e a pessoa assina de novo pelo Mercado Pago
pre.venc = { id: 'venc', status: 'authorized' }; T.subscriptions.push({ email: 'venc@ex.com', user_id: 'u9', preapproval_id: 'venc', status: 'authorized', until: '2026-01-01T00:00:00Z' });
r = await chama(S, { plano: 'mensal' }, 'venc@ex.com', todos); const nv = Object.values(pre).pop(); ok(r.j.url && pre.venc.status === 'authorized', 'renovação que falhou: abre o checkout novo sem derrubar a antiga antes da hora');
nv.status = 'authorized'; await L.syncPreapproval(todos, nv.id); ok(pre.venc.status === 'cancelled' && sub('venc@ex.com').preapproval_id === nv.id, 'e, paga a nova, a antiga é cancelada (sem cobrança dupla)');
r = await chama(S, { plano: 'mensal', email: 'mpnova@ex.com' }, null, todos); const mn = Object.values(pre).pop(); mn.status = 'authorized'; n0 = n; r = await chama(S, { plano: 'mensal', email: 'mpnova@ex.com' }, null, todos); ok(r.s === 409 && n === n0 && sub('mpnova@ex.com').status === 'authorized', 'pagou no Mercado Pago, o aviso atrasou e tentou de novo: reconhece a paga');
// banco falha ao anotar o checkout aberto
pre.venc3 = { id: 'venc3', status: 'authorized' }; T.subscriptions.push({ email: 'venc3@ex.com', preapproval_id: 'venc3', status: 'authorized', until: '2026-01-01T00:00:00Z' });
falhaPatch = true; r = await chama(S, { plano: 'mensal' }, 'venc3@ex.com', todos); falhaPatch = false; const n3 = Object.values(pre).pop(); n3.status = 'authorized'; await L.syncPreapproval(todos, n3.id); ok(r.j.url && pre.venc3.status === 'cancelled' && sub('venc3@ex.com').preapproval_id === n3.id, 'falha ao anotar o checkout: quem paga ainda recebe o acesso');
pre.venc4 = { id: 'venc4', status: 'authorized' }; T.subscriptions.push({ email: 'venc4@ex.com', preapproval_id: 'venc4', status: 'authorized', until: '2026-01-01T00:00:00Z' });
await chama(S, { plano: 'mensal' }, 'venc4@ex.com', todos); const ab = Object.values(pre).pop(); await chama(S, { plano: 'mensal', cartao }, 'venc4@ex.com', todos, '4.4.4.8'); ok(ab.status === 'cancelled' && pre.venc4.status === 'cancelled', 'pagou com o cartão: a página aberta no Mercado Pago deixa de valer');
// a mesma situação pelo cartão, com falha na leitura logo depois de aprovar
pre.venc2 = { id: 'venc2', status: 'authorized' }; T.subscriptions.push({ email: 'venc2@ex.com', preapproval_id: 'venc2', status: 'authorized', until: '2026-01-01T00:00:00Z' });
falhaGet = '*'; r = await chama(S, { plano: 'mensal', cartao }, 'venc2@ex.com', todos, '4.4.4.7'); falhaGet = ''; n0 = n; ok(r.j.situacao === 'pendente' && sub('venc2@ex.com').preapproval_id === 'venc2', '(cenário) cartão aprovado, banco ainda com a antiga');
r = await chama(S, { plano: 'mensal', cartao }, 'venc2@ex.com', todos, '4.4.4.7'); ok(r.s === 409 && n === n0 && pre.venc2.status === 'cancelled' && sub('venc2@ex.com').preapproval_id !== 'venc2', 'nova tentativa reconhece a aprovada e cancela a antiga, sem criar outra');
// conferência do cartão não é venda
await chama(W, { type: 'payment', data: { id: '77' } }); ok(!(T.payments || []).length, 'a cobrança de conferência do cartão não entra nas vendas do Painel');
// cancelamento
r = await chama(C, { confirmo: true }); ok(r.s === 401, 'cancelar exige login');
r = await chama(C, {}, 'volta@ex.com'); ok(r.s === 400 && sub('volta@ex.com').status === 'authorized', 'cancelar exige confirmação');
r = await chama(C, { confirmo: true }, 'sem@ex.com'); ok(r.s === 409, 'sem assinatura no cartão: nada a cancelar');
const pv = pre[sub('volta@ex.com').preapproval_id]; pv.next_payment_date = new Date(Date.now() + 365 * 864e5).toISOString(); r = await chama(C, { confirmo: true }, 'volta@ex.com');
ok(r.j.ok && pre[sub('volta@ex.com').preapproval_id].status === 'cancelled' && sub('volta@ex.com').status === 'cancelled' && new Date(sub('volta@ex.com').until) > Date.now() + 364 * 864e5 && r.j.until === sub('volta@ex.com').until, 'cancela no Mercado Pago e mantém o período pago, mesmo que o aviso da cobrança não tenha chegado');
pre.a1 = { id: 'a1', status: 'authorized' }; pre.a2 = { id: 'a2', status: 'authorized' }; T.subscriptions.push({ email: 'fund@ex.com', preapproval_id: 'a1', status: 'authorized', until: '2027-06-01T00:00:00Z' }); T.events.push({ kind: 'checkout_migracao', detail: 'fund@ex.com|a2|anual' });
falhaPut = 'a2'; r = await chama(C, { confirmo: true }, 'fund@ex.com'); ok(r.s === 502 && sub('fund@ex.com').status === 'authorized', 'se o Mercado Pago falhar, o site não diz que cancelou');
falhaPut = 'mudo'; r = await chama(C, { confirmo: true }, 'fund@ex.com'); ok(r.s === 502, 'se o Mercado Pago responder sem cancelar de verdade, o site também não diz que cancelou');
falhaPut = ''; r = await chama(C, { confirmo: true }, 'fund@ex.com'); ok(r.j.ok && pre.a1.status === 'cancelled' && pre.a2.status === 'cancelled', 'fundador que já renovou: cancela a atual e a renovação agendada');
pre.b1 = { id: 'b1', status: 'authorized' }; pre.b2 = { id: 'b2', status: 'authorized' }; T.subscriptions.push({ email: 'ana_luz@ex.com', preapproval_id: 'b1', status: 'authorized', until: '2027-06-01T00:00:00Z' }); T.events.push({ kind: 'checkout_migracao', detail: 'ana.luz@ex.com|b2|anual' });
r = await chama(C, { confirmo: true }, 'ana_luz@ex.com'); ok(r.j.ok && pre.b1.status === 'cancelled' && pre.b2.status === 'authorized', 'cancelar nunca alcança a conta de e-mail parecido (ana_luz × ana.luz)');
const SQL = fs.readFileSync(ROOT + 'supabase/etapa21.sql', 'utf8'); ok(/unique index[^;]+where status = 'aberto'/.test(SQL) && /enable row level security/.test(SQL) && /revoke all/.test(SQL), 'tabela dos pedidos: um aberto por e-mail, fechada ao público');
// link de teste, do link ao acesso
const CF = await import(F + '/api/config.js'), CL = await import(F + '/api/claim.js'), cod = 'ab'.repeat(12);
const et = { ...base, CARTAO_MODO: 'dono', CARTAO_TESTE_HASH: await L.sha256Hex(cod) }, cfg = async (c, e = et) => (await (await CF.onRequestGet({ env: e, request: new Request('https://site.test/api/config' + (c ? '?teste=' + c : '')) })).json()).cartao;
T.cartao_pedidos.forEach((x) => { x.created_at = '2026-12-01T00:00:00Z'; });
ok((await cfg('')) === null && (await cfg('cd'.repeat(12))) === null, 'sem o link, ou com código errado, o visitante não vê o cartão');
ok(String((await cfg(cod)).teste) === 'mensal,anual' && (await cfg(cod)).pk, 'com o link, vê o cartão nos dois planos');
ok((await cfg(cod, { ...et, CARTAO_MODO: 'desligado' })) === null && (await cfg(cod, { ...et, CARTAO_TESTE_HASH: 'off' })) === null, 'dá para desligar tudo, ou só o link, por variável');
ok(!(await K.planosDoTeste(et, cod, { ...K.TESTE, ate: '2026-01-01' })).length, 'o link vence');
r = await chama(S, { plano: 'mensal', email: 'semlink@ex.com', cartao, teste: 'cd'.repeat(12) }, null, et, '6.6.6.6'); ok(r.s === 403, 'código errado não paga');
r = await chama(S, { plano: 'mensal', email: 'conv@ex.com', cartao, teste: cod }, null, et, '6.6.6.6'); ok(r.j.situacao === 'aprovada' && r.j.claim && L.subActive(sub('conv@ex.com')), 'com o link, a convidada assina o Mensal e recebe o acesso');
ok(T.events.some((e) => e.kind === 'cartao_assinatura' && /busca achou/.test(e.detail)), 'no teste, fica registrado se a busca do Mercado Pago acha a assinatura');
ok(String((await cfg(cod)).teste) === 'anual', 'depois do Mensal, o link ainda serve para o Anual');
r = await chama(S, { plano: 'mensal', email: 'outra@ex.com', cartao, teste: cod }, null, et, '6.6.6.7'); ok(r.s === 403, 'e não para um segundo Mensal');
r = await chama(S, { plano: 'anual', email: 'outra@ex.com', cartao, teste: cod }, null, et, '6.6.6.7'); ok(r.j.situacao === 'aprovada' && MPLOG.filter((x) => x.p === '/preapproval').pop().b.auto_recurring.transaction_amount === 119.9, 'o Anual também é aprovado, com R$ 119,90');
ok((await cfg(cod)) === null, 'testados os dois planos, o link deixa de valer');
// cartão numa aba e Mercado Pago na outra, ao mesmo tempo
for (const ordem of [[cartao, undefined], [undefined, cartao]]) { const em = `mista${ordem[0] ? 1 : 2}@ex.com`; const x = await Promise.all(ordem.map((c) => chama(S, { plano: 'mensal', email: em, ...(c ? { cartao: c } : {}) }, null, todos, '7.7.7.' + (ordem[0] ? 1 : 2))));
  const vivas = Object.values(pre).filter((p) => p.payer_email !== undefined && MPLOG.some((l) => l.b && l.b.payer_email === em && l.b.external_reference === p.external_reference) && p.status !== 'cancelled'); ok(vivas.length === 1, 'cartão e Mercado Pago ao mesmo tempo: só um segue (' + x.map((y) => y.s) + ')'); }
await chama(S, { plano: 'mensal', email: 'abriu@ex.com' }, null, todos); const link1 = Object.values(pre).pop(); r = await chama(S, { plano: 'mensal', email: 'abriu@ex.com', cartao }, null, todos, '7.7.7.3');
ok(r.j.situacao === 'aprovada' && link1.status === 'cancelled' && sub('abriu@ex.com').preapproval_id === r.j.id, 'quem abriu o Mercado Pago e depois pagou com o cartão: o link antigo é cancelado');
r = await chama(S, { plano: 'mensal', email: 'abriu@ex.com' }, null, todos); ok(r.s === 409 && sub('abriu@ex.com').status === 'authorized', 'assinatura paga nunca vira pendente');
r = await chama(S, { plano: 'mensal', email: 'duas@ex.com' }, null, todos); const r2 = await chama(S, { plano: 'anual', email: 'duas@ex.com' }, null, todos); ok(r.j.url && r2.j.url && !T.cartao_pedidos.some((x) => x.email === 'duas@ex.com' && x.status === 'aberto'), 'pelo Mercado Pago, dá para voltar e trocar de plano sem ficar preso');
r = await chama(C, { confirmo: true }, 'conv@ex.com', et); ok(r.j.ok, 'a convidada cancela normalmente, mesmo com o link já usado');
pre.atras = { id: 'atras', status: 'authorized', next_payment_date: new Date(Date.now() + 9e8).toISOString() }; T.subscriptions.push({ email: 'atras@ex.com', preapproval_id: 'atras', status: 'pending', until: null });
r = await chama(C, { confirmo: true }, 'atras@ex.com'); ok(r.j.ok && pre.atras.status === 'cancelled', 'cancela mesmo com o banco atrasado (aprovada no Mercado Pago, pendente aqui)');
// tela
const A = fs.readFileSync(ROOT + 'public/app.js', 'utf8'), H = fs.readFileSync(ROOT + 'public/index.html', 'utf8');
ok(/body\.teste = TESTE/.test(A) && /'\?teste=' \+ TESTE/.test(A), 'a tela manda o código do link ao carregar e ao pagar');
ok(/id="ckNum"><\/div>/.test(H) && !/<input[^>]+id="ck(Num|Val|Cvv)"/.test(H), 'número, validade e código são campos do Mercado Pago, não do site');
ok(!/body\.(cpf|nome)/.test(A), 'CPF e nome do titular não são enviados ao nosso servidor');
ok(/data-cancelar/.test(A) && /Meu Perfil/.test(fs.readFileSync(ROOT + 'public/termos.html', 'utf8')), 'botão de cancelar no Meu Perfil e nos Termos');
console.log(bad ? `\n${bad} falharam` : '\ntodos ok'); process.exit(bad ? 1 : 0);
