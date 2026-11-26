#!/usr/bin/env python3
# ROS2 (NeoX) script.npk -> rich STRUCTURAL dump of every code object in a module.
# Builds on ros_script_decrypt.py pipeline: rotor(6) -> zlib -> reverse_string
#   -> Py2.7 marshal (strings obfuscated byte[k]^=(len-1-k)&0xff; co_code = neox-shuffled opcodes).
# Deliverable 1 (GUARANTEED): per code object emit name/file/argcount/varnames/names/consts
#   with FULLY de-obfuscated string consts (asset paths, plist keys, RPC names, tip md5 keys).
import struct, zlib, sys, math, os

KEY = (b"zxp+3uexi,fjepkfap3341s~mnv+1we!/zxp+3uexi,fj$~ap3341sfjepkfap3341s+3uexi"
       b"fjepkfap3341exi,+3uex22i,+3t56uexi,+3ue34xi,+3u34exi,+tttuexi,+lzuexi,~mnv"
       b"+1we!/zxp~mnv+1we!/zxp*&sfjepkfap3341sfjepkf1!,fjepkfap3341s~mnv+1we!/epkf"
       b"ap3341s~mnv+1we!/zxp+3uexi,fjepkfap3341s~mnv+1we!/zxp+3uexi,fjepkfap3341s~"
       b"mnv+1we!/zxp!#+3u'")

def _cmod(a,b): r=abs(a)%abs(b); return r if a>=0 else -r
def _cdiv(a,b): q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def _s16(v): v&=0xffff; return v-0x10000 if v>=0x8000 else v
class Rotor:
    def __init__(self,key,n=6):
        self.size=256; self.rotors=n
        self.e=bytearray(n*256); self.d=bytearray(n*256)
        self.pos=[0]*n; self.adv=[0]*n; self.seed=[0,0,0]
        k1,k2,k3,k4,k5=995,576,767,671,463
        for ch in key:
            ki=ch&0xff
            k1=((k1<<3|k1>>13)+ki)&65535; k2=((k2<<3|k2>>13)^ki)&65535
            k3=((k3<<3|k3>>13)-ki)&65535; k4=(ki-(k4<<3|k4>>13))&65535
            k5=((k5<<3|k5>>13)^(0xFFFF^ki))&65535
        self.key=[_s16(k1),_s16(k2|1),_s16(k3),_s16(k4),_s16(k5)]
    def _rand(self,s):
        x,y,z=self.seed
        x=171*_cmod(x,177)-2*_cdiv(x,177); y=172*_cmod(y,176)-35*_cdiv(y,176); z=170*_cmod(z,178)-63*_cdiv(z,178)
        if x<0:x+=30269
        if y<0:y+=30307
        if z<0:z+=30323
        self.seed=[x,y,z]
        t=x/30269.0+y/30307.0+z/30323.0; v=t-math.floor(t)
        return int((0.0 if v>=1.0 else v)*s)%s
    def _init(self):
        self.seed=[self.key[0],self.key[1],self.key[2]]
        ident=bytes(range(256))
        for i in range(self.rotors):
            self.e[i*256:(i+1)*256]=ident; self.d[i*256:(i+1)*256]=ident; self.pos[i]=1; self.adv[i]=1
        for i in range(self.rotors):
            base=i*256; self.pos[i]=self._rand(256); self.adv[i]=1+2*self._rand(128)
            e,d=self.e,self.d; ii=256
            while 2<=ii:
                q=self._rand(ii); ii-=1; j=e[base+q]; e[base+q]=e[base+ii]; e[base+ii]=j; d[base+j]=ii
            d[base+e[base]]=0
    def _adv1(self):
        for i in range(self.rotors):
            t=self.pos[i]+self.adv[i]; self.pos[i]=t%256
            if t>=256 and i<self.rotors-1: self.pos[i+1]=(1+self.pos[i+1])&0xFF
    def decrypt(self,data):
        self._init(); out=bytearray(len(data)); R=self.rotors; dr=self.d; pos=self.pos
        for n,c in enumerate(data):
            tc=c; i=R-1
            while 0<=i: tc=(pos[i]^dr[i*256+tc])%256; i-=1
            out[n]=tc; self._adv1()
        return bytes(out)

