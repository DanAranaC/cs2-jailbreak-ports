import os,re,struct,collections,sys
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
def mean(p):
    b=open(p,'rb').read(); w,h,bpp=struct.unpack_from('<HHB',b,12); t=b[2]; d=b[18+b[0]:]
    if t not in(2,3): return None
    n=bpp//8; s=d[:w*h*n:n*max(1,w*h//5000)]; return sum(s)/len(s)
out=collections.defaultdict(list)
for r,_,fs in os.walk(A+r'\materials'):
    for f in fs:
        if f.endswith('.vmat'):
            s=open(os.path.join(r,f),encoding='latin1').read(); m=re.search(r'"Texture(?:Layer1)?Roughness"\s+"([^"]+)"',s)
            if not m: out['no roughness'].append(f); continue
            v=m[1]
            if v.startswith('['): out[v].append(f); continue
            p=os.path.join(A,v); x=mean(p) if os.path.exists(p) else None
            out[os.path.basename(v) if 'default' in v else 'own texture'].append((f,None if x is None else round(x)))
for k,v in out.items(): print(k,len(v),v[:4] if k!='own texture' else sorted(v,key=lambda q:q[1] or 0)[:70])
