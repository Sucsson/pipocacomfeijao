# Vídeo 10 · cortes dos trechos gravados pelo André (31/12/2026) -> /home/claude/v10/seg/*.mp4, 30 fps, sem som.
# (nome, gravação, início, duração, centro x em px, topo y, altura, proporção largura/altura)
import subprocess,sys
D='/home/claude/v10/'; S=D+'seg/'
C=[('bn_canta','Snow_White',47.95,3.1,1330,0,1072,1.2),('bn_perto','Snow_White',90.7,2.9,1330,0,1072,1.2),
 ('fe_cara','Something_There',32.3,3.6,1290,0,1072,1.2),('fe_mao','Something_There',28.4,3.5,1290,0,1072,1.2),('fe_ave','Something_There',24.4,3.6,1200,0,1072,1.2),('fe_neve','Something_There',73.85,2.3,1280,0,1072,1.2),
 ('fe_livro','Something_There',90.0,5.4,1300,0,1072,1.2),('fe_abre','Library_for',34.2,2.6,1330,0,1072,1.2),('fe_bib','Library_for',36.8,9.7,1280,0,1072,1.2),('fe_salao','Beauty',61.65,1.2,1300,0,1072,1.2),('fe_danca','Beauty',31.4,1.22,1200,0,1072,1.2),
 ('ke_olha','Barbie___Main',8.4,6.3,1290,64,940,1.2),('ke_praia','Beach_You',4.7,5.1,1580,64,940,1.2),('ke_sol','Beach_You',15.2,2.2,1500,64,940,1.2),('ke_grupo','Beach_You',31.5,3.2,1330,64,940,1.2),('ke_patins','Barbie___Main',88.1,1.1,1260,64,940,1.2),
 ('ke_luva','Ken_Transforms',29.4,2.6,1330,64,940,1.2),('ke_fala','Ken_Transforms',25.6,2.45,1330,64,940,1.2),('ke_cidade','Ken_Transforms',9.5,4.7,1280,64,940,1.2),('ke_porta','Ken_Transforms',77.0,4.3,1300,64,940,1.2),('ke_monte','Ken_Transforms',5.3,2.1,1220,64,940,1.2),('ke_grupo2','Ken_Transforms',28.15,.98,1200,64,940,1.2)]
if __name__=='__main__':
    for n,f,a,d,cx,y,h,r in C:
        if len(sys.argv)>1 and n not in sys.argv[1:]: continue
        w=int(h*r)//2*2; h=h//2*2; x=max(0,min(2560-w,cx-w//2))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-i',D+f+'.mp4','-t',str(d),'-an','-vf',f'crop={w}:{h}:{x}:{y},scale=1240:-2:flags=lanczos,fps=30','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',S+n+'.mp4'],check=True)
