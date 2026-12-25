# Read only. For each suspect world mesh: the brush entity it copies, and where the real one is.
import sys; sys.path.insert(0,'tools')
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
def base(E,k): return sorted({x.split('/')[-1] for x in mesh_of(E,E[k])['materials'][1]})
ents=[]
for f in('gameplay','environment_prefab'):
    m=load(D+f+'.vmap'); E=m['E']
    for i,e in entities(E):
        for k in e['a'].get('children',[0,[]])[1]:
            if isinstance(k,int) and k>=0 and E[k]['t']=='CMapMesh':
                lo,hi=bounds(E,E[k]); ents.append((f[:4],cls(E,e),name(E,e),lo,hi,len(stream(E,mesh_of(E,E[k]),'vertexData','position')),base(E,k)))
print('brush entity meshes',len(ents)); env=E; ok=0
for k in world(E)['a']['children'][1]:
    if not(8161<=k<=9149) or E[k]['t']!='CMapMesh': continue
    lo,hi=bounds(E,E[k]); sz=[hi[i]-lo[i] for i in range(3)]; nv=len(stream(E,mesh_of(E,E[k]),'vertexData','position'))
    c=[x for x in ents if x[5]==nv and x[6]==base(E,k) and all(abs(x[4][i]-x[3][i]-sz[i])<.6 for i in range(3))]
    ok+=bool(c)
    print(k,[round(x) for x in lo],nv,'COPY OF',len(c),[(x[1],x[2],[round(q) for q in x[3]]) for x in c[:2]] if c else ('-- NO MATCH',base(E,k)))
print('matched',ok)
