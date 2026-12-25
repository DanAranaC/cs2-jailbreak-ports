import numpy as np,wave
R=44100
def track(path,bpm,prog,seed,style):
    rng=np.random.default_rng(seed);beat=60/bpm;bars=16;N=int(bars*4*beat*R);out=np.zeros((N+R,2))
    def add(t,s,g=1,pan=0):
        i=int(t*R);n=min(len(s),len(out)-i)
        if n>0: out[i:i+n,0]+=s[:n]*g*(1-max(0,pan));out[i:i+n,1]+=s[:n]*g*(1+min(0,pan))
    t=np.arange(int(.32*R))/R;kick=np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*28))))*np.exp(-t*9)
    t=np.arange(int(.2*R))/R;clap=rng.normal(size=len(t))*np.exp(-t*24);clap=np.diff(clap,prepend=0)*.6
    t=np.arange(int(.07*R))/R;hat=np.diff(np.diff(rng.normal(size=len(t)),prepend=0),prepend=0)*np.exp(-t*60)*.3
    def saw(f,d,cut,dec=3):
        t=np.arange(int(d*R))/R;s=np.zeros(len(t))
        for det in(-.004,0,.005):
            for k in range(1,14):
                if f*k<9000: s+=np.sin(2*np.pi*f*(1+det)*k*t)/k*np.exp(-(k*f/cut)**2)
        return s*np.exp(-t*dec)*np.minimum(1,t*300)*np.minimum(1,(d-t)*200)
    hz=lambda m:440*2**((m-69)/12)
    duck=np.ones(N+R)
    for b in range(bars*4):
        i=int(b*beat*R);n=int(beat*R);duck[i:i+n]=.35+.65*np.minimum(1,np.linspace(0,2.2,n))
    for bar in range(bars):
        root,ch=prog[bar%4];T=bar*4*beat;full=bar>=4
        for q in range(16):
            x=T+q*beat/4
            if style!=1 and q%2==1 or style==1 and q%4!=0: add(x,saw(hz(root-24),beat/4,700,6),.32)
            if full:
                m=ch[[0,2,1,3,2,0,3,1,0,3,2,1,2,3,0,2][(q+style*3)%16]%len(ch)]+(12 if (q*5+bar+style)%7<3 else 0)
                add(x,saw(hz(m+12),beat/4*1.4,3800,9),.13,(-1)**q*.35)
        for m in ch: add(T,saw(hz(m),4*beat,1900,.25),.055,.2*(m%3-1))
    out*=duck[:len(out),None]
    for bar in range(bars):
        T=bar*4*beat
        for b in range(4):
            if bar%8!=7 or b<2: add(T+b*beat,kick,.95)
            if b%2 and bar>=2: add(T+b*beat,clap,.35)
            if bar>=1: add(T+(b+.5)*beat,hat,.5)
        if bar%4==3:
            for r in range(8): add(T+3*beat+r*beat/8,clap,.05+.03*r)
    o=out[:N];o=np.concatenate([o,o*1.0]);o=np.tanh(o*1.15);o*=.89/np.abs(o).max();f=int(1.5*R);o[-f:]*=np.linspace(1,0,f)[:,None]
    w=wave.open(path,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes());w.close();print(path,round(len(o)/R),'s')
m=lambda r:(r,[r,r+3,r+7,r+12]);M=lambda r:(r,[r,r+4,r+7,r+12])
track('/tmp/mus/song1.wav',128,[m(57),M(53),M(48),M(55)],1,0)
track('/tmp/mus/song2.wav',138,[m(52),M(48),M(55),M(50)],2,1)
track('/tmp/mus/song3.wav',117,[m(54),M(50),M(57),M(52)],3,2)
track('/tmp/mus/song4.wav',132,[M(53),M(48),m(50),M(58)],4,3)
