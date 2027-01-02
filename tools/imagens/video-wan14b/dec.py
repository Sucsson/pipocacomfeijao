import sys,time,torch,numpy as np;from diffusers import AutoencoderKLWan;from diffusers.utils import export_to_video
out=sys.argv[1];T=time.time();torch.set_grad_enabled(False)
v=AutoencoderKLWan.from_pretrained('wan21/vae',torch_dtype=torch.bfloat16)
m=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1);s=torch.tensor(v.config.latents_std).view(1,-1,1,1,1)
l=torch.load(out+'.p4.pt')[None]*s+m
x=v.decode(l.to(torch.bfloat16),return_dict=False)[0][0].float().clamp(-1,1)
x=((x.permute(1,2,3,0)+1)/2).numpy();np.save(out+'.npy',(x*255).astype('uint8'));export_to_video(list(x),out+'.mp4',fps=16,quality=9);print('pronto',round(time.time()-T))
