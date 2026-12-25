# Map side of play test 6: the "Cross" order and the Extreme level of Colors, the pieces of the lightning bolt. Runs after fix_playtest6.py and before fix_surf.py
# (build_prefabs.sh does that), on the files as they are. Another folder to try it: python projects/arcade/fix_playtest7.py [FOLDER]
import collections, os, re, sys; sys.path.insert(0,'tools')
from vmap import *
D=sys.argv[1] if len(sys.argv)>1 else r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6"
FILES={k:os.path.join(D,'jb_arcade_b6_'+f+'.vmap') for k,f in(('game','gameplay'),('env','environment_prefab'))}; MAPS={k:load(f) for k,f in FILES.items()}
G,V=MAPS['game']['E'],MAPS['env']['E']; did=collections.Counter(); FR='materials/jb_arcade/frames/'
if any(name(G,e)=='colors_extreme' for i,e in entities(G)): sys.exit('already done: start from the files that fix_playtest6.py writes')
def meshes(E,e): return [k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
def shift(E,q,d):
    for k in [q]+(meshes(E,E[q]) if E[q]['t']!='CMapMesh' else []): set_origin(E[k],*[a+b for a,b in zip(origin(E[k]),d)])
def paint(E,k,a,b):
    M=mesh_of(E,E[k])['materials'][1]; assert any(a in m for m in M),(a,M); M[:]=[m.replace(a,b) for m in M]
# picture 26 on the four walls, left, middle and right
for i,e in list(entities(V)):
    m=re.fullmatch(r'colors_commands_(left|middle|right)__f25',name(V,e))
    if not m: continue
    q=clone(V,i); setp(V,V[q],'targetname',f'colors_commands_{m[1]}__f26'); world(V)['a']['children'][1].append(q); did['cross picture']+=1
    for k in meshes(V,V[q]): paint(V,k,'colors_commands_25','colors_commands_26')
# the free place on the board that explains the pictures
for k in list(world(V)['a']['children'][1]):
    if V[k]['t']=='CMapMesh' and FR+'colors_commands_21.vmat' in mesh_of(V,V[k])['materials'][1]:
        q=clone(V,k); shift(V,q,(0,56,0)); paint(V,q,'colors_commands_21','colors_commands_26'); world(V)['a']['children'][1].append(q); did['on the board']+=1; print('board',bounds(V,V[q]))
# the Extreme button above Hard
for tail in('','__f0','__f1'):
    q=clone(G,next(i for i,e in entities(G) if name(G,e)=='colors_hard'+tail)); e=G[q]; setp(G,e,'targetname','colors_extreme'+tail); shift(G,q,(0,8,20)); world(G)['a']['children'][1].append(q); did['extreme button']+=1
    for k in meshes(G,e): paint(G,k,'button_hard','button_extreme'); print('button',bounds(G,G[k]))
    if not tail: c=G[e['a']['connectionsData'][1][0]]['a']; assert c['overrideParam'][1]=='colors_hard'; c['overrideParam'][1]='colors_extreme'
at=(2048+40*4,-3064,-1100)
add_point_entity(G,{'classname':'prop_dynamic_override','targetname':'piece_bolt','model':'models/jb_arcade/pieces/bolt.vmdl','solid':'0','disableshadows':'1','skin':'0','fademindist':'-1','fadescale':'1','rendercolor':'255 255 255','renderamt':'255'},at)
add_point_entity(G,{'classname':'point_template','targetname':'piece_bolt_maker','Template01':'piece_bolt','spawnflags':'2'},at); did['lightning piece']+=1
assert did['cross picture']==12 and did['on the board']==1,did
for k,f in FILES.items(): compact(MAPS[k]); save_checked(MAPS[k],f)
print(dict(did))
