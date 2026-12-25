import sys,struct,math,copy,collections,glob,re;sys.path.insert(0,'/home/claude/scripts');sys.path.insert(0,'/tmp')
from dmxw import *
src=open('/home/claude/scripts/fix4.py').read();exec(src[src.index('def pr('):src.index('# environment')].replace('def swap','def swap'))
dot=lambda a,b:sum(x*y for x,y in zip(a,b));cr=lambda a,b:[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
nm=lambda a:[x/math.sqrt(dot(a,a)) for x in a]
V=collections.defaultdict(list)
for f in glob.glob('/home/claude/work/wm/w_*_refs/mesh/*lod0.dmx'):
    w=re.search(r'wm/(w_\w+?)_refs/',f)[1]
    for e in dmx.load(f):
        if e['_t']=='DmeVertexData' and e['_n']=='bind' and e.get('position$0'): V[w]+=e['position$0']
def pose(w,pad,utgt):
    if 'elite' in w: F,U=[0,-1,0],[0,0,1]
    else:
        c1,c2=[.05,-.03,1.0],[-.57,-.82,0.0];a=math.radians(20);F=nm([math.cos(a)*y+math.sin(a)*x for x,y in zip(c1,c2)]);U=nm([math.cos(a)*x-math.sin(a)*y for x,y in zip(c1,c2)])
    U=nm([u-dot(U,F)*f for u,f in zip(U,F)]);L=cr(F,U);Ft=[0,0,1];Lt=cr(Ft,utgt)
    R=[[Ft[i]*F[j]+utgt[i]*U[j]+Lt[i]*L[j] for j in range(3)] for i in range(3)]
    ctr=[0,0,0]
    ext=[]
    for ax in(F,U,L):
        d=[dot(p,ax) for p in V[w]];m=(min(d)+max(d))/2;ext.append(round(max(d)-min(d),1));ctr=[c+m*x for c,x in zip(ctr,ax)]
    org=[pad[i]-dot(R[i],ctr) for i in range(3)]
    fw=[R[i][0] for i in range(3)];lf=[R[i][1] for i in range(3)];up=[R[i][2] for i in range(3)]
    ang=[math.degrees(-math.asin(max(-1,min(1,fw[2])))),math.degrees(math.atan2(fw[1],fw[0])),math.degrees(math.atan2(lf[2],up[2]))]
    # verify with Source's angle convention
    P,Y,Q=map(math.radians,ang);cp,sp,cy,sy,c,s=math.cos(P),math.sin(P),math.cos(Y),math.sin(Y),math.cos(Q),math.sin(Q)
    M=[[cp*cy,s*sp*cy-c*sy,c*sp*cy+s*sy],[cp*sy,s*sp*sy+c*cy,c*sp*sy-s*cy],[-sp,s*cp,c*cp]]
    W=[[org[i]+dot(M[i],p) for i in range(3)] for p in V[w]];lo=[round(min(q[i] for q in W)-pad[i],1) for i in range(3)];hi=[round(max(q[i] for q in W)-pad[i],1) for i in range(3)]
    print(f'{w:22} size F/U/L {ext} -> around pad {lo} {hi} ang {[round(x) for x in ang]}');return org,ang
D='/mnt/user-data/outputs/fix4/ba_jail_electric_revamp_f3_'
m=load(D+'environment_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld')
tm=copy.deepcopy(next(pr(E,e) for e in E if e['t']=='CMapEntity' and cl(E,e)=='prop_static' and pr(E,e)['skin'][1]=='default'))
drop={i for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and cl(E,E[i])=='func_rotating'};print('rotators',len(drop))
drop_nodes(m,drop);compact(m);open(D+'environment_prefab.vmap','wb').write(save(m));dmx.load(D+'environment_prefab.vmap')
m=load(D+'gameplay.vmap');E=m['E'];n=collections.Counter()
PAD={'10':(-150,-1570),'9':(-198,-1570),'8':(-246,-1570),'7':(-298,-1569),**{str(k):(-33,-1194.2-64*(k-1)) for k in range(1,7)}}
for e in E:
    if e['t']!='CMapEntity': continue
    P=E[e['a']['entity_properties'][1]];p=P['a'];c=p['classname'][1];o=struct.unpack('<3f',e['a']['origin'][1])
    if 'weapons/w_' in p.get('model',[5,''])[1]:
        k=p['parentname'][1].split('_')[-1];x,y=PAD[k];south=int(k)>=7;w0=p['model'][1].split('/')[-1][:-5]
        if 'elite' in w0: x+=5 if n['elite'] else -5;n['elite']+=1
        org,ang=pose(w0,(x,y,112),[1,0,0] if south else [0,1,0])
        e['a']['origin'][1]=struct.pack('<3f',*org);e['a']['angles'][1]=struct.pack('<3f',*ang)
        t=copy.deepcopy(tm);t['model'][1]=p['model'][1];t['rendercolor'][1]='255 255 255';t['solid'][1]='0';P['a']=t;n['guns']+=1
    if c=='info_player_counterterrorist' and abs(o[1]+1526.4)<1:
        e['a']['origin'][1]=struct.pack('<3f',o[0],-1408,o[2]);n['ct moved']+=1
open(D+'gameplay.vmap','wb').write(save(m));dmx.load(D+'gameplay.vmap');print(n)
S=[struct.unpack('<3f',e['a']['origin'][1]) for e in E if e['t']=='CMapEntity' and cl(E,e)=='info_player_counterterrorist']
print('spawns',len(S),'closest pair',round(min(math.dist(a,b) for i,a in enumerate(S) for b in S[:i])),'closest to a pad',round(min(math.hypot(a[0]-p[0],a[1]-p[1]) for a in S for p in PAD.values())))
