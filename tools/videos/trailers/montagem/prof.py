# profundidade de cada cena (Depth Anything V2 Small, Apache-2.0): dá o movimento de câmera em 3D
import sys,torch,numpy as np,cv2
from PIL import Image
from transformers import pipeline
p=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Small-hf')
for f in sys.argv[1:]:
    d=p(Image.open(f).convert('RGB'))['predicted_depth'].squeeze().numpy();d=(d-d.min())/(d.max()-d.min());d=cv2.resize(d.astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC)
    d=cv2.GaussianBlur(cv2.dilate(d,np.ones((13,13))),(0,0),9);cv2.imwrite(f.replace('.png','_d.png'),(d*255).clip(0,255).astype(np.uint8));print(f)
