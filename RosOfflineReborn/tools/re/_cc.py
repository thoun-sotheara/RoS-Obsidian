import sys, struct, pprint
sys.path.insert(0, ".")
import ros_script_decrypt as RS
NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from("<IIII", data, b)
    raw = data[off:off+ln]
    if raw[:2] != b"\x7a\x1c": continue
    try: co = RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn = co.get("file"); fn = fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    if "ClientConsts" not in fn: continue
    print("FILE", fn, "sig", hex(sig))
    # print ALL top-level consts that are not code
    names = co.get("names")
    print("names type", type(names), "len", len(names) if names else None)
    if names:
        decn = []
        for n in names:
            if isinstance(n, bytes):
                decn.append(n.decode("latin1","ignore"))
            elif isinstance(n, (str,int)):
                decn.append(n)
            else:
                decn.append(repr(n))
        # find Lean related indices
        for idx,n in enumerate(decn):
            if isinstance(n,str) and ("Lean" in n or "lean" in n or n in ("yaw","scopeOn","scopeOff")):
                print(" name[%d]=%r" % (idx,n))
        print("ALL names containing lean/scope/yaw:")
        print([n for n in decn if isinstance(n,str) and any(s in n for s in ("Lean","lean","scope","yaw","Yaw"))])
    # Print all string/number consts at module level
    print("--- module consts ---")
    for j,k in enumerate(co.get("consts") or []):
        if isinstance(k, dict) and "code" in k:
            nm = k.get("name")
            nm = nm.decode("latin1") if isinstance(nm,bytes) else nm
            # skip enums unless lean
            continue
        if isinstance(k, bytes):
            s = k.decode("latin1","ignore")
            if any(x in s for x in ("Lean","lean","scope","yaw","offset","Parameter")) or len(s)<3:
                print(" const[%d]=bytes %r" % (j,s[:80]))
        elif isinstance(k, (int,float)):
            print(" const[%d]=%r" % (j,k))
        elif isinstance(k, (tuple,list,dict)):
            # dump if might be LeanStateParameter structure
            r = repr(k)
            if "scope" in r or "yaw" in r or "Lean" in r or len(r)<200:
                print(" const[%d]=%s" % (j, r[:500]))
        elif k is None:
            print(" const[%d]=None" % j)
    # Also search nested for LeanStateParameter name binding - look at co code names
    break
