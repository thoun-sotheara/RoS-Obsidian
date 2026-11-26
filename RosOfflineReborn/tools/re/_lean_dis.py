import sys, struct, os, dis, types
sys.path.insert(0, ".")
import ros_script_decrypt as RS
NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]
want = ("setLeanState","forceToSetLeanState","canLean","resetLeanState",
        "_updatePlayerCameraLocalLeanOffsetTarget",
        "_updatePlayerCameraLocalLeanOffsetTargetWithLeanState",
        "_updatePlayerCameraLocalLeanOffsetTargetWithOPMode",
        "updateLocalLeanOffsetTargetByLeanState",
        "playLeanStateModelAppearance","onChangePose","Start",
        "onTPLeanStateChanged","_refreshTPLeanState","Lean")
found = []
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
    if not any(x in fn for x in ("PlayerFPAppear","PlayerTPAppear","PlayerCommonAppear","FightOperation","ClientConsts")):
        continue
    def walk(c, path=""):
        nm = c.get("name")
        nm = nm.decode("latin1") if isinstance(nm,bytes) else str(nm)
        here = path+"."+nm if path else nm
        if nm in want:
            found.append((fn, here, c))
        for k in c.get("consts",[]):
            if isinstance(k, dict) and "code" in k:
                walk(k, here)
    walk(co)
print("FOUND", len(found))
for fn, here, c in found:
    print("\n====", fn, "|", here, "====")
    names = [n.decode("latin1") if isinstance(n,bytes) else n for n in c.get("names",[])]
    vns = [n.decode("latin1") if isinstance(n,bytes) else n for n in c.get("varnames",[])]
    print("argcount", c.get("argcount"), "nlocals", c.get("nlocals"))
    print("varnames", vns)
    print("names", names)
    for j,k in enumerate(c.get("consts",[])):
        if isinstance(k, dict) and "code" in k:
            continue
        if isinstance(k, bytes):
            try: s=k.decode("latin1")
            except: s=repr(k)
            print("  const[%d]=%r" % (j,s[:100]))
        else:
            print("  const[%d]=%r" % (j,k))
    code = c.get("code")
    if isinstance(code, bytes):
        print("code_len", len(code))
        # print opcodes roughly using marshal-like py2 layout: may not be valid for current python
        print("code_hex", code[:160].hex())
