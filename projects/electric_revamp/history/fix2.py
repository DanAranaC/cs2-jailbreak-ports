import sys,struct,collections;sys.path.insert(0,'/home/claude/scripts');from dmxw import *
P='/mnt/user-data/outputs/fix/ba_jail_electric_revamp_f3_';n=collections.Counter()
B={'materials/decals/'+x+'.vmat' for x in('burn01a','decalmetalspeaker002a','decalposter014b','decalgraffiti005a','decalgraffiti050a')}
for name in('environment_prefab','gameplay'):
    m=load(P+name+'.vmap');E=m['E'];cnt=collections.Counter(e['t'] for e in E)
    drop=set()
    for i,e in enumerate(E):
        a=e['a']
        if e['t']=='CMapStaticOverlay' and any(v==[5,x] or (v[0]==5+32 and x in v[1]) for v in a.values() for x in B): drop.add(i)
        if e['t']=='CMapEntity':
            p=E[a['entity_properties'][1]]['a']
            if p.get('targetname',[5,''])[1].startswith('disco_rainbow'):
                if not n['shown']: print({k:v[1] for k,v in p.items() if k in('enabled','directlight','clientSideEntity','castshadows','colormode','color','brightness_lumens','range','spawnflags')});n['shown']=1
                for k,v in dict(enabled='0',directlight='2',clientSideEntity='0',castshadows='0',colormode='0',brightness_lumens='600').items(): p[k]=[5,v]
                n['disco']+=1
            c=a.get('connectionsData')
            if c:
                keep=[]
                for j in c[1]:
                    q=E[j]['a']
                    if q['inputName'][1]=='SetBloomScale': n['bloom']+=1;continue
                    if q['targetName'][1].startswith('disco_rainbow'):
                        q['inputName'][1]={'TurnOn':'Enable','TurnOff':'Disable'}[q['inputName'][1]];n['io']+=1
                    keep.append(j)
                c[1]=keep
    ref=0
    for e in E:
        for k,v in e['a'].items():
            if v[0]==33 and drop&set(v[1]): v[1]=[x for x in v[1] if x not in drop];ref+=1;print('unlinked from',e['t'],k)
    print(name,len(drop),'overlays',cnt['CMapStaticOverlay'],'refs',ref)
    open(P+name+'.vmap','wb').write(save(m));dmx.load(P+name+'.vmap')
print(n)
