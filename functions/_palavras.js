// 01/01/2027 (André): palavras dos vídeos do Instagram. Quem comenta a palavra recebe por direct um endereço curto
// (pipocacomfeijao.com.br/palhaco) que abre a página do filme (/f/<código>). Vídeo novo com palavra: uma linha aqui.
// A palavra vale com ou sem acento, maiúscula ou minúscula. Lista dos vídeos em docs/videos-instagram.md.
export const PALAVRAS = {
  feijao: { t: 'Coherence (2013)', v: 3 },
  ficha: { t: 'Vidas em Jogo (The Game, 1997)', v: 5 },
  cor: { t: 'A Vida em Preto e Branco (Pleasantville, 1998)', v: 8 },
  principe: { t: 'Mais Estranho que a Ficção (2006)', v: 10 },
  palhaco: { t: 'Toni Erdmann (2016)', v: 11 },
};
export function leiaPalavra(caminho) {
  let p; try { p = decodeURIComponent(caminho); } catch (e) { return null; }
  const m = /^\/([^/]{2,20})\/?$/.exec(p); if (!m) return null;
  const k = m[1].normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  return Object.hasOwn(PALAVRAS, k) ? PALAVRAS[k] : null;
}
