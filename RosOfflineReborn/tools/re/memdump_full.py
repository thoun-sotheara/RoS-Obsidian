# Full address-preserving memory snapshot of the running ros.exe.
# Dumps every committed readable region into dump.bin + dump.idx (base,size,offset),
# so we can resolve any virtual-address pointer (needed to walk Python code objects).
import ctypes, ctypes.wintypes as w, sys, os
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
PROCESS_QUERY_INFORMATION = 0x0400; PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000; PAGE_GUARD = 0x100
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}

class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_ulonglong), ("AllocationBase", ctypes.c_ulonglong),
                ("AllocationProtect", w.DWORD), ("__a1", w.DWORD), ("RegionSize", ctypes.c_ulonglong),
                ("State", w.DWORD), ("Protect", w.DWORD), ("Type", w.DWORD), ("__a2", w.DWORD)]
class PE32(ctypes.Structure):
    _fields_ = [("dwSize", w.DWORD), ("cntUsage", w.DWORD), ("th32ProcessID", w.DWORD),
                ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)), ("th32ModuleID", w.DWORD),
                ("cntThreads", w.DWORD), ("th32ParentProcessID", w.DWORD), ("pcPriClassBase", ctypes.c_long),
                ("dwFlags", w.DWORD), ("szExeFile", ctypes.c_char * 260)]

def find_pid(name):
    snap = k32.CreateToolhelp32Snapshot(0x2, 0); pe = PE32(); pe.dwSize = ctypes.sizeof(pe); out = []
    if k32.Process32First(snap, ctypes.byref(pe)):
        while True:
            if pe.szExeFile.decode('latin1').lower() == name.lower(): out.append(pe.th32ProcessID)
            if not k32.Process32Next(snap, ctypes.byref(pe)): break
    k32.CloseHandle(snap); return out

pids = [int(sys.argv[1])] if (len(sys.argv) > 1 and sys.argv[1].isdigit()) else find_pid('ros.exe')
if not pids: print('ros.exe not running'); sys.exit(1)
pid = pids[0]; print('pid', pid)
h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
if not h: print('OpenProcess failed', ctypes.get_last_error()); sys.exit(1)

here = os.path.dirname(os.path.abspath(__file__))
dumpf = open(os.path.join(here, 'dump.bin'), 'wb')
idxf  = open(os.path.join(here, 'dump.idx'), 'w')
mbi = MBI(); addr = 0; off = 0; total = 0; nreg = 0
MAXVA = 0x7fff0000
while addr < MAXVA:
    if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
        break
    rs = mbi.RegionSize; nxt = mbi.BaseAddress + rs
    if mbi.State == MEM_COMMIT and (mbi.Protect & 0xff) in READABLE and not (mbi.Protect & PAGE_GUARD):
        buf = ctypes.create_string_buffer(rs); rd = ctypes.c_size_t(0)
        if k32.ReadProcessMemory(h, ctypes.c_void_p(mbi.BaseAddress), buf, rs, ctypes.byref(rd)) and rd.value:
            data = buf.raw[:rd.value]
            dumpf.write(data)
            idxf.write('%x %x %x\n' % (mbi.BaseAddress, rd.value, off))
            off += rd.value; total += rd.value; nreg += 1
    addr = nxt if nxt > addr else addr + 0x1000
k32.CloseHandle(h); dumpf.close(); idxf.close()
print('dumped %d regions, %d MB -> dump.bin / dump.idx' % (nreg, total // (1024 * 1024)))
