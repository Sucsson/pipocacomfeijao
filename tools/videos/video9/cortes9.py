# Vídeo 9 · cortes dos trechos gravados pelo André (31/12/2026) -> /home/claude/v9/seg/*.mp4, 30 fps, sem som.
# (nome, gravação, início, duração, centro x em px, topo y, altura, proporção largura/altura)
import subprocess
D='/home/claude/v9/trechos/'; S='/home/claude/v9/seg/'
C=[('ex_mao','exp',84.62,.52,1280,20,1030,1.2),('ex_1234','exp',10.06,1.2,1280,20,1030,1.7),('ex_painel','exp',38.7,1.25,1500,20,1030,1.2),('ex_amarra','exp',69.0,.9,1330,20,1030,1.2),
 ('ex_nervoso','exp',85.25,1.8,1180,20,1030,1.2),('ex_testa','exp',56.72,.7,1300,20,1030,1.2),('ex_choro','exp',35.8,.8,1330,20,1030,1.2),('ex_jaleco','exp',24.14,1.5,1230,20,1030,1.2),('ex_jaleco2','exp',19.8,1.65,1230,20,1030,1.2),
 ('fm_sarg','fmj',90.43,1.33,1240,10,1050,1.2),('fm_sarg2','fmj',29.36,1.7,1330,10,1050,1.2),('fm_cab1','cabelo',4.2,2.4,1330,0,930,1.2),('fm_cab2','cabelo',16.4,2.2,1310,0,930,1.2),('fm_cab3','cabelo',9.0,1.6,1230,0,930,1.2),
 ('fm_marcha','fmj',13.0,2.8,1130,10,1050,1.2),('fm_forma','fmj',31.2,1.6,1430,10,1050,1.2),('fm_fuzil','fmj',23.72,1.3,1250,10,1050,1.5),('fm_pyle','fmj',91.86,1.42,1480,10,1050,1.2),
 ('fm_rosca','rosq',7.0,2.6,1330,0,940,1.2),('fm_flexao','rosq',15.4,6,1280,0,940,1.45),
 ('on_corredor','onda',86.3,1.05,1280,30,1000,1.2),('on_vira','onda',87.45,1.0,1280,30,1000,1.2),('ex_fios','exp',99.7,1.7,1280,20,1030,1.2),('on_patio','onda',7.66,.5,1330,30,1000,1.3),('on_prof','onda',8.8,.75,1280,30,1000,1.2),('on_menino','onda',9.62,.6,1230,30,1000,1.2),('on_loiro','onda',10.3,.8,1000,30,1000,1.2),
 ('on_trio','onda',21.55,.75,1430,30,1000,1.25),('on_karo','onda',22.75,1.2,1330,30,1000,1.2),('on_depe','onda',20.25,1.22,1330,30,1000,1.2),('on_turma','onda',15.2,.85,900,30,1000,1.1),
 ('sa_marco','sala',3.4,1.9,1500,0,1072,1.2),('sa_branco','sala',44.6,1.35,1150,0,1072,1.6),('sa_entra','sala',9.3,1.95,1420,0,1072,1.15),('sa_geral','sala',11.4,4.5,1500,0,1072,1.55),('sa_meio','sala',24.3,1.25,1560,0,1072,1.2),('ma_ele','manson',28.32,1.46,1314,58,950,1.2),('ma_x1','manson',34.55,1.42,1314,58,950,1.2),('ma_x2','manson',36.0,1.4,902,58,950,1.2),('sa_senta','sala',16.4,2.5,1400,0,1072,1.2)]
if __name__=='__main__':
    for n,f,a,d,cx,y,h,r in C:
        w=int(h*r)//2*2; h=h//2*2; x=max(0,min(2560-w,cx-w//2))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-i',D+f+'.mp4','-t',str(d),'-an','-vf',f'crop={w}:{h}:{x}:{y},scale=1240:-2:flags=lanczos,fps=30','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',S+n+'.mp4'],check=True)
