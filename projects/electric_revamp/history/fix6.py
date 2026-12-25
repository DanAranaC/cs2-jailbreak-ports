import sys,struct,copy,os,re;sys.path.insert(0,'/home/claude/scripts')
from dmxw import *
import dmx
src=open('/home/claude/scripts/fix4.py').read();exec(src[src.index('def pr('):src.index('def swap(')])
D='/mnt/user-data/outputs/fix4/ba_jail_electric_revamp_f3_';SRC='/home/claude/work/chk/ba_jail_electric_revamp_f3_'
f3=lambda b:struct.unpack('<3f',b);I=lambda b:struct.unpack('<i',b)[0]
def bounds(E,e):
    v=pos(E,E[e['a']['meshData'][1]]);o=f3(e['a']['origin'][1]);return [round(min(p[i] for p in v)+o[i]) for i in range(3)],[round(max(p[i] for p in v)+o[i]) for i in range(3)]
nid=[900000]
def fresh(x):
    x['g']=os.urandom(16)
    if 'nodeID' in x['a']: nid[0]+=1;x['a']['nodeID'][1]=struct.pack('<i',nid[0])
    if 'referenceID' in x['a']: x['a']['referenceID'][1]=os.urandom(8)
def clone(E,i):
    mp={}
    def go(i):
        if i in mp: return mp[i]
        x=copy.deepcopy(E[i]);k=len(E);mp[i]=k;E.append(x);fresh(x)
        for v in x['a'].values():
            if v[0]==1 and isinstance(v[1],int) and v[1]>=0: v[1]=go(v[1])
            if v[0]==33: v[1]=[go(j) if isinstance(j,int) and j>=0 else j for j in v[1]]
        return k
    return go(i)
st=lambda E,me,which,name:next(E[s]['a']['data'][1] for s in E[me[which][1]]['a']['streams'][1] if E[s]['n'].startswith(name))
def loops(me):
    nx=me['edgeNextIndices'][1]
    for f,h in enumerate(me['faceEdgeIndices'][1]):
        h=I(h)
        if h<0: continue
        L=[];g=h
        while 1:
            L.append(g);g=I(nx[g])
            if g==h: break
        yield f,L
# ---- environment
m=load(SRC+'environment_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld')
gone=set()
want=[(-1534,960,128),(-1600,-1088,224),(-1536,1528,112),(-1536,1648,112),(496,-80,64),(512,1536,64),(512,1824,64),(-356,2304,-96),(-193,509,1)]
done=[]
for i,e in enumerate(E):
    if e['t']!='CMapEntity' or cl(E,e)!='func_brush': continue
    kids=e['a']['children'][1]
    if len(kids)!=1: continue
    b=bounds(E,E[kids[0]]);p=pr(E,e)
    if tuple(b[0]) in want:
        assert p['Solidity'][1]=='1' and p['spawnflags'][1]=='2' and not p['targetname'][1],(b,p['Solidity'],p['spawnflags'])
        me=E[kids[0]]['a'];me['physicsType'][1]='none';me['visexclude'][1]=b'\1'
        w['a']['children'][1][w['a']['children'][1].index(i)]=kids[0];e['a']['children'][1]=[];gone.add(i);done.append(tuple(b[0]))
drop_nodes(m,gone)
print('panels now part of the wall',len(done),'missing',set(want)-set(done))
# texture mapping measured on the yard wall
big=max((e for e in E if e['t']=='CMapMesh'),key=lambda e:len(pos(E,E[e['a']['meshData'][1]])))
me=E[big['a']['meshData'][1]]['a'];org=f3(big['a']['origin'][1]);V=pos(E,E[big['a']['meshData'][1]])
uv=st(E,me,'faceVertexData','texcoord');mi=st(E,me,'faceData','materialindex');NN=st(E,me,'faceVertexData','normal');TT=st(E,me,'faceVertexData','tangent')
for f,L in loops(me):
    if f==832:
        mat=me['materials'][1][I(mi[I(me['faceDataIndices'][1][f])])];pts=[]
        for g in L:
            c=I(me['edgeVertexDataIndices'][1][g]);p=V[I(me['vertexDataIndices'][1][I(me['edgeVertexIndices'][1][g])])];pts.append(([a+b for a,b in zip(p,org)],struct.unpack('<2f',uv[c]),f3(NN[c]),struct.unpack('<4f',TT[c])))
