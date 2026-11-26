import sys,struct
sys.path.insert(0,".")
import ros_script_decrypt as RS
NPK=r"D:/Game/RosOfflineReborn/ros/script.npk"
data=open(NPK,"rb").read()
cnt=struct.unpack_from("<I",data,4)[0]
io=struct.unpack_from("<I",data,0x14)[0]
# Search modules for OPERATE_KEY_AIM usage
hits=[]
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    raw=data[off:off+ln]
    if raw[:2]!=b"\x7a\x1c": continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn=co.get("file"); fn=fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    stack=[co]; found=False; ctx=[]
    while stack:
        c=stack.pop()
        if not isinstance(c,dict): continue
        for n in (c.get("names") or []):
            if isinstance(n,bytes):
                try: n=n.decode("latin1")
                except: continue
            if n=="OPERATE_KEY_AIM":
                found=True
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: stack.append(x)
            elif isinstance(x,bytes):
                try:
                    if x.decode("latin1")=="OPERATE_KEY_AIM": found=True
                except: pass
    if found:
        hits.append((format(sig,"08x"), fn))
print("OPERATE_KEY_AIM refs:")
for h in hits: print(" ",h)

# genOpFuncMap or similar
for i in range(cnt):
    b=io+i*28
    sig,off,ln,oln=struct.unpack_from("<IIII",data,b)
    raw=data[off:off+ln]
    if raw[:2]!=b"\x7a\x1c": continue
    try: co=RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn=co.get("file"); fn=fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    stack=[co]; hit=False
    while stack:
        c=stack.pop()
        if not isinstance(c,dict): continue
        for n in (c.get("names") or []):
            if isinstance(n,bytes):
                try: n=n.decode("latin1")
                except: continue
            if n in ("genOpFuncMap","opFuncMap","PCOpAim","keyHandlerInWorldPC"):
                hit=True
        for x in (c.get("consts") or []):
            if isinstance(x,dict) and "code" in x: stack.append(x)
            elif isinstance(x,bytes):
                try:
                    s=x.decode("latin1")
                    if s in ("genOpFuncMap","PCOpAim","OPERATE_KEY_AIM"): hit=True
                except: pass
    if hit and ("Input" in fn or "pcset" in fn.lower() or "Fight" in fn or "operation" in fn.lower()):
        print("map-ish", format(sig,"08x"), fn)
