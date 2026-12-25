import re,collections
v=open('source/jb_arcade_b6.original.vmf',encoding='latin1').read()
import math
def solids(t):
    for m in re.finditer(r'\n\t+solid\n\t+\{(.*?)\n\t{1,2}\}(?=\n)',t,re.S): yield m[1]
out=collections.Counter(); ex=[]
for s in re.split(r'\n\s*solid\s*\n',v)[1:]:
    s=re.split(r'\n\s*(?:entity|connections)\s*\n',s)[0]
    for pl,mat in re.findall(r'"plane" "([^"]+)"\s+"smoothing_groups" "[^"]*"\s+"material" "([^"]+)"',s):
        if mat.lower().startswith('tools/') and 'clip' not in mat.lower(): continue
        p=[tuple(map(float,x.split())) for x in re.findall(r'\(([^)]+)\)',pl)]
        a=[p[1][i]-p[0][i] for i in range(3)]; b=[p[2][i]-p[0][i] for i in range(3)]
        n=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]); l=math.sqrt(sum(x*x for x in n)) or 1
        nz=-n[2]/l
        if 0.2<abs(nz)<0.7:
            c=[sum(q[i] for q in p)/3 for i in range(3)]
            out[(round(abs(nz),2),mat)]+=1; ex.append((mat,[round(x) for x in c],round(nz,2)))
print(*out.most_common(25),sep='\n')
