# Read only: files used by the map/scripts, and where each one exists.
import re,os,glob,struct,collections
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
A=CS+r"\content\csgo_addons\jail_arcade"; PK='work/arcade/pak'
def vpk(p):
    b=open(p,'rb').read(); ver,ts=struct.unpack_from('<II',b,4); q=12 if ver==1 else 28; S=set()
    def z():
        nonlocal q; e=b.index(b'\0',q); s=b[q:e].decode('latin1'); q=e+1; return s
    while (x:=z()):
        while (d:=z()):
            while (n:=z()):
                pre=struct.unpack_from('<H',b,q+4)[0]; q+=18+pre; S.add(((d+'/') if d!=' ' else '')+n+'.'+x)
    return {s.lower() for s in S}
old=vpk(CS+r"\csgo\pak01_dir.vpk"); new=vpk(CS+r"\game\csgo\pak01_dir.vpk"); print('csgo vpk',len(old),'cs2 vpk',len(new))
pak={os.path.relpath(os.path.join(r,f),PK).replace('\\','/').lower() for r,_,fs in os.walk(PK) for f in fs}
txt=open('work/arcade/source/maps/jb_arcade_b6.vmf',encoding='latin1').read()
nuts={f:open(f,encoding='latin1').read() for f in glob.glob(PK+'/**/*.nut',recursive=True)}
allt=txt+'\n'.join(nuts.values())
def where(p): return 'pak' if p in pak else 'csgo' if p in old else 'NOWHERE'
snd=collections.Counter(re.sub(r'^[*#@><^)}$!?&~`+%(]+','',m.lower().replace('\\','/')) for m in re.findall(r'"([^"\n]+\.(?:wav|mp3))"',allt))
print('\n== sound files',len(snd))
for s,c in sorted(snd.items()):
    s=re.sub('/+','/',s.replace('sound/','',1) if s.startswith('sound/') else s); w=where('sound/'+s); b='sounds/'+s.rsplit('.',1)[0]+'.vsnd_c'
    print(f'  {c:4} {w:8}{"same path in CS2" if b in new else "":18}{s}')
print('\n== sound keys that are not files')
K=collections.Counter()
for k,v in re.findall(r'"(\w*(?:sound|noise|message|snd)\w*)" "([^"\n]+)"',txt,re.I):
    if not re.search(r'\.(wav|mp3)$',v): K[(k.lower(),v)]+=1
for (k,v),c in sorted(K.items()): print('  ',c,k,v[:90])
print('\n== EmitSound etc in scripts'); print(sorted(set(re.findall(r'(?:EmitSound\w*|PrecacheS\w*Sound|PlaySound\w*|playvol|play)\s*\(?\s*"([^"]+)"',allt)))[:60])
mdl=collections.Counter(m.lower().replace('\\','/') for m in re.findall(r'"([^"\n]+\.mdl)"',allt)); print('\n== models',len(mdl))
for s,c in sorted(mdl.items()):
    print(f'  {c:4} {where(s):8}{"imported " if os.path.exists(os.path.join(A,s[:-4]+".vmdl")) else "NOT IMPORTED "}{"compiled" if os.path.exists(CS+"/game/csgo_addons/jail_arcade/"+s[:-4]+".vmdl_c") else ""} {s}')
mat={('' if m.startswith('sprites/') and 0 else '')+m.lower().replace('\\','/') for m in re.findall(r'"material" "([^"\n]+)"',txt)}|{re.sub(r'\.(vmt|spr)$','',m.lower().replace('\\','/')).replace('materials/','',1) for m in re.findall(r'"([^"\n]+\.(?:vmt|spr))"',allt)}|{m.lower() for k,m in re.findall(r'"(texture|overlaymaterial|ropematerial)" "([^"\n]+)"',txt,re.I)}
print('\n== materials',len(mat),'without a .vmat:')
for s in sorted(mat):
    s=re.sub(r'\.(vmt|spr)$','',s)
    if not os.path.exists(A+'/materials/'+s.replace('{','arc_')+'.vmat'): print('  ',where('materials/'+s+'.vmt'),'cs2' if 'materials/'+s+'.vmat_c' in new else '',s)
print('\n== particles',collections.Counter(re.findall(r'"effect_name" "([^"]+)"',txt)))
print('\n== pcf / soundscript / soundscape files in pak',[p for p in pak if re.search(r'\.pcf$|soundscape|soundscript|level_sounds|particles',p)])
