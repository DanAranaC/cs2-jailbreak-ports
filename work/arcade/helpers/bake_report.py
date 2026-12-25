# How bright is every room after a bake? python work/arcade/helpers/bake_report.py FOLDER_WITH_VRAD3_FILES
import re, struct, sys, os; import numpy as np
def exr(p):
    b=open(p,'rb').read(); i=8; h={}
    while b[i]:
        e=b.index(0,i); n=b[i:e].decode(); i=e+1; e=b.index(0,i); i=e+1; s=struct.unpack_from('<i',b,i)[0]; i+=4; h[n]=b[i:i+s]; i+=s
    i+=1; ch=[]; c=h['channels']; j=0
    while c[j]: e=c.index(0,j); ch.append((c[j:e].decode(),struct.unpack_from('<i',c,e+1)[0])); j=e+17
    x0,y0,x1,y1=struct.unpack('<4i',h['dataWindow']); w,H=x1-x0+1,y1-y0+1; assert h['compression']==b'\0',h['compression']
    out={n:np.zeros((H,w),'f4') for n,_ in ch}; off=struct.unpack_from('<%dQ'%H,b,i)
    for o in off:
        y=struct.unpack_from('<i',b,o)[0]-y0; o+=8
        for n,t in ch:
            d={1:'<f2',2:'<f4',0:'<u4'}[t]; out[n][y]=np.frombuffer(b,d,w,o); o+=w*np.dtype(d).itemsize
    return out
lum=lambda c:.2126*c['R']+.7152*c['G']+.0722*c['B']
if __name__=='__main__':
    W=sys.argv[1]; L=lum(exr(W+'/irradiance.exr')); v=L[L>0]; print('lightmap',L.shape,'used %.0f%%'%(100*len(v)/L.size),'percent 1 5 25 50 75 95 99:',np.percentile(v,[1,5,25,50,75,95,99]).round(3))
    for f in sorted(os.listdir(W)):
        m=re.fullmatch(r'lpv_(\d+)_ambientcube\.exr',f)
        if m: l=lum(exr(W+'/'+f)); l=l[l>0]; print(m[1],len(l),np.percentile(l,[10,50,90]).round(3) if len(l) else 'BLACK')
