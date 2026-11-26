import sys, struct
sys.path.insert(0, ".")
import ros_script_decrypt as RS
NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]
# Get shared_const LeanState + const.LeanAvailable*
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from("<IIII", data, b)
    raw = data[off:off+ln]
    if raw[:2] != b"\x7a\x1c": continue
    try: co = RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn = co.get("file"); fn = fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    if "shared_const" not in fn and not fn.endswith("const.py") and "ClientConsts" not in fn:
        continue
    def walk(c, path=""):
        nm = c.get("name"); nm = nm.decode("latin1") if isinstance(nm,bytes) else str(nm)
        here = path+"."+nm if path else nm
        names = c.get("names") or []
        decn = []
        for n in names:
            if isinstance(n, bytes): decn.append(n.decode("latin1","ignore"))
            else: decn.append(str(n))
        if any("Lean" in n for n in decn) or "Lean" in nm:
            print("====", fn, here, "====")
            print(" names", [n for n in decn if "Lean" in n or n in ("Left","Right","Idle","STAND","SQUAT","Normal")])
            print(" all_names_sample", decn[:30])
            for j,k in enumerate(c.get("consts") or []):
                if isinstance(k, dict) and "code" in k: continue
                if isinstance(k, bytes):
                    s=k.decode("latin1","ignore")
                    print("  c[%d]=%r" % (j,s[:80]))
                else:
                    print("  c[%d]=%r" % (j,k))
        for k in c.get("consts") or []:
            if isinstance(k, dict) and "code" in k: walk(k, here)
    if "shared_const" in fn or fn.endswith("\\const.py") or fn.endswith("/const.py") or "ClientConsts" in fn:
        walk(co)
