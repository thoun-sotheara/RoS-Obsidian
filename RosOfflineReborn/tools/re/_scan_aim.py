import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
MAGIC=b"\x7a\x1c"

def all_names_lits(co):
    stack=[co]; names=set(); lits=set()
    while stack:
        c=stack.pop()
        for n in c.get("names",[]):
            if isinstance(n,bytes): n=n.decode("latin1","ignore")
            names.add(str(n))
        for x in c.get("consts",[]):
            if isinstance(x,dict) and "code" in x: stack.append(x)
            elif isinstance(x,bytes):
                try:
                    s=x.decode("latin1")
                    if all(32<=ord(ch)<127 for ch in s): lits.add(s)
                except: pass
    return names,lits

hits_update=[]; hits_aimcross=[]
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    raw=data[off:off+ln]
    if raw[:2]!=MAGIC: continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn=co.get("file"); fn=fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    names,lits=all_names_lits(co)
    if "updateAim" in names or "beginUpdateAim" in names:
        hits_update.append((format(sig,"08x"), fn, sorted(n for n in names if "aim" in n.lower() or "Aim" in n or "Scatter" in n)[:25]))
    if "AimCross" in names or "showAimCross" in names or "AimCross" in lits:
        hits_aimcross.append((format(sig,"08x"), fn, sorted(n for n in names if "aim" in n.lower() or "Aim" in n or "Cross" in n or "Rail" in n or "scope" in n.lower())[:30]))
print("=== updateAim name refs ===")
for h in hits_update: print(h)
print("=== AimCross name refs (count=%d) ==="%len(hits_aimcross))
for h in hits_aimcross: print(h)
