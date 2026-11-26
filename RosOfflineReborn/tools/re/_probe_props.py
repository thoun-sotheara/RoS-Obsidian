import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ros_dump_module as R

def name(b):
    return b.decode('latin1') if isinstance(b, bytes) else str(b)

def find(co, target, cls=None, path=''):
    res=[]
    here = path + '.' + name(co.name)
    if name(co.name)==target:
        res.append((here, co))
    for c in (co.consts or []):
        if isinstance(c, R.Code):
            res += find(c, target, cls, here)
    return res

data, index = R.load_npk()
for sig_s, label in [('ac509658','rail.py'), ('34c38fe0','DtsRail.py')]:
    sig=int(sig_s,16)
    root=R.get_code(data,index,sig)
    print('#################### %s (%s) ####################' % (label, sig_s))
    for meth in ['enableAutoReload','reloadable','repeatable','getShootInterval']:
        for pth, co in find(root, meth):
            # only classes GunRail
            if 'GunRail' not in pth: continue
            consts=[R.s_disp(c) for c in (co.consts or []) if not isinstance(c,R.Code)]
            names=[name(n) for n in (co.names or [])]
            print('%-55s names=%s consts=%s' % (pth, names, consts))
