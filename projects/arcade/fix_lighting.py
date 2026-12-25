# Lamps, exposure and light volumes. Can be run again: every value is set from the original map and from the backups.
# Order: fix_playtest5.py, then this. python projects/arcade/fix_lighting.py
import ast, collections, json, os, re, shutil, sys; sys.path[:0]=['tools']
from vmap import *
D=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest5"; did=collections.Counter()
ENV,LIG,CUB=D+'environment_prefab.vmap',D+'lighting_prefab.vmap',D+'cubemaps_prefab.vmap'
for F in(LIG,CUB):
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
old={}
for s in re.findall(r'\nentity\n\{(.*?)\n\}',open('work/arcade/source/jb_arcade_b6.original.vmf',encoding='latin1').read(),re.S):
    if re.search(r'"classname" "light(_spot)?"',s): old[tuple(round(float(x)) for x in re.search(r'"origin" "([^"]*)"',s)[1].split())]=[float(x) for x in re.search(r'"_light" "([^"]*)"',s)[1].split()]
wall={}
for l in open('projects/arcade/data/lamp_distances.txt'): # light_report.py of the lamps in their original places
    m=re.match(r'(\[[^\]]*\]) \d+ (\[[^\]]*\])',l); wall[tuple(ast.literal_eval(m[1]))]=[9999 if x=='-' else x for x in ast.literal_eval(m[2])]
ROOMS=json.load(open('projects/arcade/data/room_light.json')); m=load(ENV); E=m['E']; FREE=56
for i,e in entities(E):
    if cls(E,e)!='light_omni2': continue
    o=origin(e); at=tuple(round(x) for x in o)
    if at not in wall: raise SystemExit('run fix_playtest5.py first: this lamp was moved already %s'%(at,))
    r=wall[at]; c=old.get(at)
    if not c: did['not in the original']+=1; continue
    n=list(o); d=[]
    for k in range(3): # away from a wall, when the other side has room
        a,b=r[2*k],r[2*k+1]
        if min(a,b)<FREE and a+b>=2*FREE: s=FREE-min(a,b); n[k]+=s if a<b else -s; d.append(FREE)
        else: d.append(min(a,b))
    if n!=list(o): set_origin(e,*n); did['moved off the wall']+=1
    # rooms that came out dark in the first test bake (room_light.json, middle brightness per light volume; the map's average is about 0.47)
    vol=min((v for v in ROOMS if all(a<=x<=b for a,x,b in zip(v[0],o,v[1])) and v[1][0]-v[0][0]<9000),key=lambda v:(v[1][0]-v[0][0])*(v[1][1]-v[0][1])*(v[1][2]-v[0][2]),default=None)
    gain=min(2.5,max(1,.45/max(vol[2],.1))) if vol and vol[2]<.35 else 1; want=14*c[3]*gain; did['stronger in a dark room']+=gain>1; lm=min(want,max(150,(.28 if gain==1 else .5)*min(d)**2)); did['strength held back by a wall']+=lm<want
    setp(E,e,'brightness_lumens',str(round(lm))); setp(E,e,'color',' '.join(str(int(x)) for x in c[:3])); did['lamp strength restored']+=1
# ---- vis: ON since 2026-12-25. Only works with 32 unit vis cells (bake_vis.sh). NO_VIS_BLOCKS=1 leaves it out
if not os.environ.get("NO_VIS_BLOCKS"):
    # ---- vis: the detailed world made millions of clusters (37 GB of memory, never finished). Now vis ignores it and uses simple boxes that lie completely
    # inside solid space of the original map (vis_blocks.mjs, from the BSP tree). Run that again if walls ever move.
    W=world(E); old=[k for k in W['a']['children'][1] if E[k]['t']=='CMapMesh']; new=[]
    for q in json.load(open('projects/arcade/data/vis_blocks.json')):
        lo=[max(v,-16384) for v in q[:3]]; hi=[min(v,16384) for v in q[3:]]
        if min(b-a for a,b in zip(lo,hi))<32: continue
        k=add_box(E,lo,hi,'materials/tools/visblocker.vmat',64,64); new.append(k)
        if k not in W['a']['children'][1]: W['a']['children'][1].append(k)
    for k in old: E[k]['a']['visexclude'][1]=b'\1'
    for k in new: E[k]['a']['visexclude'][1]=b'\0'
    did['vis block']+=len(new); did['world mesh ignored by vis']+=len(old)
compact(m); save_checked(m,ENV)
m=load(LIG); E=m['E']
for i,e in entities(E):
    if cls(E,e)=='post_processing_volume': setp(E,e,'minexposure','0.7'); setp(E,e,'maxexposure','1.1'); did['exposure']+=1
    if cls(E,e)=='env_sky': setp(E,e,'skyname','materials/skybox/sky_jb_arcade.vmat'); did['original sky']+=1 # make_sky.py
save_checked(m,LIG)
m=load(os.path.join(BD,os.path.basename(CUB))); E=m['E']
import numpy as np; sys.argv=['',ENV]
from light_report import ray,AXES
NEW=[([1088,-6720,-16072],[1600,-6208,16000],'128.0'),([1152,-1184,-16072],[1408,-928,-600],'96.0'),([-2304,-568,-1557],[-768,144,-712],'48.0'),([-4490,-1588,-6644],[-4150,-1248,-2528],'96.0'),([-2496,5152,-4108],[48,7136,-3392],'96.0'),([-1280,2816,-1439],[1088,4576,96],'96.0'),
     ([-2496,5664,-5504],[48,6624,-4800],'96.0'),([-2912,576,-1728],[-2008,1088,-768],'48.0'),([2176,-1824,-1024],[2688,3744,-800],'64.0'),([2692,2368,-1024],[2815,2560,-32],'48.0'),([2692,672,-1024],[2815,800,-32],'48.0'),([2692,-1823,-1024],[2816,-1696,0],'48.0'),([3311,2784,-424],[3759,2976,-120],'48.0')]
for lo,hi,v in NEW: # the reflection is taken at the point with the most open air around it
    pts=[[lo[k]+(hi[k]-lo[k])*f for k,f in enumerate(t)] for t in [(a,b,c) for a in(.25,.5,.75) for b in(.25,.5,.75) for c in(.3,.5,.7)]]
    best=max(pts,key=lambda p:min(x if x<1e6 else 0 for x in(ray(p,d) for d in AXES))); did['light volume']+=1
    print([round(x) for x in best],'free',round(min(ray(best,d) for d in AXES))); add_probe_volume(E,best,lo,hi,v,'0')
save_checked(m,CUB); print(dict(did))
