# Map side of the fixes for play test 5. Always starts from the backup, so it can be run again
# as long as nobody edited these prefabs in Hammer after it. python projects/arcade/fix_playtest5.py
import collections, json, math, os, re, shutil, struct, sys; sys.path.insert(0,'tools')
from vmap import *
from vmap import _corner, _int
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest5"; os.makedirs(BD,exist_ok=True)
FILES={'game':D+'gameplay.vmap','env':D+'environment_prefab.vmap'}; MAPS={}
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
G,V=MAPS['game']['E'],MAPS['env']['E']; did=collections.Counter(); FR='materials/jb_arcade/frames/'; top=world(G)['a']['children'][1]
def meshes(E,e): return [k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
def find(E,n): return next(i for i,e in entities(E) if name(E,e)==n)
def toscript(c,p): c['targetName'][1]='jail_script'; c['inputName'][1]='RunScriptInput'; c['overrideParam'][1]=p
def ids(e): return e['a']['connectionsData'][1]
def shift(E,i,d):
    e=E[i]; set_origin(e,*[a+b for a,b in zip(origin(e),d)])
    for k in meshes(E,e): set_origin(E[k],*[a+b for a,b in zip(origin(E[k]),d)])

# ---- the same material twice in the list of a mesh: the compiler gave the picture to the wrong face (Auto, Close, damage number, ...)
for E in (G,V):
    for e in E:
        if e['t']!='CMapMesh': continue
        me=mesh_of(E,e); M=me['materials'][1]
        if len(set(M))==len(M): continue
        new=list(dict.fromkeys(M)); I=stream(E,me,'faceData','materialindex')
        I[:]=[struct.pack('<i',new.index(M[_int(v)])) for v in I]; M[:]=new; did['material list repaired']+=1

# ---- winners of the climb: the script picks the step. The start of the touch is used too, next to the end
KINDS={'climb_teleport':'climb_winner_normal','climb_teleport_hard':'climb_winner_hard','climb_teleport_supereasy':'climb_winner_supereasy','climb_strafe_teleport':'climb_winner_strafe'}
for i,e in list(entities(G)):
    n=name(G,e)
    if n in KINDS:
        c=next(G[k]['a'] for k in ids(e) if G[k]['a']['targetName'][1].endswith('_winners')); toscript(c,KINDS[n]); c['outputName'][1]='OnStartTouch'; did['climb winner']+=1
    if n in('surf_winner_tp','decathlon_winner_tp'):
        c=next(G[k]['a'] for k in ids(e) if G[k]['a']['overrideParam'][1].endswith('_winner')); c['outputName'][1]='OnStartTouch'; did['winner']+=1
    if n=='climb_reset_button_filter': toscript(G[ids(e)[0]]['a'],'climb_winners_reset'); ids(e)[1:]=[]; did['winner reset']+=1
    # ---- cells: the script gives the rewards, the map's own teleports would always go to the armory
    if n in('cell_vent_tp','cell_vent_trigger'): setp(G,e,'StartDisabled','1'); did['reward trigger off']+=1
    # ---- secrets
    if n=='lightning_button1': toscript(G[ids(e)[0]]['a'],'secret_lightning'); ids(e)[1:]=[]; did['secret']+=1
    if n=='secret_car_filter':
        for k in ids(e):
            if 'SetItemLocation' in G[k]['a']['overrideParam'][1]: toscript(G[k]['a'],'secret_car'); did['secret']+=1
i=find(V,'celldoors')
for k in ids(V[i]):
    if 'DisableRewards' in V[k]['a']['overrideParam'][1]: toscript(V[k]['a'],'cells_opened'); did['cells opened']+=1

# ---- "Auto Bhop" next to "Low Gravity"
src,nm='climb_lowgrav','climb_bhop'
for tail in('','__f0','__f1'):
    q=clone(G,find(G,src+tail)); e=G[q]; setp(G,e,'targetname',nm+tail); shift(G,q,(36,0,0)); top.append(q); did['bhop button']+=1
    for k in meshes(G,e): M=mesh_of(G,G[k])['materials'][1]; M[:]=[m.replace('button_lowgrav','button_bhop') for m in M]
    if not tail: toscript(G[ids(e)[-1]]['a'],nm)

# ---- Colors: the four faces hang higher, bigger and in the corner of their wall, away from the orders
def reshape(E,k,fn):
    o=origin(E[k]); s=stream(E,mesh_of(E,E[k]),'vertexData','position'); s[:]=[pvec(*[b-a for a,b in zip(o,fn([x+y for x,y in zip(vec(p),o)]))]) for p in s]
POSTER={'homer':(0,1520,1616),'bart':(1,1440,1536),'marge':(0,1232,1328),'lisa':(1,1728,1824)}
for k,e in enumerate(V):
    if e['t']!='CMapMesh': continue
    who=next((m.split('poster_')[1][:-5] for m in mesh_of(V,e)['materials'][1] if '/poster_' in m),None)
    if who not in POSTER: continue # the map has other posters too
    ax,l,h=POSTER[who]; a,b=bounds(V,e)
    def fn(p):
        p=list(p); p[ax]=l+(p[ax]-a[ax])/(b[ax]-a[ax])*(h-l); p[2]=-384+(p[2]-a[2])/(b[2]-a[2])*96; return p
    reshape(V,k,fn); did['face moved']+=1

# ---- lasers: 36 thin glowing bars in one brush entity. The script does the touching
T={}
for i,e in entities(G):
    m=re.match(r'cell_lasers_target_(start|end)_(\d+)$',name(G,e))
    if m: T.setdefault(int(m[2]),{})[m[1]]=origin(e)
T={n:t for n,t in T.items() if len(t)==2}; bars=[]
for n in sorted(T):
    a,b=T[n]['start'],T[n]['end']; L=math.dist(a,b); f=[(y-x)/L for x,y in zip(a,b)]; r=(-f[1],f[0],0) if abs(f[2])<.99 else (1,0,0); s=math.hypot(*r); r=[x/s for x in r]; u=[f[1]*r[2]-f[2]*r[1],f[2]*r[0]-f[0]*r[2],f[0]*r[1]-f[1]*r[0]]
    mid=[(x+y)/2 for x,y in zip(a,b)]; k=add_box(V,[-L/2,-.75,-.75],[L/2,.75,.75],'materials/jb_arcade/pieces/laser.vmat',64,64); o=origin(V[k]); me=mesh_of(V,V[k])
    turn=lambda p: [p[0]*f[j]+p[1]*r[j]+p[2]*u[j] for j in range(3)]
    P=stream(V,me,'vertexData','position'); P[:]=[pvec(*turn([x+y for x,y in zip(vec(p),o)])) for p in P]
    N=stream(V,me,'faceVertexData','normal'); N[:]=[pvec(*turn(vec(p))) for p in N]
    set_origin(V[k],*mid); set_angles(V[k],0,0,0); bars.append(k)
q=clone(V,find(V,'colors_damage_sign__f0')); e=V[q]; setp(V,e,'targetname','cell_lasers_beams'); setp(V,e,'StartDisabled','0'); set_origin(e,-322,1550,-620)
w=world(V)['a']['children'][1]; w[:]=[k for k in w if k not in bars]; e['a']['children'][1]=bars; w.append(q); did['lasers']=len(bars)
json.dump([[n,*[[round(v,1) for v in T[n][s]] for s in('start','end')]] for n in sorted(T)],open('projects/arcade/data/lasers.json','w'))

# ---- places of the Danger Zone items (parachute, exojump, helmet): turning words, the script gives the power
for n,(txt,x,y,z) in enumerate([('PARACHUTE',1864,1088,-112),('PARACHUTE',3096,2624,-504),('EXOJUMP',1864,982,-104),('EXOJUMP',3618,-575,-504),('HELMET',4709,-817,616)]):
    q=clone(G,find(G,'surf_timer_record1')); e=G[q]; setp(G,e,'targetname',f'dz_item{n}'); setp(G,e,'message',txt+'\nPress E'); setp(G,e,'world_units_per_pixel','0.08'); setp(G,e,'color','255 220 40'); set_origin(e,x,y,z+44); top.append(q); did['item word']+=1

for k,F in FILES.items(): compact(MAPS[k]); save_checked(MAPS[k],F)
inputs={c['overrideParam'][1] for k in FILES for i,e in entities(MAPS[k]['E']) for c in connections(MAPS[k]['E'],e) if c['targetName'][1]=='jail_script'}
json.dump(sorted(inputs),open('projects/arcade/data/script_inputs.json','w')); print(dict(did)); print('inputs',len(inputs))
