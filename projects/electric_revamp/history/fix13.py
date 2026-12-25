src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
f=D+'gameplay.vmap';m=load(f);E=m['E'];n=0
W=[(-484,-1196,126),(-1324,-751,117),(-1392,-518,139),(-1554,-1844,218),(604,1834,155)]
for e in E:
    if e['t']=='CMapEntity' and cl(E,e)=='func_button':
        o=f3(e['a']['origin'][1])
        if any(max(abs(a-b) for a,b in zip(o,w))<2 for w in W): pr(E,e)['use_sound'][1]='Buttons.snd9';n+=1
assert n==5,n;open(f,'wb').write(save(m));dmx.load(f);print('buttons',n)
