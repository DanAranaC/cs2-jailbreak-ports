import sys; sys.path.insert(0,'tools')
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
for f in('cubemaps_prefab','lighting_prefab','environment_prefab'):
    m=load(D+f+'.vmap'); E=m['E']; r=[]
    for i,e in entities(E):
        if cls(E,e)=='env_combined_light_probe_volume':
            lo=[float(x) for x in getp(E,e,'box_mins').split()]; hi=[float(x) for x in getp(E,e,'box_maxs').split()]
            r.append((max(h-l for h,l in zip(hi,lo)),i,origin(e),lo,hi,getp(E,e,'indoor_outdoor_level')))
    r.sort(key=lambda x:x[0],reverse=True); print(f,len(r))
    for x in r[:4]: print('  ',x)
