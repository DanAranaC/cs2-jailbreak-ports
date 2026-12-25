# One-time edit: picture signs + rewiring to jail_script + the script entity. Works from a backup, so it can be run again
# as long as nobody edited the gameplay prefab in Hammer after it. python work/arcade/helpers/signs.py
import collections, json, os, re, shutil, struct, sys; sys.path.insert(0,'tools')
from vmap import *
A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"
D=A+r"\maps\prefabs\jb_arcade_b6\jb_arcade_b6_"; BD=r"C:\Joao\arcade_import\before_signs"; os.makedirs(BD,exist_ok=True)
FILES={'gameplay':D+'gameplay.vmap','environment':D+'environment_prefab.vmap'}; MAPS={}
for k,F in FILES.items():
    B=os.path.join(BD,os.path.basename(F))
    if not os.path.exists(B): shutil.copy2(F,B)
    MAPS[k]=load(B)
m=MAPS['gameplay']; E=m['E']
def tga(base,kind): 
    d=A+'\\materials\\'+base.replace('/','\\'); out=[]
    while os.path.exists(f'{d}_{kind}{len(out):03d}.tga'): out.append(f'materials/{base}_{kind}{len(out):03d}.tga')
    return out
def alpha(path):
    b=open(A+'\\'+path.replace('/','\\'),'rb').read(); d=b[18+b[0]:]; return max(d[:20000]) if len(d) else 0
made={}
def frames(mat):  # picture materials, one per frame
    base=mat[len('materials/'):-5]
    if base in made: return made[base]
    col=tga(base,'color'); tr=tga(base,'trans')
    if len(col)<2: made[base]=[]; return []
    src=open(A+'\\'+mat.replace('/','\\'),encoding='latin1').read(); src=src[:src.index('"legacy_import"')].rstrip()+'\n}\n'
    out=[]
    for i,c in enumerate(col):
        t=src.replace(f'materials/{base}_color.mks',c)
        if tr: t=t.replace(f'materials/{base}_trans.mks',tr[i])
        assert '.mks' not in t,(base,re.findall(r'[^"]+\.mks',t))
        n=f'materials/jb_arcade/frames/{base.split("/")[-1]}_{i:02d}.vmat'; p=A+'\\'+n.replace('/','\\'); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='latin1',newline='\n').write(t); out.append(n)
    made[base]=out; return out
def mats(mesh): return mesh_of(E,E[mesh])['materials'][1]
def grow(mesh,by):
    s=stream(E,mesh_of(E,E[mesh]),'vertexData','position'); P=[vec(p) for p in s]; c=[(min(p[k] for p in P)+max(p[k] for p in P))/2 for k in range(3)]
    s[:]=[pvec(*[p[k]+(by if p[k]>c[k] else -by) for k in range(3)]) for p in P]

toggles={getp(E,e,'targetname'):getp(E,e,'target') for i,e in entities(E) if cls(E,e)=='env_texturetoggle'}
want=set(toggles.values()); later={t for t in want if t.startswith('tapper_tap') or '*' in t}; signs={}
NONE={'jr_floor1','jr_floor2','jr_floor3','jr_floor4','jr_wall'}
for E in [x['E'] for x in MAPS.values()]:
    kids=world(E)['a']['children'][1]
    for i,e in entities(E):
        n=name(E,e)
        if n not in want or n in later: continue
        meshes=[k for k in e['a']['children'][1] if E[k]['t']=='CMapMesh']
        count=0
        for k in meshes:
            for x in mats(k): count=max(count,len(frames(x)))
        if not count: print('no pictures for',cls(E,e),n,[mats(k) for k in meshes]); continue
        button=cls(E,e)!='func_brush'; none=n in NONE; blank=n.startswith('colors_commands')
        for f in range(count):
            if blank and f==0: continue
            q=clone(E,i); c=E[q]; c['a']['connectionsData'][1]=[]
            p=props(E,c); p['classname']=[5,'func_brush']; p['targetname']=[5,f'{n}__f{f}']; p['spawnflags']=[5,'2']; p['Solidity']=[5,'1']; p['solidity']=[5,'1']; p['StartDisabled']=[5,'0' if f==0 and not none else '1']; p['disableshadows']=[5,'1']
            for k in c['a']['children'][1]:
                if E[k]['t']!='CMapMesh': continue
                M=mats(k); M[:]=[(frames(x)[f] if f<len(frames(x)) else frames(x)[-1]) if frames(x) else 'materials/tools/toolsnodraw.vmat' for x in M]
                if button: grow(k,.25)
            kids.append(q)
        for k in meshes:
            M=mats(k); M[:]=[frames(x)[0] if frames(x) else x for x in M]
        if not button: setp(E,e,'StartDisabled','1'); setp(E,e,'targetname',n+'__old')
        signs[n]={'frames':count,'first':-1 if none else 0}
