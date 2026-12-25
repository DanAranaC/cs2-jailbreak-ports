# Pictures for play test 6: the "Cross" order (two lines, stand where they cross) and the "Extreme" button of Colors.
# python projects/arcade/make_pictures6.py
import os, re
from PIL import Image, ImageChops, ImageDraw
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'make_pictures4.py'),encoding='utf8').read()
exec(src[:src.index('\nS=[')])           # font, bold, vmat, button
S=[button('button_extreme_00','Extreme'),button('button_extreme_01','Extreme',True)]
line=Image.open(J+'colors_commands_color001.tga').convert('RGB'); m=ImageChops.darker(line,line.rotate(90)) # the map's own picture of "line", crossed with itself turned
m.save(J+'order_cross_color.tga'); vmat('colors_commands_26','materials/jb_arcade/order_cross_color.tga'); S+=[line,m]
W=Image.new('RGB',(960,170),'grey')
for i,m in enumerate(S): m=m.copy(); m.thumbnail((150,150)); W.paste(m,(8+i*158,8))
W.save(os.environ['TEMP']+r'\new6.png'); L=r'C:\Joao\arcade_import\pic6.txt'; open(L,'w').write('\n'.join(made))
r=subprocess.run([CS+r'\game\bin\win64\resourcecompiler.exe','-nop4','-threads','3','-filelist',L],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace'); print(r.stdout[-300:])
