import json,subprocess,numpy as np
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run('ffmpeg -v error -i narracao-video10.mp3 -ar 16000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32)
s,_=WhisperModel('small',compute_type='int8').transcribe(a,language='pt',word_timestamps=True)
W=[[round(float(w.start),2),round(float(w.end),2),w.word.strip()] for x in s for w in x.words]
json.dump(W,open('palavras.json','w'),ensure_ascii=False)
for i,w in enumerate(W):
    if i==0 or W[i-1][2][-1] in '.?!': print(w[0],' '.join(x[2] for x in W[i:i+5]))
print(W[-1])
