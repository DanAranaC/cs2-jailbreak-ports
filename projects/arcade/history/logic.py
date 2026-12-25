# Readable dump of every named/connected entity of the original.
import re,collections
v=open('work/arcade/source/maps/jb_arcade_b6.vmf',encoding='latin1').read(); out=[]
skip={'func_detail','light','env_cubemap','prop_static','info_overlay','light_spot'}
for b in re.split(r'(?m)^entity\s*$',v)[1:]:
    b=re.sub(r'(?ms)^\t(solid|editor)\n\t\{.*?^\t\}\n','',b)
    kv=re.findall(r'(?m)^\t"([^"]+)" "([^"]*)"',b); d=dict(kv); c=d.get('classname')
    if c in skip: continue
    io=[(k,x.split('\x1b')) for k,x in re.findall(r'(?m)^\t\t"([^"]+)" "([^"]*)"',b)]
    ex={k:x for k,x in kv if k in('vscripts','filtername','parentname','target','spawnflags','message','StartDisabled','thinkfunction','EntityTemplate','case01','delay','wait','health','speed','movedir','lip','RefireTime') or k.startswith(('Template','Case','weapon_','ammo_'))}
    out.append((c,d.get('targetname',''),d.get('origin',''),ex,io))
out.sort(key=lambda x:(x[1].lower(),x[0]))
with open('projects/arcade/history/logic.txt','w',encoding='utf-8') as f:
    for c,n,o,ex,io in out:
        f.write(f'[{c}] {n} @{o} '+' '.join(f'{k}={x}' for k,x in ex.items() if x not in('','0'))+'\n')
        for k,x in io: f.write('    '+k+' > '+' | '.join(x)+'\n')
print(len(out)); print(collections.Counter(c for c,*_ in out).most_common(60))
print([(n,ex['vscripts']) for c,n,o,ex,io in out if ex.get('vscripts')])
