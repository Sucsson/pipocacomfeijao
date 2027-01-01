// 18/12/2026 (André): Cannes no acervo, ao lado do Oscar, no filtro "Premiados" e no selo do card.
// 'v' = ganhou prêmio do júri oficial em Cannes: Competição (Palma de Ouro, Grande Prêmio, Prêmio do Júri, direção,
//       roteiro, interpretação e o Prêmio Especial do Júri das edições antigas) ou a mostra Un Certain Regard (todos os prêmios dela).
// 'i' = selecionado para a Competição Oficial (concorreu à Palma de Ouro) sem ganhar prêmio do júri.
// Fora da lista: não concorreu. Não contam: sessões fora de competição, Quinzena dos Cineastas, Semana da Crítica,
// prêmios paralelos (FIPRESCI, Vulcain, Queer Palm) nem o selo "Seleção Oficial 2020" (ano sem festival).
// Conferido em 18/12/2026 (os casos menos conhecidos, no site do festival). Ao incluir filme novo, acrescente aqui.
const V = ['O Lagosta (2015)', 'Dente Canino (2009)', 'Titane (2021)', 'Border (2018)', 'Anticristo (2009)',
  'O Sacrifício do Cervo Sagrado (2017)', 'Crash – Estranhos Prazeres (1996)', 'O Planeta Selvagem (1973)', 'Possessão (1981)',
  'Melancolia (2011)', 'Oldboy (2003)', 'Parasita (2019)', 'Triângulo da Tristeza (2022)', 'Bacurau (2019)',
  'Tio Boonmee, que Pode Recordar suas Vidas Passadas (2010)', 'Reality (2012)', 'Caché (2005)', 'Pulp Fiction (1994)',
  'Gosto de Cereja (1997)', 'A Tartaruga Vermelha (2016)', 'Lamb (2021)', 'Monster (2023)', 'Personal Shopper (2016)',
  'Depois de Horas (1985)', 'Matadouro 5 (1972)', 'Solaris (1972)', 'A Substância (2024)', 'Cidade dos Sonhos (2001)',
  'Tokyo Sonata (2008)', 'O Sétimo Selo (1957)', 'A Mulher das Dunas (1964)', 'Tipos de Gentileza (2024)',
  'O Sanatório da Clepsidra (1973)', 'Sede de Sangue (2009)', 'Força Maior (2014)', 'Whisky (2004)'];
const I = ['Enter the Void (2009)', 'Irreversível (2002)', 'Holy Motors (2012)', 'O Inquilino (1976)', 'Southland Tales (2006)',
  'Under the Silver Lake (2018)', 'O Labirinto do Fauno (2006)', 'Ladrão de Sonhos (City of Lost Children, 1995)',
  'Violência Gratuita (1997)', 'O Anjo Exterminador (1962)', 'Borgman (2013)', 'Okja (2017)', 'Sinédoque, Nova York (2008)',
  'Dogville (2003)', 'Ensaio sobre a Cegueira (2008)', 'O Buraco (1998)', 'A Pele que Habito (2011)', 'Léolo (1992)',
  'Demônio de Neon (2016)', 'Relatos Selvagens (2014)', 'A Criada (2016)', 'Em Chamas (2018)', 'Valsa com Bashir (2008)',
  'Megalópolis (2024)', 'Toni Erdmann (2016)', 'Muito Além do Jardim (1979)', 'O Segundo Rosto (Seconds, 1966)'];
const CANNES = {}; for (const t of I) CANNES[t] = 'i'; for (const t of V) CANNES[t] = 'v';
export default CANNES;
