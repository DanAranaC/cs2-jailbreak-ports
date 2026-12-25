# Map side of the fixes for Joao's play test 2. Always starts from the backup, so it can be run again
# as long as nobody edited these prefabs in Hammer after it. python projects/arcade/history/fix_playtest2.py
import collections, json, os, re, shutil, struct, sys; sys.path.insert(0,'tools')
from vmap import *
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest2"; os.makedirs(BD,exist_ok=True)
FILES={k:D+f+'.vmap' for k,f in dict(game='gameplay',env='environment_prefab',audio='audio_prefab').items()}; MAPS={}
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
G,V,S=(MAPS[k]['E'] for k in('game','env','audio')); did=collections.Counter(); vmats=[]
def meshes(E,e): return [k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
def verts(E,k): return stream(E,mesh_of(E,E[k]),'vertexData','position')
def reshape(E,k,lo,hi):  # new world box for a box-like mesh
    assert all(abs(x)<.01 for x in angles(E[k])),'turned mesh'
    a,b=bounds(E,E[k]); o=origin(E[k]); s=verts(E,k)
    s[:]=[pvec(*[lo[q]+(vec(p)[q]+o[q]-a[q])*(hi[q]-lo[q])/(b[q]-a[q])-o[q] for q in range(3)]) for p in s]
def write_vmat(n,text):
    p=A+'\\'+n.replace('/','\\'); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='latin1',newline='\n').write(text); vmats.append(p)

# ---- connections
RUN={}
for g in('surf','sj','decathlon'):
    RUN|={(g+'_script','AddToDamage(5)'):g+'_damage_more',(g+'_script','AddToDamage(-5)'):g+'_damage_less',(g+'_script','AddToWinnersSetting(1)'):g+'_winners_more',(g+'_script','AddToWinnersSetting(-1)'):g+'_winners_less',(g+'_script','ResetWinners()'):g+'_winners_reset',(g+'_script','AddToWinners()'):g+'_winner'}
RUN|={('sj_script','Recall()'):'sj_recall',('surf_script','StopActivator()'):'stop_player',('sj_script','StopActivatorZ()'):'stop_player_z',
      ('hurt_script','hurtActivator(HURTER_ONE)'):'kill_touch',('hurt_script','hurtActivator(HURTER_SIX)'):'kill_touch',('hurt_script','hurtActivator(HURTER_TWO)'):None,
      ('tapper_script','StartTimer()'):'tapper_start',('tapper_script','ResetTime()'):'tapper_reset',('tapper_script','AddToGameTime(10)'):'tapper_time_more',('tapper_script','AddToGameTime(-10)'):'tapper_time_less',('tapper_script','RandomizePlayers()'):'tapper_teams'}
RUN|={('darude_script',f'EnterCode(LETTER_{x})'):'darude_'+x for x in 'DARUE'}
SOUND={x+'_script':'sound_'+x[:-6] for x in('climb_winning_sound','toxic_river_sound','cell_bhop_sound','sj_winning_sound','surf_winning_sound')}
songs={name(S,e) for i,e in entities(S) if cls(S,e)=='ambient_generic'}
def toscript(c,p): c['targetName'][1]='jail_script'; c['inputName'][1]='RunScriptInput'; c['overrideParam'][1]=p
for E in(G,V):
    for i,e in entities(E):
        ids=e['a'].get('connectionsData',[33,[]])[1]; keep=[]; me=name(E,e)
        if not ids: continue
        if me in('climb_heal_button_on','climb_heal_button_off') and cls(E,e)=='func_button': ids=ids[:1]; toscript(E[ids[0]]['a'],'heal_on' if me.endswith('_on') else 'heal_off'); e['a']['connectionsData'][1]=ids; did['heal']+=1; continue
        if re.fullmatch(r'disco_button\d',me): ids=ids[:1]; toscript(E[ids[0]]['a'],'disco_song_'+me[-1]); e['a']['connectionsData'][1]=ids; did['disco button']+=1; continue
        if me in('rogue_button','disco_floor_timer') or re.match(r'tapper_tap\d|tapper_tap_',me): e['a']['connectionsData'][1]=[]; did['now read by the script']+=1; continue
        for j in ids:
            c=E[j]['a']; t,inp,par=c['targetName'][1],c['inputName'][1],c['overrideParam'][1]
            if inp=='RunScriptCode' and (t,par) in RUN:
                if RUN[t,par] is None: continue
                toscript(c,RUN[t,par]); did['to script']+=1
            elif inp=='RunScriptCode' and t in SOUND: toscript(c,SOUND[t]); did['sound to script']+=1
            elif inp=='RunScriptCode' and t=='tapper_script': continue
            elif t in songs and inp in('PlaySound','Volume','ToggleSound'):
                c['inputName'][1]='StopSound' if inp=='Volume' and par=='0' else 'StartSound'; c['overrideParam'][1]=''; did['sound input']+=1
            keep.append(j)
        e['a']['connectionsData'][1]=keep

