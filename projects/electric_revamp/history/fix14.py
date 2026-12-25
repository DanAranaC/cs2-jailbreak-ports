import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')]);nid[0]=940000
f=D+'gameplay.vmap';m=load(f);E=m['E'];w=next(e for e in E if e['t']=='CMapWorld');c=collections.Counter()
for e in E:
    if e['t']=='CMapEntity':
        for q in e['a']['connectionsData'][1]:
            q=E[q]['a']
            if q['targetName'][1] in('song1','song2','song3','song4'):
                if q['inputName'][1]=='PlaySound': q['inputName'][1]='StartSound'
                c[q['inputName'][1]]+=1
i=next(i for i in w['a']['children'][1] if E[i]['t']=='CMapEntity' and cl(E,E[i])=='logic_case')
for k in range(1,5):
    n=clone(E,i);E[n]['a']['connectionsData'][1]=[];E[n]['a']['origin'][1]=struct.pack('<3f',-1112+(k-2.5)*16,-1900,170)
    S=lambda v:[5,v]
    pr(E,E[n]).clear();pr(E,E[n]).update(classname=S('point_soundevent'),targetname=S(f'song{k}'),soundName=S(f'Disco.Song{k}'),startOnSpawn=S('0'),toLocalPlayer=S('0'),stopOnNew=S('1'),saveAndRestore=S('0'),sourceEntityName=S(''))
    w['a']['children'][1].append(n);c['songs']+=1
compact(m);open(f,'wb').write(save(m));dmx.load(f);print(c)
g='/mnt/user-data/outputs/fix4/soundevents_addon.vsndevts';t=open(g).read();a='\t"Buttons.snd9" = ';assert t.count(a)==1
t=t.replace(a,'''	// Disco music. To change a song, replace sounds/disco/song1.mp3 ... song4.mp3.
	"Jail.music" = 
	{
		type = "csgo_mega"
		volume = 0.8
		pitch = 1.0
		occlusion_intensity = 0.6
		distance_volume_mapping_curve = 
		[
			[
				0.0, 1.0, 0.0, 0.0,
				2.0, 3.0,
			],
			[
				450.0, 0.8, 0.0, 0.0,
				2.0, 3.0,
			],
			[
				1350.0, 0.0, 0.0, 0.0,
				2.0, 3.0,
			],
		]
	}
'''+''.join(f'''	"Disco.Song{k}" = 
	{{
		base = "Jail.music"
		vsnd_files_track_01 = "sounds/disco/song{k}.vsnd"
	}}
''' for k in range(1,5))+a);open(g,'w').write(t);print('braces',t.count('{')-t.count('}'),t.count('[')-t.count(']'))
g='/mnt/user-data/outputs/fix4/jail_electric.js';t=open(g).read()
import re
assert len(re.findall(r'TRAMPOLINE_SPEED = 965',t))==1;t=t.replace('TRAMPOLINE_SPEED = 965','TRAMPOLINE_SPEED = 936')
a=re.search(r'Instance\.OnBeginRoundRestart\(\(\) => \{\n',t)[0]
t=t.replace(a,a+'''    // Stop the disco music, or it would keep playing into the new round.
    for (const song of ["song1", "song2", "song3", "song4"]) {
        safely("music", () => Entities.FindByName(song).forEach((s) => s.FireInput({ input: "StopSound" })));
    }
''');open(g,'w').write(t)
