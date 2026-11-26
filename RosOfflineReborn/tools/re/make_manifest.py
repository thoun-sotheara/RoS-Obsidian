import re
SRC=r'D:/Game/RosOfflineReborn/tools/SCRIPT_NPK_FILEMAP.txt'
BS=chr(92)
rows=[]
for line in open(SRC, encoding='latin1'):
    line=line.rstrip('\n')
    if '\t' not in line: continue
    sig,path=line.split('\t',1)
    rows.append((sig,path))
def norm(p): return p.replace(BS,'/')
sel=[]; seen=set()
def add(sig,path):
    if sig in seen: return
    seen.add(sig); sel.append((sig,norm(path)))
named={'32d7c278','45840296','3f09d38a','0b987cd2','b909e131','016cd8dd','870e26c0'}
for sig,path in rows:
    np=norm(path); low=np.lower()
    if sig in named: add(sig,path); continue
    if '/ui/main/' in low: add(sig,path); continue
    if '/ui/ros2/' in low:
        base=low.rsplit('/',1)[-1]
        if any(k in base for k in ('main','hall','common','worldlevel','confirm','mode','select','create','team','member','lobby')):
            add(sig,path); continue
    if re.search(r'/ui/(uiselectmode|uiselecthero|uiteamthemechoose)\.py$', low):
        add(sig,path); continue
with open(r'D:/Game/RosOfflineReborn/tools/dump_manifest.txt','w',encoding='utf-8') as o:
    for sig,path in sel:
        o.write('%s %s\n'%(sig, path.split('script/',1)[-1]))
print('manifest entries:',len(sel))
for sig,path in sel: print('  ',sig, path.split('script/',1)[-1])
