import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
c=collections.Counter();ex=set()
m=load(D+'environment_prefab.vmap');E=m['E']
for e in E:
    if e['t']!='CMapEntity': continue
    p=pr(E,e)
    if p['classname'][1]!='light_omni2': continue
    x,y,z=f3(e['a']['origin'][1]);o=float(p['brightness_lumens'][1])
    if -1536<x<-690 and -2304<y<-1594: k,f='disco',4
    elif abs(x+1400)<1 and -400<y<660: k,f='cells',1.75
    elif (abs(x+1406)<6 or abs(x+1125)<3) and 1060<y<1470: k,f='radio cells',1.75
    else: k,f='other rooms',2.7
    v=str(int(min(4000,round(o*f/10)*10)));p['brightness_lumens'][1]=v;c[k]+=1;ex.add((k,int(o),v))
for e in E:
    if e['t']=='CMapEntity' and pr(E,e)['classname'][1]=='light_barn': pr(E,e)['brightness_lumens'][1]='2600';c['disco colors']+=1
print(c,sorted(ex));open(D+'environment_prefab.vmap','wb').write(save(m));dmx.load(D+'environment_prefab.vmap')
m=load(SRC+'lighting_prefab.vmap');E=m['E']
for e in E:
    if e['t']!='CMapEntity': continue
    p=pr(E,e)
    if p['classname'][1]=='post_processing_volume': p['maxexposure'][1]='1.1';p['exposurespeedup'][1]='1';c['exposure']+=1
    if p['classname'][1]=='light_environment': p['brightness'][1]='1.8';c['sun']+=1
open(D+'lighting_prefab.vmap','wb').write(save(m));dmx.load(D+'lighting_prefab.vmap');print(c)
