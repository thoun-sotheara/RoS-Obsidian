import struct, sys
sys.path.insert(0,".")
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
    names = [n.decode("latin1") if isinstance(n,bytes) else n for n in (co.get("names") or [])]
    consts = co.get("consts") or []
    code = co.get("code")
    lean_idx = names.index("LeanStateParameter")
    print("LeanStateParameter STORE name idx", lean_idx)
    # Print consts that are dicts/tuples/lists near yaw
    for j,k in enumerate(consts):
        if isinstance(k, dict) and "code" not in k:
            print("dict const", j, k)
        if isinstance(k, (dict,)) and "code" in k:
            continue
        if isinstance(k, (tuple, list)):
            r=repr(k)
            if any(isinstance(x,(int,float)) for x in (k if not isinstance(k,dict) else [])):
                # show numeric structures
                if len(r)<300 and (any(isinstance(x,(float,int)) and x not in (0,1,-1) for x in k) or any(isinstance(x,(bytes,str)) for x in k)):
                    print("seq[%d]=%r" % (j,k))
        if isinstance(k, float):
            print("float[%d]=%r" % (j,k))
    # dump all floats and small ints that could be lean yaw values near const index 138
    print("window around yaw const:")
    for j in range(120, 150):
        k=consts[j]
        if isinstance(k, dict) and "code" in k:
            print(j, "CODE", k.get("name"))
        elif isinstance(k, bytes):
            print(j, k)
        else:
            print(j, k)
    # Try to find BUILD_MAP in code that stores to LeanStateParameter by scanning for name index 170 as little-endian in code after STORE_NAME-like ops
    # Search code for bytes of lean_idx
    target = bytes([lean_idx & 0xff, (lean_idx>>8)&0xff])
    positions = []
    for p in range(len(code)-1):
        if code[p:p+2]==target:
            positions.append(p)
    print("positions of name idx bytes:", positions[:20], "count", len(positions))
    for p in positions[:5]:
        print(" context", p-10, code[max(0,p-15):p+5].hex())
    break
