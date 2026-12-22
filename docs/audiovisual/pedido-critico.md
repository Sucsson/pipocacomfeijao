# Pedido ao Agente 10 (Crítico Independente)

1. Montar o pacote (o arquivo final congelado, o roteiro, a capa e a folha de critérios):
```
python3 tools/agentes/pacote_critico.py montar --id video7-a --entrega "Vídeo 7, MP4 completo" --material X.mp4 roteiro.md capa.png --criterios docs/audiovisual/criterios-critico-video.md [--falta "o que não há"]
```
2. Acionar o subagente `agente-10-critico-independente` só com isto: **"Audite o pacote /home/claude/critico/video7-a. Siga suas instruções."** Nenhuma versão, história ou opinião.
3. `conferir --id …` (material intacto?), copiar o parecer para `docs/auditorias/`, `registrar --id … --arquivo X.mp4 --resultado "…"`.
4. Só então comparar com pareceres anteriores. Antes de chamar de final: `portao --arquivo X.mp4`.
