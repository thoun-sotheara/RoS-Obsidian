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
root=R.get_code(data,index,0xa8797608)
for m in ['cmdPlayerReloadContainer','msgPlayerReloadContainer','cmdChangeWeapon','msgFire']:
    for pth,co in find(root,m):
        print('%-30s names=%s consts=%s' % (m,[name(n) for n in (co.names or [])],[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)]))
