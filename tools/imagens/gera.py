# Gera imagens com o Z-Image Turbo (Apache-2.0) só com CPU. uso: gera.py pedidos.json pasta [W H] [filtro]
import json,sys,os,glob,time,gc,hashlib,torch
from safetensors.torch import load_file
from diffusers import ZImagePipeline,ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler
from transformers import AutoTokenizer,AutoModelForCausalLM,AutoModel
torch.set_grad_enabled(False);B=torch.bfloat16;M='/home/claude/z/m/';Z='/home/claude/z/'
P=json.load(open(sys.argv[1]));out=sys.argv[2];os.makedirs(out,exist_ok=True)
W,H=map(int,sys.argv[3:5]) if len(sys.argv)>4 else (720,1280)
so=sys.argv[5].split(',') if len(sys.argv)>5 else None
it=[p for p in P['imagens'] if not so or p['id'] in so]
tok=AutoTokenizer.from_pretrained(M+'tokenizer');sch=FlowMatchEulerDiscreteScheduler.from_pretrained(M+'scheduler')
te=AutoModel.from_pretrained(M+'text_encoder',dtype=B)
pi=ZImagePipeline(scheduler=sch,vae=None,text_encoder=te,tokenizer=tok,transformer=None);E={}
for p in it:
    t=time.time();E[p['id']]=pi.encode_prompt(p['en']+' '+P['estilo'],device='cpu',do_classifier_free_guidance=False,max_sequence_length=1024)[0];print('texto',p['id'],E[p['id']][0].shape,round(time.time()-t),flush=True)
del te,pi;gc.collect()
with torch.device('meta'): tr=ZImageTransformer2DModel.from_config(ZImageTransformer2DModel.load_config(M+'transformer'))
sd={}
for f in sorted(glob.glob(Z+'t[0-9]*.safetensors')): sd.update(load_file(f))
print(tr.load_state_dict(sd,assign=True,strict=True));tr.eval();del sd
vae=AutoencoderKL.from_pretrained(M+'vae',torch_dtype=torch.float32);vae.enable_tiling()
pi=ZImagePipeline(scheduler=sch,vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for p in it:
    for s in p.get('seeds',[7]):
        t=time.time();im=pi(prompt_embeds=E[p['id']],negative_prompt_embeds=[],height=H,width=W,num_inference_steps=int(os.environ.get('PASSOS','9')),guidance_scale=0.0,generator=torch.Generator().manual_seed(s)).images[0]
        im.save(f'{out}/{p["id"]}_{s}{os.environ.get("SUF","")}.png');print('OK',p['id'],s,round(time.time()-t),'s',flush=True)
