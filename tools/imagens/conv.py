import json,torch,glob,struct,numpy as np
from safetensors.torch import save_file
n=0;buf={};sz=0
def solta():
    global buf,sz,n
    if buf: save_file(buf,f't{n:02d}.safetensors');n+=1;buf={};sz=0
for f in sorted(glob.glob('m/transformer/*.safetensors')):
    with open(f,'rb') as h:
        L=struct.unpack('<Q',h.read(8))[0];hd=json.loads(h.read(L));b=8+L
        for k,v in hd.items():
            if k=='__metadata__':continue
            a,z=v['data_offsets'];h.seek(b+a);D={'F32':torch.float32,'BF16':torch.bfloat16,'F16':torch.float16}[v['dtype']]
            t=torch.frombuffer(bytearray(h.read(z-a)),dtype=D).reshape(v['shape']).to(torch.bfloat16).clone()
            buf[k]=t;sz+=t.numel()*2
            if sz>1.2e9:solta()
solta();print(n)
