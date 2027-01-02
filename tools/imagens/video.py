# imagem → vídeo com Wan2.2 TI2V-5B Turbo (Apache-2.0), só CPU. uso: video.py imagem.png saida.mp4 L A quadros "descrição em inglês"
import sys,glob,gc,time,torch,numpy as np
from PIL import Image
from safetensors.torch import load_file
from diffusers import WanImageToVideoPipeline,WanTransformer3DModel,AutoencoderKLWan,UniPCMultistepScheduler
from diffusers.utils import export_to_video
from transformers import AutoTokenizer,UMT5EncoderModel
torch.set_grad_enabled(False);B=torch.bfloat16;M='/home/claude/z/w/'
im,out,W,H,N,pr=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]),sys.argv[6]
T=time.time();log=lambda *a:print(*a,round(time.time()-T),'s',flush=True)
tok=AutoTokenizer.from_pretrained(M+'tokenizer');te=UMT5EncoderModel.from_pretrained(M+'text_encoder',dtype=B)
sch=UniPCMultistepScheduler.from_pretrained(M+'scheduler',flow_shift=5.0);vae=AutoencoderKLWan.from_pretrained(M+'vae',torch_dtype=B)
k=dict(tokenizer=tok,vae=vae,scheduler=sch,image_encoder=None,image_processor=None,expand_timesteps=True)
p=WanImageToVideoPipeline(text_encoder=te,transformer=None,**k);e=p.encode_prompt(pr,do_classifier_free_guidance=False,device='cpu')[0].to(B);log('texto');del te,p;gc.collect()
with torch.device('meta'):tr=WanTransformer3DModel.from_config(WanTransformer3DModel.load_config(M+'transformer'))
sd={}
for f in sorted(glob.glob(M+'transformer/*.safetensors')):sd.update(load_file(f))
tr.load_state_dict(sd,assign=True,strict=True);del sd;tr.eval()
from diffusers.models.transformers.transformer_wan import WanRotaryPosEmbed
c=tr.config;tr.rope=WanRotaryPosEmbed(c.attention_head_dim,c.patch_size,c.rope_max_seq_len)     # não vem no arquivo
print('meta:',[n for n,b in list(tr.named_buffers())+list(tr.named_parameters()) if b.is_meta])
p=WanImageToVideoPipeline(text_encoder=None,transformer=tr,**k)
I=Image.open(im).convert('RGB').resize((W,H),Image.LANCZOS)
def cb(pp,i,t,kw):log('passo',i+1);return kw
l=p(image=I,prompt_embeds=e,height=H,width=W,num_frames=N,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(7),output_type='latent',callback_on_step_end=cb).frames
torch.save(l,out+'.pt');log('latente',tuple(l.shape));del tr,p;gc.collect()
mean=torch.tensor(vae.config.latents_mean).view(1,-1,1,1,1).to(l);std=1/torch.tensor(vae.config.latents_std).view(1,-1,1,1,1).to(l)
v=vae.decode((l.to(torch.float32)/std.float()+mean.float()).to(B),return_dict=False)[0][0].float().clamp(-1,1);log('decodificado')
v=((v.permute(1,2,3,0)+1)/2).numpy();export_to_video(list(v),out,fps=24);log('pronto')
