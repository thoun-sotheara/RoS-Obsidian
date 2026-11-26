import sys, struct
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
    names = [n.decode("latin1") if isinstance(n,bytes) else n for n in (co.get("names") or [])]
    consts = co.get("consts") or []
    code = co.get("code")
    print("code len", len(code) if code else None)
    # Find STORE_NAME LeanStateParameter - name index 170
    lean_idx = names.index("LeanStateParameter")
    print("LeanStateParameter name_idx", lean_idx)
    # NeoX custom bytecode - try to find references to const 138-140 (yaw, scopeOn, scopeOff)
    # Print consts 130-145 fully
    for j in range(130, min(150, len(consts))):
        k = consts[j]
        if isinstance(k, dict) and "code" in k:
            print("c[%d]=CODE %s" % (j, k.get("name")))
        elif isinstance(k, bytes):
            print("c[%d]=%r" % (j, k[:100]))
        else:
            print("c[%d]=%r" % (j, k))
    # Heuristic: scan code for BUILD_MAP patterns near lean - dump entire code as ops if small enough
    # Try using known NeoX opcode map from disas tools
    break
# check disas_one / pycode for opcode table
import os
for f in os.listdir("."):
    if f.endswith(".py") and ("dis" in f or "opcode" in f or "pycode" in f or "decompile" in f):
        print("tool", f)
