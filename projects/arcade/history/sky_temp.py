# Temporary CS2 sky until the original six pictures are joined into one.
import shutil,sys; sys.path.insert(0,'tools')
from vmap import *
F=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_lighting_prefab.vmap"
shutil.copy2(F,r"C:\Joao\arcade_import\before_signs")
m=load(F); E=m['E']; n=0
for i,e in entities(E):
    if cls(E,e)=='env_sky': setp(E,e,'skyname','materials/skybox/sky_csgo_cloudy01.vmat'); n+=1
assert n==1; save_checked(m,F); print('sky set')
