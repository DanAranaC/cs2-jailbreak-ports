# Map side of the fixes for Joao's play test 3. Always starts from the backup, so it can be run again
# as long as nobody edited these prefabs in Hammer after it. python projects/arcade/history/fix_playtest3.py
import collections, json, os, re, shutil, struct, sys; sys.path.insert(0,'tools')
from vmap import *
from vmap import _corner, _int
from PIL import Image
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest3"; os.makedirs(BD,exist_ok=True)
FILES={'game':D+'gameplay.vmap','env':D+'environment_prefab.vmap'}; MAPS={}
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
G,V=MAPS['game']['E'],MAPS['env']['E']; did=collections.Counter(); NODRAW='materials/tools/toolsnodraw.vmat'; top=world(G)['a']['children'][1]
def meshes(E,e): return [k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
def toscript(c,p): c['targetName'][1]='jail_script'; c['inputName'][1]='RunScriptInput'; c['overrideParam'][1]=p

# ---- texts were upside down: turn them around their reading direction. They now grow upward from their origin, as in the original.
for i,e in entities(G):
    if cls(G,e)!='point_worldtext': continue
    p,y,r=angles(e); assert round(r)==-90,(name(G,e),r); set_angles(e,p,y,90); did['text']+=1
    if name(G,e) in('rope_text1','rope_text2','disco_text'): x,y,z=origin(e); set_origin(e,x,y,z-(9 if name(G,e)=='rope_text1' else 5 if name(G,e)=='rope_text2' else 2))

# ---- connections
RUN={('surf_timer','StartTimer()'):'surf_timer_start',('draw_script','SpawnPlayers()'):'tron_start',('draw_script','StopGame()'):'tron_stop',
 ('blob_script','StartTimer()'):'blob_start',('blob_script','StopButton()'):'blob_stop',('blob_script','AddToGameTime(-30)'):'blob_time_less',('blob_script','AddToGameTime(30)'):'blob_time_more',('blob_script','AddToWinnersSetting(-1)'):'blob_winners_less',('blob_script','AddToWinnersSetting(1)'):'blob_winners_more',
 ('bee_script','AddToTime(5)'):'bee_time_more',('bee_script','AddToTime(-5)'):'bee_time_less',('bee_script','SetGame(GAME_MATH)'):'bee_math',('bee_script','SetGame(GAME_SPELLING)'):'bee_spell',('bee_script','AddToDamage(-25)'):'bee_damage_less',('bee_script','AddToDamage(25)'):'bee_damage_more',
 ('bee_script','ChooseNewWordOrProblem(0)'):'bee_word_1',('bee_script','ChooseNewWordOrProblem(1)'):'bee_word_2',('bee_script','ChooseNewWordOrProblem(2)'):'bee_word_3',('bee_script','StartTimer()'):'bee_start',('bee_script','PauseTimer()'):'bee_pause'}
OLD={'surf_timer','draw_script','blob_script','bee_script','decoys_script','secret_concussion_script'}
for E in(G,V):
    for i,e in entities(E):
        ids=e['a'].get('connectionsData',[33,[]])[1]; n=name(E,e)
        if not ids: continue
        if re.fullmatch(r'(surf|climb)_tp_(open|close)',n): ids=ids[:1]; toscript(E[ids[0]]['a'],'door_'+n); E[ids[0]]['a']['delay'][1]=struct.pack('<f',0); setp(E,e,'spawnflags',int(getp(E,e,'spawnflags'))&~2048); e['a']['connectionsData'][1]=ids; did['teleport door button']+=1; continue
        keep=[]
        for j in ids:
            c=E[j]['a']; t,inp,par=c['targetName'][1],c['inputName'][1],c['overrideParam'][1]
            if inp=='RunScriptCode' and (t,par) in RUN: toscript(c,RUN[t,par]); did['to script']+=1
            elif inp=='RunScriptCode' and t in OLD: did['dead call']+=1; continue
            elif re.fullmatch(r'escalator\d_stop',n) and inp=='SetSpeed': toscript(c,n[:10]+'_toggle'); setp(E,e,'wait','1'); did['escalator button']+=1
            elif par.startswith(('sign_bee_','sign_blob_','sign_cycle_','sign_surf_tp_','sign_climb_tp_')): did['sign now set by the script']+=1; continue
            elif t.startswith('entryhall_tp_') or t in('decoyspawner_trigger','concussion_decoyspawner_trigger') or t.startswith('cycle_game'): continue
            elif inp=='Unlock' and re.fullmatch(r'(surf|climb)_tp_(open|close)',t): continue
            keep.append(j)
        e['a']['connectionsData'][1]=keep

# ---- entities
drop=collections.defaultdict(set)
for k,E in(('game',G),('env',V)):
    for i,e in entities(E):
        c,n,o=cls(E,e),name(E,e),[round(x) for x in origin(e)]
        if c=='func_conveyor' and n.startswith('escalator'): setp(E,e,'targetname',n+('_up' if float(getp(E,e,'speed'))>0 else '_down')); did['escalator belt']+=1
        if n.startswith('colors_ladder') or re.match(r'colors_(line|circle)_',n): setp(E,e,'StartDisabled','1'); did['ladders, lines, circles start hidden']+=1
        if c=='trigger_teleport' and n.startswith('entryhall_tp_') or c=='trigger_gravity' and not n or c in('trigger_teleport','trigger_multiple') and not n and o[:2] in([2376,4184],[2272,4256],[2272,4112]) \
           or c=='game_ui' and n.startswith('cycle_game') or re.match(r'cycle_(detect_player|kill|sprite|entity_maker|help_trigger)',n) or n in('surf_timer','surf_timer_timer','surf_winners_chooser','draw_script','blob_script','bee_script','decoys_script','secret_decoy_timer','decoyspawner_trigger','concussion_decoyspawner_trigger','decoyspawner_equip','secret_concussion_script','secret_concussion_trigger') \
           or re.fullmatch(r'secret_(teleportation|concussion|flight|grab)_character',n): drop[k].add(i); did['replaced by the script']+=1
        if c=='point_template':
            if re.fullmatch(r'secret_(teleportation|concussion)_template',n):
                P=props(E,e); left=[P[q][1] for q in sorted(P) if re.fullmatch(r'Template\d+',q) and P[q][1] and 'decoyspawner' not in P[q][1]]
                for q in [q for q in P if re.fullmatch(r'Template\d+',q)]: P[q]=[5,'']
                for a,b in enumerate(left): P[f'Template{a+1:02d}']=[5,b]
                did['bomb template']+=1

# ---- dancing pictures and game pieces
def prop(nm,mdl,pos,ang=(0,0,0)): add_point_entity(G,{'classname':'prop_dynamic','targetname':nm,'model':f'models/jb_arcade/pieces/{mdl}.vmdl','solid':'0','disableshadows':'1','skin':'0','fademindist':'-1','fadescale':'1','rendercolor':'255 255 255','renderamt':'255'},pos,ang)
for s,m,pos in(('teleportation','marge',(4203,764,547)),('concussion','homer_dance',(4663,2328,113)),('flight','bart',(3893,1632,-103)),('grab','maggie',(2086,767,208))): prop(f'secret_{s}_character',m,pos); did['dancing picture']+=1
have={getp(G,e,'classname') for i,e in entities(G)}; assert 'point_template' in have
for n,p in(('disc',0),('tile',40),('face',80)):
    prop('piece_'+n,n,(2048+p,-3104,-1100)); add_point_entity(G,{'classname':'point_template','targetname':f'piece_{n}_maker','Template01':'piece_'+n,'spawnflags':'2'},(2048+p,-3104,-1100)); did['game piece']+=1
add_point_entity(G,{'classname':'custom_hud_layout','targetname':'arcade_hud','layout':'panorama/layout/custom_game/arcade.vxml','observable':'1'},(2240,60,-480)); did['hud']+=1

# ---- keyboard pictures of the Spelling Bee: letters / numbers
mat='materials/jb_arcade/keyboard.vmat'; src=open(A+r'\materials\jb_arcade\keyboard.vmat',encoding='latin1').read(); src=src[:src.index('"legacy_import"')].rstrip()+'\n}\n'; KB=[]
for f in(0,1): t=src.replace('keyboard_color.mks',f'keyboard_color{f:03d}.tga'); assert '.mks' not in t; n=f'materials/jb_arcade/frames/keyboard_{f:02d}.vmat'; open(A+'\\'+n.replace('/','\\'),'w',newline='\n').write(t); KB.append(n)
def grow(E,k,by):
    a,b=bounds(E,E[k]); o=origin(E[k]); s=stream(E,mesh_of(E,E[k]),'vertexData','position'); s[:]=[pvec(*[(a[q]-by if vec(p)[q]+o[q]-a[q]<b[q]-vec(p)[q]-o[q] else b[q]+by)-o[q] for q in range(3)]) for p in s]
for i,e in list(entities(G)):
    if not re.fullmatch(r'bee_keyboard\d+',name(G,e)): continue
    assert len(meshes(G,e))==1
    for f in(0,1):
        q=clone(G,i); N=G[q]; N['a']['connectionsData'][1]=[]; p=props(G,N)
        for a,v in dict(classname='func_brush',targetname=f'bee_keys__f{f}',spawnflags=2,Solidity=1,solidity=1,StartDisabled=f,disableshadows=1).items(): p[a]=[5,str(v)]
        k=meshes(G,N)[0]; M=mesh_of(G,G[k])['materials'][1]; M[:]=[KB[f] if x==mat else NODRAW for x in M]; assert KB[f] in M; grow(G,k,.25); top.append(q); did['keyboard picture']+=1
    M=mesh_of(G,G[meshes(G,e)[0]])['materials'][1]; M[:]=[KB[0] if x==mat else x for x in M]

# ---- the importer dropped every "displacement" face: all minigame name signs, posters, windows
t=open('work/arcade/source/jb_arcade_b6.original.vmf',encoding='latin1').read(); size={}; lost=collections.Counter(); own=re.split(r'\n(?=entity\n\{)',t)
def tex(m):
    if m not in size:
        f=A+'\\materials\\'+m.replace('/','\\')+'_color.tga'; size[m]=Image.open(f).size if os.path.exists(f) and os.path.exists(f[:-10]+'.vmat') else None
    return size[m]
for b in own:
    head=re.search(r'"classname" "([^"]*)"',b)[1]
    for s in re.findall(r'\tsolid\n\t\{.*?\n\t\}',b,re.S):
        for side in re.findall(r'\t\tside\n\t\t\{.*?\n\t\t\}',s,re.S):
            if 'dispinfo' not in side: continue
            m=re.search(r'"material" "([^"]*)"',side)[1].lower(); wh=tex(m)
            dist=[float(x) for z in re.findall(r'distances\n\s*\{(.*?)\}',side,re.S) for r in re.findall(r'"row\d+" "([^"]*)"',z) for x in r.split()]
            P=[tuple(map(float,p)) for p in re.findall(r'\(([-\d.e]+) ([-\d.e]+) ([-\d.e]+)\)',re.search(r'"plane" "([^"]*)"',side)[1])]
            lo=[min(p[q] for p in P) for q in range(3)]; hi=[max(p[q] for p in P) for q in range(3)]; ax=[q for q in range(3) if hi[q]-lo[q]<.01]
            if not wh or head!='worldspawn' and head!='func_detail' or max(map(abs,dist),default=0)>.6 or len(ax)!=1: lost[(m,head,'no texture' if not wh else 'bent %.0f'%max(map(abs,dist),default=0) if len(ax)==1 else 'slanted')]+=1; continue
            q=ax[0]; pts=[float(x) for l in re.findall(r'"plane" "([^"]*)"',s) for x in re.findall(r'\(([-\d.e]+) ([-\d.e]+) ([-\d.e]+)\)',l) for x in [x[q]]]; mid=(min(pts)+max(pts))/2; front=lo[q]
            sgn=1 if front>mid else -1; a2,b2=list(lo),list(hi); a2[q],b2[q]=(front-1,front) if sgn>0 else (front,front+1)
            k=add_box(V,a2,b2,f'materials/{m}.vmat',64,64); me=mesh_of(V,V[k]); me['materials'][1]=[f'materials/{m}.vmat',NODRAW]; Nn=stream(V,me,'faceVertexData','normal'); I=stream(V,me,'faceData','materialindex'); U=stream(V,me,'faceVertexData','texcoord'); VP=stream(V,me,'vertexData','position'); c=origin(V[k])
            UV=[]
            for w in('uaxis','vaxis'): z=re.search(r'"%s" "\[([^\]]*)\] ([-\d.e]+)"'%w,side); UV.append(([float(x) for x in z[1].split()],float(z[2])))
            for face,L in loops(me):
                vi,j=_corner(me,L[0]); vis=vec(Nn[j])[q]*sgn>.5; I[_int(me['faceDataIndices'][1][face])]=struct.pack('<i',0 if vis else 1)
                if vis:
                    for g in L:
                        vi,j=_corner(me,g); w=[x+y for x,y in zip(vec(VP[vi]),c)]
                        U[j]=struct.pack('<2f',*[(sum(w[r]*x[r] for r in range(3))/sc+x[3])/wh[d] for d,(x,sc) in enumerate(UV)])
            did['lost picture']+=1; did['  '+m.split('/')[-1]]+=1
for k in FILES: drop_nodes(MAPS[k],drop[k])
for k,F in FILES.items(): compact(MAPS[k]); save_checked(MAPS[k],F)
inputs={c['overrideParam'][1] for k in FILES for i,e in entities(MAPS[k]['E']) for c in connections(MAPS[k]['E'],e) if c['targetName'][1]=='jail_script'}
json.dump(sorted(inputs),open('projects/arcade/data/script_inputs.json','w')); print(dict(did)); print('not restored',dict(lost)); print('inputs',len(inputs))
