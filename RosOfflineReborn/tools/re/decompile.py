# decompile.py -- decompile a Py2.7 .pyc (extracted from a NeoX pack) to source.
#   usage: python decompile.py <in.pyc> <out.py>
import sys, io
from uncompyle6.main import decompile_file

inp, outp = sys.argv[1], sys.argv[2]
with io.open(outp, 'w', encoding='utf-8') as f:
    try:
        decompile_file(inp, f)
        print('OK -> %s' % outp)
    except Exception as e:
        print('ERR %s: %s' % (inp, e))
