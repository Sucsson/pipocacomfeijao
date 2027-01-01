# Vídeo 11 · cortes dos trechos gravados pelo André (31/12/2026) -> /home/claude/v11/seg/*.mp4, 30 fps, sem som.
# gravações de celular já giradas (2532 x 1170): t1 = trailer O Palhaço, t2 = trailer Patch Adams, t3 = cena da ala (Patch Adams)
# (nome, gravação, início, duração, centro x, topo y, altura, proporção largura/altura)
import subprocess,sys
D='/home/claude/v11/tr/'; S='/home/claude/v11/seg/'; A,B=(26,1116),(150,868)
C=[('pa_dupla','t1',20.88,2.38,1265,*A),('pa_zaira','t1',18.52,2.24,1290,*A),('pa_cara','t1',12.42,1.88,1200,*A),('pa_ri','t1',16.78,1.10,1330,*A),('pa_plateia','t1',8.74,.60,1265,*A),
 ('pa_so','t1',26.48,1.80,1290,*A),('pa_triste','t1',28.40,6.3,1230,*A),('pa_limpo','t1',78.55,.85,1700,*A),('pa_onibus','t1',76.08,1.95,1100,*A),('pa_moto','t1',82.05,.79,1330,*A),('pa_papel','t1',82.93,1.32,1330,*A),
 ('pa_balcao','t1',85.68,2.0,1330,*A),('pa_vento','t1',91.35,1.15,900,*A),('pa_ring','t1',98.93,.80,1270,*A),('pa_festa','t1',105.25,0.8,1274,*A),('pa_costas','t1',110.75,1.43,1258,50,536),
 ('pt_ala','t3',1.0,3.5,1265,*B),('pt_entra','t3',4.70,5.2,1330,*B),('pt_olha','t3',40.6,1.18,1180,*B),('pt_bandeja','t3',41.9,1.78,1200,*B),('pt_mao','t3',49.9,1.95,1290,*B),('pt_vira','t3',53.7,1.52,930,*B),
 ('pt_nariz','t3',56.95,2.6,985,*B),('pt_menina','t3',55.35,1.42,1330,*B),('pt_riem','t2',29.76,.92,1560,*A),('pt_diretor','t2',57.48,2.18,830,*A),('pt_corredor','t2',51.0,1.12,1265,*A),('pt_osso','t2',93.06,1.62,1390,*A),
 ('pt_nome','t3',73.2,4.35,1250,*B),('pt_mao_menina','t3',79.0,3.3,1400,*B)]
if __name__=='__main__':
    for n,f,a,d,cx,y,h in C:
        if d<=0 or (len(sys.argv)>1 and n not in sys.argv[1:]): continue
        w=int(h*1.2)//2*2; h=h//2*2; x=max(232,min(2300-w,cx-w//2))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-i',D+f+'.mp4','-t',str(d),'-an','-vf',f'crop={w}:{h}:{x}:{y},scale=1240:-2:flags=lanczos,fps=30','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',S+n+'.mp4'],check=True)
