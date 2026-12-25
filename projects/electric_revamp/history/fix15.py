src=open('/home/claude/scripts/fix6.py').read();exec(src[:src.index('# ---- environment')])
f=D+'gameplay.vmap';m=load(f);E=m['E'];sw={a+x:a+y for a in('song','song_disp','ljudb') for x,y in(('1','2'),('2','1'))};n=0
for e in E:
    if e['t']=='CMapEntity' and cl(E,e)=='func_button' and pr(E,e)['targetname'][1] in('ljudb1','ljudb2'):
        p=pr(E,e);p['targetname'][1]=sw[p['targetname'][1]];n+=1
        for q in e['a']['connectionsData'][1]:
            q=E[q]['a']['targetName'];q[1]=sw.get(q[1],q[1])
assert n==2;open(f,'wb').write(save(m));dmx.load(f)
R=[]
for e in E:
    if e['t']=='CMapEntity' and cl(E,e)=='func_button' and pr(E,e)['targetname'][1].startswith('ljudb'):
        c=[tuple(E[q]['a'][k][1] for k in('targetName','inputName')) for q in e['a']['connectionsData'][1]]
        R.append((round(f3(e['a']['origin'][1])[0]),pr(E,e)['targetname'][1],[t for t,i in c if i in('StartSound','Enable','Lock')],sorted(t for t,i in c if i in('StopSound','Disable','Unlock'))))
print(*sorted(R),sep='\n')
