// 12/12/2026 (André, docs/monetizacao-recuperacao.md): crédito promocional de recuperação de conversão.
// A conta grátis NÃO tem crédito mensal nem compra de créditos. A única exceção é este bônus pontual:
//   - para quem completou a Maratona (resgatou o 3º ingresso) e, 5 dias completos depois, ainda não assinou;
//   - 1 crédito para UM sorteio personalizado (o mesmo "Sortear pelo meu gosto" do assinante, a partir do Perfil
//     Cinematográfico construído pelas escolhas da Maratona), válido por 7 dias depois de concedido;
//   - uma vez por pessoa, nunca recorrente, não acumula, não vira dinheiro. Fica separado dos créditos do chat
//     (tabela promo_credits, supabase/etapa19.sql), não aparece na carteira.
// O e-mail que avisa só vai para quem aceitou receber e-mails (mesma regra dos e-mails da trilha) e não saiu da lista;
// quem não aceitou recebe o crédito do mesmo jeito e o vê ao entrar no site.
// Sem agendador no Cloudflare Pages: a rodada é puxada pelas visitas (/api/track) e pelo Painel, no máximo a cada 20 min.
import { db, lower, isAdminEmail, getSub, subActive, hmacHex } from './_lib.js';
import { contas, enviar, layoutEmail, hashEmail, linkSair, chaveSair } from './_recupera.js';

export const PROMO = {
  ativo: false, // 28/12/2026: sai junto com a Maratona da conta grátis (decisão de 20/12)
                     //       // false = para de conceder (quem já ganhou continua podendo usar até vencer)
  dias: 5,            // dias completos depois da Maratona, sem assinar
  validade: 7,        // dias para usar o crédito depois de concedido
  controle: 0,        // fração dos elegíveis que fica sem o bônus, para comparar (0 = desligado; ex.: 0.2 = 20%)
  intervaloMin: 20,
  maxPorRodada: 40,
};
const DIA = 864e5;
const E = encodeURIComponent;
const site = (env) => (env.SITE_URL || 'https://pipocacomfeijao.com.br').replace(/\/$/, '');

// Marca a conclusão da Maratona (só a primeira vez conta; refazer não reinicia a contagem).
export async function marcarMaratona(env, email, agora = Date.now()) {
  await db(env, 'promo_credits?on_conflict=email', { method: 'POST', body: [{ email: lower(email), maratona_at: new Date(agora).toISOString() }], prefer: 'resolution=ignore-duplicates,return=minimal' });
}

// Situação para o site. null = nada a mostrar. { ate } = crédito disponível; { usado: título } = já sorteou.
export function estadoPromo(row, agora = Date.now()) {
  if (!row || row.grupo !== 'bonus' || !row.granted_at) return null;
  if (row.used_at) return row.used_title ? { usado: row.used_title } : null;
  if (!row.expires_at || new Date(row.expires_at).getTime() <= agora) return null;
  return { ate: row.expires_at };
}
export async function linhaPromo(env, email) {
  const r = await db(env, `promo_credits?email=eq.${E(lower(email))}&select=*`).catch(() => null);
  return r && r[0] ? r[0] : null;
}

// Usa o crédito: UM update condicional (só se concedido, não usado e não vencido). Devolve a linha ou null.
export async function usarPromo(env, email, agora = Date.now()) {
  const now = new Date(agora).toISOString();
  const r = await db(env, `promo_credits?email=eq.${E(lower(email))}&grupo=eq.bonus&granted_at=not.is.null&used_at=is.null&expires_at=gt.${E(now)}`, { method: 'PATCH', body: { used_at: now }, prefer: 'return=representation' }).catch(() => null);
  return r && r[0] ? r[0] : null;
}
// Se o sorteio não sair (erro), o crédito volta. Só volta o que ainda não tem filme gravado.
export async function devolverPromo(env, email) {
  await db(env, `promo_credits?email=eq.${E(lower(email))}&used_title=is.null`, { method: 'PATCH', body: { used_at: null }, prefer: 'return=minimal' }).catch(() => {});
}
export async function gravarSorteioPromo(env, email, titulo, custo) {
  await db(env, `promo_credits?email=eq.${E(lower(email))}`, { method: 'PATCH', body: { used_title: titulo, ...(custo != null ? { custo_usd: Math.round(custo * 1e5) / 1e5 } : {}) }, prefer: 'return=minimal' }).catch(() => {});
}

// Grupo de controle determinístico (o mesmo e-mail cai sempre no mesmo grupo).
export async function noControle(email, fracao = PROMO.controle) {
  if (!(fracao > 0)) return false;
  const h = await hashEmail(email);
  return parseInt(h.slice(0, 8), 16) / 0xffffffff < fracao;
}

