# refina um recorte ampliado (imagem → imagem). uso: refina.py pasta nome:descrição ...
import sys,glob,gc,time,torch
from PIL import Image
from safetensors.torch import load_file
from diffusers import ZImagePipeline,ZImageImg2ImgPipeline,ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler
from transformers import AutoTokenizer,AutoModel
torch.set_grad_enabled(False);B=torch.bfloat16;M='/home/claude/z/m/'
pa=sys.argv[1];it=[a.split(':',1) for a in sys.argv[2:]]
ES=" Photorealistic frame from a feature film, 65mm film, fine grain, sharp real skin and fabric texture, soft directional key light, deep blacks, dark violet and plum palette with warm gold accents. No text."
tok=AutoTokenizer.from_pretrained(M+'tokenizer');sch=FlowMatchEulerDiscreteScheduler.from_pretrained(M+'scheduler');te=AutoModel.from_pretrained(M+'text_encoder',dtype=B)
p=ZImagePipeline(scheduler=sch,vae=None,text_encoder=te,tokenizer=tok,transformer=None);E={n:p.encode_prompt(d+ES,device='cpu',do_classifier_free_guidance=False,max_sequence_length=512)[0] for n,d in it};del te,p;gc.collect()
with torch.device('meta'):tr=ZImageTransformer2DModel.from_config(ZImageTransformer2DModel.load_config(M+'transformer'))
sd={}
for f in sorted(glob.glob('/home/claude/z/t[0-9]*.safetensors')):sd.update(load_file(f))
tr.load_state_dict(sd,assign=True,strict=True);tr.eval();del sd
vae=AutoencoderKL.from_pretrained(M+'vae',torch_dtype=B);vae.enable_tiling()
p=ZImageImg2ImgPipeline(scheduler=sch,vae=vae,text_encoder=None,tokenizer=tok,transformer=tr)
for n,d in it:
    t=time.time();p(prompt_embeds=E[n],negative_prompt_embeds=[],image=Image.open(f'{pa}/{n}_base.png').convert('RGB'),strength=.42,height=1024,width=576,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator().manual_seed(7)).images[0].save(f'{pa}/{n}_7.png');print('OK',n,round(time.time()-t),'s',flush=True)
