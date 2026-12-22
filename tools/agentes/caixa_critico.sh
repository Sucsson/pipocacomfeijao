#!/bin/bash
# Caixa isolada do Agente 10. Uso: caixa_critico.sh <pasta do pacote> <comando>
# Dentro da caixa: disco inteiro somente leitura; só <pacote>/saida e /tmp aceitam gravação; sem rede;
# repositório, histórico, uploads e registros da conversa ficam vazios. Sem privilégio para desfazer isso.
set -euo pipefail
PAC=$(readlink -f "$1"); CMD="$2"
[ -f "$PAC/MANIFESTO.sha256" ] && [ -d "$PAC/saida" ] || { echo "caixa: pacote inválido: $PAC" >&2; exit 97; }
export PAC CMD
# registro fora do pacote: de dentro da caixa não dá para apagar nem editar
printf "%s\t%s\n" "$(date "+%F %T")" "$(printf "%s" "$CMD" | tr "\n\t" "  " | cut -c1-400)" >> "$PAC.log"
exec unshare --mount --net --pid --fork --propagation private /bin/bash -c '
set -e
B=/run/caixa_critico; mkdir -p $B; mount -t tmpfs none $B; mkdir $B/p $B/r; R=$B/r
mount --bind "$PAC" $B/p
# raiz própria: cópia somente leitura do disco, com as pastas do projeto, da conversa e dos anexos vazias
mount --bind / $R; mount -o remount,bind,ro $R
for d in home mnt run root/.claude root/.ccr tmp; do [ -d $R/$d ] && mount -t tmpfs none $R/$d; done
mount --rbind /dev $R/dev; mount -t proc proc $R/proc
mkdir -p "$R$PAC"; mount --bind $B/p "$R$PAC"; mount -o remount,bind,ro "$R$PAC"
mount --bind $B/p/saida "$R$PAC/saida"; mount -o remount,bind,rw "$R$PAC/saida"
cd $R; mkdir -p run/velha; pivot_root . run/velha; cd /; umount -l /run/velha
cd "$PAC/saida"
exec setpriv --bounding-set -all --inh-caps -all --no-new-privs env -i PATH="$PATH" HOME=/tmp LANG=C.UTF-8 /bin/bash -c "$CMD"
'
