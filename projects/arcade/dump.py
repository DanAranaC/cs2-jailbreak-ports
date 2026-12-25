import sys,re,struct; sys.path.insert(0,'tools')
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"
def dump(f,test,mesh=True,io=True):
    E=load(D+f+'.vmap')['E']
    for i,e in entities(E):
        if not test(E,e): continue
        p={k:v[1] for k,v in props(E,e).items() if k not in('classname','targetname','useLocalOffset','local.scales') and v[1] not in('','0','0 0 0','255 255 255','-1','255')}
        print(f[:4],i,cls(E,e),name(E,e) or '-',[round(x,1) for x in origin(e)],[round(x) for x in angles(e)],p)
        if mesh:
            for k in e['a']['children'][1]:
                if E[k]['t']=='CMapMesh': lo,hi=bounds(E,E[k]); print('      mesh',[round(x,1) for x in lo],[round(x,1) for x in hi],[x.split('/')[-1] for x in mesh_of(E,E[k])['materials'][1]])
        if io:
            for c in connections(E,e): print('      ',c['outputName'][1],'>',c['targetName'][1],c['inputName'][1],c['overrideParam'][1],round(struct.unpack('<f',c['delay'][1])[0],2))
