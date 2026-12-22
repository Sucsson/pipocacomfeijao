# Prédio que se acende: começa numa janela só e a câmera recua (u de 0 a 1). Devolve 1080x1560.
import cv2,numpy as np,os
im=cv2.imread(os.path.dirname(os.path.abspath(__file__))+'/arte/05b_janelas_acesas.png'); h,w=im.shape[:2]
P=[[(434,358),(430,215),(470,170),(540,150),(612,155),(620,172),(622,318)],
[(757,275),(752,112),(800,70),(870,48),(935,50),(945,72),(948,232)],
[(418,622),(415,490),(455,445),(530,425),(612,425),(620,445),(622,595)],
[(757,570),(752,410),(800,368),(880,345),(955,350),(964,375),(966,535)],
[(400,905),(402,755),(445,712),(520,690),(608,692),(620,715),(622,888)],
[(757,872),(755,712),(805,672),(885,652),(962,655),(972,680),(974,857)],
[(393,1155),(393,1030),(435,990),(520,975),(605,985),(620,1005),(622,1147)],
[(757,1142),(755,1005),(805,970),(885,957),(965,960),(978,985),(978,1135)],
[(385,1420),(388,1290),(435,1250),(520,1235),(605,1245),(620,1268),(622,1420)],
[(757,1425),(757,1285),(805,1248),(885,1235),(970,1240),(985,1265),(988,1425)]]
K=[]
for p in P:
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(p)],255); K.append(cv2.GaussianBlur(m,(0,0),3))
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); esc=cv2.add(cv2.LUT(g,np.clip(np.arange(256)*.13+4,0,255).astype(np.uint8)),np.full_like(im,(14,6,3)))
INI={k:.20+.062*i for i,k in enumerate([2,5,6,3,0,7,1,8,9])}      # fração da cena em que cada janela acende
def janelas(u):
    u=min(1,max(0,u)); m=np.zeros((h,w),np.uint8)
    for i,t0 in INI.items():
        a=1-min(1,max(0,(u-t0)/.05)); a=min(1,a*(1.25 if int(u*110)%4<2 else .8)) if 0<a<1 else a
        if a>0: m=cv2.max(m,cv2.convertScaleAbs(K[i],alpha=float(a)))
    m3=cv2.merge([m]*3); q=cv2.add(cv2.multiply(im,255-m3,scale=1/255),cv2.multiply(esc,m3,scale=1/255))
    k=u*u*(3-2*u); z=1.95-.95*k; b=min(w/1080,h/1560)/z; W2,H2=1080*b,1560*b; cx=505*(1-k)+w/2*k; cy=800*(1-k)+h/2*k; x=min(max(cx-W2/2,0),w-W2); y=min(max(cy-H2/2,0),h-H2)
    return cv2.warpAffine(q,np.float32([[1/b,0,-x/b],[0,1/b,-y/b]]),(1080,1560),flags=cv2.INTER_CUBIC)
