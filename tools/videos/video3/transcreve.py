import json,sys
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
for f in ['a','b']:
    segs,_=m.transcribe(__import__('soundfile').read(f'voz/{f}.wav',dtype='float32')[0],language='pt',word_timestamps=True)
    W=[(w.start,w.end,w.word) for s in segs for w in s.words]
    json.dump(W,open(f'voz/{f}_words.json','w'),ensure_ascii=False)
    print(f, len(W))
