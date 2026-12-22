#!/bin/bash
# Reúne em $1 o que existe do vídeo 6 no repositório para o pacote do Agente 10 (o MP4 final não fica no Git).
set -euo pipefail
R=$(cd "$(dirname "$0")/../../.." && pwd); D=$1; T=$(mktemp -d); mkdir -p "$D" "$T/troca"
python3 -c 'import soundfile, scipy' 2>/dev/null || pip install -q --break-system-packages soundfile scipy
N=$R/tools/videos/video6/narracao; cp $N/gancho.mp3 $N/resto.mp3 $T/; cp $N/p*.mp3 $T/troca/
sed "s#/home/claude/v6/#$T/#" $R/tools/videos/video6/emenda6.py > $T/e.py; python3 $T/e.py >/dev/null
ffmpeg -v error -y -i $T/gancho2.wav -i $T/resto2.wav -filter_complex '[0:a]apad=whole_dur=12.9[g];[g][1:a]concat=n=2:v=0:a=1' -c:a pcm_s16le "$D/narracao_montada.wav"
{ printf '# Roteiro do vídeo 6 (Sessão 006), texto aprovado pelo André\n\nFilme do acervo: Tokyo Sonata (2008), revelado. Os outros três filmes (Aftersun, À Procura da Felicidade, A Vida é Bela) não são ditos; aparecem no crédito. Sem pergunta para comentar no fim, por decisão do André.\n\n'; sed -n '/^\[GANCHO/,$p' $R/docs/roteiros/video6-pai-que-esconde.txt; } > "$D/roteiro.md"
cp $R/tools/videos/video6/capa_video6.png "$D/capa.png"; cp $R/tools/videos/video6/card/card_tokyo.png "$D/card_do_acervo.png"; cp $R/tools/videos/assets/tela_final_clique.mp4 "$D/tela_final.mp4"
rm -rf $T; ls "$D"