E=m['E']
assert want-later==set(signs),want-later-set(signs)
print('signs',len(signs),'pictures',sum(s['frames'] for s in signs.values()))

# ---- connections
C={'SetNextDifficulty(0)':'colors_easy','SetNextDifficulty(1)':'colors_medium','SetNextDifficulty(2)':'colors_hard','StartGame()':'colors_start','EndGame()':'colors_end','SetAuto(true)':'colors_auto_on','SetAuto(false)':'colors_auto_off','AddToDamage(25)':'colors_damage_more','AddToDamage(-25)':'colors_damage_less'}
SPEED={'jr_difficulty%d'%i:'jr_speed_%d'%i for i in range(1,7)}|{'jr_stop':'jr_stop','jr_togglecolors':'jr_colors'}
used=collections.Counter()
def toscript(c,p): c['targetName'][1]='jail_script'; c['inputName'][1]='RunScriptInput'; c['overrideParam'][1]=p; used[p]+=1
for E in [x['E'] for x in MAPS.values()]:
  for i,e in entities(E):
      ids=e['a'].get('connectionsData',[33,[]])[1]; keep=[]; me=name(E,e); first=True
      for j in ids:
          c=E[j]['a']; t,inp,par=c['targetName'][1],c['inputName'][1],c['overrideParam'][1]
          if cls(E,e)=='func_button' and c['outputName'][1]=='OnIn': c['outputName'][1]='OnPressed'
          if t in toggles:
              s=toggles[t]
              if s in later: continue
              assert s in signs,(t,s)
              if inp=='SetTextureIndex' and not par.strip().isdigit():
                  if not me.startswith('jr_'): print('needs script later:',cls(E,e),me,c['outputName'][1],'>',t)
                  continue
              toscript(c,f'sign_{s}_next' if inp=='IncrementTextureIndex' else f'sign_{s}_{int(par)}')
          elif t=='colors_script':
              if par not in C: continue   # Setup, help text and the old jump trigger: the new script does this itself
              toscript(c,C[par])
          elif t in('colors_invis_script','jumprope_invis_script','jr_counter'): continue
          elif me in SPEED:
              if not first: continue
              first=False; toscript(c,SPEED[me])
          elif re.fullmatch(r'give_weapon\d+',t): toscript(c,'armory_'+t[11:])
          elif t=='armorcharger_equipkevlar': toscript(c,'armory_armor')
          keep.append(j)
      if ids: e['a']['connectionsData'][1]=keep
E=m['E']
gone={i for i,e in entities(E) if cls(E,e)=='env_texturetoggle' and toggles.get(name(E,e)) not in later}
gone|={i for i,e in entities(E) if name(E,e).startswith(('jr_color','jr_counter','jr_toggle_','jr_stop_relay','jr_autooff')) or name(E,e) in('jr_toggle','jumprope_invis_script','colors_invis_script','colors_script','colors_timer','colors_jump_trigger','ropehurt')}
gone-={i for i,e in entities(E) if cls(E,e)=='func_button'}
print('old entities removed',len(gone)); drop_nodes(m,gone)
add_point_entity(E,{'classname':'point_script','targetname':'jail_script','cs_script':'maps/scripts/jail_arcade.vjs'},(1160,1880,-60))
compact(m); save_checked(m,FILES['gameplay']); compact(MAPS['environment']); save_checked(MAPS['environment'],FILES['environment']); print('script inputs',len(used),sum(used.values()))
js='projects/arcade/jail_arcade.js'; s=open(js,encoding='utf-8').read()
body='{\n'+''.join(f'    {n}: {{ frames: {v["frames"]}, first: {v["first"]} }},\n' for n,v in sorted(signs.items()))+'}'
s=re.sub(r'/\*SIGNS\*/.*?/\*END\*/',lambda _:'/*SIGNS*/'+body+'/*END*/',s,flags=re.S); open(js,'w',encoding='utf-8',newline='\n').write(s)
d=A+r'\maps\scripts'; os.makedirs(d,exist_ok=True); shutil.copy2(js,d+r'\jail_arcade.js')
json.dump(sorted(used),open('work/arcade/script_inputs.json','w'))
fl=[A+'\\'+x.replace('/','\\') for v in made.values() for x in v]; open(r'C:\Joao\arcade_import\frames_list.txt','w').write('\n'.join(fl)); print('picture materials',len(fl))
