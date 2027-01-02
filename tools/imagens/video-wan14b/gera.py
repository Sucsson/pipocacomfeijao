# uso: gera.py imagem chave_do_texto saida L A quadros semente
import sys,os,time,torch,numpy as np;from PIL import Image;import wan
from diffusers import AutoencoderKLWan
im,k,out,W,H,N,seed=sys.argv[1],sys.argv[2],sys.argv[3],*map(int,sys.argv[4:8]);T=time.time()
log=lambda *a:print(*a,round(time.time()-T),'s',flush=True)
I=Image.open(im).convert('RGB');s=max(W/I.width,H/I.height);I=I.resize((round(I.width*s),round(I.height*s)),Image.LANCZOS);x0,y0=(I.width-W)//2,(I.height-H)//2;I=I.crop((x0,y0,x0+W,y0+H))
c=out+'.cond.pt';f=(N-1)//4+1
if not os.path.exists(c):
  v=AutoencoderKLWan.from_pretrained('wan21/vae',torch_dtype=torch.bfloat16)
  x=torch.zeros(1,3,N,H,W);x[0,:,0]=torch.from_numpy(np.array(I)).permute(2,0,1)/127.5-1
  l=v.encode(x.to(torch.bfloat16)).latent_dist.mode().float()[0]
  m=torch.tensor(v.config.latents_mean).view(-1,1,1,1);sd=torch.tensor(v.config.latents_std).view(-1,1,1,1);l=(l-m)/sd
  mk=torch.zeros(4,f,H//8,W//8);mk[:,0]=1;torch.save(torch.cat([mk,l]),c);del v;log('imagem codificada')
cond=torch.load(c);txt=torch.load('textos.pt')[k]
g=torch.Generator().manual_seed(seed);lat=torch.randn(16,f,H//8,W//8,generator=g)
sg=[5*s/(1+4*s) for s in(1,.75,.5,.25)]+[0];i0=0
for i in range(4,0,-1):
  if os.path.exists(f'{out}.p{i}.pt'):lat=torch.load(f'{out}.p{i}.pt');i0=i;break
for i in range(i0,4):
  v=wan.passo(lat,cond,sg[i]*1000,txt,'h' if i<2 else 'l',log);lat=lat+(sg[i+1]-sg[i])*v;torch.save(lat,f'{out}.p{i+1}.pt');log('passo',i+1,'desvio',round(lat.std().item(),3))