// Imagem de abertura do e-mail (assinada, para ninguém marcar a abertura de outra pessoa).
export const assinaAbriu = async (env, e) => (await hmacHex(chaveSair(env), 'promo-abriu|' + lower(e))).slice(0, 32);
export async function linkAbriu(env, e) { return `${site(env)}/api/promo?abriu=${E(lower(e))}&s=${await assinaAbriu(env, e)}`; }

const dataBR = (iso) => new Date(new Date(iso).getTime() - 3 * 3600e3).toISOString().slice(0, 10).split('-').reverse().slice(0, 2).join('/');
export function textoPromo(f) {
  return {
    subject: 'Você ganhou um presente do Pipoca com Feijão 🍿',
    titulo: 'Tem uma surpresa esperando por você!',
    paras: [
      'Lembra dos três filmes que você escolheu durante sua jornada no Pipoca com Feijão?',
      'Com base nas suas escolhas, preparamos uma recomendação personalizada para o seu gosto cinematográfico.',
      'Você ganhou 1 crédito para sortear um filme que combina com você!',
      'Volte à plataforma, utilize seu bônus e descubra qual será sua próxima surpresa cinematográfica.',
    ],
    cta: ['RESGATAR MEU CRÉDITO', `${f.site}/?promo=1&utm_source=email&utm_medium=recuperacao&utm_campaign=promo`],
    nota: f.ate ? `Seu crédito vale até ${dataBR(f.ate)}.` : '',
    // "fora da caixa" do documento trocado por "fora do comum" (regra da troca de nome: sem "fora da caixa" na comunicação)
    fim: [
      'E se quiser ir além, no Premium você tem acesso ao nosso acervo completo e a muito mais possibilidades de descobrir filmes fora do comum.',
      'Seu próximo filme pode estar a um sorteio de distância.',
      'Equipe Pipoca com Feijão 🍿',
    ],
    pixel: f.pixel || '',
  };
}
export const emailPromo = (f) => layoutEmail(textoPromo(f), f.sair, 'Você recebe este e-mail porque pediu novidades e indicações do Pipoca com Feijão.');

const ev = (env, kind, detail) => db(env, 'events', { method: 'POST', prefer: 'return=minimal', body: [{ kind, level: 'info', detail }] }).catch(() => {});

