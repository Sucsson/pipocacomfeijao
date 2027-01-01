# uso: bash junta.sh A|B|C saida.mp4 : junta o mudo com a mixagem; imagem codificada uma vez só (v11/imagem.mp4), abaixo de 32 MB no total.
I=/home/claude/v11/imagem.mp4
[ $I -nt /home/claude/v11/mudo.mp4 ] || ffmpeg -v error -y -i /home/claude/v11/mudo.mp4 -an -c:v libx264 -preset medium -crf 23 -maxrate 1450k -bufsize 4M -pix_fmt yuv420p $I
ffmpeg -v error -y -i $I -i /home/claude/v11/trilhas/video11-trilha-$1.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
