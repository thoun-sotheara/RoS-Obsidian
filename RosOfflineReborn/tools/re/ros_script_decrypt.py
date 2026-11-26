#!/usr/bin/env python3
# ROS2 (NetEase NeoX) script.npk decryptor -- FULLY WORKING.
# Pipeline per member: rotor.decrypt(KEY, num_rotors=6) -> zlib.decompress -> reverse_string
#   -> Py2.7 marshal (co_code = NeoX-shuffled opcodes; string consts obfuscated byte[k]^=(len-1-k)).
import struct, zlib, sys, math, re

# ---- the recovered ROS2 rotor key (313 bytes; lifted from asdf_tm in dump.bin) ----
KEY = (b"zxp+3uexi,fjepkfap3341s~mnv+1we!/zxp+3uexi,fj$~ap3341sfjepkfap3341s+3uexi"
       b"fjepkfap3341exi,+3uex22i,+3t56uexi,+3ue34xi,+3u34exi,+tttuexi,+lzuexi,~mnv"
       b"+1we!/zxp~mnv+1we!/zxp*&sfjepkfap3341sfjepkf1!,fjepkfap3341s~mnv+1we!/epkf"
       b"ap3341s~mnv+1we!/zxp+3uexi,fjepkfap3341s~mnv+1we!/zxp+3uexi,fjepkfap3341s~"
       b"mnv+1we!/zxp!#+3u'")

# ---- faithful CPython-2 rotor (carry masked to uchar -- the critical fix) ----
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
            if t>=256 and i<self.rotors-1: self.pos[i+1]=(1+self.pos[i+1])&0xFF   # <-- FIX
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
def deob(b):  # string-constant deobfuscation
    L=len(b); return bytes((c^((L-1-k)&0xff)) for k,c in enumerate(b))

def member_marshal(raw):
    return reverse_string(zlib.decompress(Rotor(KEY,6).decrypt(raw)))

# ---- minimal Py2.7 unmarshaller (deobfuscates strings; refs hold deob'd) ----
class P:
    def __init__(s,b): s.b=b; s.i=0; s.refs=[]
    def i32(s): v=struct.unpack_from('<i',s.b,s.i)[0]; s.i+=4; return v
    def load(s):
        t=s.b[s.i]&0x7f; s.i+=1; c=chr(t)
        if c=='c':
            for _ in range(4): s.i32()
            code=s.load(); consts=s.load(); names=s.load(); varnames=s.load()
            free=s.load(); cell=s.load(); fn=s.load(); nm=s.load(); s.i32(); ln=s.load()
            return {'code':code,'consts':consts,'names':names,'varnames':varnames,'file':fn,'name':nm}
        if c in ('s','t','u'):
            n=s.i32(); v=deob(s.b[s.i:s.i+n]); s.i+=n
            if c=='t': s.refs.append(v)
            return v
        if c=='R': idx=s.i32(); return s.refs[idx] if 0<=idx<len(s.refs) else b''
        if c in('(','[','<','>'): n=s.i32(); return [s.load() for _ in range(n)]
        if c=='N': return None
        if c in('T','F','.'): return c
        if c=='i': return s.i32()
        if c=='I': s.i+=8; return 0
        if c=='l':
            n=s.i32()
            for _ in range(abs(n)): s.i+=2
            return 0
        if c=='g': s.i+=8; return 0.0
        if c=='f': n=s.b[s.i]; s.i+=1; s.i+=n; return 0.0
        return None

def main():
    data=open(r'D:/Game/RosOfflineReborn/ros/script.npk','rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    rows=[]; errs=0
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c':
            rows.append((sig,'<special/manifest>')); continue
        try:
            co=P(member_marshal(raw)).load()
            fn=co['file'].decode('latin1') if isinstance(co['file'],bytes) else str(co['file'])
            rows.append((sig,fn))
        except Exception as ex:
            errs+=1; rows.append((sig,'<ERR %s>'%ex))
    print('members=%d decoded_ok=%d errors=%d'%(cnt,sum(1 for _,f in rows if f.startswith('D:')),errs))
    with open('SCRIPT_NPK_FILEMAP.txt','w',encoding='latin1') as o:
        for sig,fn in rows: o.write('%08x\t%s\n'%(sig,fn))
    # locate targets
    print('--- TARGET MODULES ---')
    for sig,fn in rows:
        low=fn.lower()
        if any(k in low for k in ('uiselectcharacter','uimain.py','uir2main','iros2worldlevel','createrole','redirect.py','npkimporter')):
            print('  %08x  %s'%(sig,fn))
    # show a fully-decoded UI module's co_names as proof
    print('--- sample co_names (UISelectCharacter if present, else first ui) ---')
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b); raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        co=P(member_marshal(raw)).load()
        fn=co['file'].decode('latin1','ignore')
        if 'UISelectCharacter' in fn or 'SelectRole' in fn:
            ns=[x.decode('latin1') for x in co['names'] if isinstance(x,bytes)]
            print('  %s'%fn); print('  co_names:',ns[:40]); break

if __name__=='__main__': main()
