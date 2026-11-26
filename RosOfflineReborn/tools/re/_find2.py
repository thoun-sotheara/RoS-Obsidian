import sys, struct
sys.path.insert(0, ".")
import ros_script_decrypt as RS
NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]
# search all modules for string LeanStateParameter as const
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from("<IIII", data, b)
    raw = data[off:off+ln]
    if raw[:2] != b"\x7a\x1c": continue
    try: co = RS.P(RS.member_marshal(raw)).load()
    except: continue
    fn = co.get("file"); fn = fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    def has(c):
        names = c.get("names") or []
        for n in names:
            if isinstance(n,bytes) and b"LeanStateParameter" in n: return True
            if n == "LeanStateParameter" or (isinstance(n,bytes) and n==b"LeanStateParameter"): return True
        for k in c.get("consts") or []:
            if isinstance(k, dict) and "code" in k:
                if has(k): return True
            if isinstance(k, bytes) and b"LeanStateParameter" in k: return True
        return False
    if has(co):
        # print top-level names related
        top = [n.decode("latin1") if isinstance(n,bytes) else n for n in (co.get("names") or [])]
        leanish = [n for n in top if "Lean" in str(n) or "lean" in str(n)]
        print("HIT", fn, "leanish_top", leanish)
        # dump module-level consts that are dict-like or numbers near Lean
        for j,k in enumerate(co.get("consts") or []):
            if isinstance(k, dict) and "code" in k:
                nm = k.get("name"); nm = nm.decode("latin1") if isinstance(nm,bytes) else nm
                if nm and ("Lean" in str(nm) or nm in ("<module>",)):
                    pass
            elif isinstance(k, (int,float)) and k not in (0,1,-1):
                pass
            elif isinstance(k, bytes) and (b"scope" in k or b"Lean" in k or b"yaw" in k):
                print("  lit", k)