print(mat);[print([round(x) for x in p],[round(x,3) for x in u],n,t) for p,u,n,t in pts]
ys=sorted(pts,key=lambda q:q[0][1]);zs=sorted(pts,key=lambda q:q[0][2])
ku=(ys[-1][1][0]-ys[0][1][0])/(ys[-1][0][1]-ys[0][0][1]);kv=(zs[-1][1][1]-zs[0][1][1])/(zs[-1][0][2]-zs[0][0][2])
cu=ys[0][1][0]-ku*ys[0][0][1];cv=zs[0][1][1]-kv*zs[0][0][2];print('per unit',1/ku,1/kv)
tpl=next(i for i,e in enumerate(E) if e['t']=='CMapMesh' and len(pos(E,E[e['a']['meshData'][1]]))==8 and any('toolsplayerclip' in x for x in E[e['a']['meshData'][1]]['a']['materials'][1]) and i in w['a']['children'][1])
def box(lo,hi,material):
    k=clone(E,tpl);a=E[k]['a'];me=E[a['meshData'][1]]['a'];c=[(x+y)/2 for x,y in zip(lo,hi)];h=[(y-x)/2 for x,y in zip(lo,hi)]
    a['origin'][1]=struct.pack('<3f',*c);a['physicsType'][1]='none';a['visexclude'][1]=b'\1'
    P=st(E,me,'vertexData','position');old=[f3(p) for p in P]
    for j,p in enumerate(old): P[j]=struct.pack('<3f',*[h[q] if p[q]>0 else -h[q] for q in range(3)])
    me['materials'][1]=[material]
    U=st(E,me,'faceVertexData','texcoord');N=st(E,me,'faceVertexData','normal');T=st(E,me,'faceVertexData','tangent')
    for f,L in loops(me):
        for g in L:
            j=I(me['edgeVertexDataIndices'][1][g]);p=[x+y for x,y in zip(f3(P[I(me['vertexDataIndices'][1][I(me['edgeVertexIndices'][1][g])])]),c)];n=f3(N[j])
            along=1 if abs(n[0])>.5 or abs(n[2])>.5 else 0
            t=[0,0,0];sgn=1 if ku>0 else -1
            if abs(n[1])>.5: u=ku*(-n[1])*p[0]+cu;t[0]=-n[1]*sgn
            else: u=ku*p[1]*(n[0] if abs(n[0])>.5 else 1)+cu;t[1]=(n[0] if abs(n[0])>.5 else 1)*sgn
            v=kv*p[2]+cv if abs(n[2])<.5 else ku*p[0]
            U[j]=struct.pack('<2f',u,v);T[j]=struct.pack('<4f',*t,pts[0][3][3])
    w['a']['children'][1].append(k);return k
new=[box((-1975,-2208,330),(-1967,161,704),mat),box((-3560,153,330),(-1975,161,704),mat)]
print('new walls',[bounds(E,E[k]) for k in new])
compact(m);print('old panel entities left',sum(1 for e in m['E'] if e['t']=='CMapEntity' and not e['a']['children'][1] and cl(m['E'],e)=='func_brush'));open(D+'environment_prefab.vmap','wb').write(save(m));dmx.load(D+'environment_prefab.vmap')
# ---- brighter cells
import collections
for n in('gameplay','lighting_prefab','environment_prefab'):
    p=(D if n!='lighting_prefab' else SRC)+n+'.vmap';m=load(p);E=m['E'];c=collections.Counter()
    for e in E:
        if e['t']!='CMapEntity' or cl(E,e)!='light_omni2': continue
        x,y,z=f3(e['a']['origin'][1]);q=pr(E,e)
        if -1340<x<-1330 and -400<y<660: e['a']['origin'][1]=struct.pack('<3f',-1400,y,z);q['brightness_lumens'][1]='800';c['cells']+=1
        elif (abs(x+1406)<6 or abs(x+1125)<3) and 1060<y<1470: q['brightness_lumens'][1]='600';c['radio cells']+=1
        elif abs(x+1434)<2 and abs(y+727)<2: q['brightness_lumens'][1]='300';c['solitary']+=1
    print(n,dict(c))
    if c: open(D+n+'.vmap','wb').write(save(m));dmx.load(D+n+'.vmap')
# ---- light sample box for the sliding secret in the yard corner
m=load(SRC+'cubemaps_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld')
i=next(i for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and 'probe' in cl(E,E[i]));k=clone(E,i);p=pr(E,E[k])
E[k]['a']['origin'][1]=struct.pack('<3f',-1500,-1544,276);p['box_mins'][1]='-54 -48 -52';p['box_maxs'][1]='26 48 52';p['voxel_size'][1]='12.0';p['indoor_outdoor_level'][1]='1'
w['a']['children'][1].append(k);open(D+'cubemaps_prefab.vmap','wb').write(save(m));dmx.load(D+'cubemaps_prefab.vmap');print('light box ok')
