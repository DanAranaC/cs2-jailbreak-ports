import sys,struct,collections,copy,uuid,os;sys.path.insert(0,'/home/claude/scripts');from dmxw import *
I='/mnt/user-data/outputs/fix/ba_jail_electric_revamp_f3_';O='/mnt/user-data/outputs/fix4/ba_jail_electric_revamp_f3_';n=collections.Counter()
GL=('materials/glass/glasswindow070c.vmat','materials/ar_baggage/baggage_glass_clear_01.vmat');WA=('materials/dev/dev_water2.vmat','materials/liquids/nuke_water.vmat')
def pr(E,e): return E[e['a']['entity_properties'][1]]['a']
def cl(E,e): return pr(E,e)['classname'][1] if 'entity_properties' in e['a'] else ''
def pos(E,me):
    for s in E[me['a']['vertexData'][1]]['a']['streams'][1]:
        st=E[s]
        if st['a'].get('semanticName',[0,''])[1]=='position' or st['n'].startswith('position'): return [struct.unpack('<3f',x) for x in st['a']['data'][1]]
def drop_nodes(m,drop):
    E=m['E']
    for e in E:
        for k,v in list(e['a'].items()):
            if v[0]==33 and drop&set(x for x in v[1] if isinstance(x,int)):
                L=len(v[1]);idx=[j for j,x in enumerate(v[1]) if x not in drop]
                if e['t']=='CVisibilityMgr':
                    for k2,v2 in e['a'].items():
                        if k2!=k and v2[0]>32 and len(v2[1])==L: v2[1]=[v2[1][j] for j in idx]
                v[1]=[v[1][j] for j in idx]
def compact(m):
    E=m['E'];seen=set();st=[0]+[i for i,e in enumerate(E) if e['t']=='$prefix_element$']
    while st:
        i=st.pop()
        if i<0 or i in seen: continue
        seen.add(i)
        for v in E[i]['a'].values():
            if v[0]==1 and isinstance(v[1],int): st.append(v[1])
            if v[0]==33: st+=[x for x in v[1] if isinstance(x,int)]
    keep=[i for i in range(len(E)) if i in seen];mp={o:k for k,o in enumerate(keep)}
    for i in keep:
        for v in E[i]['a'].values():
            if v[0]==1 and isinstance(v[1],int) and v[1]>=0: v[1]=mp[v[1]]
            if v[0]==33: v[1]=[mp[x] if isinstance(x,int) and x>=0 else x for x in v[1]]
    m['E']=[E[i] for i in keep]
def swap(m):
    for d in [e['a'] for e in m['E']]:
        for k,v in d.items():
            if v[0]==37:
                for a,b in(GL,WA):
                    if a in v[1]: v[1]=[b if x==a else x for x in v[1]];n[b]+=1
    for p in m['pre']:
        for k,v in p:
            if v[0]==37: v[1]=[dict((GL,WA)).get(x,x) for x in v[1]]
# environment
m=load(I+'environment_prefab.vmap');E=m['E']
w=next(e for e in E if e['t']=='CMapWorld');drop=set()
for i in w['a']['children'][1]:
    e=E[i]
    if e['t']!='CMapMesh': continue
    org=struct.unpack('<3f',e['a']['origin'][1]);v=pos(E,E[e['a']['meshData'][1]])
    v=[tuple(a+b for a,b in zip(p,org)) for p in v];lo=[min(p[k] for p in v) for k in range(3)];hi=[max(p[k] for p in v) for k in range(3)]
    if all(abs(lo[k])<=130 and abs(hi[k])<=130 and abs(lo[k]+hi[k])<=25 for k in range(3)): drop.add(i)
