# One-time edit after fix02: the last two strays.
import sys; sys.path.insert(0,'tools')
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
m=load(D+'environment_prefab.vmap'); E=m['E']; want={(4096,-144,-160),(-752,-800,0)}; drop=set()
for k in world(E)['a']['children'][1]:
    if 8161<=k<=8180 and E[k]['t']=='CMapMesh' and tuple(round(x) for x in bounds(E,E[k])[0]) in want: drop.add(k)
assert len(drop)==2; drop_nodes(m,drop); compact(m); save_checked(m,D+'environment_prefab.vmap'); print('removed 2')
import re,collections
v=open('work/arcade/source/maps/jb_arcade_b6.vmf',encoding='latin1').read()
o=collections.Counter(re.search(r'"classname" "([^"]+)"',b)[1] for b in re.split(r'(?m)^entity\s*$',v)[1:] if re.search(r'(?m)^\tsolid\s*$',b))
n=collections.Counter()
for f in('gameplay','environment_prefab','audio_prefab','cubemaps_prefab','lighting_prefab','nav_prefab'):
    q=load(D+f+'.vmap')['E']
    for i,e in entities(q):
        if any(isinstance(k,int) and k>=0 and q[k]['t']=='CMapMesh' for k in e['a'].get('children',[0,[]])[1]): n[cls(q,e)]+=1
print('brush entities, original -> with a shape now, differences only:',{c:(o[c],n[c]) for c in o if o[c]!=n[c]},'| total',sum(o.values())-o['func_detail'],sum(n.values()))
