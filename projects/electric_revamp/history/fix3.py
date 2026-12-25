import sys;sys.path.insert(0,'/home/claude/scripts');from dmxw import *
f='/mnt/user-data/outputs/fix/ba_jail_electric_revamp_f3_environment_prefab.vmap';m=load(f);E=m['E']
B={'materials/decals/'+x+'.vmat' for x in('burn01a','decalmetalspeaker002a','decalposter014b','decalgraffiti005a','decalgraffiti050a')}
drop={i for i,e in enumerate(E) if e['t']=='CMapStaticOverlay' and set(E[e['a']['meshData'][1]]['a']['materials'][1])<=B}
print('drop',len(drop))
for i,e in enumerate(E):
    for k,v in e['a'].items():
        if v[0]==1 and v[1] in drop: print('single ref!',e['t'],k)
        if v[0]==33 and drop&set(v[1]):
            idx=[j for j,x in enumerate(v[1]) if x not in drop];L=len(v[1])
            if e['t']=='CVisibilityMgr':
                for k2,v2 in e['a'].items():
                    if v2[0]>32 and len(v2[1])==L and k2!=k: v2[1]=[v2[1][j] for j in idx];print('parallel',k2)
            v[1]=[v[1][j] for j in idx];print(e['t'],k,L,'->',len(v[1]))
# remove unreachable elements, remap indices
seen=set();st=[0]+[i for i,e in enumerate(E) if e['t']=='$prefix_element$']
while st:
    i=st.pop()
    if i in seen or i<0: continue
    seen.add(i)
    for v in E[i]['a'].values():
        if v[0]==1 and isinstance(v[1],int): st.append(v[1])
        if v[0]==33: st+= [x for x in v[1] if isinstance(x,int)]
keep=[i for i in range(len(E)) if i in seen];mp={o:n for n,o in enumerate(keep)}
for i in keep:
    for v in E[i]['a'].values():
        if v[0]==1 and isinstance(v[1],int) and v[1]>=0: v[1]=mp[v[1]]
        if v[0]==33: v[1]=[mp[x] if isinstance(x,int) and x>=0 else x for x in v[1]]
print('elements',len(E),'->',len(keep));m['E']=[E[i] for i in keep]
for e in [x for x in m['E'] if x['t']=='$prefix_element$']+[None]:
    if e: v=e['a']['map_asset_references'];v[1]=[x for x in v[1] if x not in B]
for p in m['pre']:
    for k,v in p:
        if k=='map_asset_references': v[1]=[x for x in v[1] if x not in B]
b=save(m);open(f,'wb').write(b);dmx.load(f);print('left',sum(b.count(x.encode()) for x in B),len(b))
