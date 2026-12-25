# Map side of the fixes for Joao's play test 4. Always starts from the backup, so it can be run again
# as long as nobody edited these prefabs in Hammer after it. python projects/arcade/history/fix_playtest4.py
import collections, json, os, re, shutil, struct, sys; sys.path.insert(0,'tools')
from vmap import *
from vmap import _corner, _int
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest4"; os.makedirs(BD,exist_ok=True)
FILES={'game':D+'gameplay.vmap','env':D+'environment_prefab.vmap'}; MAPS={}
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
G,V=MAPS['game']['E'],MAPS['env']['E']; did=collections.Counter(); NODRAW='materials/tools/toolsnodraw.vmat'; FR='materials/jb_arcade/frames/'; top=world(G)['a']['children'][1]
def meshes(E,e): return [k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
def find(E,n): return next(i for i,e in entities(E) if name(E,e)==n)
def toscript(c,p): c['targetName'][1]='jail_script'; c['inputName'][1]='RunScriptInput'; c['overrideParam'][1]=p

# ---- "Change Text Color": gone next to the cells button, "Tutorial" in the cells
drop=set()
for i,e in entities(G):
    if name(G,e)!='changecolor': continue
    if origin(e)[2]>-200: drop.add(i); did['sign removed']+=1; continue
    ids=e['a']['connectionsData'][1]; toscript(G[ids[0]]['a'],'tutorial'); e['a']['connectionsData'][1]=ids[:1]
    for k in meshes(G,e): M=mesh_of(G,G[k])['materials'][1]; assert any('changetextcolor' in m for m in M); M[:]=[FR+'button_tutorial.vmat' if 'changetextcolor' in m else m for m in M]
    setp(G,e,'targetname','tutorial_button'); did['tutorial button']+=1
for k,e in enumerate(V): # the two metal posts behind them sink into the rail below
    if e['t']!='CMapMesh': continue
    a,b=bounds(V,e)
    if [round(x) for x in a+b]!=[772,-344,-160,960,440,-80]: continue
    s=stream(V,mesh_of(V,e),'vertexData','position'); o=origin(e)
    for q,p in enumerate(s):
        x,y,z=[u+v for u,v in zip(vec(p),o)]
        if 771<x<781 and z>-119 and (263<y<313 or -249<y<-199): s[q]=pvec(x-o[0],y-o[1],-122-o[2]); did['post corner']+=1

# ---- new buttons, copied from existing ones: (copy from, name, script input, moved to, pictures; two pictures = the script switches them)
def shift(E,i,d):
    e=E[i]; set_origin(e,*[a+b for a,b in zip(origin(e),d)])
    for k in meshes(E,e): set_origin(E[k],*[a+b for a,b in zip(origin(E[k]),d)])
def new_button(src,nm,param,to,pics,old):
    i=find(G,src); d=[a-b for a,b in zip(to,origin(G[i]))]; q=clone(G,i); e=G[q]; ids=e['a']['connectionsData'][1]; toscript(G[ids[-1]]['a'],param); G[ids[-1]]['a']['outputName'][1]='OnPressed'; e['a']['connectionsData'][1]=ids[-1:]
    setp(G,e,'targetname',nm); shift(G,q,d); top.append(q); hits=0
    for k in meshes(G,e): M=mesh_of(G,G[k])['materials'][1]; hits+=sum(old in m for m in M); M[:]=[FR+pics[0]+'.vmat' if old in m else m for m in M]
    assert hits,nm; did['new button']+=1
    if len(pics)>1:
        for f,pic in enumerate(pics):
            q=clone(G,find(G,f'{src}__f0')); e=G[q]; setp(G,e,'targetname',f'{nm}__f{f}'); setp(G,e,'StartDisabled',str(int(f>0))); shift(G,q,d); top.append(q)
            for k in meshes(G,e): M=mesh_of(G,G[k])['materials'][1]; assert any(old in m for m in M); M[:]=[FR+pic+'.vmat' if old in m else m for m in M]
            did['new button picture']+=1
new_button('bee_math','bee_change','bee_change',(3518.5,1644,-18),['button_change'],'button_math')
new_button('bee_math','bee_lang','bee_lang',(3518.5,1644,-38),['button_lang_00','button_lang_01'],'button_math')
new_button('bee_math','bee_typing','bee_typing',(3518.5,1604,-38),['button_typing_00','button_typing_01'],'button_math')
new_button('surf_stop','climb_lowgrav','climb_lowgrav',(4336,-800.5,252),['button_lowgrav_00','button_lowgrav_01'],'button_close')

# ---- Colors: wider ladders that start at the floor
def reshape(E,k,fn):
    o=origin(E[k]); s=stream(E,mesh_of(E,E[k]),'vertexData','position'); s[:]=[pvec(*[b-a for a,b in zip(o,fn([x+y for x,y in zip(vec(p),o)]))]) for p in s]
WIDE={'colors_ladder':96,'colors_ladder_brush_easy':96,'colors_ladder_brush_medium':64,'colors_ladder_brush_hard':40}
for i,e in entities(V):
    n=name(V,e)
    if n not in WIDE: continue
    for k in meshes(V,e):
        a,b=bounds(V,V[k]); ax=0 if b[0]-a[0]>b[1]-a[1] else 1; mid=(a[ax]+b[ax])/2; f=WIDE[n]/(b[ax]-a[ax]); low=n=='colors_ladder'
        def fn(p):
            p=list(p); p[ax]=mid+(p[ax]-mid)*f
            if low and p[2]<-300: p[2]=-508
            return p
        reshape(V,k,fn); did['ladder']+=1

# ---- pictures on the walls: four faces to look at, and every Colors order next to the Colors sign
def picture(lo,hi,ax,sgn,mat):
    k=add_box(V,lo,hi,mat,64,64); me=mesh_of(V,V[k]); me['materials'][1]=[mat,NODRAW]; N=stream(V,me,'faceVertexData','normal'); I=stream(V,me,'faceData','materialindex'); U=stream(V,me,'faceVertexData','texcoord'); P=stream(V,me,'vertexData','position'); o=origin(V[k]); w=1-ax; right=(sgn if ax==0 else -sgn); seen=0
    for face,L in loops(me):
        vis=vec(N[_corner(me,L[0])[1]])[ax]*sgn>.5; seen+=vis; I[_int(me['faceDataIndices'][1][face])]=struct.pack('<i',0 if vis else 1)
        if vis:
            for g in L:
                vi,j=_corner(me,g); p=[x+y for x,y in zip(vec(P[vi]),o)]; u=(p[w]-lo[w])/(hi[w]-lo[w]); U[j]=struct.pack('<2f',u if right>0 else 1-u,(hi[2]-p[2])/(hi[2]-lo[2]))
    assert seen; did['picture']+=1
Z=(-480,-416)
picture((1536,1848,Z[0]),(1600,1849,Z[1]),1,-1,FR+'poster_homer.vmat'); picture((1640,1456,Z[0]),(1641,1520,Z[1]),0,-1,FR+'poster_bart.vmat')
picture((1248,1415,Z[0]),(1312,1416,Z[1]),1,1,FR+'poster_marge.vmat'); picture((1207,1744,Z[0]),(1208,1808,Z[1]),0,1,FR+'poster_lisa.vmat')
WALL=[1,2,3,4,13,14,24,25,8,12,21] # same order as WALL_CARDS in the script
for n,pic in enumerate(WALL): y=1116+(n%4)*56; z=-376-(n//4)*56; picture((1152,y,z),(1153,y+48,z+48),0,1,FR+f'colors_commands_{pic:02d}.vmat')

# ---- a blue (selected) button picture lies 0.2 in front of the orange one, so it wins even when both are on
for i,e in entities(G):
    if not re.search(r'__f[1-9]\d*$',name(G,e)): continue
    for k in meshes(G,e):
        me=mesh_of(G,G[k]); M=me['materials'][1]
        if not any('/button_' in m for m in M): continue
        I=stream(G,me,'faceData','materialindex'); N=stream(G,me,'faceVertexData','normal')
        face=next((L for fc,L in loops(me) if '/button_' in M[_int(I[_int(me['faceDataIndices'][1][fc])])]),None); assert face,name(G,e)
        n=vec(N[_corner(me,face[0])[1]]); set_origin(G[k],*[a+.2*round(b) for a,b in zip(origin(G[k]),n)]); did['picture in front']+=1

drop_nodes(MAPS['game'],drop)
for k,F in FILES.items(): compact(MAPS[k]); save_checked(MAPS[k],F)
inputs={c['overrideParam'][1] for k in FILES for i,e in entities(MAPS[k]['E']) for c in connections(MAPS[k]['E'],e) if c['targetName'][1]=='jail_script'}
json.dump(sorted(inputs),open('projects/arcade/data/script_inputs.json','w')); print(dict(did)); print('inputs',len(inputs))
