# General disassembler over ALL dumped chunks. Resolves rip-relative + string xrefs.
import capstone, glob, os, sys, re
FNDIR = r"D:\Game\RosOfflineReborn\tools\logs\fndump"
BASE = 0x140000000

# load all _at_ chunks: map load-RVA -> bytes
chunks = {}
for f in glob.glob(os.path.join(FNDIR, "*_at_0x*.bin")):
    m = re.search(r"_at_(0x[0-9a-f]+)\.bin$", f)
    if m:
        rva = int(m.group(1),16)
        b = open(f,"rb").read()
        # prefer larger chunk if overlap
        if rva not in chunks or len(b) > len(chunks[rva]):
            chunks[rva] = b
# also load bare files like ros64_0x123c0ae.bin as rva=that value
for f in glob.glob(os.path.join(FNDIR, "ros64_0x*.bin")):
    if "_at_" in f: continue
    m = re.search(r"ros64_(0x[0-9a-f]+)\.bin$", f)
    if m:
        rva=int(m.group(1),16)
        if rva not in chunks:
            chunks[rva]=open(f,"rb").read()

segs = sorted((a, a+len(b), b) for a,b in chunks.items())

def read(rva, n):
    out=bytearray()
    cur=rva
    while len(out)<n:
        found=False
        for s,e,b in segs:
            if s <= cur < e:
                off=cur-s
                take=min(n-len(out), e-cur)
                out+=b[off:off+take]
                cur+=take
                found=True
                break
        if not found:
            break
    return bytes(out) if out else None

def covered(rva):
    for s,e,b in segs:
        if s<=rva<e: return True
    return False

def read_cstr(rva, maxlen=200):
    for s,e,b in segs:
        if s<=rva<e:
            off=rva-s
            end=b.find(b"\x00", off)
            if end<0: end=min(len(b), off+maxlen)
            return b[off:end].decode("latin1","replace")
    return None

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64); md.detail=True

def ripdisp(insn):
    # returns absolute rva target if insn has rip-relative mem operand or rel imm
    for op in insn.operands:
        if op.type==capstone.x86.X86_OP_MEM and op.mem.base==capstone.x86.X86_REG_RIP:
            tgt = insn.address + insn.size + op.mem.disp
            return tgt - BASE
    return None

def cmd_dis(rva, count):
    data = read(rva, count*16+64)
    if data is None:
        print("addr %x not covered" % rva); return
    print("===== +%x =====" % rva)
    n=0
    for insn in md.disasm(data, rva+BASE):
        r=insn.address-BASE; note=""
        t=ripdisp(insn)
        if t is not None and covered(t):
            sv=read_cstr(t)
            if sv and all(32<=ord(c)<127 or c in "\t" for c in sv[:40]) and len(sv)>2:
                note="   ; -> +%x  \"%s\"" % (t, sv[:80])
            else:
                note="   ; -> +%x" % t
        elif t is not None:
            note="   ; -> +%x (uncovered)" % t
        # direct call/jmp targets
        if insn.mnemonic in ("call","jmp") and insn.op_str.startswith("0x"):
            try:
                dt=int(insn.op_str,16)-BASE
                note += "  [+%x]" % dt
            except: pass
        print("  +%07x  %-8s %s%s" % (r, insn.mnemonic, insn.op_str, note))
        n+=1
        if n>=count: break

def cmd_xref(target_rva):
    # sliding-window: disasm one insn from EVERY offset, collect rip-target matches
    print("xrefs to +%x:" % target_rva)
    seen=set()
    for s,e,b in segs:
        for off in range(len(b)):
            for insn in md.disasm(b[off:off+15], s+off+BASE, count=1):
                t=ripdisp(insn)
                if t==target_rva:
                    a=insn.address-BASE
                    if a not in seen:
                        seen.add(a)
                        print("  +%07x  %-8s %s" % (a, insn.mnemonic, insn.op_str))
                break

if __name__=="__main__":
    if sys.argv[1]=="xref":
        cmd_xref(int(sys.argv[2],16))
    else:
        rva=int(sys.argv[1],16)
        count=int(sys.argv[2]) if len(sys.argv)>2 else 60
        cmd_dis(rva,count)
