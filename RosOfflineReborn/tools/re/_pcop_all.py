import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# Dump ALL PCOp* method names from InputInterpred
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=0x7f1e7cf6: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    def all_methods(c, out):
        nm=c.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
        out.append(nm)
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: all_methods(x,out)
    ms=[]
    all_methods(co,ms)
    for m in ms:
        if m.startswith("PCOp") or "Aim" in m or "Scope" in m or "Sight" in m or "Snipe" in m or "Operate" in m:
            print(m)
# Also dump common/pcsetconst OperateKey members related to aim
print("--- pcsetconst ---")
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    raw=data[off:off+ln]
    if raw[:2]!=b"\x7a\x1c": continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn=co.get("file"); fn=fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    if "pcsetconst" not in fn.lower(): continue
    print("FILE",fn,format(sig,"08x"))
    names=[]
    stack=[co]
    while stack:
        c=stack.pop()
        for n in (c.get("names") or []):
            if isinstance(n,bytes):
                try: n=n.decode("latin1")
                except: continue
            if isinstance(n,str) and ("AIM" in n or "SCOPE" in n or "SNIPE" in n or "OPERATE" in n or "FIRE" in n):
                names.append(n)
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: stack.append(x)
            elif isinstance(x,bytes):
                try:
                    s=x.decode("latin1")
                    if "AIM" in s or "SCOPE" in s or "SNIPE" in s: names.append(s)
                except: pass
    print(sorted(set(names))[:80])
