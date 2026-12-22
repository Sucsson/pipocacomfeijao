#!/bin/bash
# Caixa isolada do Agente 10. Uso: caixa_critico.sh <pasta do pacote> <comando>
# Dentro da caixa: disco inteiro somente leitura; só <pacote>/saida e /tmp aceitam gravação; sem rede;
# repositório, histórico, uploads e registros da conversa ficam vazios. Sem privilégio para desfazer isso.
set -euo pipefail
PAC=$(readlink -f "$1"); CMD="$2"
[ -f "$PAC/MANIFESTO.sha256" ] && [ -d "$PAC/saida" ] || { echo "caixa: pacote inválido: $PAC" >&2; exit 97; }
export PAC CMD
exec unshare --mount --net --pid --fork --propagation private /bin/bash -c '
set -e
B=/run/caixa_critico; mkdir -p $B; mount -t tmpfs none $B; mkdir $B/p $B/vazio
mount --bind "$PAC" $B/p
for m in $(awk "{print \$2}" /proc/mounts | grep -vE "^/(proc|sys|dev)(/|$)|^/run/caixa_critico" | sort -u); do mount -o remount,bind,ro "$m" 2>/dev/null || true; done
mount --bind / / ; mount -o remount,bind,ro /
for d in /home /mnt /root/.claude /root/.ccr /tmp; do [ -d $d ] && mount -t tmpfs none $d; done
mkdir -p "$PAC"; mount --bind $B/p "$PAC"; mount -o remount,bind,ro "$PAC"
mount --bind $B/p/saida "$PAC/saida"; mount -o remount,bind,rw "$PAC/saida"
umount $B/p; mount -t proc proc /proc
cd "$PAC/saida"
exec setpriv --bounding-set -all --inh-caps -all --no-new-privs env -i PATH="$PATH" HOME=/tmp LANG=C.UTF-8 /bin/bash -c "$CMD"
'
