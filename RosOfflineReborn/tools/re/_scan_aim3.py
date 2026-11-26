import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
MAGIC=b"\x7a\x1c"

def walk(co):
    stack=[co]; names=set(); lits=set()
    while stack:
        c=stack.pop()
        if not isinstance(c,dict):
            continue
        ns=c.get("names")
        if isinstance(ns,(list,tuple)):
            for n in ns:
                if isinstance(n,bytes):
                    try: n=n.decode("latin1","ignore")
                    except: n=str(n)
                if isinstance(n,str): names.add(n)
        cs=c.get("consts")
        if isinstance(cs,(list,tuple)):
            for x in cs:
                if isinstance(x,dict) and "code" in x:
                    stack.append(x)
                elif isinstance(x,bytes):
                    try:
                        s=x.decode("latin1")
                        if s and all(32<=ord(ch)<127 for ch in s): lits.add(s)
                    except: pass
    return names,lits

hits=[]
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    raw=data[off:off+ln]
    if raw[:2]!=MAGIC: continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    if not isinstance(co,dict): continue
    fn=co.get("file"); fn=fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    names,lits=walk(co)
    tags=[]
    if "updateAim" in names or "beginUpdateAim" in names: tags.append("updateAim")
    if "AimCross" in names or "showAimCross" in names or "AimCross" in lits: tags.append("AimCross")
    if "coneSize" in names: tags.append("coneSize")
    if "lengthFactor" in names: tags.append("lengthFactor")
    if "getScatter" in names: tags.append("getScatter")
    if "onChangeOperateMode" in names: tags.append("onChangeOperateMode")
    if tags:
        hits.append((format(sig,"08x"), tags, fn))
for h in hits:
    print(h[0], h[1], h[2])
print("TOTAL", len(hits))
