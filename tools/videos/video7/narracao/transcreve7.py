import numpy as np,subprocess,json,os
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a=np.frombuffer(subprocess.run('ffmpeg -v error -i narracao7.wav -ar 16000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32)
s,_=WhisperModel('medium',compute_type='int8').transcribe(a,language='pt',word_timestamps=True)
W=[[round(float(w.start),2),round(float(w.end),2),w.word.strip()] for x in s for w in x.words]; json.dump(W,open('palavras.json','w'),ensure_ascii=False)
print(' '.join(f'{w[2]}[{w[0]}]' if i%6==0 else w[2] for i,w in enumerate(W)))
