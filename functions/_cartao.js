import { db, mp, isAdmin, sha256Hex, lower } from './_lib.js';
// Cartão digitado no próprio site (01/01/2027, André). Os campos do cartão são do Mercado Pago (Secure Fields, em iframes dele):
// número, validade e código nunca passam pelo nosso servidor; aqui só chega o "token" de uso único. O CPF e o nome também vão
// do navegador direto para o Mercado Pago. Evita o login no Mercado Pago e o erro "Seu e-mail não corresponde ao da assinatura".
// PUBLIC_KEY: a chave PÚBLICA da conta do CNPJ (não é segredo). Vazia = recurso desligado e tudo segue como antes.
export const PUBLIC_KEY = 'APP_USR-2d43d467-941c-4990-9ab6-f3aa7809a542';
// 'dono' = só o dono vê (teste com cartão real) · 'todos' = no ar para todo mundo.
export const MODO = 'dono';
// Link de teste (?teste=código): uma pessoa de confiança assina com o e-mail e o cartão dela, sem entrar na conta do dono.
// Aqui fica só o hash do código. Vence sozinho. Para desligar antes, apague o hash.
export const TESTE = { desde: '2027-01-01T22:00:00-03:00', hash: '69542b4f5ff9537fd32586b0353c7dc5fc74f2ff2ca20f4db00d9b47093395c9', ate: '2027-01-08T23:59:59-03:00' };

const chave = (env) => (modo(env) === 'desligado' ? '' : String(env.MP_PUBLIC_KEY || PUBLIC_KEY).trim());
const modo = (env) => String(env.CARTAO_MODO || MODO).trim();
export const cartaoLiberado = (env, user) => !!chave(env) && (modo(env) === 'todos' || isAdmin(user, env));
// Vale para UMA assinatura aprovada pelo link, só no plano Mensal. Desliga também pelo Cloudflare: CARTAO_MODO=desligado (tudo) ou CARTAO_TESTE_HASH=off.
export async function testeValido(env, c, T = TESTE) {
  const hash = String(env.CARTAO_TESTE_HASH || T.hash);
  if (!/^[a-f0-9]{64}$/.test(hash) || !(Date.now() < Date.parse(T.ate)) || !/^[a-f0-9]{24}$/.test(String(c || '')) || (await sha256Hex(String(c))) !== hash) return false;
  const usados = await db(env, `cartao_pedidos?status=eq.aprovado&created_at=gt.${encodeURIComponent(new Date(T.desde).toISOString())}&select=ref&limit=1`).catch(() => null);
  return !!usados && !usados.length; // sem conseguir conferir, não libera
}
// O que o navegador precisa para mostrar o formulário (null = não mostra).
export const cartaoPublico = (env, user, teste = false) => (cartaoLiberado(env, user) || (teste && chave(env)) ? { pk: chave(env), ...(cartaoLiberado(env, user) ? {} : { teste: true }) } : null);

const TOKEN = /^[A-Za-z0-9]{16,80}$/, DEVICE = /^[\w.+/=:|-]{8,1000}$/;
// Confere o que veio do navegador. Devolve { token, device } ou null.
export function lerCartao(c) {
  if (!c || typeof c !== 'object' || !TOKEN.test(String(c.token || ''))) return null;
  return { token: String(c.token), device: DEVICE.test(String(c.device || '')) ? String(c.device) : '' };
}
// O Mercado Pago recusou o cartão (e não outro erro qualquer)? O /preapproval costuma devolver só "CC_VAL_433".
export const foiRecusa = (e) => /: 4\d\d /.test(String(e && e.message || e)) && /CC_VAL_433|cc_rejected_|card validation has failed|"code":\s*"rejected"/i.test(String(e && e.message || e));
// Erro 4xx: o Mercado Pago respondeu e não criou nada. Sem resposta, 5xx, 408 ou 409 (pedido repetido): não dá para afirmar.
export const semResposta = (e) => !/^mp \w+ \S+: 4(?!08|09)\d\d /.test(String(e && e.message || e));

