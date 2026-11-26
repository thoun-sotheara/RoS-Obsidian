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
# PlayerMachineMgr.cmdFire
root=R.get_code(data,index,0xa8797608)
for pth,co in find(root,'cmdFire'):
    print('CMDFIRE names=',[name(n) for n in (co.names or [])])
    print('CMDFIRE consts=',[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)])
for pth,co in find(root,'cmdFirePrepare'):
    print('CMDPREP names=',[name(n) for n in (co.names or [])],'consts=',[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)])
# WeaponStates WeaponOperate.onTrigger
root2=R.get_code(data,index,0xa3902f26)
for pth,co in find(root2,'onTrigger'):
    if 'WeaponOperate' in pth:
        print('OPER.onTrigger names=',[name(n) for n in (co.names or [])])
        print('OPER.onTrigger consts=',[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)])
