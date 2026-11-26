import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R
def name(b): return b.decode('latin1') if isinstance(b,bytes) else str(b)
def find(co, target, path=''):
    res=[]; here=path+'.'+name(co.name)
    if name(co.name)==target: res.append((here,co))
    for c in (co.consts or []):
        if isinstance(c,R.Code): res+=find(c,target,here)
    return res
data,index=R.load_npk()
root=R.get_code(data,index,0x8556c538)
for pth,co in find(root,'handleMsg'):
    print(pth)
    print('  names =',[name(n) for n in (co.names or [])])
    print('  consts=',[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)])
# Also check PWEventEnum member values if present in ClientConsts