// Trava contra teste de cartões roubados: no máximo 5 tentativas por hora por conexão e por e-mail, e 40 no site todo.
// Guarda só o hash (nem IP nem e-mail aparecem). Sem conseguir conferir, não deixa passar.
export async function podeTentar(env, request, email) {
  const sal = String(env.SUPABASE_SERVICE_KEY || '').slice(-24);
  const ip = request.headers.get('cf-connecting-ip') || 'sem-ip';
  const [a, b] = (await Promise.all([sha256Hex(sal + '|ip|' + ip), sha256Hex(sal + '|em|' + lower(email))])).map((h) => h.slice(0, 24));
  await db(env, 'events', { method: 'POST', body: [{ kind: 'cartao_tentativa', level: 'info', detail: `${a}|${b}` }] });
  const desde = new Date(Date.now() - 3600e3).toISOString();
  const L = (await db(env, `events?kind=eq.cartao_tentativa&created_at=gt.${desde}&select=detail&limit=200`)) || [];
  const n = (i, h) => L.filter((r) => String(r.detail).split('|')[i] === h).length;
  if (n(0, a) > 5 || n(1, b) > 5) return 'pessoa';
  return L.length > 40 ? 'site' : 'ok';
}
// Cobrança de conferência do cartão (valor simbólico, devolvido pelo Mercado Pago na hora): não é venda, fica fora do Painel.
export const ehConferencia = (p) => !!p && (p.operation_type === 'card_validation' || /AUTOMATIC_PAYMENTS_VALIDATION/i.test(String(p.description || '')));

// ---------- pedido anotado antes de chamar o Mercado Pago (supabase/etapa21.sql) ----------
// Um pedido 'aberto' por e-mail (índice único no banco): duas abas não criam duas assinaturas. Sem resposta do Mercado Pago, o pedido
// continua aberto e segura novas tentativas até o aviso dele chegar (syncPreapproval acha a pessoa pelo ref) ou a busca resolver.
const ESPERA_MIN = 15;
export const fechaPedido = (env, ref, status, preapproval_id) => db(env, `cartao_pedidos?ref=eq.${encodeURIComponent(ref)}`, { method: 'PATCH', body: { status, ...(preapproval_id ? { preapproval_id } : {}) } });
// Há pedido aberto deste e-mail? Devolve null (não há, ou ficou resolvido), { aprovada: id } (tinha dado certo) ou { espere: true }.
export async function resolvePedido(env, email) {
  const velho = ((await db(env, `cartao_pedidos?email=eq.${encodeURIComponent(lower(email))}&status=eq.aberto&select=*&limit=1`)) || [])[0];
  if (!velho) return null;
  const idade = Date.now() - new Date(velho.created_at).getTime();
  if (idade < 60e3) return { espere: true }; // o outro pedido ainda está em andamento
  const r = await mp(env, `/preapproval/search?payer_email=${encodeURIComponent(lower(email))}&limit=100`);
  const achada = ((r && r.results) || []).find((p) => p.external_reference === velho.ref);
  if (achada && achada.status === 'authorized') return { aprovada: achada.id };
  if (!achada && idade < ESPERA_MIN * 60e3) return { espere: true };
  await fechaPedido(env, velho.ref, 'sem_resposta', achada && achada.id);
  return null;
}
// Anota o pedido. Devolve { ref } (pode seguir) ou o que resolvePedido disser.
export async function abrePedido(env, email, plano) {
  // Faxina: pedidos resolvidos saem em 90 dias; os códigos da trava, em 2 dias.
  const antes = (d) => new Date(Date.now() - d * 864e5).toISOString();
  await Promise.all([`cartao_pedidos?status=neq.aberto&created_at=lt.${antes(90)}`, `events?kind=eq.cartao_tentativa&created_at=lt.${antes(2)}`].map((p) => db(env, p, { method: 'DELETE' }).catch(() => {})));
  const novo = async () => { const ref = crypto.randomUUID(); await db(env, 'cartao_pedidos', { method: 'POST', body: [{ ref, email: lower(email), plano }] }); return { ref }; };
  try { return await novo(); } catch (e) { if (!/: 409 |23505/.test(String(e.message || e))) throw e; }
  return (await resolvePedido(env, email)) || novo();
}
// Situação real, no Mercado Pago, da última assinatura que o banco ainda dá como 'pending' (o aviso dele pode não ter chegado).
export async function pendenteAutorizada(env, sub) {
  if (!sub || sub.status !== 'pending' || !sub.preapproval_id) return false;
  try { const p = await mp(env, `/preapproval/${encodeURIComponent(sub.preapproval_id)}`); return !!p && p.status === 'authorized'; }
  catch (e) { if (/: 4(00|01|03|04) /.test(String(e.message || e))) return false; throw e; } // não existe (mais): segue
}
