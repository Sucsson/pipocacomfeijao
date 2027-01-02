import sys,time,torch
from diffusers import AutoencoderKLWan
from diffusers.utils import export_to_video
torch.set_grad_enabled(False);B=torch.bfloat16;o=sys.argv[1]
vae=AutoencoderKLWan.from_pretrained('/home/claude/z/w/vae',torch_dtype=B);t=time.time();l=torch.load(o+'.pt').float()
m=torch.tensor(vae.config.latents_mean).view(1,-1,1,1,1);s=torch.tensor(vae.config.latents_std).view(1,-1,1,1,1);z=(l*s+m).to(B)
# faixas horizontais com sobreposição (cabe na memória e repete pouco trabalho)
h=z.shape[3];P,Q=18,14;R=[];y=0
while True:
    a=min(y,max(0,h-P));v=vae.decode(z[:,:,:,a:a+P],return_dict=False)[0][0].float();R.append((a*16,v));print('faixa',a,tuple(v.shape),round(time.time()-t),'s',flush=True)
    if a+P>=h:break
    y+=Q
H=h*16;o_=torch.zeros(3,R[0][1].shape[1],H,R[0][1].shape[3]);w=torch.zeros(1,1,H,1)
for a,v in R:
    n=v.shape[2];k=torch.minimum(torch.arange(n)+1,n-torch.arange(n)).clamp(max=48).float().view(1,1,n,1);o_[:,:,a:a+n]+=v*k;w[:,:,a:a+n]+=k
v=(o_/w).clamp(-1,1);export_to_video(list(((v.permute(1,2,3,0)+1)/2).numpy()),o,fps=24);print('pronto',round(time.time()-t),'s')
