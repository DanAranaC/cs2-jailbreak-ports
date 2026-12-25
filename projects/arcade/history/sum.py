import re,collections
t=open('info/entities.txt',encoding='latin1').read()
B=[re.findall(r'^"([^"]*)" "(.*)"$',x,re.M) for x in re.findall(r"\{\n(.*?)\n\}",t,re.S)]
print("== scripts")
for b in B:
    d=dict(b)
    if d.get('vscripts'): print(d['classname'],d.get('targetname'),d['vscripts'],d.get('origin'),d.get('thinkfunction',''))
print("== RunScriptCode calls")
c=collections.Counter()
for b in B:
    d=dict(b)
    for k,v in b:
        p=v.split(',')
        if len(p)>=5 and 'runscript' in p[1].lower(): c[(d['classname'],k,p[0],p[2][:70])]+=1
for k,v in sorted(c.items(),key=lambda x:x[0][2]): print(v,*k,sep=' | ')
