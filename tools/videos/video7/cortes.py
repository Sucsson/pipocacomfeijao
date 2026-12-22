import subprocess,glob
U='/mnt/user-data/uploads/'
F=dict(hv='*Hill_Valley*',hb='*HoverBoard*',la='*Power_Laces*',fi='*Fired*',ela='*beach*',me='*Cityscape*14-59*',sh='*Shift*',mad='*madhouse*',re='*Retro*',na='*Nature*')
C=dict(hv='1902:1030:328:22',hb='1902:1030:328:22',la='1902:1064:328:4',fi='1870:1064:344:4',ela='1902:1020:328:26',me='1410:1050:576:14',sh='920:1000:826:36',mad='1902:1064:328:4',re='1902:1064:328:4',na='1902:1064:328:4')
S=dict(hv_carro=('hv',17.5,5),hb_skate=('hb',22.6,4),la_tenis=('la',.9,4.5),fi_tv=('fi',9.2,4.5),fi_ini=('fi',0,3),
ela_por=('ela',65,7),ela_bolso=('ela',51,4.5),ela_ri=('ela',55,6),ela_deita=('ela',6,6),ela_luz=('ela',72.4,5),ela_trem=('ela',78,12),
me_trem=('me',4,7),me_cid=('me',19,8),me_rua=('me',33,6),me_torre=('me',42,10),sh_corr=('sh',8,7),sh_marcha=('sh',17,8),sh_elev=('sh',55,14),

na_cid=('na',26,8),re_malk=('re',3,6),na_malk=('na',10.5,5),na_cofre=('na',44,6),re_cofre=('re',38,7),re_cont=('re',17,7),re_vulto=('re',55,6))
# recortes finais (enquadramento próprio): nome -> (fonte, início, duração, crop)
E=dict(hv_beco=('hv',3.2,4.5,'1902:900:328:52'),hv_carro=('hv',19.2,3.6,'1902:930:328:22'),fi_marty=('fi',7.0,2.4,C['fi']),
mad_fim=('mad',7.4,2.25,'1902:1000:328:4'),mad_agua=('mad',0,2.3,'1902:1000:328:4'),mad_homem=('mad',2.5,2.0,'1180:620:700:4'),
mad_ri=('mad',5.2,2.4,'1180:620:480:4'),re_malk=('re',4.2,3.9,'1902:1064:328:4'))
S={**{n:(k,a,d,C[k]) for n,(k,a,d) in S.items()},**E}
if __name__=='__main__':
    for n,(k,a,d,c) in S.items():
        f=glob.glob(U+F[k])[0]
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',f,'-an','-vf',f'crop={c},fps=30,scale=1100:-2:flags=lanczos','-c:v','libx264','-crf','14','-preset','veryfast',f'seg/{n}.mp4'],check=True)
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'seg/{n}.mp4','-vf',f"fps={8/d},scale=230:206:force_original_aspect_ratio=decrease,pad=230:215:0:0,drawtext=text='{n}':x=4:y=195:fontsize=16:fontcolor=white,tile=8x1",'-frames:v','1',f'fc/s_{n}.png'],check=True)
