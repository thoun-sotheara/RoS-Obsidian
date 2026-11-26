import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# FightOperation SwitchScope detail
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    if sig!=0x53f6435c: continue
    co=RS.P(RS.member_marshal(data[off:off+ln])).load()
    def find(c,name):
        nm=c.get("name"); nm=nm.decode("latin1") if isinstance(nm,bytes) else nm
        if nm==name: return c
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x:
                r=find(x,name)
                if r: return r
        return None
    for m in ["SwitchScope","StartFire","ChangeWeapon","__init__","_reset","Squat"]:
        c=find(co,m)
        if not c: print("missing",m); continue
        names=[(n.decode("latin1") if isinstance(n,bytes) else str(n)) for n in (c.get("names") or []) if not isinstance(n,int)]
        # filter only str-like
        names2=[]
        for n in (c.get("names") or []):
            if isinstance(n,bytes):
                try: names2.append(n.decode("latin1"))
                except: pass
            elif isinstance(n,str): names2.append(n)
        lits=[]
        for x in (c.get("consts") or []):
            if isinstance(x,bytes):
                try:
                    s=x.decode("latin1")
                    if all(32<=ord(ch)<127 for ch in s) and s: lits.append(s)
                except: pass
        print("====",m,"====")
        print("N:", names2)
        print("L:", lits)
