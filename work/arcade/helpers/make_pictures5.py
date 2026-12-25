# Pictures for play test 5: "Auto Bhop" button, framed faces with a name for the Colors room, the glowing red of the lasers.
# python work/arcade/helpers/make_pictures5.py
import os, re
from PIL import Image, ImageDraw
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'make_pictures4.py'),encoding='utf8').read()
exec(src[:src.index('\nS=[')])           # font, bold, vmat, button
exec(src[src.index('\nWHO=['):src.index('\nfor (n,bg),look,go')]) # WHO, face, board
S=[button('button_bhop_00','Auto Bhop'),button('button_bhop_01','Auto Bhop',True)]
for n,bg in WHO: # a framed portrait: white border and the name, so it can't be mistaken for an order
    m=Image.new('RGB',(256,256),(250,250,250)); d=ImageDraw.Draw(m); d.rectangle([12,12,243,243],fill=(27,35,33)); d.rectangle([18,18,237,190],fill=bg); face(m,n,(48,24,160))
    d.text((128,215),n.upper(),font=bold(36),fill=(250,250,250),anchor='mm'); m.save(J+f'portrait_{n}_color.tga'); vmat('poster_'+n,f'materials/jb_arcade/portrait_{n}_color.tga'); S.append(m)
P=A+r'\jb_arcade\pieces\laser.vmat'; open(P,'w',newline='\n').write(re.sub(r'"g_vColorTint"\s+"[^"]*"','"g_vColorTint"\t\t"[1.000000 0.010000 0.010000 0.000000]"',open(A+r'\jb_arcade\pieces\red.vmat').read())); made.append(P)
W=Image.new('RGB',(960,170),'grey')
for i,m in enumerate(S): m=m.copy(); m.thumbnail((150,150)); W.paste(m,(8+i*158,8))
W.save(os.environ['TEMP']+r'\new5.png'); L=r'C:\Joao\arcade_import\pic5.txt'; open(L,'w').write('\n'.join(made))
r=subprocess.run([CS+r'\game\bin\win64\resourcecompiler.exe','-nop4','-threads','3','-filelist',L],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace'); print(r.stdout[-300:])
