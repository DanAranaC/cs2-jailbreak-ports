import re,collections
t=open('info/entities.txt',encoding='latin1').read()
B=[re.findall(r'^"([^"]*)" "(.*)"$',x,re.M) for x in re.findall(r"\{\n(.*?)\n\}",t,re.S)]
g=collections.defaultdict(list)
for b in B:
    d=dict(b)
    if d['classname'] in('light','info_player_terrorist','info_player_counterterrorist','env_beam','env_texturetoggle'): continue
    if d.get('targetname'): g[d['classname']].append(d['targetname'])
for k in sorted(g): print(k,':',', '.join(f'{n}x{c}' if c>1 else n for n,c in sorted(collections.Counter(g[k]).items()))[:1500])
for b in B:
    d=dict(b)
    if d['classname'] in('trigger_gravity','trigger_push','point_servercommand','logic_auto','func_tracktrain','logic_case') or 'rope' in d.get('targetname','').lower(): print('\n',[ (k,v[:110]) for k,v in b if k not in('hammerid','spawnflags','angles')])
