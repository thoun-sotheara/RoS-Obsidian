import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# MechanicalEvaluator updateAim - reconstruct formula from names order + deob floats if available
# Also check AimCross inheritance: class bases aren't in names dump easily.
# Dump AimCross class code names for bases via LOAD_BUILD_CLASS pattern - look at module-level
co_sig=0xbe64fb9b
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=co_sig: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    # module names and first-level class
    names=[]
    for n in (co.get("names") or []):
        if isinstance(n,bytes):
            try: names.append(n.decode("latin1"))
            except: pass
    print("module names head:", names[:30])
    # AimCross nested
    for x in (co.get("consts") or []):
        if isinstance(x,dict) and "code" in x:
            nm=x.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
            if nm=="AimCross":
                cn=[]
                for n in (x.get("names") or []):
                    if isinstance(n,bytes):
                        try: cn.append(n.decode("latin1"))
                        except: pass
                print("AimCross class names:", cn[:40])
# updateAim formula reconstruction
print("=== updateAim bytecode hex ===")
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=0x1bfb1a8c: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    def find(c,name):
        nm=c.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
        if nm==name: return c
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x:
                r=find(x,name)
                if r: return r
        return None
    ua=find(co,"updateAim")
    code=ua.get("code")
    print("len", len(code))
    # print constants used
    for idx,x in enumerate(ua.get("consts") or []):
        if isinstance(x,dict) and "code" in x: print(idx,"CODE")
        else: print(idx, repr(x)[:80])
