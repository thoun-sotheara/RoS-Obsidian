#!/usr/bin/env python3
"""Hostile verify ClientConsts.LeanStateParameter from script.npk sig f5566c6f."""
import struct
import sys
import ros_dump_module as R
import disf

def deob_float(v):
    b = bytearray(struct.pack("<d", v))
    for k in range(8):
        b[k] ^= ((8 - 1 - k) & 0xFF)
    return struct.unpack("<d", bytes(b))[0]

def nm(b):
    try:
        return b.decode("latin1") if isinstance(b, bytes) else str(b)
    except Exception:
        return repr(b)

def cdisp(c):
    if isinstance(c, R.Code):
        return "<code %s>" % nm(c.name)
    if isinstance(c, bytes):
        try:
            return repr(c.decode("utf-8"))
        except Exception:
            return repr(c)
    if isinstance(c, float):
        return "FLOAT raw=%r deob=%r" % (c, deob_float(c))
    return repr(c)

data, index = R.load_npk()
root = R.get_code(data, index, 0xF5566C6F)
print("FILE:", nm(root.filename) if hasattr(root, "filename") else "?")
print("MODULE:", nm(root.name))

# names of interest
names = [nm(x) for x in (root.names or [])]
for i, n in enumerate(names):
    if "Lean" in n or n in ("yaw", "scopeOn", "scopeOff"):
        print("NAME[%d] = %r" % (i, n))

# key consts near lean table strings
print("\n=== KEY CONSTS ===")
for j in [0, 2, 3, 4, 5, 6, 74, 75, 76, 77, 116, 117, 138, 139, 140]:
    if j < len(root.consts or []):
        print("  CONST[%d] = %s" % (j, cdisp(root.consts[j])))

# Manual disassembly of module co_code focusing on LeanStateParameter STORE
# Reuse disf maps
N2S = disf.N2S
STD = disf.STD
HAVE_ARG = disf.HAVE_ARG
code = root.code
consts = list(root.consts or [])
varn = [nm(x) for x in (root.varnames or [])]
free = [nm(x) for x in (root.freevars or [])] + [nm(x) for x in (root.cellvars or [])]

print("\n=== FULL DISASM HITS for Lean/scope/yaw (with +/- context) ===")
lines = []
i = 0
n = len(code)
while i < n:
    neox = code[i]
    off = i
    i += 1
    std = N2S.get(neox)
    if std is None:
        lines.append((off, "??neox=%d" % neox, None, None))
        i += 2
        continue
    opn = STD.get(std, "op%d" % std)
    if std < HAVE_ARG:
        lines.append((off, opn, None, None))
    else:
        arg = code[i] | (code[i + 1] << 8)
        i += 2
        ex = None
        if opn in (
            "LOAD_GLOBAL",
            "LOAD_NAME",
            "STORE_NAME",
            "LOAD_ATTR",
            "STORE_ATTR",
            "IMPORT_NAME",
            "IMPORT_FROM",
            "STORE_GLOBAL",
            "DELETE_ATTR",
        ):
            ex = names[arg] if arg < len(names) else "?"
        elif opn in ("LOAD_FAST", "STORE_FAST", "DELETE_FAST"):
            ex = varn[arg] if arg < len(varn) else "?"
        elif opn in ("LOAD_DEREF", "STORE_DEREF", "LOAD_CLOSURE"):
            ex = free[arg] if arg < len(free) else "?"
        elif opn == "LOAD_CONST":
            ex = cdisp(consts[arg]) if arg < len(consts) else "?"
        else:
            ex = str(arg)
        lines.append((off, opn, arg, ex))

# find LeanStateParameter
hits = [idx for idx, t in enumerate(lines) if t[3] == "LeanStateParameter" or (t[3] and "scope" in str(t[3])) or t[3] == "yaw"]
if not hits:
    # broader
    hits = [idx for idx, t in enumerate(lines) if t[3] and ("Lean" in str(t[3]) or "scope" in str(t[3]) or t[3] == "yaw")]

print("hit line indices:", hits)
for hi in hits:
    start = max(0, hi - 40)
    end = min(len(lines), hi + 15)
    print("\n--- context around lines[%d] PC=%d ---" % (hi, lines[hi][0]))
    for j in range(start, end):
        off, opn, arg, ex = lines[j]
        mark = ">>" if j == hi else "  "
        if arg is None:
            print("%s %4d  %s" % (mark, off, opn))
        else:
            print("%s %4d  %-20s %s  (%s)" % (mark, off, opn, arg, ex))

# Also: reconstruct by scanning for STORE_NAME LeanStateParameter and walk backwards
print("\n=== RECONSTRUCT LeanStateParameter BUILD sequence ===")
for idx, (off, opn, arg, ex) in enumerate(lines):
    if opn == "STORE_NAME" and ex == "LeanStateParameter":
        # print 80 instructions before store
        start = max(0, idx - 80)
        print("STORE at PC=%d (lines idx=%d); dump PC window:" % (off, idx))
        for j in range(start, idx + 1):
            off2, opn2, arg2, ex2 = lines[j]
            if arg2 is None:
                print("  %4d  %s" % (off2, opn2))
            else:
                print("  %4d  %-20s %s  (%s)" % (off2, opn2, arg2, ex2))

# Sanity: print raw bytes around STORE LeanStateParameter name index
lsp_name_idx = names.index("LeanStateParameter")
print("\nLeanStateParameter names index =", lsp_name_idx)
