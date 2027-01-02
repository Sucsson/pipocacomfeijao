import json,re,sys,glob
D=json.load(open('/home/claude/vis/cat.json'));N=json.load(open('/home/claude/vis/pdf/num.json'));s=open('/home/claude/vis/pdf/faz.py').read();NM=eval(re.search(r'NM=(\{.*?\})',s).group(1))
done={int(x) for f in glob.glob('/home/claude/vis/dir/lote*.txt') for x in re.findall(r'^#(\d+)$',open(f).read(),re.M)}|{N[t] for t in NM}
R=sorted((N[d[0]],d) for d in D if N[d[0]] not in done);print('faltam',len(R))
for n,d in R[:int(sys.argv[1])]:print(f"{n}|{d[0]}|{d[13]}|{d[12]}|{d[8]}|{d[5]}|{d[7]}")
