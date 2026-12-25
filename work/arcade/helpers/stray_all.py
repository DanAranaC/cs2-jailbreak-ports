# Read only. World meshes with no original world/func_detail solid of the same material in the same place.
import re,sys; sys.path.insert(0,'tools')
from vmap import *
P=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_environment_prefab.vmap"
v=open('work/arcade/source/maps/jb_arcade_b6.vmf',encoding='latin1').read()
owner='?'; stack=[]; last=''; pts=[]; mats=set(); S=[]; start=0
for line in v.splitlines():
    s=line.strip()
    if s=='{':
        stack.append(last)
        if last=='solid': pts=[]; mats=set()
        if last in('entity','world'): start=len(S); owner='worldspawn' if last=='world' else '?'
    elif s=='}':
        k=stack.pop()
        if k=='solid' and pts: S.append([owner,[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)],mats])
        if k=='entity':
            for q in S[start:]: q[0]=owner
    elif s.startswith('"classname"') and stack[-1] in('entity','world'): owner=s.split('"')[3]
    elif s.startswith('"plane"'): pts+=[tuple(map(float,x.split())) for x in re.findall(r'\(([^)]+)\)',s)]
    elif s.startswith('"material"') and stack[-1]=='side': mats.add(s.split('"')[3].lower().replace('{','arc_').replace('toolsskybox2d','toolsskybox'))
    else: last=s
W=[q for q in S if q[0] in('worldspawn','func_detail')]
m=load(P); E=m['E']; n=0; out=[]
for k in world(E)['a']['children'][1]:
    if E[k]['t']!='CMapMesh': continue
    n+=1; lo,hi=bounds(E,E[k]); mt={x.lower().replace('materials/','',1).replace('.vmat','') for x in mesh_of(E,E[k])['materials'][1]}
    hit=[q for q in W if q[3]&mt and all(q[1][i]>=lo[i]-2 and q[2][i]<=hi[i]+2 for i in range(3))]
    if not hit: out.append((k,[round(x) for x in lo],[round(x) for x in hi],[x.split('/')[-1] for x in mt][:3]))
print('world meshes',n,'without an original',len(out))
for o in out: print('  ',*o)
print('original world solids',len(W),'by owner',{o:sum(q[0]==o for q in W) for o in('worldspawn','func_detail')})
