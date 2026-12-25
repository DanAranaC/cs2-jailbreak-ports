import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
f=D+'environment_prefab.vmap';m=load(f);E=m['E'];c=collections.Counter()
for e in E:
    if e['t']!='CMapEntity' or cl(E,e)!='light_omni2': continue
    p=pr(E,e);x,y,z=f3(e['a']['origin'][1]);b=p['brightness_lumens'];o=b[1]
    if abs(x+1400)<1 and -400<y<660: b[1]='520'
    elif (abs(x+1406)<6 or abs(x+1125)<3) and 1060<y<1470: b[1]='400'
    elif abs(x+1434)<2 and abs(y+727)<2: b[1]='310'
    if b[1]!=o: c[o+' -> '+b[1]]+=1
print(c);open(f,'wb').write(save(m));dmx.load(f)
