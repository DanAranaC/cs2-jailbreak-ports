# Stand-in game folder for vis tests: links to the real CS2 files, only csgo\gameinfo.gi is an own copy (written by vis_test.py). Changes nothing in CS2.
# REMOVE ONLY with: python work/arcade/helpers/vis_game.py remove   (a normal recursive delete could walk through the links into the real game)
import os, sys, _winapi  # optional second name: vis_game.py srvgame   /   vis_game.py remove srvgame
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; N=[a for a in sys.argv[1:] if a!="remove"]; R="C:\\Joao\\arcade_import\\"+(N[0] if N else "visgame")
def link(a,b):
    if not os.path.lexists(b): _winapi.CreateJunction(a,b)
if "remove" in sys.argv[1:]:
    def clear(d):
        for e in list(os.scandir(d)):
            if os.path.isjunction(e.path): os.rmdir(e.path)      # removes the link only
            elif e.is_dir(): clear(e.path)
            else: os.unlink(e.path)                               # own copy or hard link: the real file stays
        os.rmdir(d)
    clear(R); print('removed'); sys.exit()
os.makedirs(R+r'\game\csgo',exist_ok=True); link(CS+r'\content',R+r'\content'); n=0
for e in os.scandir(CS+r'\game'):
    if e.is_dir() and e.name!='csgo': link(e.path,R+'\\game\\'+e.name); n+=1
for e in os.scandir(CS+r'\game\csgo'):
    t=R+'\\game\\csgo\\'+e.name
    if e.is_dir(): link(e.path,t); n+=1
    elif e.name.lower()!='gameinfo.gi' and not os.path.exists(t): os.link(e.path,t); n+=1
print('linked',n)
