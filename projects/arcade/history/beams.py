# One-time edit (2026-12-24): removes env_beam (crashes CS2) and the obsolete HoldAnimation key.
import glob,os,shutil,sys; sys.path.insert(0,'tools')
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6"
BD=r"C:\Joao\arcade_import\before_beams"; os.makedirs(BD,exist_ok=True)
for f in glob.glob(D+r'\*.vmap'):
    m=load(f); E=m['E']; gone=set(); hold=0
    for i,e in entities(E):
        if cls(E,e)=='env_beam': gone.add(i)
        p=props(E,e)
        if 'HoldAnimation' in p: print('hold',name(E,e),p['HoldAnimation'],p.get('DefaultAnim'),p.get('IdleAnim')); del p['HoldAnimation']; hold+=1
    if gone or hold:
        b=os.path.join(BD,os.path.basename(f))
        if not os.path.exists(b): shutil.copy2(f,b)
        if gone: drop_nodes(m,gone); compact(m)
        save_checked(m,f); print(os.path.basename(f),'beams removed',len(gone),'hold keys',hold)
