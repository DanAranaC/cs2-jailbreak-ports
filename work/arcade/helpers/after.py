import sys,re,collections; sys.path.insert(0,'tools')
from vmap import *
P=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
for n in ('environment_prefab','gameplay','lighting_prefab'):
    m=load(P+n+'.vmap'); E=m['E']; print('\n==',n,collections.Counter(e['t'] for e in E).most_common(14))
    kids=world(E)['a']['children'][1]; stray=0
    for k in kids:
        e=E[k]
        if e['t']!='CMapMesh': continue
        try: b=bounds(E,e)
        except Exception as x: print('bounds?',x); break
        c=[(b[0][i]+b[1][i])/2 for i in range(3)]
        if max(map(abs,c))<2: stray+=1
    print('world meshes',sum(E[k]['t']=='CMapMesh' for k in kids),'centred on origin',stray)
    for i,e in entities(E):
        if cls(E,e) in('env_sky','post_processing_volume','light_environment'): print(cls(E,e),{k:v[1] for k,v in props(E,e).items() if re.search('sky|expos|bright|color',k)})
