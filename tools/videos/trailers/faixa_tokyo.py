# Faixa do card Tokyo Sonata com o pai de costas, o desenho e o quarto (02/01/2027, André). Base: cf2/tokyo.png (fotografar_cards.py). Troca só a faixa de arvore/c-tokyo.jpg.
import cv2,numpy as np
s=open('faixa_familia.py').read().split("for n in A:faixa(n)")[0]
s=s.replace("[0,te-.30,te-.06,te+.05,.80,.87,1],[0,.05,.26,.88,.84,.46,.42]","[0,.24,.34,.42,.80,.87,1],[0,.25,.75,.95,.95,.5,.3]");exec(s)
A={'tokyo':('arvore/f6.jpg',.5,.2,0.50,.575,.3)};faixa('tokyo')
n=cv2.resize(cv2.imread('cf2/tokyo_f.png'),(744,1360),interpolation=cv2.INTER_AREA);o=cv2.imread('arvore/c-tokyo.jpg');o[:180]=n[:180];cv2.imwrite('arvore/c-tokyo.jpg',o,[1,92])
