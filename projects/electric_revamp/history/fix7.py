import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
c=collections.Counter()
sw={'800':'600','600':'450'}
for n in('environment_prefab','gameplay'):
    m=load(D+n+'.vmap');E=m['E']
    for e in E:
        if e['t']!='CMapEntity': continue
        p=pr(E,e);k=p['classname'][1];x,y,z=f3(e['a']['origin'][1]);t=p['targetname'][1] if 'targetname' in p else ''
        if k=='light_omni2' and p['brightness_lumens'][1] in sw and -1420<x<-1100 and -400<y<1470: p['brightness_lumens'][1]=sw[p['brightness_lumens'][1]];c['cells']+=1
        if t.startswith('disco_rainbow_'):
            p['directlight'][1]='3';p['bouncelight'][1]='0';p['brightness_lumens'][1]='1200';c['disco']+=1
        if k=='prop_door_rotating' and 'door_interior_112' in p['model'][1]:
            for key,v in(('soundmoveoverride','Jail.DoorOpen'),('soundopenoverride','Jail.DoorFullOpen'),('soundcloseoverride','Jail.DoorClose')): p[key]=[5,v]
            c['doors']+=1
        if t in('show_button','show_button_off'):
            for q in e['a']['connectionsData'][1]:
                q=E[q]['a']
                if q['targetName'][1]=='rainbow_timer':
                    q['targetName'][1]='jail_script';q['inputName'][1]='RunScriptInput';q['overrideParam'][1]='disco_on' if t=='show_button' else 'disco_off';c['buttons']+=1
    open(D+n+'.vmap','wb').write(save(m));dmx.load(D+n+'.vmap')
print(c)
m=load(D+'cubemaps_prefab.vmap');E=m['E'];w=next(e for e in E if e['t']=='CMapWorld');nid[0]=910000
i=next(i for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and 'probe' in cl(E,E[i]))
for o,lo,hi in(((-1400,190,115),(-1536,-516,64),(-1290,772,328)),((-1250,1200,260),(-1536,968,64),(-1000,1528,324))):
    k=clone(E,i);p=pr(E,E[k]);E[k]['a']['origin'][1]=struct.pack('<3f',*o)
    p['box_mins'][1]=' '.join(str(a-b) for a,b in zip(lo,o));p['box_maxs'][1]=' '.join(str(a-b) for a,b in zip(hi,o));p['voxel_size'][1]='24.0';p['indoor_outdoor_level'][1]='1'
    w['a']['children'][1].append(k);print('volume',p['box_mins'][1],p['box_maxs'][1])
open(D+'cubemaps_prefab.vmap','wb').write(save(m));dmx.load(D+'cubemaps_prefab.vmap')
