import { cartaoPublico } from '../_cartao.js';
import { nomeDaConta } from '../_nome.js';
import { linhaPromo, estadoPromo } from '../_promo.js';
import { promoCard } from './curador.js';
import { REWARDS, checkRewards } from '../_creditos.js';
import { pontosDe, RANK_KINDS } from '../_comunidade.js';
import { db, json, getUser, getSub, subActive, isAdmin, pickStatus, migracaoMP, naContaAntiga, isFundador, renovacaoAutorizada } from '../_lib.js';
export const onRequestGet = async ({ request, env }) => {
  const user = await getUser(request, env);
  if (!user) return json({ loggedIn: false });
  const sub = await getSub(env, user.email);
  // 30/12/2026 (André): recompensas já liberadas (ex.: 1ª resenha depois de 24 h no ar) entram na visita, sem precisar abrir a Carteira.
  // Antes de montar a resposta, para os pontos ao lado do nome já virem certos. Cada recompensa tem chave única: não paga duas vezes.
  if (!isAdmin(user, env) && subActive(sub)) await checkRewards(env, user.email).catch(() => {});
  return json({
    loggedIn: true,
    email: user.email,
    // Nome de usuário (10/12/2026): usado em todo o site; sem nome, o site pede para escolher. Veja _nome.js.
    ...(await nomeDaConta(env, user.email).catch(() => ({ nick: null, regras: false }))),
    admin: isAdmin(user, env),
    cartao: cartaoPublico(env, user), // cartão no site (01/01/2027)
    // 30/12/2026: respostas do Fale conosco ainda não lidas (número no botão)
    ...(isAdmin(user, env) || subActive(sub) ? { fale: ((await db(env, `contact_messages?email=eq.${encodeURIComponent(user.email.toLowerCase())}&de=eq.equipe&lida_at=is.null&select=id&limit=50`).catch(() => [])) || []).length } : {}),
    active: isAdmin(user, env) || subActive(sub),
    until: sub ? sub.until : null,
    status: sub ? sub.status : null,
    // 30/12/2026 (André): créditos que entraram e a pessoa ainda não viu (aviso e número na Carteira; abrir a Carteira marca como vistos)
    ...(!isAdmin(user, env) && subActive(sub) ? { novosCred: ((await db(env, `credit_ledger?email=eq.${encodeURIComponent(user.email.toLowerCase())}&seen=eq.false&delta=gt.0&select=delta,kind,note&order=created_at.desc&limit=20`).catch(() => [])) || []).filter((r) => r.kind !== 'estorno').map((r) => ({ v: r.delta, k: r.kind, n: r.note || '' })) } : {}),
    // Contagem central das 3 indicações grátis (trilha + chat) e saldos comprados antes.
    picks: await pickStatus(env, user.email),
    // 11/12/2026 (André): pontos conquistados participando (resenhas, HYPAR, amigos indicados, Desafio do Mês), ao lado do nome.
    pontos: pontosDe(await db(env, `credit_ledger?email=eq.${encodeURIComponent(user.email.toLowerCase())}&kind=in.(${RANK_KINDS.join(',')})&select=kind,delta&limit=5000`).catch(() => [])),
    // 12/12/2026: crédito promocional de recuperação (conta grátis, 5 dias depois da Maratona). Assinante e dono não veem.
    // 13/12/2026 (André): anualAte = até quando o Anual ainda dá o bônus (24 h depois de completar a Maratona)
    ...(!isAdmin(user, env) && !subActive(sub) ? await (async () => { const row = await linhaPromo(env, user.email), p = estadoPromo(row), ate = row && row.maratona_at ? new Date(row.maratona_at).getTime() + REWARDS.ANUAL_H * 3600e3 : 0; return { ...(p ? { promo: p.usado ? { usado: p.usado, film: promoCard(p.usado) } : p } : {}), ...(ate > Date.now() ? { anualAte: new Date(ate).toISOString() } : {}) }; })().catch(() => ({})) : {}),
    // Migração para a conta do CNPJ: assinatura ativa que ainda está na conta antiga → o site pede para renovar (sem cobrar agora).
    ...(migracaoMP(env) && sub && sub.status === 'authorized' && subActive(sub) && !isAdmin(user, env) && await naContaAntiga(env, sub.preapproval_id).catch(() => false)
      && !(await renovacaoAutorizada(env, user.email).catch(() => null))
      ? { migrar: { fundador: await isFundador(env, user.email), ate: sub.until } } : {}),
  });
};
