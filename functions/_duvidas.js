// 29/12/2026 (André): na conta grátis o chat é só a seção de dúvidas: categorias, perguntas em botões e respostas FIXAS, aprovadas por ele
// (doc "Dúvidas da conta grátis: respostas para revisar"). Sem campo para digitar e sem IA. Preços e créditos vêm das constantes do site.
// Formato: [categoria, [[pergunta, [blocos], planos?]]]. Bloco = parágrafo (texto, com **negrito**) ou lista (array). planos = 1 põe o botão dos planos.
import { PLANOS } from './_lib.js';
import { REWARDS } from './_creditos.js';
import { CFG } from './_comunidade.js';

const brl = (v) => 'R$ ' + Number(v).toFixed(2).replace('.', ','), M = PLANOS.mensal.valor, A = PLANOS.anual.valor;

export const DUVIDAS = [
  ['🫘 Conheça o Pipoca com Feijão', [
    ['O que é o Pipoca com Feijão?', ['É uma curadoria de filmes com histórias que fogem do óbvio, daquelas que fazem você pensar: “como assim existe um filme sobre isso?”. Tem comédia, romance, animação, drama, suspense e terror, de mais de 40 países. O nome vem daí: uma combinação que ninguém espera e que desperta a curiosidade.']],
    ['O que torna a curadoria diferente?', ['**O filme certo vai além do gênero.** “Drama” e “comédia” são rótulos frios: não dizem o que você procura. Dois dramas podem não ter nada em comum. Por isso, aqui você busca de outro jeito:',
      ['**Pela premissa:** a ideia que te fisga, como “e se o Recife virasse uma cidade gelada?”', '**Pela emoção:** o que você quer sentir, de boas risadas a roer as unhas', '**Pelo Grau de Feijão:** o quanto você topa sair do comum, de 1 a 10'],
      'Combine os três e chegue a histórias que talvez nunca aparecessem para você. Cada filme entra no acervo pela história, não pela fama.']],
    ['Como funciona a plataforma?', ['Você responde a 7 perguntas rápidas e recebe um filme escolhido para você, com o motivo da escolha. Depois, tem mais 9 títulos para descobrir, usando os filtros: premissa, emoção, Grau de Feijão e outros. Com a assinatura, o acervo inteiro fica aberto.']],
    ['Posso assistir aos filmes pelo site?', ['Não. O Pipoca com Feijão ajuda você a descobrir o filme, mas não exibe. Também não informamos em que plataforma ele está, porque os catálogos mudam o tempo todo. Para encontrar, procure pelo título original e pelo ano, que aparecem no card.']],
    ['O que é o Grau de Feijão?', ['É uma escala de 1 a 10 que mostra o quanto o filme foge do convencional. Quanto maior o grau, mais inesperado ele é. Não é nota de qualidade: um filme de grau 3 pode ser ótimo, e um de grau 9 pode não ser para hoje.']],
    ['O que são as premissas?', ['Premissa é a ideia que põe a história em movimento. Organizamos o acervo em 9: E se…?, Tempo fora de ordem, Realidades alternativas, Amores incomuns, Jogos de identidade, O impossível acontece, Experimentos psicológicos, Destinos improváveis e Mundos imaginários. Toque em qualquer uma delas, na página dos seus 9 títulos, para ver o que significa.']],
  ]],
  ['⭐ Assinatura e acesso', [
    ['Como funciona o acesso gratuito?', ['Você entra só com o e-mail, sem senha e sem cartão. A conta grátis inclui um filme escolhido pelas suas respostas no quiz, 9 títulos do acervo, um de cada premissa, e o seu Perfil Cinematográfico, um retrato do seu gosto que você pode ajustar.']],
    ['Já vi o filme do meu ingresso. E agora?', ['Marque 👎 no ingresso e peça uma nova descoberta. Você pode trocar uma única vez. Os seus 9 títulos continuam abertos do mesmo jeito.']],
    ['O que é o Meu Perfil Cinematográfico?', ['É um retrato do seu gosto, montado com as suas respostas e com o que você marca nos filmes. Só você vê. Se algo não combinar com você, dá para corrigir, descartar ou acrescentar uma nuance.']],
    ['O que está incluído na assinatura?', [['Acervo completo, com mais de 500 títulos e bastidores de cada filme', 'Todos os filtros, para combinar premissa, emoção e Grau de Feijão', 'Sorteios à vontade e lista para salvar o que você quer ver', `Chat com o curador, com ${REWARDS.MENSAL} créditos por mês`, 'Comunidade, para ler e escrever resenhas']], 1],
    ['Quanto custa e como pago?', ['São dois planos, no cartão, pelo Mercado Pago:', [`**Mensal:** ${brl(M)} por mês.`, `**Anual:** ${brl(A)} por ano, cobrados de uma vez. Sai por cerca de ${brl(Math.floor(A / 12 * 100) / 100)} ao mês, uma economia de ${brl(M * 12 - A)} em relação a 12 meses do Mensal. Não é parcelado.`], 'Os dois se renovam automaticamente até você cancelar.'], 1],
    ['Posso cancelar quando quiser?', ['Sim, pelo Mercado Pago, a qualquer momento. A próxima renovação não é cobrada, e o seu acesso continua até o fim do período já pago. No Anual, até completar os 12 meses.'], 1],
    ['Para que servem os créditos?', [`Os créditos são dos assinantes e servem para pedir indicações ao curador no chat: cada filme indicado usa 1. Quem assina recebe ${REWARDS.MENSAL} por mês, que valem até o fim do mês. Explorar o acervo, usar os filtros e sortear filmes não gasta créditos.`], 1],
  ]],
  ['✍️ Comunidade', [
    ['Como funcionam as resenhas?', [`Na Comunidade, aberta aos assinantes, cada pessoa conta com as próprias palavras o que um filme despertou nela. É uma resenha por filme, com pelo menos ${CFG.REVIEW_MIN} caracteres, e dá para editar ou excluir depois. Quem conta uma reviravolta ou o final marca “contém spoiler”.`]],
    ['Como funciona o HYPAR?', ['É o 🔥 que os assinantes dão a uma resenha que valeu a leitura. Cada pessoa pode dar um HYPAR por resenha, e não vale na própria.']],
    ['Como funciona o ranking?', [`Todo mês, o ranking da Comunidade destaca os assinantes que mais ganharam créditos participando, com resenhas e amigos indicados. Créditos comprados ou recebidos com o plano não contam. Ele aparece quando pelo menos ${CFG.RANK_MIN} pessoas pontuam no mês.`]],
  ]],
];
