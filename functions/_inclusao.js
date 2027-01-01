// Data de inclusão de cada filme no catálogo (Etapa 4: mural "Recém Adicionados do Mês", cada filme fica 3 semanas; André, 29/12/2026).
// O acervo inicial (os 506 títulos de curadoria/acervo-inicial.json, migrados em 04/12/2026) não tem data:
// ele não conta como novidade, para o mural nunca simular lançamentos.
// AO INCLUIR UM FILME NOVO em functions/_catalog.js, acrescente aqui: "Título exatamente como no catálogo": "AAAA-MM-DD".
// (tests/etapa4a.test.mjs falha se um título novo ficar sem data.)
export const JANELA_DIAS = 21;
export default {
  "O Ensaio (2022)": "2026-12-07",
  "American Vandal (2017)": "2026-12-07",
  "Como Seria se…? (2022)": "2026-12-11",
  "Interestelar (2014)": "2026-12-12",
  "Alquimia das Almas (2022)": "2026-12-15",
  "Toni Erdmann (2016)": "2026-12-16",
  "Contrastes Humanos (1941)": "2026-12-22",
  "The Contestant (2023)": "2027-01-01",
  "Experimenter (2015)": "2027-01-01",
  "Metrópolis (1927)": "2027-01-01",
  "Megalópolis (2024)": "2027-01-01",
};