def reverse_string(b):
    l=bytearray(b)
    for i in range(min(128,len(l))): l[i]^=154
    l.reverse(); return bytes(l)
def deob(b):
    L=len(b); return bytes((c^((L-1-k)&0xff)) for k,c in enumerate(b))
def member_marshal(raw):
    return reverse_string(zlib.decompress(Rotor(KEY,6).decrypt(raw)))

# ---- Code object holder ----
class Code:
    __slots__=('argcount','nlocals','stacksize','flags','code','consts','names',
               'varnames','freevars','cellvars','filename','name','firstlineno','lnotab')

# ---- Py2.7 unmarshaller. Strings de-obfuscated. Code objects -> Code(). ----
class P:
    def __init__(s,b): s.b=b; s.i=0; s.refs=[]
    def u8(s): v=s.b[s.i]; s.i+=1; return v
    def i32(s): v=struct.unpack_from('<i',s.b,s.i)[0]; s.i+=4; return v
    def load(s):
        t=s.b[s.i]&0x7f; s.i+=1; c=chr(t)
        if c=='c':
            o=Code()
            o.argcount=s.i32(); o.nlocals=s.i32(); o.stacksize=s.i32(); o.flags=s.i32()
            o.code=s.load(); o.consts=s.load(); o.names=s.load(); o.varnames=s.load()
            o.freevars=s.load(); o.cellvars=s.load(); o.filename=s.load(); o.name=s.load()
            o.firstlineno=s.i32(); o.lnotab=s.load()
            return o
        if c in ('s','t','u'):
            n=s.i32(); v=deob(s.b[s.i:s.i+n]); s.i+=n
            if c=='t': s.refs.append(v)
            return v
        if c=='R': idx=s.i32(); return s.refs[idx] if 0<=idx<len(s.refs) else b'<BADREF>'
        if c in('(','[','<','>'): n=s.i32(); return [s.load() for _ in range(n)]
        if c=='{':
            d={}
            while True:
                k=s.load()
                if k is _NULL: break
                d[_keyrepr(k)]=s.load()
            return d
        if c=='0': return _NULL
        if c=='N': return None
        if c=='T': return True
        if c=='F': return False
        if c=='.': return Ellipsis
        if c=='S': return '<StopIteration>'
        if c=='i': return s.i32()
        if c=='I':
            lo=s.i32()&0xffffffff; hi=s.i32(); return (hi<<32)|lo
        if c=='l':
            n=s.i32(); sign=-1 if n<0 else 1; n=abs(n); val=0
            for k in range(n):
                d=struct.unpack_from('<H',s.b,s.i)[0]; s.i+=2; val|=d<<(k*15)
            return val*sign
        if c=='f':  # ascii float
            n=s.u8(); v=s.b[s.i:s.i+n]; s.i+=n
            try: return float(v)
            except: return 0.0
        if c=='g':  # binary double
            v=struct.unpack_from('<d',s.b,s.i)[0]; s.i+=8; return v
        if c=='x':  # complex (binary)
            r=struct.unpack_from('<d',s.b,s.i)[0]; s.i+=8
            im=struct.unpack_from('<d',s.b,s.i)[0]; s.i+=8; return complex(r,im)
        return _UNK
class _N: pass
_NULL=_N(); _UNK=_N()
def _keyrepr(k):
    if isinstance(k,bytes):
        try: return k.decode('latin1')
        except: return repr(k)
    return k

# ---- pretty printing of consts ----
def s_disp(v):
    """Render a const for the dump (strings shown readable + repr)."""
    if isinstance(v,bytes):
        try:
            txt=v.decode('utf-8')
            return repr(txt)
        except:
            return 'b'+repr(v)
    if isinstance(v,Code):
        return '<code %s argc=%d>'%(_name(v.name), v.argcount)
    if isinstance(v,list):
        return '['+', '.join(s_disp(x) for x in v)+']'
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if v is Ellipsis: return 'Ellipsis'
    if v is _UNK: return '<UNK>'
    return repr(v)
