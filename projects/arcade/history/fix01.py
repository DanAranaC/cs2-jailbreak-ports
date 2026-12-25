# One-time edit after the import. Do not run twice.
import sys; sys.path.insert(0,'tools')
from vmap import *
P=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
REN={'materials/simpsons/{%s.vmat'%n:'materials/simpsons/arc_%s.vmat'%n for n in('branch1','sewerladder','simpladder','simptrees')}
REN['materials/tools/toolsskybox2d.vmat']='materials/tools/toolsskybox.vmat'
for n in('environment_prefab','gameplay'):
    f=P+n+'.vmap'; m=load(f); E=m['E']; ren={}
    def fix(x):
        if isinstance(x,str) and x.lower() in REN: ren[x]=ren.get(x,0)+1; return REN[x.lower()]
        return x
    for e in E:
        for k,v in e['a'].items():
            if v[0]==5: v[1]=fix(v[1])
            elif v[0]==37: v[1]=[fix(x) for x in v[1]]
    drop=set()
    for k in world(E)['a']['children'][1]:
        e=E[k]
        if e['t']=='CMapMesh':
            lo,hi=bounds(E,e)
            if max(abs(lo[i]+hi[i])/2 for i in range(3))<2: drop.add(k)
    # wider look: anything else small near the origin, only reported
    for k in world(E)['a']['children'][1]:
        e=E[k]
        if e['t']=='CMapMesh' and k not in drop:
            lo,hi=bounds(E,e); c=[(lo[i]+hi[i])/2 for i in range(3)]
            if max(map(abs,c))<64: print('near origin, kept:',[round(x,1) for x in c],[round(hi[i]-lo[i]) for i in range(3)])
    assert len(drop)==(56 if n=='environment_prefab' else 0),len(drop)
    if drop: drop_nodes(m,drop); compact(m)
    save_checked(m,f); print(n,'renamed',ren,'removed',len(drop))
