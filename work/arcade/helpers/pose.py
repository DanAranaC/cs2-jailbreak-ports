# Reads importer model files (.dmx, "binary_seqids 9"): size of each mesh and bone turn in the idle pose.
import sys,struct,math; sys.path.insert(0,'tools')
import vmap
def load(p):
    b=open(p,'rb').read()
    for gl in (16,4,0,8):
        r=vmap._Reader(b); r.z()
        def one(t,arr,inl,S):
            if t==1:
                i=r.i(); return ('ext',r.z()) if i==-2 else i
            if t==5: return r.z() if arr or inl else S[r.i()]
            if t==6: return r.raw(r.i())
            return r.raw(struct.calcsize('<'+vmap.FMT[t]))
        def val(S,inl=False):
            t=r.u8(); return [t,[one(t-32,True,inl,S) for _ in range(r.i())] if t>32 else one(t,False,inl,S)]
        try:
            [[(r.z(),val(None,True)) for _ in range(r.i())] for _ in range(r.i())]
            S=[r.z() for _ in range(r.i())]; E=[]
            for _ in range(r.i()): t=S[r.i()]; n=S[r.i()]; E.append(dict(t=t,n=n,g=r.raw(gl),a={}))
            for e in E:
                for _ in range(r.i()): k=S[r.i()]; e['a'][k]=val(S)
            if r.p==len(b): return E
        except Exception as x: err=x
    raise err
if __name__=='__main__':
    A=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\models"
    for f in (r'\unconid\arcade_machine_refs\anim\_idle_0.dmx',r'\props_fairgrounds\gallery_button_refs\anim\_idle_0.dmx',r'\props_fairgrounds\gallery_button_refs\anim\_idle_off_2.dmx',r'\unconid\arcade_machine_refs\mesh\arcade_machine_bg_default_lod0.dmx',r'\unconid\arcade_machine_refs\mesh\arcade_machine_bg_mybody_lod0.dmx',r'\props_fairgrounds\gallery_button_refs\mesh\gallery_button_bg_body_lod0.dmx'):
        E=load(A+f); print('##',f,len(E)); 
        for e in E:
            for k,v in e['a'].items():
                fl=lambda q:[round(x,3) for x in struct.unpack('<%df'%(len(q)//4),q)]
                if 'anim' in f and e['t'] in('DmeTransform','DmeQuaternionLogLayer','DmeVector3LogLayer') and k in('orientation','position','values'): print(' ',e['t'],e['n'],k,[fl(x) for x in v[1][:2]] if isinstance(v[1],list) else fl(v[1]))
                if 'mesh' in f and k.startswith('position') and v[0]>32 and v[1] and isinstance(v[1][0],bytes) and len(v[1][0])==12:
                    P=[fl(x) for x in v[1]]; print('  mesh',e['n'],k,len(P),[min(p[i] for p in P) for i in range(3)],[max(p[i] for p in P) for i in range(3)])
                if 'mesh' in f and e['t']=='DmeTransform' and k in('orientation','position'): print('  T',e['n'],k,fl(v[1]))
