import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8')
for f in ('gancho','resto'):
    a=np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f}.mp3 -ar 16000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32)
    s,_=m.transcribe(a,language='pt',word_timestamps=True)
    W=[[round(float(w.start),2),round(float(w.end),2),w.word.strip()] for x in s for w in x.words]
    json.dump(W,open(f+'.json','w'),ensure_ascii=False)
    print(' '.join(w[2] for w in W))
