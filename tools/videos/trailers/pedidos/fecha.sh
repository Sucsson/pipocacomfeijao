#!/bin/bash
# fecha.sh N : confere, monta o PDF e guarda no projeto
set -e
N=$1; cd /home/claude/vis/pdf; python3 ../dir/confere.py ../dir/lote$(printf %02d $N).txt
python3 lote.py $N >/dev/null 2>&1; F="Trailers - direcao de arte lote $N.pdf"; pdfinfo "$F" | grep Pages; pdftotext "$F" - | grep -c "^Imagem 7\."; python3 falta.py 0
cd /home/claude/pipocacomfeijao; git fetch -q; git checkout -q main; git pull -q --ff-only; git checkout -q -B trailers-lote$N
cp ../vis/dir/lote*.txt docs/roteiros/trailers/acervo/; cp ../vis/pdf/{lote,falta}.py ../vis/pdf/fecha.sh ../vis/dir/{confere,trocar}.py tools/videos/trailers/pedidos/
FALTA=$(python3 ../vis/pdf/falta.py 0 | cut -d' ' -f2); python3 - "$N" "$FALTA" <<'P'
import sys,re
p='docs/roteiros/trailers/acervo/LEIA-ME.md';s=open(p).read();s=re.sub(r'- Lote 1 .*\n- .*\n',"- O André aprovou o estilo do lote 1 em 01/01/2027 e pediu os demais.\n- Feitos até o lote 0. Faltam 0 títulos (ordem alfabética).\n",s);s=re.sub(r'- Feitos até o lote \d+\. Faltam \d+ títulos',f'- Feitos até o lote {sys.argv[1]}. Faltam {sys.argv[2]} títulos',s);open(p,'w').write(s)
P
git add -A; git commit -qm "Direção de arte do acervo: lote $N"; git push -q -f -u origin trailers-lote$N 2>/dev/null
R=repos/Sucsson/pipocacomfeijao; X=$(gh api $R/pulls -f title="Direção de arte do acervo: lote $N" -f head=trailers-lote$N -f base=main -f body='Documentação.' --jq .number); sleep 5; gh api -X PUT $R/pulls/$X/merge -f merge_method=squash --jq .message
