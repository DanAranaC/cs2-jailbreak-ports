import re,collections,sys
g=r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game'
have=set()
for f in ('core/base.fgd','csgo/csgo.fgd'):
    s=open(g+'/'+f,encoding='latin1').read(); have|=set(x.lower() for x in re.findall(r'^@\w*Class\b[^\[]*?=\s*(\w+)',s,re.M))
t=open('info/entities.txt',encoding='latin1').read()
v=open('source/maps/jb_arcade_b6.vmf',encoding='latin1').read()
c=collections.Counter(re.findall(r'"classname" "([^"]+)"',v))
print('missing in CS2 fgd:'); [print(f'  {n:5} {k}') for k,n in c.most_common() if k.lower() not in have]
skip=[l.strip() for l in open(g+'/csgo/import_scripts/source1import_map_entityexclusionlist.txt') if l.strip() and not l.startswith('//')]
print('skipped by importer:',[(k,n) for k,n in c.items() if any(s in k for s in skip)])
print('names hit by "tele.":',[x for x in set(re.findall(r'"targetname" "([^"]+)"',v)) if 'tele.' in x][:5])
print('world materials',len(set(re.findall(r'"material" "([^"]+)"',v))),'prop_static',c['prop_static'],'solids',v.count('\tsolid\n'),'disp',v.count('dispinfo'))
