// 30/12/2026 (André): os Termos trazem as regras de créditos com os mesmos valores do código
import fs from 'fs';
const { REWARDS: R, PACOTES: P } = await import('../functions/_creditos.js');
const T = fs.readFileSync(new URL('../public/termos.html', import.meta.url), 'utf8');
let bad = 0; const t = (c, m) => { if (!c) bad++; console.log((c ? '✅ ' : '❌ ') + m); };
t(T.includes(`${R.MENSAL} a cada mês de assinatura ativa`), 'créditos do mês');
t(T.includes(`${R.ANUAL} de bônus para quem assina o plano Anual em até ${R.ANUAL_H} horas`), 'bônus do Anual');
t(T.includes(`${R.FIRST_REVIEW} pela primeira resenha publicada com no mínimo ${R.FIRST_REVIEW_LINHAS} linhas`) && T.includes(`${R.REVIEW_HOLD_H} horas no ar`), 'primeira resenha');
t(T.includes(`${R.REFERRAL} por amigo que assinar`) && T.includes(`A partir de ${R.REFERRAL_MAX_MONTH} recompensas por indicação em 30 dias`), 'amigo indicado');
t(Object.values(P).every((p) => T.includes(`${p.qty} créditos por R$ ${p.valor.toFixed(2).replace('.', ',')}`)), 'pacotes à venda');
t(!new RegExp(`${R.HYPE_AT}\\s*HYPAR`).test(T), 'a recompensa oculta não aparece');
t(!/quiz do desafio/i.test(T), 'Quiz do Desafio fora até ir ao ar');
if (bad) process.exit(1);
