import re,json,sys
t=open(sys.argv[1]).read();B=re.split(r'^#(\d+)\n',t,flags=re.M)[1:];I=[]
for n,b in zip(B[::2],B[1::2]):
    I.append(int(n));k=[l[:2] for l in b.strip().split('\n')]
    if k!=['G:','S:','M:','C:','T:','W:','1.','2.','3.','4.','5.','6.','7.']:print('ERRO',n,k)
print(len(I),len(set(I)),len(t.split()),I[0],I[-1])
