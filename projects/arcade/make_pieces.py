# Flat models that the script moves around: agar.io circles and faces, Tron tiles, the dancing pictures above the secret bombs.
# One skin per picture (entity input "Skin"). Also writes the HUD files. Run again any time: python projects/arcade/make_pieces.py
import math, os, subprocess
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; A=CS+r"\content\csgo_addons\jail_arcade"
P='jb_arcade/pieces/'; made=[]
for d in(r'\models\jb_arcade\pieces',r'\materials\jb_arcade\pieces',r'\panorama\layout\custom_game',r'\panorama\styles\custom_game'): os.makedirs(A+d,exist_ok=True)
def put(rel,text): open(A+'\\'+rel.replace('/','\\'),'w',newline='\n',encoding='utf8').write(text)
def vmat(n,color,trans=None,tint=(1,1,1)):
    f=f'materials/{P}{n}.vmat'; extra=f'\t"F_BLEND_MODE"\t\t"2"\n\t"TextureTranslucency"\t\t"materials/{trans}.tga"\n' if trans else ''
    put(f,'"Layer0"\n{\n\t"shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_RENDER_BACKFACES"\t\t"1"\n'+extra+f'\t"TextureColor"\t\t"materials/{color}.tga"\n\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"\n}}\n'%tint); made.append(f); return f
