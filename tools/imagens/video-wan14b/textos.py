import torch,gc
from transformers import AutoTokenizer,UMT5EncoderModel
torch.set_grad_enabled(False);M='/home/claude/z/w/'
P=dict(
riso="Cinematic close-up, static camera. The woman laughs out loud with genuine joy, her shoulders shake, her head tilts back slightly and returns, her eyes squeeze shut and open again. The red clown nose stays on her nose. Dark purple wall behind her. Photorealistic film, natural facial movement, soft cinematic light.",
serio="Cinematic close-up, static camera. The woman stares straight into the camera with a serious, controlled expression. She breathes slowly, blinks once, and a tiny muscle moves at the corner of her mouth as she holds back a smile. Dark purple wall behind her. Photorealistic film, subtle natural facial movement, soft cinematic light.",
jantar="Cinematic shot, static camera. At an elegant dinner, a waiter's hand in a white glove lifts the silver dome upward and out of the frame, steam rises, revealing a set of dentures served on the white plate. The two men in tuxedos behind lower their eyes to look at the plate, puzzled. Photorealistic film, natural movement, warm candle light, purple velvet curtain.",
camarim="Cinematic shot, the camera slowly pushes in. An old man seen from behind sits still in front of a dressing room mirror with glowing light bulbs, he breathes slowly and lowers his head a little. A curly brown wig lies on the table beside him. Dark purple room. Photorealistic film, melancholic, subtle natural movement.",
bola="Cinematic shot, static camera. A small red ball rolls slowly along the polished dark marble table toward the camera. The executives in suits sitting on both sides turn their heads and follow the ball with their eyes in silence. Purple wall. Photorealistic film, natural movement.")
tok=AutoTokenizer.from_pretrained(M+'tokenizer');te=UMT5EncoderModel.from_pretrained(M+'text_encoder',dtype=torch.bfloat16)
o={}
for k,p in P.items():
  t=tok(p,return_tensors='pt');h=te(t.input_ids,attention_mask=t.attention_mask).last_hidden_state[0].float()
  e=torch.zeros(512,h.shape[1]);e[:h.shape[0]]=h;o[k]=e;print(k,h.shape,h.std().item(),flush=True)
torch.save(o,'textos.pt')