// Uma rodada: marca conversões, concede o bônus aos elegíveis e manda o e-mail. opts.agora (ms) e opts.forcar.
export async function rodarPromo(env, opts = {}) {
  const agora = opts.agora || Date.now();
  if (!env.SUPABASE_URL) return { pulou: 'sem configuração' };
  try {
    const cfg = await db(env, 'site_config?key=eq.promo_run&select=value').catch(() => null);
    const last = cfg && cfg[0] && cfg[0].value ? Number(cfg[0].value.at) || 0 : 0;
    if (!opts.forcar && agora - last < PROMO.intervaloMin * 60e3) return { pulou: 'intervalo' };
    await db(env, 'site_config?on_conflict=key', { method: 'POST', body: [{ key: 'promo_run', value: { at: agora } }], prefer: 'resolution=merge-duplicates,return=minimal' });
  } catch (e) { return { pulou: 'site_config' }; }
  const rows = await db(env, 'promo_credits?converted_at=is.null&skipped=is.null&select=*&order=maratona_at.asc&limit=2000').catch(() => null);
  if (!rows) return { pulou: 'tabela' }; // etapa19.sql ainda não rodou
  const subs = await db(env, 'subscriptions?select=email,until').catch(() => []);
  const ativo = new Set((subs || []).filter((s) => s.until && new Date(s.until).getTime() > agora).map((s) => lower(s.email)));
  const now = new Date(agora).toISOString();
  let conversoes = 0, concedidos = 0, enviados = 0, controle = 0;
  // 1) conversões: quem assinou sai da régua (e entra na conta do Painel).
  //    'antes' = assinou sem precisar do crédito (nos 5 dias); 'depois' = assinou depois de virar elegível (com crédito ou no controle).
  for (const r of rows) if (ativo.has(lower(r.email))) {
    const fase = r.granted_at || r.grupo ? 'depois' : 'antes';
    await db(env, `promo_credits?email=eq.${E(r.email)}&converted_at=is.null`, { method: 'PATCH', body: { converted_at: now, converted_fase: fase }, prefer: 'return=minimal' }).catch(() => {});
    conversoes++;
  }
  if (!PROMO.ativo) return { conversoes, concedidos, enviados, controle };
  // 2) elegíveis: 5 dias completos, sem assinatura, sem bônus ainda
  const eleg = rows.filter((r) => !r.granted_at && !r.grupo && !ativo.has(lower(r.email)) && new Date(r.maratona_at).getTime() + PROMO.dias * DIA <= agora);
  if (!eleg.length) return { conversoes, concedidos, enviados, controle };
  let users = null, sairam = null;
  for (const r of eleg) {
    if (concedidos + controle >= PROMO.maxPorRodada) break;
    const e = lower(r.email);
    if (isAdminEmail(e, env)) { await db(env, `promo_credits?email=eq.${E(e)}`, { method: 'PATCH', body: { skipped: 'dono' }, prefer: 'return=minimal' }).catch(() => {}); continue; }
    // confere de novo a assinatura, logo antes de conceder
    if (subActive(await getSub(env, e).catch(() => null))) continue; // a próxima rodada registra a conversão
    const h = await hashEmail(e);
    if (await noControle(e)) {
      const c = await db(env, `promo_credits?email=eq.${E(e)}&grupo=is.null`, { method: 'PATCH', body: { grupo: 'controle' }, prefer: 'return=representation' }).catch(() => null);
      if (c && c.length) { controle++; await ev(env, 'promo_controle', 'e:' + h); }
      continue;
    }
    const exp = new Date(agora + PROMO.validade * DIA).toISOString();
    // concede: só se ainda não foi concedido (nunca duas vezes, mesmo com duas rodadas cruzadas)
    const g = await db(env, `promo_credits?email=eq.${E(e)}&granted_at=is.null&grupo=is.null`, { method: 'PATCH', body: { grupo: 'bonus', granted_at: now, expires_at: exp }, prefer: 'return=representation' }).catch(() => null);
    if (!g || !g.length) continue;
    concedidos++;
    // e-mail: só com aceite de novidades e sem ter saído da lista
    if (!users) {
      users = await contas(env).catch(() => new Map());
      const sa = await db(env, `events?kind=eq.email_sair&select=detail&limit=20000`).catch(() => []);
      sairam = new Set((sa || []).map((x) => String(x.detail || '').replace(/^e:/, '')));
    }
    const u = users.get(e), aceite = !!(u && u.user_metadata && u.user_metadata.marketing === true) && !sairam.has(h);
    let mandou = false;
    if (aceite && env.RESEND_API_KEY) {
      const sair = await linkSair(env, site(env), e);
      try { mandou = await enviar(env, e, emailPromo({ site: site(env), sair, ate: exp, pixel: await linkAbriu(env, e) }), sair); } catch (er) {}
      if (mandou) { enviados++; await db(env, `promo_credits?email=eq.${E(e)}`, { method: 'PATCH', body: { email_at: new Date().toISOString() }, prefer: 'return=minimal' }).catch(() => {}); }
    }
    await ev(env, 'promo_concedido', `e:${h}|m:${mandou ? 1 : 0}`);
  }
  return { conversoes, concedidos, enviados, controle };
}

// Indicadores para o Painel (uma linha por pessoa que completou a Maratona). Função pura: rows = promo_credits.
export function resumoPromo(rows, pagos = [], agora = Date.now()) {
  const R = rows || [], n = (f) => R.filter(f).length;
  const bonus = R.filter((r) => r.grupo === 'bonus'), ctrl = R.filter((r) => r.grupo === 'controle');
  const depois = (L) => L.filter((r) => r.converted_fase === 'depois').length;
  const recup = new Set(bonus.filter((r) => r.converted_fase === 'depois').map((r) => lower(r.email)));
  const receita = (pagos || []).filter((p) => recup.has(lower(p.email || ''))).reduce((s, p) => s + Number(p.net != null ? p.net : p.amount || 0), 0);
  const custo = bonus.reduce((s, r) => s + Number(r.custo_usd || 0), 0);
  return {
    completaram: R.length,
    aguardando: n((r) => !r.converted_at && !r.grupo && !r.skipped && new Date(r.maratona_at).getTime() + PROMO.dias * DIA > agora),
    assinaram5dias: n((r) => r.converted_fase === 'antes'),
    concedidos: bonus.length,
    emails: n((r) => r.email_at), abertos: n((r) => r.opened_at), cliques: n((r) => r.clicked_at),
    usados: n((r) => r.used_at && r.used_title),
    vencidos: bonus.filter((r) => !r.used_at && r.expires_at && new Date(r.expires_at).getTime() <= agora).length,
    assinaramDepoisBonus: depois(bonus),
    controle: ctrl.length, assinaramControle: depois(ctrl),
    assinaramTotal: n((r) => r.converted_at),
    custoUSD: Math.round(custo * 1e4) / 1e4,
    receitaRecuperada: Math.round(receita * 100) / 100,
    regras: { dias: PROMO.dias, validade: PROMO.validade, controle: PROMO.controle, ativo: PROMO.ativo },
  };
}