n['strays']=len(drop);drop_nodes(m,drop);compact(m);E=m['E']
tm=next(e for e in E if e['t']=='CMapEntity' and cl(E,e)=='prop_static' and pr(E,e)['skin'][1]=='default')
def static(e,skin='default'):
    old=pr(E,e);model=old['model'][1];rc=old.get('rendercolor',[5,'255 255 255'])[1];new=copy.deepcopy(pr(E,tm))
    new['model'][1]=model;new['rendercolor'][1]=rc;new['skin'][1]=skin;new['solid'][1]='6'
    E[e['a']['entity_properties'][1]]['a']=new
for e in E:
    if e['t']!='CMapEntity': continue
    p=pr(E,e);c=cl(E,e);mo=p.get('model',[5,''])[1]
    if c=='prop_physics' and ('furnituremattress' in mo or 'furniturebed' in mo): static(e);n['beds']+=1
    if c=='prop_ragdoll': s=p.get('skin',[5,'0'])[1];print('kirby skin',s);static(e,'default' if s in('0','default') else s);n['kirby']+=1
swap(m);b=save(m);open(O+'environment_prefab.vmap','wb').write(b);dmx.load(O+'environment_prefab.vmap')
# gameplay
m=load(I+'gameplay.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld');drop=set()
P=lambda e:pr(E,e)
for i in w['a']['children'][1]:
    e=E[i]
    if e['t']!='CMapEntity': continue
    c=cl(E,e);p=P(e);tn=p.get('targetname',[5,''])[1]
    if c in('trigger_push','point_template','point_servercommand') or tn=='reset_ball' or (c=='trigger_hurt' and tn!='vent_hurt'): drop.add(i);n['removed '+c]+=1
    if c=='func_water_analog': E[e['a']['entity_properties'][1]]['a']={k:v for k,v in p.items() if k in('classname',)};P(e)['classname'][1]='func_water';n['water ent']+=1
    keep=[]
    for j in e['a']['connectionsData'][1]:
        q=E[j]['a']
        if q['targetName'][1] in('foot_spawnballs','pushscale'): n['conn removed']+=1;continue
        if q['targetName'][1].startswith('armory_give_'):
            k=q['targetName'][1][12:];q['targetName'][1]='jail_script';q['inputName'][1]='RunScriptInput';q['overrideParam'][1]='give_'+k;n['armory']+=1
        keep.append(j)
    e['a']['connectionsData'][1]=keep
for i in w['a']['children'][1]:
    if E[i]['t']=='CMapEntity' and P(E[i]).get('targetname',[5,''])[1].startswith('armory_give_'): drop.add(i);n['equip removed']+=1
src=next(e for e in E if e['t']=='CMapEntity' and cl(E,e)=='logic_case')
def clone(e,**kw):
    x=copy.deepcopy(e);x['g']=uuid.uuid4().bytes
    for k in('entity_properties','relayPlugData','transformPin'):
        j=x['a'][k][1]
        if isinstance(j,int) and j>=0:
            y=copy.deepcopy(E[j]);y['g']=uuid.uuid4().bytes;E.append(y);x['a'][k][1]=len(E)-1
    ids=[struct.unpack('<i',q['a']['nodeID'][1])[0] for q in E if 'nodeID' in q['a']]
    x['a']['nodeID'][1]=struct.pack('<i',max(ids)+1);x['a']['referenceID'][1]=os.urandom(8);x['a']['connectionsData'][1]=[];E.append(x);return len(E)-1
j=clone(src);E[j]['a']['origin'][1]=struct.pack('<3f',-852,-1191,340)
E[E[j]['a']['entity_properties'][1]]['a']={'classname':[5,'point_script'],'targetname':[5,'jail_script'],'cs_script':[5,'maps/scripts/jail_electric.vjs']}
drop_nodes(m,drop);w['a']['children'][1].append(j);compact(m);swap(m)
open(O+'gameplay.vmap','wb').write(save(m));dmx.load(O+'gameplay.vmap');print(n)
print('nodeID attrs',m['pre'][0][:0],[ (k,v[1] if v[0]<33 else len(v[1])) for k,v in m['pre'][0]] if m['pre'] else '')
