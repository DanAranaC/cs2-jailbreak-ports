# Pictures for Joao's play test 4: new buttons in the style of the map, "look at / go to" orders with faces instead of north, east, south, west.
# python work/arcade/helpers/make_pictures4.py
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; A=CS+r"\content\csgo_addons\jail_arcade\materials"; J=A+r"\jb_arcade"+'\\'; made=[]
font=lambda n: ImageFont.truetype(r'C:\Windows\Fonts\DejaVuSans.ttf',n); bold=lambda n: ImageFont.truetype(r'C:\Windows\Fonts\DejaVuSans-Bold.ttf',n)
def vmat(name,tga):
    s=open(J+r'frames\button_math_01.vmat').read(); assert s.count('materials/jb_arcade/button_math_color001.tga')==1
    open(J+'frames\\'+name+'.vmat','w',newline='\n').write(s.replace('materials/jb_arcade/button_math_color001.tga',tga)); made.append(J+'frames\\'+name+'.vmat')
def button(name,text,on=False,square=False):
    m=Image.open(J+('button_changetextcolor_color.tga' if square else 'button_close_color000.tga')).convert('RGB'); w,h=m.size
    if on: m.putdata([(0,0,160) if r>g+40 and r>b+60 else (r,g,b) for r,g,b in m.getdata()])
    fill=m.getpixel((w//2,h//5) if not square else (w//2,h//7)); k=256//w; m=m.resize((w*k,h*k),Image.NEAREST); d=ImageDraw.Draw(m)
    pad=(9*k,6*k) if not square else (9*k,9*k); d.rectangle([pad[0],pad[1],w*k-pad[0],h*k-pad[1]],fill=fill)
    lines=text.split('\n'); n=60
    while max(d.textlength(('→%s←'%l if on else l),font=font(n)) for l in lines)>w*k-2*pad[0]-(4 if not square else 0) or n*1.2*len(lines)>h*k-2*pad[1]: n-=1
    for i,l in enumerate(lines): d.text((w*k/2,h*k/2+(i-(len(lines)-1)/2)*n*1.15),'→%s←'%l if on else l,font=font(n),fill=(20,20,20),anchor='mm')
    m.save(J+name+'_color.tga'); vmat(name,f'materials/jb_arcade/{name}_color.tga'); return m
S=[button('button_tutorial','Tutorial',square=True),button('button_change','Change'),button('button_lang_00','English'),button('button_lang_01','Português'),button('button_typing_00','Typing'),button('button_typing_01','Typing',True),button('button_lowgrav_00','Low\nGravity'),button('button_lowgrav_01','Low\nGravity',True)]
# four walls, each with its own face and color
WHO=[('homer',(150,205,255)),('bart',(255,190,110)),('marge',(170,230,150)),('lisa',(255,170,205))]
def face(m,n,box):
    f=Image.open(A+rf'\sprites\arcade_blob_{n}2_color.tga').convert('RGB'); t=Image.open(A+rf'\sprites\arcade_blob_{n}2_trans.tga').convert('L'); s=box[2]
    m.paste(f.resize((s,s),Image.LANCZOS),box[:2],t.resize((s,s),Image.LANCZOS))
def board(bg): m=Image.new('RGB',(256,256),(27,35,33)); ImageDraw.Draw(m).rectangle([14,14,241,241],fill=bg); return m
for (n,bg),look,go in zip(WHO,(8,6,7,5),(12,10,11,9)):
    m=board(bg); face(m,n,(38,38,180)); m.save(J+f'poster_{n}_color.tga'); vmat('poster_'+n,f'materials/jb_arcade/poster_{n}_color.tga'); S.append(m)
    m=board(bg); d=ImageDraw.Draw(m); d.text((128,44),'LOOK AT',font=bold(40),fill=(20,20,20),anchor='mm'); face(m,n,(92,76,150))
    d.polygon([(26,150),(52,128),(78,150),(52,172)],fill='white',outline=(20,20,20)); d.ellipse([40,138,64,162],fill=(20,20,20)); m.save(J+f'order_look_{n}_color.tga'); vmat(f'colors_commands_{look:02d}',f'materials/jb_arcade/order_look_{n}_color.tga'); S.append(m)
    m=board(bg); d=ImageDraw.Draw(m); d.text((128,44),'GO TO',font=bold(40),fill=(20,20,20),anchor='mm'); face(m,n,(92,76,150))
    d.polygon([(24,138),(52,138),(52,118),(84,150),(52,182),(52,162),(24,162)],fill=(20,20,20)); m.save(J+f'order_go_{n}_color.tga'); vmat(f'colors_commands_{go:02d}',f'materials/jb_arcade/order_go_{n}_color.tga'); S.append(m)
W=Image.new('RGB',(1280,640),'grey')
for i,m in enumerate(S): m=m.copy(); m.thumbnail((150,150)); W.paste(m,(8+i%8*158,8+i//8*158))
W.save(os.environ['TEMP']+r'\new.png')
L=r'C:\Joao\arcade_import\pic4.txt'; open(L,'w').write('\n'.join(made)); r=subprocess.run([CS+r'\game\bin\win64\resourcecompiler.exe','-nop4','-threads','3','-filelist',L],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace'); print([x for x in r.stdout.splitlines() if 'OK:' in x or 'rror' in x])
