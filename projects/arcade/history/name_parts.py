import re,sys
for p in sys.argv[1:]:
    s=open(p,encoding='utf-8',newline='').read(); n=[0]
    def f(m): n[0]+=1; return m[1]+m[2]+'name = "part_%d"'%n[0]+m[2]
    t=re.sub(r'(_class = "BodyGroupChoice")(\r?\n\s*)(?!name\b|\s)',lambda m:f(m),s)
    if t!=s: open(p,'w',encoding='utf-8',newline='').write(t)
    print(n[0],'parts named',p.split('/')[-1])
