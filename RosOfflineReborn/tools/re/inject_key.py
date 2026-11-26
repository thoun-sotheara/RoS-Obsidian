# Extract getMd5's two long constants exactly (the RSA n + e). JS reads the 15-bit digit arrays;
# Python reconstructs the big integers and analyzes them.
import sys, time, frida
EXE=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'; CWD=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'
JS=r'''
var HOOK=ptr('0x1560f10'),EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];var AddMod=null,installed=false,done=false;
function u32(p){return ptr(p).readU32();}function i32(p){return ptr(p).readS32();}
function cstr(p){try{return ptr(p).readUtf8String();}catch(e){return '?';}}
function tname(o){try{return cstr(u32(u32(o+4)+0xc));}catch(e){return '?';}}
function isstr(o){var t=tname(o);return t==='str'||t==='string';}
function pyb(p){try{var n=u32(p+8);if(n<0||n>100000)return null;var u=new Uint8Array(ptr(p+0x14).readByteArray(n));var s='';for(var i=0;i<u.length;i++){var c=u[i];s+=(c>=32&&c<127)?String.fromCharCode(c):'.';}return s;}catch(e){return null;}}
function digits(p){var sz=i32(p+8);var n=Math.abs(sz);var ds=[];for(var i=0;i<n;i++)ds.push(u32(p+0xc+2*i)&0x7fff);return {sign:sz<0?-1:1,d:ds};}
function findInDict(d,name){var mask=u32(d+0x10),tbl=u32(d+0x14);for(var i=0;i<=mask&&i<40000;i++){var e=tbl+i*12,k,v;try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}if(k&&v&&isstr(k)&&pyb(k)===name)return v;}return 0;}
function install(){if(installed)return;try{var b=new Uint8Array(HOOK.readByteArray(6));for(var i=0;i<6;i++)if(b[i]!==EXPECT[i])return;}catch(e){return;}
 installed=true;AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
 Interceptor.attach(HOOK,{onEnter:function(args){if(done)return;var nm='';try{nm=args[0].readUtf8String();}catch(e){}
  if(nm&&nm.indexOf('urllib2')>=0){done=true;
   var mod=AddMod(Memory.allocUtf8String('patch.Headcode'));var m=mod.toInt32()>>>0;var d=u32(m+8);
   var g=findInDict(d,'getMd5');var out={longs:[]};
   if(g){var co=u32(g+8);
     for(var off=8;off<0x4c;off+=4){var v;try{v=u32(co+off);}catch(e){continue;}if(!v)continue;
       if(tname(v)==='tuple'){var sz=u32(v+8);if(sz<0||sz>50)continue;
         for(var i=0;i<sz;i++){var x=u32(v+0xc+4*i);if(x&&tname(x)==='long')out.longs.push(digits(x));}}}}
   send(out);
  }}});send('HOOK INSTALLED');}
setInterval(install,6);send('polling...');
'''
RES={}
def on_msg(m,d):
    p=m.get('payload',m)
    if isinstance(p,dict) and 'longs' in p: RES['longs']=p['longs']; print('[+] got %d longs'%len(p['longs']))
    else: print('[f]',p)
print('spawning ...');pid=frida.spawn([EXE],cwd=CWD);session=frida.attach(pid)
s=session.create_script(JS);s.on('message',on_msg);s.load();frida.resume(pid)
time.sleep(24)
print('=== reconstructed RSA constants in getMd5 ===')
for idx,L in enumerate(RES.get('longs',[])):
    val=0
    for i,dig in enumerate(L['d']): val += dig << (15*i)
    val*=L['sign']
    print('long[%d]: bits=%d' % (idx, val.bit_length()))
    print('   dec= %d' % val)
    print('   hex= %x' % val)
open(r'D:\Game\RosOfflineReborn\ros-revival\RSA_KEY.txt','w').write(repr(RES.get('longs')))
