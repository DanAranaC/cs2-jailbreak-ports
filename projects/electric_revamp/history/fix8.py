src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')]);nid[0]=920000
m=load(D+'cubemaps_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld')
i=next(i for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and 'probe' in cl(E,E[i]))
R={'garage':((-1850,-1024,230),(-2098,-1284,64),(-1544,-764,320),'24.0'),
'yard north':((-750,350,200),(-1284,-384,64),(576,1536,864),'48.0'),
'yard south':((-1000,-1000,200),(-1544,-1586,64),(-498,-384,448),'48.0'),
'football':((-2764,-1024,300),(-3552,-2200,64),(-2104,152,704),'48.0'),
'disco':((-1112,-1850,180),(-1536,-2304,64),(-690,-1594,290),'48.0'),
'armory':((-200,-1350,130),(-494,-1600,64),(0,-1100,200),'24.0')}
for nme,(o,lo,hi,vx) in R.items():
    k=clone(E,i);p=pr(E,E[k]);E[k]['a']['origin'][1]=struct.pack('<3f',*o)
    p['box_mins'][1]=' '.join(str(a-b) for a,b in zip(lo,o));p['box_maxs'][1]=' '.join(str(a-b) for a,b in zip(hi,o));p['voxel_size'][1]=vx;p['indoor_outdoor_level'][1]='0' if nme.startswith('yard') else '1'
    w['a']['children'][1].append(k)
open(D+'cubemaps_prefab.vmap','wb').write(save(m));dmx.load(D+'cubemaps_prefab.vmap')
# is each camera point in open space? cast rays against map faces, and list props close by
import re
s=open('/tmp/w.py').read().split("m=load(P")[0].replace("/home/claude/work/chk","/mnt/user-data/outputs/fix4");exec(s)
F=[(mt,p) for _,_,mt,p in faces(load(P+'environment_prefab.vmap')) if 'nodraw' not in mt and 'clip' not in mt and 'trigger' not in mt and 'invisible' not in mt]
def hit(o,ax,sg,p):
    a,b=[q for q in range(3) if q!=ax]
    n=nrm(p)
    if abs(n[ax])<.5: return
    c=0
    for u,v in zip(p,p[1:]+p[:1]):
        if (u[b]>o[b])!=(v[b]>o[b]) and o[a]<(v[a]-u[a])*(o[b]-u[b])/(v[b]-u[b])+u[a]: c^=1
    if c:
        d=(p[0][ax]-o[ax])*sg
        if d>0: return d,n[ax]*sg<0
for nme,(o,*_) in R.items():
    r=[]
    for ax in range(3):
        for sg in(1,-1):
            h=sorted(x+(mt,) for mt,p in F if (x:=hit(o,ax,sg,p)));r.append(('+-'[sg<0]+'xyz'[ax],round(h[0][0]),'front' if h[0][1] else 'BACK',h[0][2][:18]) if h else None)
    print(nme,r)
