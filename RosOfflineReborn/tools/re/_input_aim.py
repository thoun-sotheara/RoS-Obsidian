import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# InputInterpred - aim key bindings
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=0x7f1e7cf6: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    print("FILE",co.get("file"))
    def walk(c,d=0):
        nm=c.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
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
                    if all(32<=ord(ch)<127 for ch in s) and any(k in s.lower() for k in ("aim","scope","snipe","operate","fire","ipt","cross","ads","gun")):
                        lits.append(s)
                except: pass
        if any(k in " ".join(names).lower() for k in ("aim","scope","snipe","operate","cross","gun","fire")) or lits:
            print("  "*d+nm, "N=",[n for n in names if any(k in n.lower() for k in ("aim","scope","snipe","operate","cross","gun","fire","ipt","switch"))][:30])
            if lits: print("  "*d+" L=",lits[:20])
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: walk(x,d+1)
    walk(co)
