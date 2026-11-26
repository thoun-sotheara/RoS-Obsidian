# Foundational test: at startup, find getMd5's RSA exponent long (the one == e) and patch it to 1
# in the live heap (ob_size=1 @ +8, digit[0]=1 @ +0xc), then re-read to confirm it now equals 1.
# If this holds, getMd5(sig) becomes sig mod n -> signatures are forgeable without factoring.
import sys, time, frida
EXE=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'; CWD=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'
# known exponent e (long[0]); we match the const long by its low digits to be sure we patch e, not n
E_LOW = 0x240a721  # low bits of e

JS=r'''
var HOOK=ptr('0x1560f10'),EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];var AddMod=null,installed=false,done=false;
function u32(p){return ptr(p).readU32();}function i32(p){return ptr(p).readS32();}
function w32(p,v){ptr(p).writeU32(v);}function w16(p,v){ptr(p).writeU16(v);}
function cstr(p){try{return ptr(p).readUtf8String();}catch(e){return '?';}}
function tname(o){try{return cstr(u32(u32(o+4)+0xc));}catch(e){return '?';}}
function isstr(o){var t=tname(o);return t==='str'||t==='string';}
function pyb(p){try{var n=u32(p+8);if(n<0||n>100000)return null;var u=new Uint8Array(ptr(p+0x14).readByteArray(n));var s='';for(var i=0;i<u.length;i++){var c=u[i];s+=(c>=32&&c<127)?String.fromCharCode(c):'.';}return s;}catch(e){return null;}}
function findInDict(d,name){var mask=u32(d+0x10),tbl=u32(d+0x14);for(var i=0;i<=mask&&i<40000;i++){var e=tbl+i*12,k,v;try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}if(k&&v&&isstr(k)&&pyb(k)===name)return v;}return 0;}
// low 30 bits of a PyLong = digit0 | (digit1<<15)
function low30(p){var d0=u32(p+0xc)&0x7fff; var d1=u32(p+0xe)&0x7fff; return d0|(d1<<15);}
function install(){if(installed)return;try{var b=new Uint8Array(HOOK.readByteArray(6));for(var i=0;i<6;i++)if(b[i]!==EXPECT[i])return;}catch(e){return;}
 installed=true;AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
 Interceptor.attach(HOOK,{onEnter:function(args){if(done)return;var nm='';try{nm=args[0].readUtf8String();}catch(e){}
  if(nm&&nm.indexOf('urllib2')>=0){done=true;var L=[];
   var mod=AddMod(Memory.allocUtf8String('patch.Headcode'));var m=mod.toInt32()>>>0;var d=u32(m+8);
   var g=findInDict(d,'getMd5'); if(!g){send('getMd5 not found');return;}
   var co=u32(g+8);
   // find consts tuple (has the two longs); scan offsets
   for(var off=8;off<0x4c;off+=4){var v;try{v=u32(co+off);}catch(e){continue;}if(!v||tname(v)!=='tuple')continue;
     var sz=u32(v+8); if(sz<0||sz>50)continue;
     for(var i=0;i<sz;i++){var x=u32(v+0xc+4*i); if(!x||tname(x)!=='long')continue;
       var lo=low30(x)>>>0; var szdig=i32(x+8);
       L.push('long@0x'+x.toString(16)+' digits='+szdig+' low30=0x'+lo.toString(16));
       if((lo & 0xfffffff)=== (0x240a721 & 0xfffffff)){
         // this is e -> patch to 1
         w32(x+8, 1);      // ob_size = 1
         w16(x+0xc, 1);    // digit[0] = 1
         var nd=i32(x+8); var nlo=low30(x)>>>0;
         L.push('  >> PATCHED e: ob_size now='+nd+' low30=0x'+nlo.toString(16)+'  (==1 ? '+(nd===1&&nlo===1)+')');
       }
     }
   }
   send(L.join('\n'));
  }}});send('HOOK INSTALLED');}
setInterval(install,6);send('polling...');
'''
def on_msg(m,d): print('[f]',m.get('payload',m))
print('spawning ...');pid=frida.spawn([EXE],cwd=CWD);session=frida.attach(pid)
s=session.create_script(JS);s.on('message',on_msg);s.load();frida.resume(pid);time.sleep(22);print('done.')
