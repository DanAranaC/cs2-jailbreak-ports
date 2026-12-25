# Read only: what did the original have near 0 0 0, and what is there now?
import re,sys; sys.path.insert(0,'tools')
from vmap import *
R=r"C:\Joao\arcade_import\addon_backup\content\maps\prefabs\jb_arcade_b6\jb_arcade_b6_environment_prefab.vmap"
P=R.replace(r"C:\Joao\arcade_import\addon_backup\content",r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade")
v=open('work/arcade/source/maps/jb_arcade_b6.vmf',encoding='latin1').read()
owner='?'; depth=0; stack=[]; last=''; pts=[]; mats=set(); S=[]
for line in v.splitlines():
    s=line.strip()
    if s=='{':
        stack.append(last)
        if last=='solid': pts=[]; mats=set()
        if last=='entity': owner='?'; start=len(S)
        if last=='world': start=len(S); owner='worldspawn'
    elif s=='}':
        k=stack.pop()
        if k=='solid' and pts:
            lo=[min(p[i] for p in pts) for i in range(3)]; hi=[max(p[i] for p in pts) for i in range(3)]
            S.append([owner,lo,hi,mats,k])
        if k=='entity':
            for q in S[start:]: q[0]=owner
    elif s.startswith('"classname"') and stack and stack[-1] in('entity','world'): owner=s.split('"')[3]
    elif s.startswith('"plane"'): pts+=[tuple(map(float,x.split())) for x in re.findall(r'\(([^)]+)\)',s)]
    elif s.startswith('"material"') and stack[-1]=='side': mats.add(s.split('"')[3].lower())
    else: last=s
print('original solids',len(S))
near=[q for q in S if max(abs(q[1][i]+q[2][i])/2 for i in range(3))<800 and all(q[1][i]<200 and q[2][i]>-200 for i in range(3))]
print('original solids touching the +-200 box round 0 0 0:',len(near))
for q in near[:40]: print('  ',q[0],[round(x) for x in q[1]],[round(x) for x in q[2]],sorted(q[3])[:3])
for tag,f in(('backup',R),('now',P)):
    m=load(f); E=m['E']; n=0; big=[]
    for k in world(E)['a']['children'][1]:
        if E[k]['t']!='CMapMesh': continue
        lo,hi=bounds(E,E[k])
        if all(lo[i]<200 and hi[i]>-200 for i in range(3)):
            n+=1; ms=E[k]; big.append((k,[round(x) for x in lo],[round(x) for x in hi],[x.split('/')[-1] for x in mesh_of(E,ms)['materials'][1]][:4]))
    print('==',tag,'meshes touching that box',n)
    if tag=='now':
        for b in big: print('  ',*b)
