# Disassemble arbitrary RVA(s) straight from ros64.exe, resolving rip-rel string xrefs.
import struct, sys, capstone
EXE = r"D:\Game\RosOfflineReborn\06_GAME_RES\x64\ros64.exe"
BASE = 0x140000000
data = open(EXE, "rb").read()
pe = data.find(b"PE\0\0"); coff = pe + 4
nsec = struct.unpack_from("<H", data, coff + 2)[0]
optsz = struct.unpack_from("<H", data, coff + 16)[0]
opt = coff + 20; sect = opt + optsz
secs = []
for i in range(nsec):
    o = sect + i * 40
    name = data[o:o+8].rstrip(b"\0").decode("latin1", "replace")
    vsize, vaddr, rawsize, rawptr = struct.unpack_from("<IIII", data, o + 8)
    secs.append((name, vaddr, vsize, rawptr, rawsize))

def rva2off(rva):
    for name, va, vs, rp, rs in secs:
        if va <= rva < va + max(vs, rs):
            return rp + (rva - va)
    return None

def read_cstr(rva, n=160):
    o = rva2off(rva)
    if o is None: return None
    end = data.find(b"\x00", o, o + n)
    if end < 0: end = o + n
    try:
        return data[o:end].decode("latin1", "replace")
    except Exception:
        return None

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64); md.detail = True

def ripdisp(insn):
    for op in insn.operands:
        if op.type == capstone.x86.X86_OP_MEM and op.mem.base == capstone.x86.X86_REG_RIP:
            return insn.address + insn.size + op.mem.disp - BASE
    return None

def dis(rva, count):
    off = rva2off(rva)
    if off is None:
        print("  +%x not in any section" % rva); return
    code = data[off:off + count * 16 + 64]
    print("===== +%x (%d insns) =====" % (rva, count))
    n = 0
    for insn in md.disasm(code, rva + BASE):
        r = insn.address - BASE; note = ""
        t = ripdisp(insn)
        if t is not None:
            sv = read_cstr(t)
            if sv and len(sv) > 2 and all(32 <= ord(c) < 127 or c in "\t" for c in sv[:40]):
                note = '   ; -> +%x  "%s"' % (t, sv[:90])
            else:
                note = "   ; -> +%x" % t
        if insn.mnemonic in ("call", "jmp") and insn.op_str.startswith("0x"):
            try: note += "  [+%x]" % (int(insn.op_str, 16) - BASE)
            except Exception: pass
        print("  +%07x  %-8s %s%s" % (r, insn.mnemonic, insn.op_str, note))
        n += 1
        if n >= count: break

if __name__ == "__main__":
    rva = int(sys.argv[1], 16)
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    dis(rva, count)
