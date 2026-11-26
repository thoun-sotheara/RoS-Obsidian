# Dump verifyHotfixCode's COMPLETE code object: every field with type, all string-tuples
# (co_names/co_varnames/co_consts) and the raw co_code bytes. This reconstructs how the hotfix
# response is parsed (split into code+signature) and verified -> the format we must serve.
import sys, time, frida
EXE=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'; CWD=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'
JS=r'''
var HOOK=ptr('0x1560f10'),EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];var AddMod=null,installed=false,done=false;
function u32(p){return ptr(p).readU32();}function i32(p){return ptr(p).readS32();}
function cstr(p){try{return ptr(p).readUtf8String();}catch(e){return '?';}}
function tname(o){try{return cstr(u32(u32(o+4)+0xc));}catch(e){return '?';}}
function isstr(o){var t=tname(o);return t==='str'||t==='string';}
function pyb(p){try{var n=u32(p+8);if(n<0||n>100000)return null;var u=new Uint8Array(ptr(p+0x14).readByteArray(n));var s='';for(var i=0;i<u.length;i++){var c=u[i];s+=(c>=32&&c<127)?String.fromCharCode(c):'.';}return s;}catch(e){return null;}}
function pyhex(p){try{var n=u32(p+8);if(n<0||n>100000)return null;var u=new Uint8Array(ptr(p+0x14).readByteArray(n));var s='';for(var i=0;i<u.length;i++)s+=('0'+u[i].toString(16)).slice(-2);return s;}catch(e){return null;}}
function findInDict(d,name){var mask=u32(d+0x10),tbl=u32(d+0x14);for(var i=0;i<=mask&&i<40000;i++){var e=tbl+i*12,k,v;try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}if(k&&v&&isstr(k)&&pyb(k)===name)return v;}return 0;}
function install(){if(installed)return;try{var b=new Uint8Array(HOOK.readByteArray(6));for(var i=0;i<6;i++)if(b[i]!==EXPECT[i])return;}catch(e){return;}
 installed=true;AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
 Interceptor.attach(HOOK,{onEnter:function(args){if(done)return;var nm='';try{nm=args[0].readUtf8String();}catch(e){}
  if(nm&&nm.indexOf('urllib2')>=0){done=true;var L=[];
   var mod=AddMod(Memory.allocUtf8String('patch.Headcode'));var m=mod.toInt32()>>>0;var d=u32(m+8);
   var hc=findInDict(d,'HeadCode');var cld=u32(hc+0xc);
   var fn=findInDict(cld,'verifyHotfixCode'); if(!fn){send({dump:'verifyHotfixCode not found'});return;}
   var co=u32(fn+8);
   L.push('verifyHotfixCode code@0x'+co.toString(16));
   for(var off=8;off<0x4c;off+=4){var v;try{v=u32(co+off);}catch(e){continue;}
     var tag='+0x'+off.toString(16);
     if(!v){L.push(tag+' = 0');continue;}
     var tn=tname(v);
     if(tn==='int'){L.push(tag+' int '+i32(v+8));}
     else if(tn==='tuple'){var sz=u32(v+8);if(sz<0||sz>2000){L.push(tag+' tuple?bad');continue;}var it=[];
       for(var i=0;i<sz;i++){var x=u32(v+0xc+4*i);if(!x){it.push('None');continue;}var xt=tname(x);
         if(xt==='str'||xt==='string')it.push("'"+pyb(x)+"'");else if(xt==='int')it.push(''+i32(x+8));else if(xt==='long')it.push('LONG');else it.push('<'+xt+'>');}
       L.push(tag+' TUPLE['+sz+'] '+it.join(', ').slice(0,900));}
     else if(tn==='str'||tn==='string'){var s=pyb(v);
       if(s&&/^[\x20-\x7e]*$/.test(s)&&s.length<120){L.push(tag+" str '"+s+"'");}
       else {L.push(tag+' BYTES len='+u32(v+8)+' hex='+pyhex(v));}}
     else L.push(tag+' <'+tn+'>');
   }
   send({dump:L.join('\n')});
  }}});send('HOOK INSTALLED');}
setInterval(install,6);send('polling...');
'''
def on_msg(m,d):
    p=m.get('payload',m)
    if isinstance(p,dict) and 'dump' in p: open(r'D:\Game\RosOfflineReborn\ros-revival\VHC.txt','w',encoding='latin1').write(p['dump']);print('[+] VHC.txt')
    else: print('[f]',p)
print('spawning ...');pid=frida.spawn([EXE],cwd=CWD);session=frida.attach(pid)
s=session.create_script(JS);s.on('message',on_msg);s.load();frida.resume(pid);time.sleep(24);print('done.')
