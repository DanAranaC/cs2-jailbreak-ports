# Copy what Arcade needs out of the CS:GO vpk, so csgo_legacy is no longer needed.
import re,os,struct,sys
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; OUT=r"C:\Joao\arcade_import\csgo_keep"
def vpk(p):
    b=open(p,'rb').read(); ver,ts=struct.unpack_from('<II',b,4); q=h=12 if ver==1 else 28; S={}
    def z():
        nonlocal q; e=b.index(b'\0',q); s=b[q:e].decode('latin1'); q=e+1; return s
    while (x:=z()):
        while (d:=z()):
            while (n:=z()):
                crc,pre,ar,off,ln,t=struct.unpack_from('<IHHIIH',b,q); q+=18; S[(((d+'/') if d!=' ' else '')+n+'.'+x).lower()]=(ar,off,ln,b[q:q+pre]); q+=pre
    return S,b,h+ts
old,b0,base=vpk(CS+r"\csgo\pak01_dir.vpk")
def read(k):
    ar,off,ln,pre=old[k]
    if ar==0x7fff: return pre+b0[base+off:base+off+ln]
    with open(CS+r"\csgo\pak01_%03d.vpk"%ar,'rb') as f: f.seek(off); return pre+f.read(ln)
saved={}
def save(k):
    if k in saved or k not in old: return k in old
    d=read(k); p=os.path.join(OUT,k.replace('/','\\')); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d); saved[k]=len(d); return True
scripts={k:read(k).decode('latin1') for k in old if k.startswith('scripts/') and k.endswith('.txt') and ('sound' in k)}
for k in scripts: save(k)
print('sound script files',len(scripts))
ev={}
for f,t in scripts.items():
    t=re.sub(r'//[^\n]*','',t)
    for m in re.finditer(r'(?m)^"?([\w.\-]+)"?\s*\n?\s*\{',t):
        d=0;i=m.end()-1
        for j in range(i,len(t)):
            d+=(t[j]=='{')-(t[j]=='}')
            if d==0: break
        ev.setdefault(m[1].lower(),(f,m[1],t[i:j+1]))
print('sound events',len(ev))
want=['doors.move14','dospark','buttons.snd14','buttons.snd0','tr.bellnormal','tr.timerbell']
want+=[k for k in ev if re.search(r'exojump|parachute|breachcharge|bumpmine|dronegun|snowball|^tr\.|jumppad|survival\.armor|ladder\.|fists?\.',k)]
for k in dict.fromkeys(want):
    if k not in ev: print('  no event',k); continue
    w=[re.sub(r'^[*#@><^)}$!?&~`+%(]+','',x.lower().replace('\\','/')) for x in re.findall(r'"([^"\n]+\.(?:wav|mp3))"',ev[k][2])]
    miss=[x for x in w if not save('sound/'+x)]
    if k in want[:6] or miss: print('  ',ev[k][1],ev[k][0],w[:6],'MISSING' if miss else '')
for x in ['sound/ambient/machines/zap1.wav']+[k for k in old if re.match(r'sound/(buttons|doors)/',k)]: save(x)
M=['props_survival/dronegun/dronegun','props_survival/upgrades/exojump','props_survival/upgrades/parachutepack','props_survival/upgrades/upgrade_dz_helmet','weapons/v_parachute','weapons/v_pist_cz_75','weapons/v_pist_revolver','weapons/w_rif_m4a1_s','weapons/v_breachcharge','weapons/w_eq_charge','weapons/w_eq_charge_dropped']
M=[n for n in M if 'models/'+n+'.mdl' in old]; print('breach models in CS:GO:',[k for k in old if 'breach' in k and k.endswith('.mdl')])
def tex(vmt):
    if not save(vmt): return False
    t=read(vmt).decode('latin1')
    for v in re.findall(r'"?\$?\w+"?\s+"?([\w/\\.\- ]+?)"?\s*\n',t):
        v=v.strip().lower().replace('\\','/').removesuffix('.vtf'); save('materials/'+v+'.vtf')
        if v.endswith('.vmt'): tex(v if v.startswith('materials/') else 'materials/'+v)
    return True
for n in M:
    fs=[k for k in old if k.startswith('models/'+n+'.')]
    for k in fs: save(k)
    d=read('models/'+n+'.mdl'); nt,ti,nc,ci=struct.unpack_from('<4i',d,204); st=lambda p:d[p:d.index(b'\0',p)].decode('latin1')
    names=[st(ti+i*64+struct.unpack_from('<i',d,ti+i*64)[0]) for i in range(nt)]; dirs=[st(struct.unpack_from('<i',d,ci+4*i)[0]) for i in range(nc)]
    bad=[x for x in names if not any([tex(('materials/'+c+x+'.vmt').replace('\\','/').replace('//','/').lower()) for c in dirs])]
    inc=re.findall(rb'models/[\w/\-]+\.mdl',d); print(n,len(fs),'files, materials',names,'not found:',bad,'includes',[x.decode() for x in inc][:4])
    for x in inc:
        for k in old:
            if k.startswith(x.decode().lower()[:-3]): save(k)
bad=[k for k,l in saved.items() if os.path.getsize(os.path.join(OUT,k.replace('/','\\')))!=l]
print('saved',len(saved),'files',round(sum(saved.values())/1e6,1),'MB, wrong size',len(bad)); 
