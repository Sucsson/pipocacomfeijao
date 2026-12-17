// 14/12/2026 (André): Oscar no acervo. 'v' = venceu ao menos um Oscar (inclui o Oscar honorário de filme estrangeiro de Rashomon);
// 'i' = indicado sem vencer. Filme fora da lista = nunca indicado. Conferido à mão até a 98ª cerimônia (15/03/2026).
// Ao incluir filme novo indicado ou vencedor, acrescente aqui (o título é a chave do catálogo).
const V = ['Adaptação (2002)', 'A Chegada (2016)', 'A Mosca (1986)', 'A Forma da Água (2017)', 'A Substância (2024)',
  'Tudo em Todo o Lugar ao Mesmo Tempo (2022)', 'Brilho Eterno de uma Mente sem Lembranças (2004)', 'O Labirinto do Fauno (2006)',
  '2001: Uma Odisseia no Espaço (1968)', 'Cisne Negro (2010)', 'A Origem (2010)', 'Ela (2013)', 'Parasita (2019)', 'Druk: Mais uma Rodada (2020)',
  'Pobres Criaturas (2023)', 'Muito Além do Jardim (1979)', 'Rashomon (1950)', 'Jojo Rabbit (2019)', 'O Discreto Charme da Burguesia (1972)',
  'Meia-Noite em Paris (2011)', 'Corra! (2017)', 'Matrix (1999)', 'A Viagem de Chihiro (2001)', 'Os Fantasmas se Divertem (1988)',
  'Ficção Americana (2023)', 'A Morte Lhe Cai Bem (1992)', 'Pulp Fiction (1994)', 'O Menino e a Garça (2023)', 'Divertida Mente (2015)',
  'Soul (2020)', 'WALL·E (2008)', 'Flow (2024)', 'Monstros S.A. (2001)', 'Ratatouille (2007)', 'Interestelar (2014)'];
const I = ['Toni Erdmann (2016)', 'Quero Ser John Malkovich (1999)', 'O Lagosta (2015)', 'Dente Canino (2009)', 'Cidade dos Sonhos (2001)', 'Border (2018)',
  'Laranja Mecânica (1971)', 'Viagens Alucinantes (1980)', 'Veludo Azul (1986)', 'A Pequena Loja dos Horrores (1986)',
  'O Mundo Imaginário do Dr. Parnassus (2009)', 'O Farol (2019)', 'Brazil (1985)', 'As Aventuras do Barão de Munchausen (1988)', 'Peixe Grande (2003)',
  'Blade Runner (1982)', 'O Homem Sem Sombra (2000)', 'Relatos Selvagens (2014)', 'O Sexto Sentido (1999)', 'A Rosa Púrpura do Cairo (1985)',
  'As Memórias de Marnie (2014)', 'Ilha dos Cachorros (2018)', 'Triângulo da Tristeza (2022)', 'Bugonia (2025)', 'Amnésia (2000)',
  'O Show de Truman (1998)', 'A Vida em Preto e Branco (Pleasantville, 1998)', 'O Segundo Rosto (Seconds, 1966)', 'Anomalisa (2015)',
  'A Mulher das Dunas (1964)', 'Filhos da Esperança (2006)', 'Corpo e Alma (2017)', 'Zelig (1983)', 'Os 12 Macacos (1995)', 'Gattaca (1997)',
  'A Garota Ideal (Lars and the Real Girl, 2007)', 'Quero Ser Grande (1988)', 'Dr. Fantástico (1964)', 'Free Guy: Assumindo o Controle (2021)',
  'Clube da Luta (1999)', 'O Abutre (Nightcrawler, 2014)', 'Incêndios (2010)', 'Mirai (2018)', 'Valsa com Bashir (2008)',
  'As Bicicletas de Belleville (2003)', 'Coraline e o Mundo Secreto (2009)', 'O Estranho Mundo de Jack (1993)', 'Perdi Meu Corpo (2019)',
  'A Tartaruga Vermelha (2016)', 'Marcel the Shell (2021)', 'Meu Amigo Robô (2023)', 'O Menino e o Mundo (2013)', 'Click (2006)'];
const OSCAR = {}; for (const t of I) OSCAR[t] = 'i'; for (const t of V) OSCAR[t] = 'v';
export default OSCAR;
