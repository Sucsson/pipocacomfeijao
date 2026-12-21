# Animações em Remotion

Remotion é gratuito para pessoas e empresas de até 3 pessoas, inclusive para uso comercial. Ele anima por código (React) com molas, curvas, contagem e camadas, e renderiza no Chrome do ambiente do Claude, sem GPU.

Testado em 20/12/2026: `Bilheteria` (6 s, 1080×1920, 30 fps) renderiza em cerca de 26 s.

```
cd tools/videos/remotion
npm install                 # uma vez por ambiente
node render.mjs Bilheteria  # gera out/Bilheteria.mp4 (sem áudio)
```

- Cada animação é um componente em `src/` registrado em `src/Root.tsx` (1080×1920, 30 fps).
- O vídeo sai mudo: entra no compositor como trecho (`clipf`) e o som vem do `pcf_som.Mix`.
- Paleta da casa: `#E8B53A` (dourado), `#D63A2F` (vermelho), `#F4E9D2` (creme), fundo radial escuro.
- Manter o conteúdo acima de y ≈ 1250 (a legenda fica embaixo) e dentro das bordas mesmo quando gira ou amplia.
