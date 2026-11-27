# Find rip-relative lea xrefs to a target RVA inside ros64.exe, and disasm around hits.
import struct, sys, capstone
EXE = r"D:\Game\RosOfflineReborn\06_GAME_RES\x64\ros64.exe"
BASE = 0x140000000
data = open(EXE,"rb").read()

# parse PE
pe = data.find(b"PE\0\0")
assert pe>0
coff = pe+4
nsec = struct.unpack_from("<H", data, coff+2)[0]
optsz = struct.unpack_from("<H", data, coff+16)[0]
opt = coff+20
sect = opt+optsz
secs=[]
for i in range(nsec):
    o=sect+i*40
    name=data[o:o+8].rstrip(b"\0").decode("latin1","replace")
    vsize,vaddr,rawsize,rawptr = struct.unpack_from("<IIII", data, o+8)
    secs.append((name,vaddr,vsize,rawptr,rawsize))

def rva2off(rva):
    for name,va,vs,rp,rs in secs:
        if va<=rva<va+max(vs,rs):
            return rp+(rva-va)
    return None
def off2rva(off):
    for name,va,vs,rp,rs in secs:
        if rp<=off<rp+rs:
            return va+(off-rp)
    return None

def read_cstr(rva, n=200):
    o=rva2off(rva)
    if o is None: return None
    end=data.find(b"\x00", o, o+n)
    if end<0: end=o+n
    return data[o:end].decode("latin1","replace")

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64); md.detail=True

def find_lea_xrefs(target_rva):
    # scan all executable sections for lea r64,[rip+disp32] -> target_rva
    hits=[]
    leamods={0x05,0x0d,0x15,0x1d,0x25,0x2d,0x35,0x3d}
    for name,va,vs,rp,rs in secs:
        if name not in (".text",): continue
        blob=data[rp:rp+rs]
        for f in range(3, len(blob)-4):
            b0=blob[f-3]
            if 0x48<=b0<=0x4f and blob[f-2]==0x8d and blob[f-1] in leamods:
                disp=struct.unpack_from("<i", blob, f)[0]
                instr_rva = va + (f-3)
                tgt = instr_rva + 7 + disp
                if tgt==target_rva:
                    hits.append(instr_rva)
    return hits

def disasm(rva, count=60):
    o=rva2off(rva)
    blob=data[o:o+count*16+64]
    print("===== +%x =====" % rva)
    n=0
    for insn in md.disasm(blob, rva+BASE):
        r=insn.address-BASE; note=""
        for op in insn.operands:
            if op.type==capstone.x86.X86_OP_MEM and op.mem.base==capstone.x86.X86_REG_RIP:
                t=insn.address+insn.size+op.mem.disp-BASE
                s=read_cstr(t)
                if s and len(s)>2 and all(31<ord(c)<127 for c in s[:30]):
                    note="   ; -> +%x \"%s\"" % (t, s[:90])
                else:
                    note="   ; -> +%x" % t
        if insn.mnemonic in ("call","jmp") and insn.op_str.startswith("0x"):
            note+="  [+%x]"%(int(insn.op_str,16)-BASE)
        print("  +%07x  %-8s %s%s"%(r,insn.mnemonic,insn.op_str,note))
        n+=1
        if n>=count: break

if __name__=="__main__":
    if sys.argv[1]=="xref":
        for t in sys.argv[2:]:
            tr=int(t,16)
            print("== xrefs to +%x (%r) ==" % (tr, read_cstr(tr)))
            for h in find_lea_xrefs(tr):
                print("  lea @ +%x" % h)
    elif sys.argv[1]=="dis":
        disasm(int(sys.argv[2],16), int(sys.argv[3]) if len(sys.argv)>3 else 60)
    elif sys.argv[1]=="secs":
        for s in secs: print(s)
