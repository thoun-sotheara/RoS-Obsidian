# Print the instruction window that produces each `STORE_NAME <target>` at module level.
# Usage: python op_window.py <module_substr> <NAME> [NAME2 ...]
import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_named as EN   # reuse float-aware PF loader + get_module

STORE_NAME=157; LOAD_CONST=101; LOAD_NAME=153; STORE_ATTR=132; LOAD_ATTR=149
HAVE_ARG=90
OPN={157:'STORE_NAME',101:'LOAD_CONST',153:'LOAD_NAME',132:'STORE_ATTR',149:'LOAD_ATTR',
     70:'BINARY_MULTIPLY',66:'BINARY_ADD',57:'BINARY_SUBTRACT',44:'BINARY_DIVIDE',
     135:'BUILD_MAP',103:'BUILD_LIST_?',114:'CALL_FUNCTION',63:'BINARY_RSHIFT',
     71:'BINARY_RSHIFT?'}

def dec(x): return x.decode('latin1') if isinstance(x,bytes) else x

def main():
    sub=sys.argv[1]; targets=sys.argv[2:]
    co=EN.get_module(sub)
    code=co['code']; code=code.encode('latin1') if isinstance(code,str) else code
    names=[dec(x) for x in co.get('names',[])]; consts=co.get('consts',[])
    ops=[]; i=0; n=len(code)
    while i<n:
        op=code[i]; i+=1
        if op>=HAVE_ARG:
            arg=code[i]|(code[i+1]<<8); i+=2; ops.append((op,arg))
        else: ops.append((op,None))
    def operand(op,arg):
        if op==LOAD_CONST and arg is not None and arg<len(consts):
            c=consts[arg]; return repr(c) if not isinstance(c,dict) else '<code>'
        if op in (STORE_NAME,LOAD_NAME,STORE_ATTR,LOAD_ATTR) and arg is not None and arg<len(names):
            return names[arg]
        return str(arg)
    for k,(op,arg) in enumerate(ops):
        if op==STORE_NAME and arg is not None and arg<len(names) and names[arg] in targets:
            print('--- %s (op#%d) ---' % (names[arg], k))
            for j in range(max(0,k-9), k+1):
                o,a=ops[j]
                print('   %-14s %s' % (OPN.get(o,'op%d'%o), operand(o,a)))
main()
