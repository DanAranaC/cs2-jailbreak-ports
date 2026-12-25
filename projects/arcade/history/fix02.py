# One-time edit after fix01. Do not run twice.
import os,re,shutil,sys; sys.path.insert(0,'tools'); sys.argv=['x']
from vmap import *
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; B=r"C:\Joao\arcade_import\before_fix02"; os.makedirs(B)
for f in('environment_prefab','cubemaps_prefab'): shutil.copy2(D+f+'.vmap',B)
src=open('projects/arcade/history/stray_all.py').read().split("W=[q")[0].split("v=open",1)[1]
exec("v=open"+src)   # fills S: [owner, lo, hi, materials] of every original solid
W=[q for q in S if q[0] in('worldspawn','func_detail')]
m=load(D+'environment_prefab.vmap'); E=m['E']; drop=set(); kept=[]
for k in world(E)['a']['children'][1]:
    if E[k]['t']!='CMapMesh' or not 8161<=k<=9016: continue
    lo,hi=bounds(E,E[k]); mt={x.lower().replace('materials/','',1).replace('.vmat','') for x in mesh_of(E,E[k])['materials'][1]}
    real=[q for q in W if (q[3]&mt)-{'tools/toolsnodraw'} and all(q[1][i]<hi[i]-.1 and q[2][i]>lo[i]+.1 or (hi[i]-lo[i]<.2 and q[1][i]<=lo[i]<=q[2][i]) for i in range(3))]
    # nodraw-only pieces: any original solid with nodraw that lies fully inside
    if mt=={'tools/toolsnodraw'}: real=[q for q in W if 'tools/toolsnodraw' in q[3] and all(q[1][i]>=lo[i]-1 and q[2][i]<=hi[i]+1 for i in range(3))]
    (kept.append((k,[round(x) for x in lo],[round(x) for x in hi],sorted(mt),real[:2])) if real else drop.add(k))
print('remove',len(drop)); print('kept, original has something there:',*kept,sep='\n   ')
drop_nodes(m,drop); compact(m); save_checked(m,D+'environment_prefab.vmap')
m=load(D+'cubemaps_prefab.vmap'); E=m['E']; n=0
for i,e in entities(E):
    if cls(E,e)=='env_combined_light_probe_volume' and getp(E,e,'indoor_outdoor_level')=='-2':
        o=origin(e)
        for key in('box_mins','box_maxs'): setp(E,e,key,' '.join('%g'%(float(x)-y) for x,y in zip(getp(E,e,key).split(),o)))
        n+=1; print('light volume',o,getp(E,e,'box_mins'),'|',getp(E,e,'box_maxs'))
assert n==1; save_checked(m,D+'cubemaps_prefab.vmap')
C=A+r"\materials\models\ronniecars\simpsons_sedan"; L=[]
for f in os.listdir(C):
    if f.endswith('.vmat'):
        p=os.path.join(C,f); s=open(p,newline='').read(); t=s.replace('[0.050000 0.050000 0.050000 1.000000]','[0.700000 0.700000 0.700000 1.000000]')
        if t!=s: open(p,'w',newline='').write(t); L.append(p)
open(r'C:\Joao\arcade_import\shiny_list.txt','w').write('\n'.join(L)); print('car materials',len(L))