def model(n,pts,skins):  # pts: engine x, y, z, u, v. The importer reads an obj as Y-up: write y z x
    o=['o piece']+[f'v {y:.4f} {z:.4f} {x:.4f}' for x,y,z,u,v in pts]+[f'vt {u:.4f} {v:.4f}' for x,y,z,u,v in pts]+['usemtl piece']
    o+=['f '+' '.join(f'{i+1}/{i+1}' for i in(0,k,k+1)) for k in range(1,len(pts)-1)]
    put(f'models/{P}{n}.obj','\n'.join(o)+'\n')
    groups=f'{{ _class = "DefaultMaterialGroup" remaps = [ {{ from = "piece.vmat" to = "{skins[0]}" }} ] use_global_default = false global_default_material = "" }},\n'
    groups+=''.join(f'{{ _class = "MaterialGroup" name = "skin{i}" remaps = [ {{ from = "{skins[0]}" to = "{s}" }} ] }},\n' for i,s in enumerate(skins) if i)
    put(f'models/{P}{n}.vmdl','<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n'+groups+f' ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/{P}{n}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
    made.append(f'models/{P}{n}.vmdl')
W='default/default_mask'; W='jb_arcade/pieces/plain'
from PIL import Image; Image.new('RGB',(16,16),(255,255,255)).save(A+r'\materials\jb_arcade\pieces\plain.tga')
c=lambda n,r,g,b: vmat(n,W,tint=tuple((x/255)**2.2 for x in(r,g,b)))
RED,GREEN,BLUE,LIGHT=c('red',255,1,1),c('green',1,255,1),c('blue',1,60,255),c('light',200,200,200)
disc=[(8*math.cos(t),8*math.sin(t),0,.5+.5*math.cos(t),.5+.5*math.sin(t)) for t in(2*math.pi*k/24 for k in range(24))]
flat=lambda h:[(-h,-h,0,0,0),(h,-h,0,1,0),(h,h,0,1,1),(-h,h,0,0,1)]
model('disc',disc,[GREEN,RED,BLUE,c('yellow',255,225,40),c('orange',255,140,30),c('pink',255,110,200),c('purple',160,80,255),c('cyan',60,230,255)])  # 3-7: food of CSG.ari.O
# 0-3 heads, 4-7 trails, 8 wall
model('tile',flat(7.5),[RED,GREEN,BLUE,LIGHT,c('red2',255,150,150),c('green2',150,255,150),c('blue2',140,150,255),c('white2',255,255,255),c('wall',110,110,110)])
FACES=["white","csgo","thorgot","steam","white","homer","marge","bart","lisa","maggie","itchy","scratchy","doge","thinking","pokeball","rainbow"]
model('face',flat(8),[vmat('face_'+n,f'sprites/arcade_blob_{n}2_color',f'sprites/arcade_blob_{n}2_trans') for n in FACES]+[BLUE])
# upright pictures, 64 high as in the original
for n,k in(('marge',16),('homer_dance',10),('bart',12),('maggie',20),('lisa',34)):
    F=[vmat(f'{n}_{i:02d}',f'jb_arcade/{n}_color{i:03d}',f'jb_arcade/{n}_trans{i:03d}') for i in range(k)]; w=16 if n=='marge' else 32
    model(n,[(0,-w,-32,0,0),(0,w,-32,1,0),(0,w,32,1,1),(0,-w,32,0,1)],F)
# coloured swirl above the two gift weapons (env_spritetrail does not exist in CS2): 8 bands on a circle of 32, 15 wide at the head, thin at the tail
def many(n,quads,skins):
    model(n,quads[0],skins); k=[p for q in quads for p in q]
    o=['o piece']+[f'v {y:.4f} {z:.4f} {x:.4f}' for x,y,z,u,v in k]+[f'vt {u:.4f} {v:.4f}' for x,y,z,u,v in k]+['usemtl piece']
    for a in range(0,len(k),4): o+=[f'f {a+1}/{a+1} {a+2}/{a+2} {a+3}/{a+3}',f'f {a+1}/{a+1} {a+3}/{a+3} {a+4}/{a+4}']
    put(f'models/{P}{n}.obj','\n'.join(o)+'\n')
Q=[]
for arm in range(8):
    for k in range(10):
        e=[(2*math.pi*arm/8-math.radians(6)*j, .5+7*(1-j/10)) for j in(k,k+1)]
        at=lambda a,r,z: (r*math.cos(a),r*math.sin(a),z,.5,.5)
        Q.append([at(e[0][0],32,-e[0][1]),at(e[1][0],32,-e[1][1]),at(e[1][0],32,e[1][1]),at(e[0][0],32,e[0][1])])
        Q.append([at(e[0][0],32-e[0][1],0),at(e[1][0],32-e[1][1],0),at(e[1][0],32+e[1][1],0),at(e[0][0],32+e[0][1],0)])
many('swirl',Q,[c('swirl_blue',60,140,255),c('swirl_pink',255,90,200)])
# virus of CSG.ari.O: a disc with 16 points, radius 8
R=lambda r,k:(r*math.cos(math.pi*k/16),r*math.sin(math.pi*k/16),0,.5,.5); many('virus',[[(0,0,0,.5,.5),R(6.6,2*k-1),R(8.4,2*k),R(6.6,2*k+1)] for k in range(16)],[c('virus',40,190,40)])
# one piece of a lightning bolt: 64 long along x, bent twice, two crossed strips so it is seen from every side (env_beam crashes CS2)
B=[(0,0,0),(22,5,-4),(42,-5,4),(64,0,0)]; K=[]
for (x0,y0,z0),(x1,y1,z1) in zip(B,B[1:]):
    w=1.1; K+=[[(x0,y0-w,z0,.5,.5),(x1,y1-w,z1,.5,.5),(x1,y1+w,z1,.5,.5),(x0,y0+w,z0,.5,.5)],[(x0,y0,z0-w,.5,.5),(x1,y1,z1-w,.5,.5),(x1,y1,z1+w,.5,.5),(x0,y0,z0+w,.5,.5)]]
many('bolt',K,[c('bolt',255,238,90),c('bolt_white',255,255,255)])
# ---- HUD: a help card on the left and one status line at the top
put('panorama/layout/custom_game/arcade.xml','''<root>
	<styles>
		<include src="file://{resources}/styles/custom_game/arcade.css" />
	</styles>
	<Panel class="Root">
		<Panel id="help" class="Hidden">
			<Label class="Title" text="{s:title}" />
'''+''.join(f'\t\t\t<Label class="Line" text="{{s:line{i}}}" />\n' for i in range(1,7))+'''			<Label class="Hint" text="{s:hint}" />
		</Panel>
		<Panel id="page" class="Hidden">
			<Label class="Title" text="{s:title}" />
'''+''.join(f'\t\t\t<Label class="Line" text="{{s:line{i}}}" />\n' for i in range(1,7))+'''			<Label class="Hint" text="{s:hint}" />
		</Panel>
		<Panel id="board" class="Hidden">
			<Label class="Title" text="{s:title}" />
'''+''.join(f'\t\t\t<Label class="Line" text="{{s:line{i}}}" />\n' for i in range(1,7))+'''			<Label class="Hint" text="{s:hint}" />
		</Panel>
		<Panel id="status" class="Hidden">
			<Label class="Status" text="{s:text}" />
		</Panel>
	</Panel>
</root>
''')
put('panorama/styles/custom_game/arcade.css','''.Root {
    width: 100%;
    height: 100%;
}

#help {
    width: 460px;
    margin-left: 24px;
    margin-top: 330px;
    flow-children: down;
    padding: 14px 18px;
    background-color: #1b0f1fdd;
    border: 2px solid #ffd21f;
    border-radius: 8px;
    transition-property: opacity;
    transition-duration: .3s;
    opacity: 1;
}

#board {
    width: 340px;
    horizontal-align: right;
    margin-right: 24px;
    margin-top: 240px;
    flow-children: down;
    padding: 14px 18px;
    background-color: #1b0f1faa;
    border-radius: 8px;
    opacity: 1;
}

#board.Hidden {
    opacity: 0;
}

#page {
    width: 820px;
    horizontal-align: center;
    margin-top: 260px;
    flow-children: down;
    padding: 24px 32px;
    background-color: #1b0f1ff2;
    border: 3px solid #ffd21f;
    border-radius: 10px;
    opacity: 1;
}

#page.Hidden {
    opacity: 0;
}

#page .Title {
    font-size: 40px;
}

#page .Line {
    font-size: 27px;
    margin-bottom: 4px;
}

.Hint {
    font-size: 17px;
    color: #ffd21f;
    margin-top: 10px;
}

#status {
    horizontal-align: center;
    margin-top: 120px;
    padding: 6px 18px;
    background-color: #1b0f1fcc;
    border-radius: 8px;
    opacity: 1;
}

#help.Hidden {
    opacity: 0;
}

#status.Hidden {
    opacity: 0;
}

.Title {
    font-size: 28px;
    color: #ffd21f;
    margin-bottom: 6px;
}

.Line {
    font-size: 20px;
    color: white;
    width: 100%;
}

.Status {
    font-size: 26px;
    color: white;
    text-align: center;
}
''')
made+=['panorama/styles/custom_game/arcade.css','panorama/layout/custom_game/arcade.xml']
L=r'C:\Joao\arcade_import\pieces.txt'; open(L,'w').write('\n'.join(A+'\\'+m.replace('/','\\') for m in made))
r=subprocess.run([CS+r'\game\bin\win64\resourcecompiler.exe','-nop4','-threads','3','-filelist',L],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace')
print('\n'.join(x for x in r.stdout.splitlines() if any(w in x for w in('rror','arning','nable','OK:','failed','FAIL'))))
G=CS+r'\game\csgo_addons\jail_arcade'; print('not compiled:',[m for m in made if not os.path.exists(G+'\\'+m.replace('/','\\').replace('.xml','.vxml').replace('.css','.vcss')+'_c')])
