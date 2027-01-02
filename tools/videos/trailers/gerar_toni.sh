#!/bin/bash
# Trailer do Toni Erdmann (prova). Rodar nesta pasta. I = Jogos de identidade; 11 = família do vídeo 11.
set -e
cd "$(dirname "$0")"
python3 abertura.py I
python3 trailer_toni_audio.py
COR=I FAMI=11 python3 trailer_toni_video.py
ffmpeg -v error -y -i m2.mp4 -i a2.wav -c:v copy -c:a aac -b:a 192k -shortest "Trailer Toni Erdmann - prova.mp4"