def _name(b):
    if isinstance(b,bytes):
        try: return b.decode('latin1')
        except: return repr(b)
    return str(b)
def _names_list(lst):
    if not isinstance(lst,list): return []
    return [_name(x) for x in lst]

# ---- recursive code-object walk ----
def walk(co, path, out):
    out.append((path, co))
    if isinstance(co.consts,list):
        idx=0
        for cst in co.consts:
            if isinstance(cst,Code):
                child=_name(cst.name)
                walk(cst, path+'.'+child, out)
            idx+=1

def dump_module(co_root, modpath):
    out=[]; walk(co_root, _name(co_root.name), out)
    lines=[]
    lines.append('='*100)
    lines.append('MODULE: %s'%modpath)
    lines.append('co_filename: %s'%_name(co_root.filename))
    lines.append('total code objects: %d'%len(out))
    lines.append('='*100)
    for path, co in out:
        lines.append('')
        lines.append('-'*100)
        lines.append('FUNC: %s'%path)
        lines.append('  co_name       : %s'%_name(co.name))
        lines.append('  co_filename   : %s'%_name(co.filename))
        lines.append('  co_firstlineno: %d'%co.firstlineno)
        lines.append('  co_argcount   : %d'%co.argcount)
        lines.append('  co_nlocals    : %d   co_stacksize: %d   co_flags: 0x%x'%(co.nlocals,co.stacksize,co.flags))
        lines.append('  co_varnames   : %s'%_names_list(co.varnames))
        lines.append('  co_names      : %s'%_names_list(co.names))
        fv=_names_list(co.freevars); cv=_names_list(co.cellvars)
        if fv: lines.append('  co_freevars   : %s'%fv)
        if cv: lines.append('  co_cellvars   : %s'%cv)
        lines.append('  co_consts     :')
        if isinstance(co.consts,list):
            for j,cst in enumerate(co.consts):
                lines.append('      [%d] %s'%(j, s_disp(cst)))
        else:
            lines.append('      <none>')
    return '\n'.join(lines)+'\n'

def load_npk(npk_path=r'D:/Game/RosOfflineReborn/ros/script.npk'):
    data=open(npk_path,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    index={}
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        index[sig]=(off,ln)
    return data, index

def get_code(data, index, sig):
    off,ln=index[sig]; raw=data[off:off+ln]
    return P(member_marshal(raw)).load()

if __name__=='__main__':
    # sig (hex) modpath outfile  [repeatable triplets] OR a manifest file
    OUTDIR=r'D:/Game/RosOfflineReborn/Analyze/KB/src'
    os.makedirs(OUTDIR, exist_ok=True)
    data, index = load_npk()
    targets=[]
    # default target list
    if len(sys.argv)>1 and sys.argv[1]=='--manifest':
        for line in open(sys.argv[2]):
            line=line.strip()
            if not line or line.startswith('#'): continue
            sig_s, modpath = line.split(None,1)
            targets.append((int(sig_s,16), modpath))
    else:
        for i in range(1,len(sys.argv),2):
            targets.append((int(sys.argv[i],16), sys.argv[i+1]))
    for sig, modpath in targets:
        base=modpath.rsplit('/',1)[-1].replace('.py','')
        outf=os.path.join(OUTDIR, base+'.dump.txt')
        if sig not in index:
            print('MISSING %08x %s'%(sig,modpath)); continue
        try:
            co=get_code(data,index,sig)
            txt=dump_module(co, modpath)
            open(outf,'w',encoding='utf-8').write(txt)
            n=txt.count('\nFUNC:')
            print('OK   %08x -> %s  (%d code objs)'%(sig, outf, n))
        except Exception as ex:
            import traceback; traceback.print_exc()
            print('ERR  %08x %s : %s'%(sig,modpath,ex))
