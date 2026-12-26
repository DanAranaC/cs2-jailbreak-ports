# Stand-in game folder for builds with vis: links to the real CS2 files, only csgo\gameinfo.gi is an own copy with bigger vis cells. Changes nothing in CS2.
# python tools/vis_game.py FOLDER [CELL]     e.g. C:\Joao\undertale_import\visgame 32. Then build with -game FOLDER\game\csgo and -i FOLDER\content\...
# REMOVE ONLY with: python tools/vis_game.py remove FOLDER   (a normal recursive delete could walk through the links into the real game)
import os, sys, _winapi
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; N=[a for a in sys.argv[1:] if a!="remove"]; R=os.path.abspath(N[0]) if N else sys.exit("folder missing")
assert "steam" not in R.lower(), "not inside the game"
def link(a,b):
    if not os.path.lexists(b): _winapi.CreateJunction(a,b)
if "remove" in sys.argv[1:]:
    def clear(d):
        for e in list(os.scandir(d)):
            if os.path.isjunction(e.path): os.rmdir(e.path)      # removes the link only
            elif e.is_dir(): clear(e.path)
            else: os.unlink(e.path)                               # own copy or hard link: the real file stays
        os.rmdir(d)
    assert os.path.isjunction(R+r'\content'), 'not a stand-in folder'
    clear(R); print('removed'); sys.exit()
os.makedirs(R+r'\game\csgo',exist_ok=True); link(CS+r'\content',R+r'\content'); n=0
for e in os.scandir(CS+r'\game'):
    if e.is_dir() and e.name!='csgo': link(e.path,R+'\\game\\'+e.name); n+=1
for e in os.scandir(CS+r'\game\csgo'):
    t=R+'\\game\\csgo\\'+e.name
    if e.is_dir(): link(e.path,t); n+=1
    elif e.name.lower()!='gameinfo.gi' and not os.path.exists(t): os.link(e.path,t); n+=1
print('linked',n)
real=CS+r'\game\csgo\gameinfo.gi'; own=R+r'\game\csgo\gameinfo.gi'; g=open(real,encoding='utf8').read(); k='MaxVisClusters "4096"'; assert g.count(k)==1, 'gameinfo.gi of CS2 changed'
assert not os.path.exists(own) or not os.path.samefile(own,real); open(own,'w',encoding='utf8').write(g.replace(k,k+'\n\t\t\tBaseVoxelSize "'+(N[1] if len(N)>1 else '32')+'"')); print('vis cells',N[1] if len(N)>1 else '32')
