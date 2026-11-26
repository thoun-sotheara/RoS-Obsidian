import ros_dump_module as R
def nm(b):
    return b.decode('latin1') if isinstance(b,bytes) else str(b)
data,index=R.load_npk()
root=R.get_code(data,index,0xf5566c6f)
def walk(co):
    yield co
    for c in (co.consts or []):
        if isinstance(c,R.Code):
            for x in walk(c): yield x
for co in walk(root):
    n=nm(co.name)
    if n in ('BulletTypeEnum','BulletEmitEnum','FireType','FireTypeEnum'):
        print(n,'VARNAMES:',[nm(x) for x in (co.varnames or [])])
        print('   NAMES:',[nm(x) for x in (co.names or [])])
