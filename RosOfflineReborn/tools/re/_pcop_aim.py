import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# InputInterpred PC ops for aim/scope
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=0x7f1e7cf6: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    def walk(c,d=0,path=""):
        nm=c.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
        here=(path+"."+nm) if path else nm
        names=[]
        for n in (c.get("names") or []):
            if isinstance(n,bytes):
                try: names.append(n.decode("latin1"))
                except: pass
        lits=[]
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: continue
            if isinstance(x,bytes):
                try:
                    s=x.decode("latin1")
                    if all(32<=ord(ch)<127 for ch in s): lits.append(s)
                except: pass
        interesting = any(k in nm for k in ("PCOp","Aim","Scope","Snipe","Operate","Fire","Sight")) or any("PCOp" in n or "Scope" in n or "Aim" in n or "Snipe" in n or "Operate" in n for n in names+lits)
        if interesting and ("PC" in nm or "Scope" in nm or "Aim" in nm or "Snipe" in nm or "Sight" in nm or "Operate" in nm):
            print(here)
            print("  N:", [n for n in names if any(k in n for k in ("Aim","Scope","Snipe","Operate","Fire","Ipt","fight","user","Send","Mode","Sight","PC"))][:40])
            print("  L:", [l for l in lits if any(k in l for k in ("Aim","Scope","Snipe","Operate","Ipt","Mode","Sight","PC","cmd"))][:30])
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: walk(x,d+1,here)
    walk(co)
