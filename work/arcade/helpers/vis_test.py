# Build the map with vis, no light, and stop before the PC runs out of memory. python work/arcade/helpers/vis_test.py FOLDER [THREADS] [MINUTES]
import ctypes, os, subprocess, sys, threading, time
CS=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; B='C:\\Joao\\arcade_import\\'+sys.argv[1]; T=sys.argv[2] if len(sys.argv)>2 else '6'; MIN=float(sys.argv[3]) if len(sys.argv)>3 else 600
for d in('game','tmp'): os.makedirs(B+'\\'+d,exist_ok=True)
class M(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in('tot','free','ptot','pfree','vt','vf','x')]
class P(ctypes.Structure): _fields_=[('cb',ctypes.c_ulong),('pf',ctypes.c_ulong)]+[(k,ctypes.c_size_t) for k in('peakws','ws','a','b','c','d','page','peakpage','private')]
def free(): m=M(); m.n=ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free>>20
G=[]; IN=CS
if os.environ.get('VOXEL'): # own copy of gameinfo.gi with another vis cell size; Valve's file is only read
    g=open(CS+r'\game\csgo\gameinfo.gi',encoding='utf8').read(); k='MaxVisClusters "4096"'; assert g.count(k)==1
    V=r'C:\Joao\arcade_import\visgame'; t=V+r'\game\csgo\gameinfo.gi'; assert os.path.isdir(V) and (not os.path.exists(t) or not os.path.samefile(t,CS+r'\game\csgo\gameinfo.gi')),'run vis_game.py first'
    open(t,'w',encoding='utf8').write(g.replace(k,k+'\n\t\t\tBaseVoxelSize "%s"'%os.environ['VOXEL'])); G=['-game',V+r'\game\csgo']; IN=V
p=subprocess.Popen([CS+r'\game\bin\win64\resourcecompiler.exe',*G,'-threads',T,'-fshallow','-maxtextureres','256','-quiet','-unbufferedio','-i',IN+r'\content\csgo_addons\jail_arcade\maps\jb_arcade_b6.vmap','-noassert','-world','-skipauxfiles','-nolightmaps','-vis','-retail','-nop4','-outroot',B+'\\game'],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'TEMP':B+'\\tmp','TMP':B+'\\tmp'},text=True,errors='replace')
t=time.time(); log=open(B+'\\log.txt','w',encoding='utf8'); peak=0
def size():
    q=P(); q.cb=ctypes.sizeof(q); f=ctypes.windll.psapi.GetProcessMemoryInfo; f.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ulong]; f(int(p._handle),ctypes.byref(q),q.cb); return q.private>>20
def guard():
    global peak
    while p.poll() is None:
        s=size(); peak=max(peak,s); f=free()
        if f<900 or s>11000 or time.time()-t>MIN*60: log.write('%6.0f STOPPED by the guard: %d MB used, %d MB free\n'%(time.time()-t,s,f)); log.flush(); p.kill(); return
        time.sleep(1)
threading.Thread(target=guard,daemon=True).start()
for l in p.stdout: log.write('%6.0f %s\n'%(time.time()-t,l.rstrip())); log.flush()
time.sleep(1.5); log.write('%6.0f end, exit %s, peak %d MB\n'%(time.time()-t,p.wait(),peak)); log.close()
