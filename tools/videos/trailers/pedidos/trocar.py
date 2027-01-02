import re,sys,glob
T={f:open(f).read() for f in glob.glob('lote*.txt')}
for l in open(sys.argv[1]).read().strip().split('\n'):
    k,v=l.split('|',1);n,i=k.split('.');ok=0
    for f,t in T.items():
        u,c=re.subn(rf'(?ms)(^#{n}\n(?:(?!^#).)*?^){i}\. [^\n]*',lambda m:m.group(1)+f'{i}. {v}',t);T[f]=u;ok+=c
    assert ok==1,(k,ok)
for f,t in T.items():open(f,'w').write(t)
