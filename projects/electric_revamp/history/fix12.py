import collections
src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
f=D+'environment_prefab.vmap';m=load(f);E=m['E'];c=collections.Counter()
for e in E:
    if e['t']!='CMapEntity' or cl(E,e)!='prop_door_rotating': continue
    p=pr(E,e);md=p['model'][1]
    k='Jail.MetalDoor' if 'metal_door_001' in md else 'Jail.Door'
    p['soundmoveoverride']=[5,k+'Open'];p['soundcloseoverride']=[5,k+'Close']
    if k=='Jail.Door': p['soundopenoverride']=[5,'Jail.DoorFullOpen']
    c[md.split('/')[-1],k]+=1
print(c);open(f,'wb').write(save(m));dmx.load(f)
g='/mnt/user-data/outputs/fix4/soundevents_addon.vsndevts';t=open(g).read();a='\t"Buttons.snd9" = ';assert t.count(a)==1
t=t.replace(a,'''	"Jail.MetalDoorOpen" = 
	{
		base = "jail.base"
		volume = 0.9
		vsnd_files_track_01 = "sounds/doors/door_metal_thin_open1.vsnd"
	}
	"Jail.MetalDoorClose" = 
	{
		base = "jail.base"
		volume = 0.9
		vsnd_files_track_01 = "sounds/doors/door_metal_thin_close2.vsnd"
	}
'''+a);open(g,'w').write(t);print('braces',t.count('{')-t.count('}'))
