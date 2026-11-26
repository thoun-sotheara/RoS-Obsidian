import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
MAGIC=b"\x7a\x1c"

need=["updateAim","beginUpdateAim","stopUpdateAim","_isUpdateAim","doFireShot","onChangeOperateMode","doSetRail","getActScatter","getScatter"]
for needle in need:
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
        stack=[co]; found=False
        while stack and not found:
            c=stack.pop()
            if not isinstance(c,dict): continue
            ns=c.get("names")
            if isinstance(ns,(list,tuple)):
                for n in ns:
                    if isinstance(n,bytes):
                        try: n=n.decode("latin1")
                        except: continue
                    if n==needle: found=True; break
            cs=c.get("consts")
            if isinstance(cs,(list,tuple)):
                for x in cs:
                    if isinstance(x,dict) and "code" in x: stack.append(x)
                    elif isinstance(x,bytes):
                        try:
                            if x.decode("latin1")==needle: found=True; break
                        except: pass
        if found:
            hits.append((format(sig,"08x"), fn.split("script")[-1] if "script" in fn else fn))
    print("==", needle, "count", len(hits))
    for h in hits[:25]:
        print(" ", h[0], h[1])