# ---- gameplay prefab
def frames(mat):
    base=mat[len('materials/'):-5]; out=[]; src=open(A+'\\'+mat.replace('/','\\'),encoding='latin1').read(); src=src[:src.index('"legacy_import"')].rstrip()+'\n}\n'
    while os.path.exists(A+'\\materials\\'+base.replace('/','\\')+f'_color{len(out):03d}.tga'):
        t=src.replace(f'materials/{base}_color.mks',f'materials/{base}_color{len(out):03d}.tga'); assert '.mks' not in t
        n=f'materials/jb_arcade/frames/{base.split("/")[-1]}_{len(out):02d}.vmat'
        if A+'\\'+n.replace('/','\\') not in vmats: write_vmat(n,t)
        out.append(n)
    return out
NODRAW='materials/tools/toolsnodraw.vmat'
def grow(E,k,by): a,b=bounds(E,E[k]); reshape(E,k,[x-by for x in a],[x+by for x in b])
gun={'ssg08':('ssg08/weapon_snip_ssg08',1760+72,7),'ak47':('ak47/weapon_rif_ak47',1760,6),'m4a1_s':('m4a1_silencer/weapon_rif_m4a1_silencer',1688,6),'m4a1':('m4a4/weapon_rif_m4a4',1616,6),'aug':('aug/weapon_rif_aug',1544,2),'mp5sd':('mp5sd/weapon_smg_mp5sd',1472,3),'p90':('p90/weapon_smg_p90',1400,0),'elite':('elite/weapon_pist_elite',1328,2),
     'p250':('p250/weapon_pist_p250',1256,2),'tec9':('tec9/weapon_pist_tec9',1184,2),'fiveseven':('fiveseven/weapon_pist_fiveseven',1112,2),'cz_75':('cz75a/weapon_pist_cz75a',1040,2),'deagle':('deagle/weapon_pist_deagle',968,2),'revolver':('revolver/weapon_pist_revolver',896,2)}
