# Dump the UNPACKED engine code region from a running ros.exe.
# The packer decrypts the real code into SECTION.0 (0x00401000-0x02e70fff) at runtime;
# we snapshot it to a flat image (file offset 0 == vaddr 0x00401000) for Ghidra import.
import ctypes, ctypes.wintypes as w, sys, os
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
PROCESS_QUERY_INFORMATION = 0x0400; PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000; PAGE_GUARD = 0x100
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}
START, END = 0x00401000, 0x02e71000   # SECTION.0 (the unpacked code)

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
if not pids:
    print('ros.exe not running'); sys.exit(1)
pid = pids[0]; print('attaching pid', pid)
h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
if not h:
    print('OpenProcess failed err=%d' % ctypes.get_last_error()); sys.exit(1)

out = bytearray(END - START)
mbi = MBI(); addr = START; got = 0; nonzero = 0
while addr < END:
    if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
        break
    nxt = mbi.BaseAddress + mbi.RegionSize
    if mbi.State == MEM_COMMIT and (mbi.Protect & 0xff) in READABLE and not (mbi.Protect & PAGE_GUARD):
        ra = max(mbi.BaseAddress, START); re = min(mbi.BaseAddress + mbi.RegionSize, END)
        if re > ra:
            buf = ctypes.create_string_buffer(re - ra); read = ctypes.c_size_t(0)
            if k32.ReadProcessMemory(h, ctypes.c_void_p(ra), buf, re - ra, ctypes.byref(read)) and read.value:
                out[ra - START:ra - START + read.value] = buf.raw[:read.value]; got += read.value
    addr = nxt if nxt > addr else addr + 0x1000
k32.CloseHandle(h)
outp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unpacked_text.bin')
open(outp, 'wb').write(out)
nonzero = sum(1 for b in out[:200000] if b)  # quick sanity: is the head populated?
print('committed=%d bytes  image=%d bytes  base=0x%x' % (got, len(out), START))
print('head-200k nonzero bytes: %d  ->  %s' % (nonzero, outp))
