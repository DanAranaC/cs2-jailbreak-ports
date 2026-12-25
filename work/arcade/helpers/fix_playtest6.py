# Map side of the fixes for the secrets test. Runs after fix_playtest5.py and fix_lighting.py. Always starts from its own backup,
# so it can be run again as long as nobody edited these prefabs in Hammer after it. python work/arcade/helpers/fix_playtest6.py
import collections, os, re, shutil, sys; sys.path.insert(0,'tools')
from vmap import *
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_playtest6"; os.makedirs(BD,exist_ok=True)
FILES={'game':D+'gameplay.vmap','env':D+'environment_prefab.vmap'}; MAPS={}; did=collections.Counter()
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
G,V=MAPS['game']['E'],MAPS['env']['E']; drop=collections.defaultdict(set)
for k,E in(('game',G),('env',V)):
    for i,e in entities(E):
        n,c=name(E,e),cls(E,e)
        if c=='env_spritetrail' or n=='secret_lunge_character' or re.fullmatch(r'secret_sprite2?_rot[12]',n): drop[k].add(i); did['replaced by the script']+=1
        if n in('secret_sprite_template','secret_sprite2_template'):
            for q in('Template02','Template03','Template04'): props(E,e).pop(q)
            did['weapon template']+=1
        if n in('secret_sprite_weapon','secret_sprite_weapon2'): e['a']['connectionsData'][1]=[]
        if n=='poison_item': x,y,z=origin(e); set_origin(e,x,y+4.5,z); set_angles(e,0,0,0); did['Tec-9 off the wall']+=1 # CS2 guns point along +x, CS:GO's were turned
        if n=='secret_car_model': setp(E,e,'rendermode','kRenderNormal'); setp(E,e,'renderamt','255'); did['car visible']+=1
        m=re.fullmatch(r'dz_item(\d)',n)
        if m: set_angles(e,0,{0:90,1:225,2:90,3:225,4:0}[int(m[1])],90); did['still word']+=1 # yaw = side of the reader + 90
def prop(nm,mdl,pos): add_point_entity(G,{'classname':'prop_dynamic_override','targetname':nm,'model':mdl,'solid':'0','disableshadows':'1','skin':'0','fademindist':'-1','fadescale':'1','rendercolor':'255 255 255','renderamt':'255'},pos); did['model']+=1
prop('secret_lunge_character','models/jb_arcade/pieces/lisa.vmdl',(1065,-1580,133))
U='models/props_survival/upgrades/'
for n,(kind,mdl) in enumerate((('parachute',U+'parachutepack.vmdl'),('exojump',U+'exojump.vmdl'),('helmet',U+'upgrade_dz_helmet.vmdl'),('swirl','models/jb_arcade/pieces/swirl.vmdl'))):
    at=(2048+40*n,-3064,-1100); prop('piece_'+kind,mdl,at); add_point_entity(G,{'classname':'point_template','targetname':f'piece_{kind}_maker','Template01':'piece_'+kind,'spawnflags':'2'},at)
# where the navigation mesh starts to grow. Without one of these it stays empty and bots can not join the map
seeds=[]
for c in('info_player_terrorist','info_player_counterterrorist'): seeds+=[origin(e) for i,e in entities(G) if cls(G,e)==c][::9]
seeds+=[(2000,0,-500),(3000,-1500,-500),(2000,3400,-500),(2500,1600,-500),(4350,-2000,-150),(5200,-1300,-150)]
for x,y,z in seeds: add_point_entity(G,{'classname':'point_nav_walkable'},(x,y,z+8)); did['nav start']+=1
for k,F in FILES.items():
    drop_nodes(MAPS[k],drop[k]); compact(MAPS[k]); save_checked(MAPS[k],F)
print(dict(did))
