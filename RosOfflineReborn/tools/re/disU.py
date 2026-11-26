import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_script_decrypt as RS
NPK = r'D:/Game/RosOfflineReborn/ros/script.npk'
def dec(x):
    if isinstance(x,bytes):
        try: return x.decode('latin1')
        except: return repr(x)
    return x
HAVE_ARG=90
def dis(co,label):
    code=co['code']
    if isinstance(code,str): code=code.encode('latin1')
    names=[dec(n) for n in co.get('names',[])]
    varnames=[dec(n) for n in co.get('varnames',[])]
    consts=co.get('consts',[])
    def cr(i):
        if i>=len(consts): return '?'
        c=consts[i]
        if isinstance(c,dict): return '<code %s>'%dec(c.get('name'))
        if isinstance(c,bytes): return "'%s'"%dec(c)[:30]
        return repr(c)
    print('\n==== %s ==== (names=%d vars=%d consts=%d)'%(label,len(names),len(varnames),len(consts)))
    i=0;n=len(code);ext=0
    while i<n:
        op=code[i] if isinstance(code[i],int) else ord(code[i]); off=i;i+=1
        if op>=HAVE_ARG:
            b0=code[i] if isinstance(code[i],int) else ord(code[i])
            b1=code[i+1] if isinstance(code[i+1],int) else ord(code[i+1])
            arg=b0|(b1<<8)|(ext<<16);i+=2;ext=0
            res=[]
            if arg<len(names): res.append('N:%s'%names[arg])
            if arg<len(varnames): res.append('V:%s'%varnames[arg])
            if arg<len(consts): res.append('C:%s'%cr(arg))
            print('%4d  op%-3d  %-5d  %s'%(off,op,arg,'  '.join(res)))
        else:
            print('%4d  op%-3d'%(off,op))
def find(co,target,res,path=''):
    nm=dec(co.get('name')); here=path+'.'+nm if path else nm
    if nm in target: res.append((here,co))
    for c in co.get('consts',[]):
        if isinstance(c,dict) and 'code' in c: find(c,target,res,here)
def main():
    modsub=sys.argv[1].lower(); targets=set(sys.argv[2:])
    data=open(NPK,'rb').read()
    cnt=struct.unpack_from('<I',data,4)[0]; io=struct.unpack_from('<I',data,0x14)[0]
    for i in range(cnt):
        b=io+i*28; sig,off,ln,oln=struct.unpack_from('<IIII',data,b)
        raw=data[off:off+ln]
        if raw[:2]!=b'\x7a\x1c': continue
        try: co=RS.P(RS.member_marshal(raw)).load()
        except: continue
        fn=co.get('file'); fn=fn.decode('latin1','ignore') if isinstance(fn,bytes) else str(fn)
        low=fn.lower().replace(chr(92),'/')
        if modsub in low:
            res=[]; find(co,targets,res)
            for name,c in res: dis(c,name)
            return
main()
