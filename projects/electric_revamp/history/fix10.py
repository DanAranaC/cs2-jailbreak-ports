import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')]);nid[0]=930000
OUT='/mnt/user-data/outputs/fix4/ba_jail_electric_revamp_f3_'
c=collections.Counter();log=[]
_r=open('/tmp/rooms.py').read();ns={};exec(_r,ns);ray=ns['ray'];AX=ns['AX']
D=OUT
m=load(D+'environment_prefab.vmap');E=m['E']
for e in E:
    if e['t']!='CMapEntity' or cl(E,e)!='light_omni2': continue
    p=pr(E,e);x,y,z=o=f3(e['a']['origin'][1]);lm=float(p['brightness_lumens'][1]);old=lm
    if abs(x+640)<1 and abs(y+766)<1: y=-815;e['a']['origin'][1]=struct.pack('<3f',x,y,z);c['infirmary light moved']+=1
    if -2000<x<-1690 and -1200<y<-830: lm=650
    disco=-1536<x<-690 and -2304<y<-1594;cell=-1420<x<-1100 and -400<y<1470
    if not disco and not cell:
        d=min(ray((x,y,z),a)[0] for a in AX);lm=min(lm,max(100,.25*d*d))
    if 490<x<580 and 1600<y<1830: lm=min(lm,130)
    lm=round(lm/10)*10
    if lm!=old: p['brightness_lumens'][1]=str(int(lm));log.append(([round(q) for q in(x,y,z)],int(old),int(lm)))
print(len(log),'lamps changed');[print(' ',*l) for l in log]
open(D+'environment_prefab.vmap','wb').write(save(m));dmx.load(D+'environment_prefab.vmap')
m=load(D+'gameplay.vmap');E=m['E']
for e in E:
    if e['t']=='CMapEntity' and cl(E,e)=='func_door':
        p=pr(E,e)
        if p['targetname'][1] in('','kitchen_vent','rz_secret1') and f3(e['a']['origin'][1])[0]>-1700: p['lightmapstatic']=[5,'1'];c['secret doors block light']+=1
open(D+'gameplay.vmap','wb').write(save(m));dmx.load(D+'gameplay.vmap')
m=load(D+'cubemaps_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld')
V=[(i,pr(E,E[i])) for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and 'probe' in cl(E,E[i])]
for i,p in V:
    if p['indoor_outdoor_level'][1]=='-2':
        o=(-750,350,200);E[i]['a']['origin'][1]=struct.pack('<3f',*o)
        p['box_mins'][1]=' '.join(str(a-b) for a,b in zip((-3600,-2304,-514),o));p['box_maxs'][1]=' '.join(str(a-b) for a,b in zip((1256,3272,864),o));c['map-wide volume fixed']+=1
R=[('upper hall',(-200,-832,342),(-256,-1590,284),(-144,-64,400)),('upper hall 2',(64,-144,342),(-144,-208,284),(584,-62,400)),
('infirmary',(-640,-900,110),(-728,-1150,60),(-506,-746,180)),('room by infirmary',(-640,-496,112),(-774,-702,60),(-506,-338,180)),
('secret corridor',(-1572,-1231,243),(-1600,-1930,180),(-1551,-958,322)),('office hall',(-60,2999,154),(-588,2938,84),(396,3068,228)),
('office room',(-75,3151,154),(-245,3068,84),(65,3274,228)),('tower',(-442,3016,677),(-572,2938,628),(-252,3076,750)),
('ladder shaft',(536,1769,416),(492,1708,60),(580,1828,748)),('shaft passage',(538,1680,360),(492,1460,60),(580,1708,412)),
('room A',(-790,2140,154),(-1024,1812,62),(-572,2430,260)),('room B',(-790,2690,154),(-1024,2434,62),(-572,2948,260)),
('low tunnel',(-622,2144,-64),(-820,2108,-100),(-290,2308,-14)),('deep tunnel',(-384,-172,-452),(-420,-1195,-516),(-350,1027,-420)),
('east tunnel',(596,-530,84),(556,-1218,28),(628,-100,132)),('trap room',(-126,700,-38),(-196,505,-92),(-66,939,4)),
('stands south',(-2688,-2144,619),(-3556,-2204,563),(-1974,-2084,699)),('stands north',(-2663,96,619),(-3556,36,563),(-1974,156,699)),
('solitary',(-1434,-727,125),(-1532,-828,62),(-1326,-620,196))]
for nme,o,lo,hi in R:
    assert all(l<q<h for l,q,h in zip(lo,o,hi)),nme
    k=clone(E,V[0][0]);p=pr(E,E[k]);E[k]['a']['origin'][1]=struct.pack('<3f',*o)
    p['box_mins'][1]=' '.join(str(a-b) for a,b in zip(lo,o));p['box_maxs'][1]=' '.join(str(a-b) for a,b in zip(hi,o));p['voxel_size'][1]='24.0';p['indoor_outdoor_level'][1]='1'
    w['a']['children'][1].append(k);c['rooms']+=1
    r=[ray(o,a) for a in AX];print(nme,'rays -x+x-y+y-z+z',[round(min(r[j][0],9999)) for j in(1,0,3,2,5,4)],'box',[round(o[q]-lo[q]) if s else round(hi[q]-o[q]) for q in range(3) for s in(1,0)])
open(D+'cubemaps_prefab.vmap','wb').write(save(m));dmx.load(D+'cubemaps_prefab.vmap');print(c,'volumes',len(V)+len(R))
