# Fix disas for NeoX: treat opcodes with known arg-bearing standard forms
# Raw interpret using inverted map where possible; for unmapped, if next 2 bytes look like arg, print both
import struct, sys
sys.path.insert(0,".")
import ros_script_decrypt as RS
from disas_one import DEC, STD, ENC, cmp_op, nm, const_disp, HAVE_ARG

NPK = r"D:/Game/RosOfflineReborn/ros/script.npk"
data = open(NPK,"rb").read()
cnt = struct.unpack_from("<I", data, 4)[0]
io = struct.unpack_from("<I", data, 0x14)[0]

def find_co(file_sub, method):
    for i in range(cnt):
        b = io + i*28
        sig, off, ln, oln = struct.unpack_from("<IIII", data, b)
        raw = data[off:off+ln]
        if raw[:2] != b"\x7a\x1c": continue
        try: co = RS.P(RS.member_marshal(raw)).load()
        except: continue
        fn = co.get("file"); fn = fn.decode("latin1","ignore") if isinstance(fn,bytes) else str(fn)
        if file_sub not in fn: continue
        def walk(c):
            n = c.get("name"); n = n.decode("latin1") if isinstance(n,bytes) else str(n)
            if n == method: return c
            for k in c.get("consts") or []:
                if isinstance(k, dict) and "code" in k:
                    r = walk(k)
                    if r is not None: return r
            return None
        r = walk(co)
        if r: return r, fn
    return None, None

# Better disas: use standard HAS_ARG on DECODED opcode
def disas2(c):
    code = c.get("code")
    names = [nm(x) for x in (c.get("names") or [])]
    varnames = [nm(x) for x in (c.get("varnames") or [])]
    consts = list(c.get("consts") or [])
    print("VARNAMES", varnames)
    print("NAMES", names)
    i=0
    while i < len(code):
        neox = code[i]; off=i; i+=1
        std = DEC.get(neox)
        if std is None:
            # try interpret as arg-bearing unknown
            if i+1 < len(code):
                arg = code[i] | (code[i+1]<<8)
                print("%4d  ??neox=%d arg=%d" % (off, neox, arg))
                i += 2
            else:
                print("%4d  ??neox=%d" % (off, neox))
            continue
        opn = STD.get(std, "op%d"%std)
        if std < 90:
            print("%4d  %s" % (off, opn))
        else:
            arg = code[i] | (code[i+1]<<8); i+=2
            extra=""
            if opn in ("LOAD_GLOBAL","LOAD_NAME","STORE_NAME","LOAD_ATTR","STORE_ATTR","IMPORT_NAME","IMPORT_FROM","STORE_GLOBAL"):
                extra = names[arg] if arg < len(names) else "?"
            elif opn in ("LOAD_FAST","STORE_FAST"):
                extra = varnames[arg] if arg < len(varnames) else "?"
            elif opn == "LOAD_CONST":
                extra = const_disp(consts[arg]) if arg < len(consts) else "?"
            elif opn == "COMPARE_OP":
                extra = cmp_op[arg] if arg < len(cmp_op) else "?"
            elif opn.startswith("CALL_FUNCTION"):
                extra = "pos=%d kw=%d" % (arg&0xff,(arg>>8)&0xff)
            elif opn in ("POP_JUMP_IF_FALSE","POP_JUMP_IF_TRUE","JUMP_ABSOLUTE","JUMP_FORWARD","SETUP_LOOP","FOR_ITER","SETUP_EXCEPT","SETUP_FINALLY","SETUP_WITH","CONTINUE_LOOP"):
                extra = str(arg)
            else:
                extra = str(arg)
            print("%4d  %-24s %d (%s)" % (off, opn, arg, extra))

for file_sub, method in [
    ("PlayerFPAppear", "setLeanState"),
    ("PlayerFPAppear", "forceToSetLeanState"),
    ("PlayerFPAppear", "canLean"),
    ("PlayerFPAppear", "updateLocalLeanOffsetTargetByLeanState"),
    ("PlayerFPAppear", "_updatePlayerCameraLocalLeanOffsetTarget"),
    ("PlayerFPAppear", "_updatePlayerCameraLocalLeanOffsetTargetWithLeanState"),
    ("PlayerCommonAppear", "playLeanStateModelAppearance"),
    ("PlayerCommonAppear", "isLeanHitHead"),
    ("PlayerCommonAppear", "_isLeanHitHead"),
    ("FightOperation", "Lean"),
    ("PlayerAnimationTreeManager", "onLeanStart"),
    ("PlayerAnimationTreeManager", "onLeanEnd"),
    ("PlayerTPAppear", "onTPLeanStateChanged"),
    ("PlayerCameraController", "_updatePushingOrPulling"),
    ("PlayerCameraController", "updateCamPR"),
    ("PlayerCameraController", "_getLocalLeanOffsetTargetX"),
]:
    c, fn = find_co(file_sub, method)
    print("\n====", file_sub, method, "====")
    if not c:
        print("NOT FOUND")
        continue
    disas2(c)
