import sys,glob,re,uuid,struct,collections;sys.path.insert(0,'/home/claude/scripts');from dmxw import *
M=glob.glob('/mnt/user-data/uploads/Counter-Strike*/content/csgo_addons/*/maps/prefabs/*')[0]+'/ba_jail_electric_revamp_f3_'
v=open('/mnt/user-data/uploads/Downloads/jail_port/mapsrc/maps/ba_jail_electric_revamp_f3.vmf',encoding='latin1').read()
L={}
for b in re.split(r'(?m)^entity\s*$',v)[1:]:
    if '"classname" "light"' in b:
        o=tuple(round(float(x),2) for x in re.search(r'"origin" "([^"]+)"',b)[1].split());L[o]=float(re.search(r'"_light" "([^"]+)"',b)[1].split()[3])
def props(m,e): return m['E'][e['a']['entity_properties'][1]]
n=collections.Counter()
for name in('environment_prefab','gameplay','lighting_prefab','audio_prefab','cubemaps_prefab'):
    m=load(M+name+'.vmap');ch=0
    tmpl=next((e for e in m['E'] if e['t']=='DmeConnectionData'),None)
    for e in list(m['E']):
        if e['t']!='CMapEntity' or 'entity_properties' not in e['a']: continue
        p=props(m,e)['a'];c=p.get('classname',[5,''])[1];o=tuple(round(x,2) for x in struct.unpack('<3f',e['a']['origin'][1]))
        if c in('light_omni2','light_barn') and p['brightness'][1]=='nan': p['brightness'][1]='0';ch=1
        if c=='light_omni2':
            k=min(L,key=lambda q:sum((a-b)**2 for a,b in zip(q,o)));i=L[k] if sum((a-b)**2 for a,b in zip(k,o))<1 else None
            if i is None: n['light unmatched']+=1;continue
            p['brightness_lumens'][1]=str(round(5.1*i));n['lights']+=1;n[f'lm {round(5.1*i)}']+=1
        if c=='func_button' and o in((-484.5,-1196.0,126.5),(-504.5,-716.0,166.87)):
            assert e['a']['connectionsData'][1]==[]
            a={k:[t,x] for k,(t,x) in tmpl['a'].items()}
            a['outputName'][1]='OnPressed';a['targetName'][1]='armory_door';a['inputName'][1]='Open';a['overrideParam'][1]=''
            ref=next(x for x in m['E'] if x['t']=='DmeConnectionData' and x['a']['targetName'][1]=='solitary_door' and x['a']['outputName'][1]=='OnPressed')
            a['targetType']=list(ref['a']['targetType']);a['overrideParam']=list(ref['a']['overrideParam']);a['delay']=list(ref['a']['delay']);a['timesToFire']=list(ref['a']['timesToFire'])
            m['E'].append(dict(t='DmeConnectionData',n='',g=uuid.uuid4().bytes,a=a));e['a']['connectionsData'][1]=[len(m['E'])-1];ch=1;n['buttons']+=1
    if ch:
        out='/mnt/user-data/outputs/fix/ba_jail_electric_revamp_f3_'+name+'.vmap';open(out,'wb').write(save(m));dmx.load(out);print(name,len(m['E']))
print(n)
