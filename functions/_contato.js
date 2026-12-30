// "Fale conosco" (30/12/2026, pedido do André): conversa do assinante com a equipe, com o contexto escolhido por botões.
// Tabela contact_messages (supabase/etapa20.sql). Site: /api/contato. Painel: /api/admin/contato (Comunidade › Fale conosco).
import { MAIL_FROM_PADRAO } from './_lib.js';
export const CONTATO = { LIMITE_DIA: 20, MIN: 2, MAX: 2000 };
// chave: [nome, contextos, seção do Painel que ajuda a resolver]. Os mesmos nomes aparecem nos botões do site (public/app.js, FL_CTX).
export const ASSUNTOS = {
  assinatura: ['Assinatura e pagamento', ['Cobrança', 'Trocar de plano', 'Cancelar', 'Reembolso'], '#assinaturas'],
  problema: ['Problema no site', ['Entrar na conta', 'Filtros e busca', 'Sorteios', 'Chat com o curador', 'Resenhas', 'Outra parte'], '#saude'],
  filme: ['Filme do acervo', ['Informação errada', 'Dúvida sobre o filme'], '#acervo'],
  ideia: ['Ideia ou elogio', [], ''],
  outro: ['Outro assunto', [], ''],
};
export const nomeAssunto = (a, d) => ((ASSUNTOS[a] || [a])[0]) + (d ? ' › ' + d : '');
export const limparMsg = (m) => String(m || '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, ' ').trim().slice(0, CONTATO.MAX);
export function validarContato(b) {
  const assunto = Object.hasOwn(ASSUNTOS, String(b && b.assunto)) ? String(b.assunto) : '';
  if (!assunto) return { error: 'assunto' };
  const detalhe = ASSUNTOS[assunto][1].includes(b.detalhe) ? b.detalhe : null;
  const msg = limparMsg(b.msg);
  if (msg.length < CONTATO.MIN) return { error: 'mensagem' };
  return { assunto, detalhe, msg };
}
// Junta as mensagens (da mais antiga para a mais nova) em uma conversa por pessoa; esperando resposta primeiro, as mais antigas no topo.
export function conversas(rows) {
  const M = new Map();
  for (const r of rows) { if (!M.has(r.email)) M.set(r.email, { email: r.email, msgs: [], novas: 0, assunto: '', detalhe: null, at: '', desde: '' });
    const c = M.get(r.email); c.msgs.push({ id: r.id, de: r.de, assunto: r.assunto, detalhe: r.detalhe, msg: r.msg, at: r.created_at, lida: !!r.lida_at }); c.at = r.created_at;
    if (r.de === 'pessoa') { if (r.status === 'nova') { if (!c.novas) c.desde = r.created_at; c.novas++; } c.assunto = r.assunto; c.detalhe = r.detalhe; } }
  // assuntos = os que ainda esperam resposta (a pessoa pode ter escrito sobre mais de um)
  for (const c of M.values()) { const abertas = rows.filter((r) => r.email === c.email && r.de === 'pessoa' && r.status === 'nova'); c.assuntos = [...new Set(abertas.length ? abertas.map((r) => r.assunto) : [c.assunto])]; }
  return [...M.values()].sort((a, b) => (b.novas > 0) - (a.novas > 0) || (a.novas ? a.desde.localeCompare(b.desde) : b.at.localeCompare(a.at)));
}
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export async function mailContato(env, { para, assunto, titulo, sub, msg, link, botao }) {
  if (!env.RESEND_API_KEY || !para) return false;
  try {
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
      body: JSON.stringify({
        from: env.MAIL_FROM || MAIL_FROM_PADRAO, to: [para], reply_to: env.MAIL_REPLY_TO || 'contato@pipocacomfeijao.com.br', subject: assunto,
        html: `<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.5;color:#2a1216;max-width:560px"><p style="font-size:18px;font-weight:bold;margin:0 0 6px">${esc(titulo)}</p><p style="margin:0 0 14px;color:#6b4a46">${esc(sub)}</p><p style="margin:0;padding:12px 14px;background:#fff6e6;border-radius:12px">${esc(msg).replace(/\n/g, '<br>')}</p><p style="margin:18px 0 0"><a href="${link}" style="color:#b3122e;font-weight:bold">${esc(botao)}</a></p></div>`,
        text: `${titulo}\n${sub}\n\n${msg}\n\n${botao}: ${link}`,
      }),
    });
    if (!r.ok) console.log('contato resend', r.status);
    return r.ok;
  } catch (e) { console.log('contato resend', String(e)); return false; }
}
