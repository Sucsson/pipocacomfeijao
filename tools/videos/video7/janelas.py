import cv2,numpy as np,subprocess
im=cv2.imread('/home/claude/pipocacomfeijao/tools/videos/video7/arte/05b_janelas_acesas.png'); h,w=im.shape[:2]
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
for i,p in enumerate(P):
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(p)],255); K.append(cv2.GaussianBlur(m,(0,0),3))
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
esc=cv2.LUT(g,np.clip(np.arange(256)*.13+4,0,255).astype(np.uint8)); esc=cv2.add(esc,np.full_like(esc,(14,6,3)))
fps=30; N=int(fps*4.2); ordem=[2,5,6,3,0,7,1,8,9]; ini={k:.7+.27*i-.008*i*i for i,k in enumerate(ordem)}
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p janelas.mp4'.split(),stdin=subprocess.PIPE)
cw=h*9/16
for f in range(N):
    t=f/fps; m=np.zeros((h,w),np.uint8)
    for i in range(10):
        if i==4: continue
        a=np.clip((t-ini[i])/.22,0,1); a=1-a
        if 0<a<1: a=min(1,a*(1.25 if int(t*30)%4<2 else .8))
        m=cv2.max(m,cv2.convertScaleAbs(K[i],alpha=float(a)))
    m3=cv2.merge([m]*3); q=cv2.add(cv2.multiply(im,255-m3,scale=1/255),cv2.multiply(esc,m3,scale=1/255))
    u=t/(N/fps); u=u*u*(3-2*u); z=1.9-0.9*u; W2=cw/z; H2=h/z; cx=(512*(1-u)+ (w-cw/2-10)*u); cy=(800*(1-u)+h/2*u)
    x0=np.clip(cx-W2/2,0,w-W2); y0=np.clip(cy-H2/2,0,h-H2); s=1080/W2
    o=cv2.warpAffine(q,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(1080,1920),flags=cv2.INTER_CUBIC); p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
