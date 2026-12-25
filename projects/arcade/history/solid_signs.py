# Colors command pictures: their alpha is only a grey copy of the picture, so alpha test cut out all dark parts. Make them solid.
import glob,re,os,numpy as np
from PIL import Image
M=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\materials"
L=[]
for f in sorted(glob.glob(M+r'\jb_arcade\frames\colors_commands_*.vmat')):
    t=open(f,encoding='latin1').read(); n=re.sub(r'\t"(TextureLayer1Translucency|F_ALPHA_TEST|g_flAlphaTestReference)"[^\n]*\n','',t)
    open(f,'w',encoding='latin1',newline='\n').write(n); L.append(f); assert 'ALPHA' not in n and 'Translucency' not in n
open(r'C:\Joao\arcade_import\solid_list.txt','w').write('\n'.join(L)); print('solid signs',len(L))
for f in glob.glob(M+r'\**\*.vmat',recursive=True):
    t=open(f,encoding='latin1').read()
    if not re.search(r'F_(ALPHA_TEST|TRANSLUCENT)"\s+"1"',t): continue
    c=re.search(r'Color"\s+"([^"]+\.tga)"',t); a=re.search(r'Translucency"\s+"([^"]+\.tga)"',t)
    if not(c and a): continue
    p=[os.path.join(os.path.dirname(M),x.group(1)) for x in (c,a)]
    if not all(map(os.path.exists,p)): continue
    C=np.asarray(Image.open(p[0]).convert('L'),float); T=np.asarray(Image.open(p[1]).convert('L'),float)
    if C.shape==T.shape and C.std()>5 and T.std()>5 and abs(C-T).mean()<12: print('same fault?',os.path.relpath(f,M),'cut out %d%%'%(100*(T<128).mean()))
