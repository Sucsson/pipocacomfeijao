import { json, getUser, mp, db, upsertSub, getSub, syncPreapproval, notify, subActive, lower, randomToken, sha256Hex, planoValido, isAdminEmail, isFundador, NOME_PLANO, naContaAntiga, renovacaoAutorizada } from '../_lib.js';
import { cartaoPublico, planosDoTeste, buscaAcha, soltaPedido, lerCartao, foiRecusa, semResposta, podeTentar, abrePedido, fechaPedido, autorizadaEsquecida, semTabela } from '../_cartao.js';
import { bindReferral } from '../_creditos.js';
import { linkOrigin, serverEvent } from '../_analitica.js';
import { cleanAttr, validSid } from '../_metricas.js';
// Cria a assinatura no Mercado Pago e devolve o link do checkout.
// Funciona com ou sem login:
//  - logado: usa o e-mail da conta (como antes);
//  - visitante: usa o e-mail digitado na janela de assinatura. A conta é criada depois que o
//    pagamento é aprovado (/api/claim e webhook). Para ligar a compra a este navegador, devolvemos
//    um código de uso único (claim) que fica só no navegador; no banco guardamos apenas o hash dele.
export const onRequestPost = async (ctx) => {
  try { return await handle(ctx); }
  catch (e) { console.log('subscribe crash', String(e && e.stack || e)); return json({ error: 'crash', msg: 'Algo falhou do nosso lado. Tente de novo em instantes.' }); }
};
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/;
const INCERTO = 'O Mercado Pago não respondeu a tempo, e ainda não sabemos se a assinatura foi criada. Não tente de novo agora: se tiver dado certo, o seu acesso é liberado e avisamos por e-mail. Se em 15 minutos nada chegar, pode tentar outra vez.';
const handle = async ({ request, env }) => {
  const user = await getUser(request, env);
  const body = await request.json().catch(() => ({}));
  const email = user ? user.email : lower(body.email);
  if (!user && !EMAIL_RE.test(email)) return json({ error: 'email', msg: 'Digite um e-mail válido.' }, 400);
  // Plano escolhido na tela: 'mensal' (R$ 14,90 por mês) ou 'anual' (R$ 119,90 por ano, cobrado inteiro). Sem plano = mensal.
  const plano = planoValido(body.plano || 'mensal');
  if (!plano) return json({ error: 'plano', msg: 'Escolha o plano mensal ou o anual.' }, 400);
  // Plano de fundador (R$ 9,99): só para quem já pagou esse valor, logado.
  if (plano.restrito && !(user && await isFundador(env, email))) return json({ error: 'plano', msg: 'Este plano é exclusivo dos assinantes fundadores.' }, 403);
  let prev = await getSub(env, email);
  // Quem já tem assinatura no cartão ativa não abre outra (evita cobrança duplicada). Exceção: migração para a conta do CNPJ
  // (a assinatura atual ainda está na conta antiga). A nova só começa a cobrar quando venceria a antiga, que é cancelada sozinha.
  let migra = false;
  if (user && prev && prev.status === 'authorized' && subActive(prev)) {
    migra = await naContaAntiga(env, prev.preapproval_id).catch(() => false);
    if (!migra) return json({ error: 'assinante', msg: 'Você já tem uma assinatura ativa. Para trocar de plano, cancele a atual em Meu Perfil e assine de novo quando ela terminar.' }, 409);
    // Já renovou na conta do CNPJ (aguardando a 1ª cobrança): não abre outra renovação, que cancelaria a que já está feita.
    if (migra && await renovacaoAutorizada(env, email).catch(() => null)) return json({ error: 'renovado', msg: 'Você já renovou sua assinatura na conta nova. A primeira cobrança cai na data em que a antiga renovaria.' }, 409);
  }
  if (plano.restrito && !migra) return json({ error: 'plano', msg: 'O plano de fundador vale para renovar a sua assinatura atual.' }, 403);
  // 1ª cobrança da assinatura nova na migração: no dia em que a antiga cobraria (acesso pago até prev.until, com 3 dias de folga).
  const inicio = migra && prev.until ? new Date(Math.max(Date.now() + 10 * 60e3, new Date(prev.until).getTime() - 3 * 864e5)).toISOString() : null;
  // Visitante digitando um e-mail que já tem assinatura ativa: não mexe na assinatura dessa pessoa.
  if (!user && prev && subActive(prev)) return json({ error: 'ativa', msg: 'Este e-mail já tem uma assinatura ativa. Entre com ele para acessar o acervo.' }, 409);
  if (!user) { // no máximo 5 checkouts por e-mail por hora, sem login
    const since = new Date(Date.now() - 3600e3).toISOString();
    const n = await db(env, `sub_claims?email=eq.${encodeURIComponent(email)}&created_at=gt.${since}&select=token_hash`).catch(() => []);
    if (n && n.length >= 5) return json({ error: 'limite', msg: 'Muitas tentativas com este e-mail. Tente de novo daqui a pouco.' }, 429);
  }
  // Cartão digitado no site (01/01/2027): vem só o token de uso único do Mercado Pago. A assinatura já nasce autorizada, sem login lá.
  let teste = false, viaLink = false;
  const cartao = body.cartao ? lerCartao(body.cartao) : null;
  if (body.cartao) {
    const lib = cartaoPublico(env, user, await planosDoTeste(env, body.teste));
    viaLink = !!(lib && lib.teste); teste = viaLink || isAdminEmail(email, env);
    if (!lib || (lib.teste && !lib.teste.includes(plano.id)) || migra || plano.restrito) return json({ error: 'cartao_off', msg: body.teste ? 'Este link de teste não vale mais para este plano. Não pague por outro caminho: avise quem te mandou.' : 'O pagamento com o cartão aqui no site não está disponível agora. Use o Mercado Pago.' }, 403);
    if (!cartao) return json({ error: 'cartao', msg: 'Confira os dados do cartão.' }, 400);
    const v = await podeTentar(env, request, email).catch(() => 'site');
    if (v !== 'ok') return json({ error: 'limite', msg: v === 'pessoa' ? 'Muitas tentativas seguidas. Tente de novo daqui a uma hora ou pague pela sua conta do Mercado Pago.' : 'O pagamento com o cartão aqui no site está indisponível por alguns minutos. Você pode pagar pela sua conta do Mercado Pago.' }, 429);
  }
  // Antes de criar (ou cancelar) qualquer coisa: a assinatura que o banco ainda dá como pendente já foi aprovada? Há pedido de cartão sem resposta?
  const jaTem = async (id) => { const s = id ? await syncPreapproval(env, id, { email }).catch(() => null) : null; return json({ error: 'assinante', msg: s ? 'Sua assinatura já foi aprovada! Não criamos outra. Entre com o seu e-mail para usar o acervo.' : 'Seu pagamento anterior foi aprovado, e estamos liberando o acesso. Não criamos outra assinatura: avisamos por e-mail.' }, 409); };
  const ANDAMENTO = { error: 'andamento', msg: 'Já existe um pagamento em andamento para este e-mail. Espere alguns minutos antes de tentar de novo: se ele for aprovado, avisamos por e-mail.' };
  // O Mercado Pago só deixa pagar se a pessoa estiver logada lá com o mesmo e-mail do payer_email.
  // Por isso aceitamos o e-mail da conta do MP à parte; o acesso ao acervo continua no `email`
  // (a ligação é feita pelo id da assinatura no banco, não pelo e-mail do pagador).
  const mpRaw = lower(body.mp_email || '');
  if (mpRaw && !EMAIL_RE.test(mpRaw)) return json({ error: 'email', msg: 'Confira o e-mail da sua conta do Mercado Pago.' }, 400);
  // Uma vez só por e-mail, nos DOIS caminhos (cartão e Mercado Pago): quem chega junto espera. O pedido vira o external_reference, então a
  // assinatura sempre acha a dona. No Mercado Pago, a vez é solta assim que o checkout abre; no cartão, quando se sabe o resultado.
  const FALHOU = { error: 'assinante', msg: 'Algo falhou do nosso lado antes do pagamento, e nada foi enviado ao Mercado Pago. Tente de novo em instantes.' };
  let pedido = '', criada = false;
  if (!migra) {
    const a = await abrePedido(env, email, plano.id, viaLink).catch((e) => { console.log('pedido', String(e.message || e).slice(0, 200)); return !cartao && semTabela(e) ? { ref: '' } : { falhou: true }; });
    if (a.falhou) return json(FALHOU, 503);
    if (a.aprovada) return jaTem(a.aprovada);
    if (a.espere) return json(cartao ? ANDAMENTO : { ...ANDAMENTO, error: 'assinante' }, 409);
    pedido = a.ref;
    // Com a vez garantida, confere tudo de novo: outra aba pode ter acabado de assinar.
    const solta = () => (pedido ? soltaPedido(env, pedido).catch(() => {}) : null);
    try {
      prev = await getSub(env, email);
      if (prev && subActive(prev) && (prev.status === 'authorized' || (!user && prev.status === 'manual'))) { await solta(); return json({ error: 'assinante', msg: 'Este e-mail já tem uma assinatura ativa. Nenhuma outra foi criada.' }, 409); }
      const ja = await autorizadaEsquecida(env, email, prev); if (ja) { await solta(); return jaTem(ja); }
    } catch (e) { await solta(); return json(FALHOU, 503); }
  }
  const payerEmail = (!cartao && mpRaw) || email;
  const site = (env.SITE_URL || new URL(request.url).origin).replace(/\/$/, '');
  try {
    // O Mercado Pago às vezes recusa o pedido com "invalid or disallowed content".
    // Tentamos variações seguras (endereço de retorno) até uma passar.
    // Referência opaca (sem e-mail): o Mercado Pago costuma recusar e-mail nesse campo com
    // "invalid or disallowed content". O webhook acha o e-mail pelo id da assinatura no banco.
    const ref = pedido || (user ? user.id : crypto.randomUUID());
    const base = (back, ext = ref) => ({
      reason: plano.id === 'anual' ? 'Acervo Completo Anual - Pipoca com Feijão' : plano.id === 'fundador' ? 'Acervo Completo Fundador - Pipoca com Feijão' : 'Acervo Completo Mensal - Pipoca com Feijão',
      external_reference: ext,
      payer_email: payerEmail,
      back_url: back,
      ...(cartao ? { status: 'authorized', card_token_id: cartao.token } : { status: 'pending' }),
      // mensal: 14,90 a cada 1 mês · anual: 119,90 a cada 12 meses (cobrado de uma vez, renova todo ano)
      auto_recurring: { frequency: plano.meses, frequency_type: 'months', transaction_amount: plano.valor, currency_id: 'BRL', ...(inicio ? { start_date: inicio } : {}) },
    });
    const alt = env.PAGES_URL || 'https://filmesforadacaixa.pages.dev';
    const tries = [base(`${site}/?assinatura=ok`), base(`${site}/`), base(`${alt}/?assinatura=ok`)];
    let p = null, lastErr = null;
    for (let i = 0; i < tries.length && !p; i++) {
      try { p = await mp(env, '/preapproval', { method: 'POST', body: tries[i], headers: cartao ? { 'X-Idempotency-Key': `${pedido}-${i}`, ...(cartao.device ? { 'X-meli-session-id': cartao.device, 'X-Device-Session-Id': cartao.device } : {}) } : {} }); }
      catch (e) { lastErr = e; console.log('preapproval tentativa', i + 1, String(e.message || e).slice(0, 300)); if (!/disallowed content/i.test(String(e.message))) break; }
    }
    if (!p) throw lastErr;
    criada = true; // daqui em diante o pedido nunca é apagado: é por ele que a assinatura acha a dona
    // Conferência: o Mercado Pago tem de ter gravado exatamente o valor e a frequência do plano (o que aparece é o que se cobra).
    const ar = p.auto_recurring || {};
    if (ar.transaction_amount != null && (Math.abs(Number(ar.transaction_amount) - plano.valor) > 0.001 || Number(ar.frequency || plano.meses) !== plano.meses)) {
      const desfez = await mp(env, `/preapproval/${p.id}`, { method: 'PUT', body: { status: 'cancelled' } }).then(() => true, () => false);
      // Não deu para desfazer: no cartão, o pedido continua aberto (com o id) e segura outra tentativa até a equipe resolver.
      if (cartao) await fechaPedido(env, pedido, desfez ? 'erro' : 'aberto', p.id).catch(() => {});
      if (!desfez) await notify(env, 'assinatura_divergente', 'Assinatura com valor errado: cancele no Mercado Pago', [`A assinatura ${p.id} (${email}) saiu com valor diferente do plano e o site não conseguiu cancelar. Cancele no Mercado Pago.`], 'erro').catch(() => {});
      console.log('preapproval divergente', JSON.stringify(ar).slice(0, 200));
      return json({ error: 'mp', msg: desfez ? 'O Mercado Pago não confirmou o valor do plano, e desfizemos a assinatura. Tente de novo em instantes.' : 'Algo saiu errado com o valor do plano. Já avisamos a equipe, que vai resolver e falar com você por e-mail. Não tente de novo agora.' });
    }
    // Checkout anterior desta pessoa que ficou aberto (não pago): cancela, para ela não acabar pagando dois.
    if (prev && prev.preapproval_id && prev.preapproval_id !== p.id && prev.status === 'pending') {
      await mp(env, `/preapproval/${prev.preapproval_id}`, { method: 'PUT', body: { status: 'cancelled' } }).catch((e) => console.log('cancelar checkout antigo', String(e.message || e).slice(0, 160)));
    }
    if (migra) {
      // Migração: a assinatura registrada continua sendo a atual (conta antiga) até a nova ser paga. Só garantimos o user_id
      // (a nova assinatura é ligada à pessoa por ele) e guardamos o id do checkout para cancelar os anteriores não pagos.
      await db(env, `subscriptions?email=eq.${encodeURIComponent(email)}`, { method: 'PATCH', body: { user_id: user.id } }).catch(() => {});
      const ant = await db(env, `events?kind=eq.checkout_migracao&detail=like.${encodeURIComponent(email + '|*')}&select=detail`).catch(() => []);
      for (const e of (ant || []).filter((x) => String(x.detail || '').split('|')[0] === email)) { const id = String(e.detail).split('|')[1]; if (!id || id === p.id) continue; const q = await mp(env, `/preapproval/${encodeURIComponent(id)}`).catch(() => null); if (q && q.status === 'pending') await mp(env, `/preapproval/${encodeURIComponent(id)}`, { method: 'PUT', body: { status: 'cancelled' } }).catch(() => {}); }
      await db(env, 'events', { method: 'POST', body: [{ kind: 'checkout_migracao', level: 'info', detail: email + '|' + p.id + '|' + plano.id }] }).catch(() => {});
    } else if (!(pedido && prev && prev.status === 'authorized')) // anterior ainda autorizada (ex.: renovação que falhou): só sai no syncPreapproval, quando a nova for paga, e aí é cancelada
    await upsertSub(env, {
      email,
      user_id: user ? user.id : prev ? prev.user_id : null,
      preapproval_id: p.id,
      status: prev && prev.status === 'authorized' ? prev.status : 'pending',
      until: prev ? prev.until : null,
    }, { prev, source: 'checkout', reason: 'checkout aberto no Mercado Pago' });
    // Fase 2 do painel: "checkout iniciado" (gravado aqui, no servidor, só quando o Mercado Pago abriu de verdade)
    // e a origem da 1ª visita ligada a este e-mail (vale também para quem assina sem conta).
    if (validSid(body.sid)) {
      const attr = cleanAttr(body.a, body.sid, body.src);
      await Promise.all([
        serverEvent(env, { sid: body.sid, kind: 'checkout', step: user ? 1 : 0, src: body.src, dev: attr && attr.dev }),
        isAdminEmail(email, env) ? null : linkOrigin(env, email, body.sid, attr, 'assinatura'),
      ]);
    }
    // Veio pelo link de um amigo (?ref=): registra a indicação (só vale para quem nunca assinou).
    if (body.ref && !(prev && (prev.until || prev.status === 'authorized'))) await bindReferral(env, email, String(body.ref).toLowerCase(), user ? user.created_at : null).catch(() => {});
    let claim = null;
    if (!user) {
      claim = randomToken();
      await db(env, 'sub_claims', { method: 'POST', body: [{ token_hash: await sha256Hex(claim), email, preapproval_id: p.id, marketing: body.marketing === true }] });
    }
    if (cartao) {
      await fechaPedido(env, pedido, 'aprovado', p.id).catch(() => {});
      // Páginas do Mercado Pago que esta pessoa deixou abertas sem pagar: fecha, para ela não pagar duas vezes.
      const abertas = (await db(env, `cartao_pedidos?email=eq.${encodeURIComponent(email)}&status=eq.checkout&select=preapproval_id&limit=10`).catch(() => [])) || [];
      for (const { preapproval_id: id } of abertas) if (id && id !== p.id) try { const q = await mp(env, `/preapproval/${encodeURIComponent(id)}`); if (q && q.status === 'pending') await mp(env, `/preapproval/${encodeURIComponent(id)}`, { method: 'PUT', body: { status: 'cancelled' } }); } catch (e) { console.log('fechar checkout', String(e.message || e).slice(0, 160)); }
      // Guarda a resposta do Mercado Pago (sem dados da pessoa) para conferir a 1ª cobrança.
      await db(env, 'events', { method: 'POST', body: [{ kind: 'cartao_assinatura', level: 'info', detail: [p.id, p.status, 'prox ' + (p.next_payment_date || '-'), 'cobradas ' + ((p.summarized && p.summarized.charged_quantity) ?? '-'), cartao.device ? 'com aparelho' : 'sem aparelho', ...(teste ? [await buscaAcha(env, email, pedido)] : [])].join(' | ') }] }).catch(() => {});
      const s = p.status === 'authorized' ? await syncPreapproval(env, p.id, { email }).catch((e) => { console.log('cartao sync', String(e.message || e).slice(0, 200)); return null; }) : null;
      return json({ situacao: s && s.status === 'authorized' ? 'aprovada' : 'pendente', id: p.id, plano: plano.id, valor: plano.valor, ...(claim ? { claim } : {}) });
    }
    if (pedido) await fechaPedido(env, pedido, 'checkout', p.id).catch(() => fechaPedido(env, pedido, 'checkout', p.id)).catch((e) => console.log('pedido checkout', String(e.message || e).slice(0, 160)));
    return json({ url: p.init_point, id: p.id, plano: plano.id, valor: plano.valor, ...(inicio ? { inicio } : {}), ...(claim ? { claim } : {}) });
  } catch (e) {
    const detail = String(e.message || e);
    let msg = ''; try { const j = JSON.parse(detail.slice(detail.indexOf('{'))); msg = j.message || j.error || ''; } catch (_) {}
    if (!msg) msg = detail.slice(0, 160);
    console.log('subscribe error', detail);
    if (cartao && foiRecusa(e)) {
      await fechaPedido(env, pedido, 'recusado').catch(() => {});
      await notify(env, 'cobranca_recusada', `Cartão recusado no site: ${email}`, [`O cartão de ${email} não passou na conferência do Mercado Pago (plano ${NOME_PLANO[plano.id]}, R$ ${plano.valor.toFixed(2).replace('.', ',')}). A assinatura não foi criada e o Mercado Pago não tenta de novo sozinho: a pessoa viu na tela como tentar outra vez.`]).catch(() => {});
      return json({ error: 'recusado' }, 402);
    }
    if (cartao && semResposta(e)) { // o pedido continua aberto: segura outra tentativa até o aviso do Mercado Pago ou a busca resolver
      await notify(env, 'cartao_incerto', 'Pagamento no site sem resposta do Mercado Pago', [`${email} tentou assinar (plano ${NOME_PLANO[plano.id]}) e o Mercado Pago não respondeu. Confira lá se a assinatura foi criada.`], 'erro').catch(() => {});
      return json({ error: 'incerto', msg: INCERTO }, 502);
    }
    if (cartao) { await fechaPedido(env, pedido, 'erro').catch(() => {}); return json({ error: 'mp', msg: 'O Mercado Pago não aceitou o pedido, e a assinatura não foi criada. Confira os dados do cartão e tente de novo.' }, 502); }
    return json({ error: 'mp', msg });
  } finally { if (!cartao && pedido && !criada) await soltaPedido(env, pedido).catch(() => {}); }
};
