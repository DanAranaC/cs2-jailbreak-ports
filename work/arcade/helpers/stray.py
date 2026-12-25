import sys,collections; sys.path.insert(0,'tools')
from vmap import *
P=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_environment_prefab.vmap"
m=load(P); E=m['E']
for k in world(E)['a']['children'][1]:
    e=E[k]
    if e['t']!='CMapMesh': continue
    b=bounds(E,e); o=origin(e); c=[(b[0][i]+b[1][i])/2 for i in range(3)]
    if max(map(abs,c))<2: print([round(x) for x in o],[round(b[1][i]-b[0][i]) for i in range(3)])
