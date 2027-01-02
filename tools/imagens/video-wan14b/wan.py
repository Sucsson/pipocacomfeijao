# Wan2.2 I2V A14B (4 passos, lightx2v, Apache-2.0) só CPU: um bloco por vez na memória
import torch,torch.nn.functional as F,math,time,sys,os
from safetensors import safe_open
torch.set_grad_enabled(False);B=torch.bfloat16;D=5120;NH=40;HD=128
DIR={'h':'mod/wan2.2_i2v_A14b_high_noise_scaled_fp8_e4m3_lightx2v_4step_1030_split/','l':'mod/wan2.2_i2v_A14b_low_noise_scaled_fp8_e4m3_lightx2v_4step_split/'}
def carrega(f):
  d={}
  with safe_open(f,'pt') as s:
    ks=set(s.keys())
    for k in ks:
      if k.endswith('_scale'):continue
      t=s.get_tensor(k)
      if t.dtype==torch.float8_e4m3fn:t=t.to(B)*s.get_tensor(k+'_scale').to(B)
      d[k]=t
  return d
def lin(x,d,n):return F.linear(x.to(B),d[n+'.weight'].to(B),d[n+'.bias'].to(B))
def rms(x,w):x=x.float();return (x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+1e-6)*w).to(B)
def rope(f,h,w):
  def fr(d):return 1/(10000**(torch.arange(0,d,2).double()/d))
  dt=HD-4*(HD//6);dh=2*(HD//6);a=[torch.outer(torch.arange(n).double(),fr(k)) for n,k in((f,dt),(h,dh),(w,dh))]
  g=torch.cat([a[0][:,None,None].expand(f,h,w,-1),a[1][None,:,None].expand(f,h,w,-1),a[2][None,None].expand(f,h,w,-1)],-1).reshape(f*h*w,-1)
  return g.cos().float(),g.sin().float()
def rot(x,r):
  c,s=r;x=x.float();a,b=x[...,::2],x[...,1::2];return torch.stack([a*c-b*s,a*s+b*c],-1).flatten(-2).to(B)
def cab(x):return x.view(1,-1,NH,HD).transpose(1,2)
def at(q,k,v):return F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(1,-1,D)
def bloco(x,e,ctx,r,d,i):
  p=f'blocks.{i}.';m=(d[p+'modulation']+e).chunk(6,1)
  ln=lambda y:F.layer_norm(y.float(),(D,),eps=1e-6)
  y=(ln(x)*(1+m[1])+m[0]).to(B);s=p+'self_attn.'
  q=rot(cab(rms(lin(y,d,s+'q'),d[s+'norm_q.weight'])),r);k=rot(cab(rms(lin(y,d,s+'k'),d[s+'norm_k.weight'])),r);v=cab(lin(y,d,s+'v'))
  x=x+lin(at(q,k,v),d,s+'o').float()*m[2];del q,k,v
  y=F.layer_norm(x,(D,),d[p+'norm3.weight'],d[p+'norm3.bias'],1e-6).to(B);s=p+'cross_attn.'
  q=cab(rms(lin(y,d,s+'q'),d[s+'norm_q.weight']));k=cab(rms(lin(ctx,d,s+'k'),d[s+'norm_k.weight']));v=cab(lin(ctx,d,s+'v'))
  x=x+lin(at(q,k,v),d,s+'o').float()
  y=(ln(x)*(1+m[4])+m[3]).to(B)
  o=torch.cat([lin(F.gelu(lin(c,d,p+'ffn.0'),approximate='tanh'),d,p+'ffn.2').float() for c in y.split(4096,1)],1)
  return x+o*m[5]
def passo(lat,cond,t,txt,qual,log=None):
  P=DIR[qual];n=carrega(P+'non_block.safetensors')
  x=F.conv3d(torch.cat([lat,cond],0)[None].float(),n['patch_embedding.weight'].float(),n['patch_embedding.bias'].float(),stride=(1,2,2))
  _,_,f,h,w=x.shape;x=x.flatten(2).transpose(1,2);r=rope(f,h,w)
  half=128;a=float(t)*torch.pow(10000,-torch.arange(half).double()/half);e=torch.cat([a.cos(),a.sin()])[None].float()
  L=lambda y,k:F.linear(y,n[k+'.weight'].float(),n[k+'.bias'].float())
  e=L(F.silu(L(e,'time_embedding.0')),'time_embedding.2');e0=L(F.silu(e),'time_projection.1').view(1,6,D)
  ctx=L(F.gelu(L(txt[None].float(),'text_embedding.0'),approximate='tanh'),'text_embedding.2').to(B)
  for i in range(40):
    T=time.time();d=carrega(P+f'block_{i}.safetensors');T1=time.time();x=bloco(x,e0,ctx,r,d,i);del d
    if log and i%10==0:log('  bloco',i,'carga',round(T1-T,1),'conta',round(time.time()-T1,1))
  m=(n['head.modulation']+e[:,None]).chunk(2,1)
  x=L(F.layer_norm(x,(D,),eps=1e-6)*(1+m[1])+m[0],'head.head')
  return x.view(f,h,w,1,2,2,16).permute(6,0,3,1,4,2,5).reshape(16,f,h*2,w*2)
