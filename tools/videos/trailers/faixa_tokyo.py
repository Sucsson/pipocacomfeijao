# Faixa do card Tokyo Sonata com a cabeça do pai e o desenho da criança (02/01/2027, André). Base: cf2/tokyo.png (fotografar_cards.py). Troca só a faixa de arvore/c-tokyo.jpg.
import cv2,numpy as np
s=open('faixa_familia.py').read().split("for n in A:faixa(n)")[0]
s=s.replace("[0,te-.30,te-.06,te+.05,.80,.87,1],[0,.05,.26,.88,.84,.46,.42]","[0,.17,.27,.36,.80,.87,1],[0,.04,.45,.9,.9,.46,.3]");exec(s)
A={'tokyo':('arvore/f6.jpg',.457,.158,.82,.428,.3)};faixa('tokyo')
n=cv2.resize(cv2.imread('cf2/tokyo_f.png'),(744,1360),interpolation=cv2.INTER_AREA);o=cv2.imread('arvore/c-tokyo.jpg');o[:180]=n[:180];cv2.imwrite('arvore/c-tokyo.jpg',o,[1,92])