top=world(G)['a']['children'][1]
for i,e in entities(G):
    n,c=name(G,e),cls(G,e); K=meshes(G,e)
    if c=='point_worldtext':
        setp(G,e,'font_size',float(getp(G,e,'font_size'))*4); did['text size']+=1
        m=re.fullmatch(r'tapper_(timer_text|rank_text|score|score_outer)(\d)',n)
        if m:
            x,y,z=origin(e); b=int(m[2]); set_origin(e,x,1632 if b==4 else 1296+224*b,z); setp(G,e,'justify_horizontal','1')
            if m[1]=='rank_text': setp(G,e,'message','')
        if n.startswith('rogue_text'): setp(G,e,'font_name','Consolas'); setp(G,e,'justify_horizontal','1'); setp(G,e,'font_size','48'); o=origin(e); set_origin(e,4204,o[1],o[2])
    if n in('escalator1_stop','escalator2_stop'):
        setp(G,e,'spawnflags','1537'); up=n[9]=='2'; d=(1088,0,352) if up else (0,0,0); reshape(G,K[0],[a+b for a,b in zip((3032,22,-474),d)],[a+b for a,b in zip((3050,43,-460),d)]); did['escalator button']+=1
    w=re.fullmatch(r'models/weapons/[vw]_\w+?_(\w+)\.vmdl',getp(G,e,'model'))
    if c=='prop_dynamic_override' and w and w[1] in gun and abs(origin(e)[0]-2255)<8:
        m,y,back=gun[w[1]]; setp(G,e,'model',f'weapons/models/{m}.vmdl'); set_origin(e,2256,y-back,-118); set_angles(e,0,90,0); did['armory gun']+=1
    if n.startswith('armorydoor_button'):
        M=mesh_of(G,G[K[0]])['materials'][1]; M[:]=[x.replace('jb_arcade/button_open.vmat','jb_arcade/frames/button_open_00.vmat') for x in M]; did['open button']+=any('button_open_00' in x for x in M)
    if c=='trigger_multiple' and re.fullmatch(r'by_ball\d',getp(G,e,'parentname')): setp(G,e,'targetname','by_ball_hit'); did['ball']+=1
    if c=='trigger_hurt' and [round(x) for x in origin(e)][:2]==[4928,-2064]: setp(G,e,'damage','0'); did['river']+=1
    # shop buttons: one picture brush per state, the script shows the right one
    x=re.fullmatch(r'tapper_tap_upgrade(\d+)|tapper_tap_buttonupgrade(\d)_(\d)',n)
    if x and c=='func_button':
        y,z=origin(e)[1:]; b=int((y-1200)//224); row=round((-103-z)/8); base=f'tapper_up{b}_{row}' if x[1] else f'tapper_extra{b}_{row}'
        if x[2]: assert (row,b)==(int(x[2]),int(x[3])),n
        M=mesh_of(G,G[K[0]])['materials'][1]; pic=next(q for q in M if '/tapper_' in q); F=frames(pic); assert len(F)==(20 if x[1] else 3)
        for f,fm in enumerate(F):
            q=clone(G,i); N=G[q]; N['a']['connectionsData'][1]=[]; p=props(G,N)
            for a,v in dict(classname='func_brush',targetname=f'{base}__f{f}',spawnflags=2,Solidity=1,solidity=1,StartDisabled=int(f>0),disableshadows=1).items(): p[a]=[5,str(v)]
            for k in meshes(G,N): QM=mesh_of(G,G[k])['materials'][1]; QM[:]=[fm if q2==pic else NODRAW for q2 in QM]; grow(G,k,.25)
            top.append(q); did['shop picture']+=1
        M[:]=[F[0] if q==pic else q for q in M]
    if re.fullmatch(r'tapper_tap\d',n): p=props(G,e); p['classname']=[5,'func_brush']; p['spawnflags']=[5,'2']; did['tap button']+=1

# ---- thin triggers have no collision in CS2 ("Flat Hull"): make them thicker, downward for floors
for k,E in(('game',G),('env',V)):
    for i,e in entities(E):
        c=cls(E,e)
        if not(c.startswith('trigger_') or name(E,e)=='blob_boost'): continue
        for k in meshes(E,e):
            lo,hi=map(list,bounds(E,E[k])); d=[b-a for a,b in zip(lo,hi)]; q=d.index(min(d))
            if d[q]>4.01 or max(d)<d[q]*30: continue
            if q==2: lo[2]-=12; hi[2]+=0 if c=='func_button' else 2
            else: lo[q]-=3; hi[q]+=3
            reshape(E,k,lo,hi); did['thicker trigger']+=1

# ---- texts
def text(msg,nm,pos,ang,size,**kw): add_point_entity(G,{'classname':'point_worldtext','targetname':nm,'message':msg,'enabled':'1','fullbright':'1','color':'255 255 255','world_units_per_pixel':'0.25','font_size':str(size*4),'font_name':'Arial Black','justify_horizontal':'1','justify_vertical':'0','depth_render_offset':'0.125',**kw},pos,ang)
text('ROPE: OFF','rope_text1',(4504,-616,236),(0,0,-90),9); text('COLORS: OFF','rope_text2',(4504,-616,226),(0,0,-90),7)
text('Pick a song','disco_text',(5551.5,32,368),(0,270,-90),7)

# ---- environment prefab
for i,e in entities(V):
    m=getp(V,e,'model'); turn=90 if re.search('arcade_machine|gallery_button',m) else 180 if 'simpsons_sedan' in m else 0
    if turn: p,y,r=angles(e); set_angles(e,p,(y+turn)%360,r); did['model turned']+=1
    if cls(V,e)=='func_breakable' and getp(V,e,'material')=='10':
        j=next(j for i2,e2 in entities(V) for j in e2['a']['connectionsData'][1]); q=clone(V,j); c=V[q]['a']; c['outputName'][1]='OnBreak'; toscript(c,'sound_vent_break'); c['delay'][1]=struct.pack('<f',0); e['a']['connectionsData'][1].append(q); did['vent break']+=1
for lo,hi,mat,u in[((4096,-3040,-177),(4288,-1280,-176),'watercartoon_green',256),((4288,-1472,-177),(5952,-1280,-176),'watercartoon_green',256),((1152,1312,-673),(1744,1952,-672),'watercartoon_green',128),((72,2464,-993),(1088,2752,-992),'watercartoon_green',128),((-1976,-568,-713),(-768,-224,-712),'watercartoonblue',128)]:
    add_box(V,lo,hi,f'materials/jb_arcade/{mat}.vmat',u,u); did['water']+=1
tpl=next(i for i,e in entities(V) if name(V,e)=='colors_circle_easy')
for f,b in((1,'sideshow_bob'),(2,'krusty')):
    mat=f'materials/jb_arcade/frames/{b}.vmat'
    write_vmat(mat,open(A+r'\materials\jb_arcade\colors_circle.vmat',encoding='latin1').read().split('"legacy_import"')[0].rstrip().replace('materials/jb_arcade/colors_circle_',f'materials/sprites/{b}_')+'\n}\n')
    box=add_box(V,(4715,32,192),(4716,64,256),mat,32,64); w=world(V)['a']['children'][1]; w.remove(box)
    me=mesh_of(V,V[box]); me['materials'][1]=[mat,NODRAW]; N=stream(V,me,'faceVertexData','normal'); I=stream(V,me,'faceData','materialindex')
    from vmap import _corner
    for face,L in loops(me): I[face]=struct.pack('<i',0 if abs(vec(N[_corner(me,L[0])[1]])[0])>.5 else 1)
    q=clone(V,tpl); e=V[q]; e['a']['children'][1]=[box]; e['a']['connectionsData'][1]=[]; set_origin(e,4715.5,48,224); set_angles(e,0,0,0)
    for a,v in dict(targetname=f'follower_face{f}',StartDisabled=int(f==2),Solidity=1,solidity=1,spawnflags=2,parentname='').items(): setp(V,e,a,v)
    w.append(q); did['flying picture']+=1

# ---- sounds: ambient_generic does nothing in CS2, point_soundevent does
EV={}; FILE={'tr.TimerBell':'sounds/training/timer_bell.vsnd','tr.BellNormal':'sounds/training/bell_normal.vsnd','sounds/ambient/machines/zap1.vsnd':'sounds/jb_arcade/zap1.vsnd'}; ents={x for E in(G,V,S) for x in(name(E,e) for i,e in entities(E))}
for i,e in list(entities(S)):
    if cls(S,e)!='ambient_generic': continue
    g=lambda k:getp(S,e,k); snd=FILE.get(g('message'),g('message')); r=min(4000,max(500,float(g('radius'))*1.5)); vol=round(int(g('health'))/10,1); ev='arcade.'+os.path.basename(snd)[:-5]+(f'_{int(r)}_{int(vol*10)}'); EV[ev]=(snd,r,vol)
    src=next((props(S,e)[k][1] for k in props(S,e) if k.lower()=='sourceentityname'),''); nm=name(S,e)
    moved=nm in('climb_winning_sound','toxic_river_sound','sj_winning_sound','surf_winning_sound') or nm.startswith('cell_bhop_sound')
    p=props(S,e); p.clear(); p.update({a:[5,b] for a,b in{'classname':'point_soundevent','targetname':nm,'soundName':ev,'sourceEntityName':src if src in ents and not moved else '','startOnSpawn':'0','toLocalPlayer':'0','stopOnNew':'1','saveAndRestore':'0'}.items()}); did['sound']+=1
add_point_entity(S,{'classname':'point_soundevent','targetname':'vent_break_sound','soundName':'arcade.vent_break','sourceEntityName':'','startOnSpawn':'0','toLocalPlayer':'0','stopOnNew':'0'},(1792,1208,104))

# ---- old entities that the script replaced
def gone(E,test): return {i for i,e in entities(E) if test(cls(E,e),name(E,e),e)}
drop_nodes(MAPS['game'],gone(G,lambda c,n,e:n in('climb_heal_button_on_relay','disco_floor_timer','tapper_autotapper','tapper_script','surf_script','sj_script','decathlon_script','hurt_script','rogue_script','rogue_game','follower_script','follower_train','follower_track1','follower_track2','darude_script') or re.fullmatch(r'climb_heal_template\d',n) or c=='env_texturetoggle' and n.startswith('tapper_') or n in SOUND))
drop_nodes(MAPS['env'],gone(V,lambda c,n,e:n in('follower_sprite1','follower_sprite2')))
for k,F in FILES.items(): compact(MAPS[k]); save_checked(MAPS[k],F)
inputs={c['overrideParam'][1] for k in FILES for i,e in entities(MAPS[k]['E']) for c in connections(MAPS[k]['E'],e) if c['targetName'][1]=='jail_script'}
json.dump(sorted(inputs),open('projects/arcade/data/script_inputs.json','w')); json.dump(EV,open('projects/arcade/data/sound_events.json','w'),indent=1)
open(r'C:\Joao\arcade_import\playtest2_materials.txt','w').write('\n'.join(vmats))
left=collections.Counter(c['targetName'][1] for k in FILES for i,e in entities(MAPS[k]['E']) for c in connections(MAPS[k]['E'],e) if c['inputName'][1]=='RunScriptCode')
print(dict(did)); print('inputs',len(inputs),'events',len(EV),'materials',len(vmats)); print('old scripts still called:',dict(left))
