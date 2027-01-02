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
// Vale para UMA assinatura aprovada de CADA plano (um Mensal e um Anual). Devolve os planos que ainda dá para testar ([] = link inválido,
// vencido ou já usado). Desliga também pelo Cloudflare: CARTAO_MODO=desligado (tudo) ou CARTAO_TESTE_HASH=off (só o link).
export async function planosDoTeste(env, c, T = TESTE) {
  const hash = String(env.CARTAO_TESTE_HASH || T.hash);
  if (!/^[a-f0-9]{64}$/.test(hash) || !(Date.now() < Date.parse(T.ate)) || !/^[a-f0-9]{24}$/.test(String(c || '')) || (await sha256Hex(String(c))) !== hash) return [];
  const usados = await db(env, `cartao_pedidos?teste=is.true&status=eq.aprovado&created_at=gt.${encodeURIComponent(new Date(T.desde).toISOString())}&select=plano&limit=50`).catch(() => null);
  return usados ? ['mensal', 'anual'].filter((p) => !usados.some((u) => u.plano === p)) : []; // sem conseguir conferir, não libera
}
// O que o navegador precisa para mostrar o formulário (null = não mostra).
export const cartaoPublico = (env, user, planos = []) => (cartaoLiberado(env, user) ? { pk: chave(env) } : planos.length && chave(env) ? { pk: chave(env), teste: planos } : null);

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

export const semTabela = (e) => /42P01|42703|PGRST20[45]|: 404 /.test(String(e.message || e)); // etapa21.sql ainda não rodou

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
  // Com o id anotado, pergunta direto; sem ele (resposta perdida), procura pela referência.
  const achada = velho.preapproval_id ? await mp(env, `/preapproval/${encodeURIComponent(velho.preapproval_id)}`)
    : (((await mp(env, `/preapproval/search?payer_email=${encodeURIComponent(lower(email))}&limit=100`)) || {}).results || []).find((p) => p.external_reference === velho.ref);
  if (achada && achada.status === 'authorized') { await fechaPedido(env, velho.ref, 'aprovado', achada.id).catch(() => {}); return { aprovada: achada.id }; }
  if (!achada && idade < ESPERA_MIN * 60e3) return { espere: true };
  await fechaPedido(env, velho.ref, 'sem_resposta', achada && achada.id);
  return null;
}
// Anota o pedido. Devolve { ref } (pode seguir) ou o que resolvePedido disser.
export async function abrePedido(env, email, plano, teste = false) {
  // Faxina: pedidos resolvidos saem em 90 dias; os códigos da trava, em 2 dias.
  const antes = (d) => new Date(Date.now() - d * 864e5).toISOString();
  await Promise.all([`cartao_pedidos?status=neq.aberto&created_at=lt.${antes(90)}`, `events?kind=eq.cartao_tentativa&created_at=lt.${antes(2)}`].map((p) => db(env, p, { method: 'DELETE' }).catch(() => {})));
  const novo = async () => { const ref = crypto.randomUUID(); await db(env, 'cartao_pedidos', { method: 'POST', body: [{ ref, email: lower(email), plano, teste }] }); return { ref }; };
  try { return await novo(); } catch (e) { if (!/: 409 |23505/.test(String(e.message || e))) throw e; }
  return (await resolvePedido(env, email)) || novo();
}
// Esta pessoa já tem uma assinatura aprovada no Mercado Pago que o banco ainda não sabe? (o aviso dele atrasou, ou a leitura falhou)
// Olha a que o banco dá como 'pending' e os últimos pedidos anotados. Devolve o id dela ou null. Falha de rede: erro (quem chama não segue).
export async function autorizadaEsquecida(env, email, sub) {
  const ids = sub && sub.status === 'pending' && sub.preapproval_id ? [sub.preapproval_id] : [];
  const peds = await db(env, `cartao_pedidos?email=eq.${encodeURIComponent(lower(email))}&status=in.(aprovado,checkout)&select=preapproval_id&order=created_at.desc&limit=5`).catch((e) => { if (semTabela(e)) return []; throw e; });
  for (const p of peds || []) if (p.preapproval_id && !(sub && sub.status !== 'pending' && sub.preapproval_id === p.preapproval_id)) ids.push(p.preapproval_id);
  for (const id of new Set(ids)) {
    try { const p = await mp(env, `/preapproval/${encodeURIComponent(id)}`); if (p && p.status === 'authorized') return id; }
    catch (e) { if (!/: 4(00|01|03|04) /.test(String(e.message || e))) throw e; } // não existe (mais): segue
  }
  return null;
}
// A busca por e-mail do Mercado Pago encontra a assinatura que acabou de nascer? (só no teste, para validar a proteção contra resposta perdida)
export const buscaAcha = (env, email, ref) => mp(env, `/preapproval/search?payer_email=${encodeURIComponent(lower(email))}&limit=100`).then((r) => (((r && r.results) || []).some((p) => p.external_reference === ref) ? 'busca achou' : 'busca NÃO achou'), () => 'busca falhou');
// Libera a vez sem deixar rastro (nada chegou a ser criado)
export const soltaPedido = (env, ref) => db(env, `cartao_pedidos?ref=eq.${encodeURIComponent(ref)}`, { method: 'DELETE' });
