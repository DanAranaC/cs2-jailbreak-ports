# The original sky (six pictures of Source 1) as one CS2 sky picture. python work/arcade/helpers/make_sky.py [test]
import os, struct, subprocess, sys; import numpy as np; from PIL import Image
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; A=CS+r"\content\csgo_addons\jail_arcade\materials\skybox"; G=CS+r"\game\csgo_addons\jail_arcade\materials\skybox"
# Source 1 (gl_warp.cpp): direction = AXIS*depth + S*(to the right) + T*(up)
FACE={'rt':((1,0,0),(0,-1,0),(0,0,1)),'lf':((-1,0,0),(0,1,0),(0,0,1)),'bk':((0,1,0),(1,0,0),(0,0,1)),'ft':((0,-1,0),(-1,0,0),(0,0,1)),'up':((0,0,1),(0,-1,0),(-1,0,0)),'dn':((0,0,-1),(0,-1,0),(1,0,0))}
def load():
    return {f:np.asarray(Image.open(f'{A}\\jb_arcade{f}_color.tga').convert('RGB'),dtype='f4') for f in FACE}
def sample(img,d):
    """colours of the old sky in the world directions d (n,3)"""
    out=np.zeros((len(d),3),'f4'); best=np.full(len(d),-9.)
    for f,(ax,s,t) in FACE.items():
        q=d@np.array(ax,float); m=q>best; best[m]=q[m]
    for f,(ax,s,t) in FACE.items():
        q=d@np.array(ax,float); m=q>=best-1e-9; I=img[f]; n=I.shape[0]
        x=((d[m]@np.array(s,float))/q[m]+1)/2*n-.5; y=(1-(d[m]@np.array(t,float))/q[m])/2*n-.5
        x=np.clip(x,0,n-1.001); y=np.clip(y,0,n-1.001); a=x.astype(int); b=y.astype(int); u=(x-a)[:,None]; v=(y-b)[:,None]
        out[m]=(I[b,a]*(1-u)+I[b,a+1]*u)*(1-v)+(I[b+1,a]*(1-u)+I[b+1,a+1]*u)*v
    return out
def lz4(b):
    o=bytearray(); i=0
    def more(n):
        nonlocal i
        if n==15:
            while True:
                c=b[i]; i+=1; n+=c
                if c!=255: break
        return n
    while i<len(b):
        t=b[i]; i+=1; n=more(t>>4); o+=b[i:i+n]; i+=n
        if i>=len(b): break
        d=b[i]|b[i+1]<<8; i+=2; n=more(t&15)+4
        for _ in range(n): o.append(o[-d])
    return bytes(o)
def faces(path,n,packed):
    """the 6 faces of a compiled DXT1 cube with one mip"""
    b=open(path,'rb').read(); size=n*n//2*6; d=lz4(b[-packed:]) if packed<size else b[-size:]; assert len(d)==size,(len(d),size)
    B=np.frombuffer(d,'u1').reshape(6,-1,8); c=B[:,:,:4].copy().view('<u2').astype(int); r=np.stack([(c>>11)*255//31,((c>>5)&63)*255//63,(c&31)*255//31],-1); a,z=r[:,:,0],r[:,:,1]
    k=(c[:,:,0]>c[:,:,1])[...,None]; P=np.stack([a,z,np.where(k,(2*a+z)//3,(a+z)//2),np.where(k,(a+2*z)//3,0)],2); w=B[:,:,4:].copy().view('<u4')[...,0]; q=n//4; out=np.zeros((6,n,n,3),'u1')
    for y in range(4):
        for x in range(4):
            v=np.take_along_axis(P,((w>>(2*(4*y+x)))&3).astype(int)[...,None,None].repeat(3,-1),2)[:,:,0]; out[:,y::4,x::4]=v.reshape(6,q,q,3)
    return out
# how the graphics card reads a cube: face -> (depth, right, down) in world directions
CUBE=[((1,0,0),(0,0,-1),(0,-1,0)),((-1,0,0),(0,0,1),(0,-1,0)),((0,1,0),(1,0,0),(0,0,1)),((0,-1,0),(1,0,0),(0,0,-1)),((0,0,1),(1,0,0),(0,-1,0)),((0,0,-1),(-1,0,0),(0,-1,0))]
def grid(n): c=(np.arange(n)+.5)/n*2-1; return np.meshgrid(c,c)
def wanted(img,n):
    u,v=grid(n); return [sample(img,(np.array(a,float)+u[...,None]*np.array(r,float)+v[...,None]*np.array(d,float)).reshape(-1,3)).reshape(n,n,3) for a,r,d in CUBE]
def write(name,pic):
    os.makedirs(A,exist_ok=True); Image.fromarray(np.clip(pic+.5,0,255).astype('u1')).save(f'{A}\\{name}_cube.tga')
    open(f'{A}\\{name}.vmat','w',newline='\n').write('Layer0\n{\n\tshader "sky.vfx"\n\tF_TEXTURE_FORMAT2 1\n\tSkyTexture "materials/skybox/%s_cube.tga"\n}\n'%name)
def compile(name):
    r=subprocess.run([CS+r'\game\bin\win64\resourcecompiler.exe','-nop4','-f','-i',f'{A}\\{name}.vmat'],stdin=subprocess.DEVNULL,capture_output=True,text=True,errors='replace'); return r.stdout
# where the texture compiler takes every face from the cross: compiled face -> (cell row, column, quarter turns, mirrored). Measured with a test sky.
CELL={0:(1,2,3,1),1:(1,0,1,1),2:(1,1,2,1),3:(1,3,0,1),4:(0,1,2,1),5:(2,1,0,1)}
if __name__=='__main__':
    n=1024; W=wanted(load(),n); Z=np.zeros((3*n,4*n,3),'f4')
    for f,(r,c,q,m) in CELL.items(): g=np.rot90(W[f],q); Z[r*n:(r+1)*n,c*n:(c+1)*n]=g[:,::-1] if m else g
    write('sky_jb_arcade',Z); print(compile('sky_jb_arcade')[-220:])
