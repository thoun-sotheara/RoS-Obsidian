import sys, struct
sys.path.insert(0, ".")
import ros_script_decrypt as RS
NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]

def dec(x):
    if isinstance(x, bytes):
        try: return x.decode("latin1")
        except: return repr(x)
    return x

# Find ClientConsts and any module mentioning LeanStateParameter
hits = []
for i in range(cnt):
    b = io + i*28
    sig, off, ln, oln = struct.unpack_from("<IIII", data, b)
    raw = data[off:off+ln]
    if raw[:2] != b"\x7a\x1c":
        continue
    try:
        co = RS.P(RS.member_marshal(raw)).load()
    except Exception:
        continue
    fn = co.get("file")
    fn = fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
    blob_names = []
    def collect(c, acc):
        for n in c.get("names",[]):
            acc.append(dec(n))
        for k in c.get("consts",[]):
            if isinstance(k, dict) and "code" in k:
                collect(k, acc)
            elif isinstance(k, bytes):
                s = dec(k)
                if "Lean" in s or "lean" in s or "scopeOn" in s or "scopeOff" in s:
                    acc.append("LIT:"+s)
    acc = []
    collect(co, acc)
    if any("LeanStateParameter" in str(x) or "LeanAvailable" in str(x) or x=="LIT:scopeOn" for x in acc):
        hits.append((fn, [x for x in acc if "Lean" in str(x) or "lean" in str(x) or "scope" in str(x).lower()][:40]))
print("modules with lean params:", len(hits))
for fn, acc in hits:
    print(fn)
    print(" ", acc)
