# Reconstruct getMd5's two long constants (RSA n + e) and read verifyHotfixCode (HeadCode method).
import sys, time, frida
EXE=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'; CWD=r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'
JS=r'''
var HOOK=ptr('0x1560f10'),EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];var AddMod=null,installed=false,done=false;
function u32(p){return ptr(p).readU32();}function i32(p){return ptr(p).readS32();}
function cstr(p){try{return ptr(p).readUtf8String();}catch(e){return '?';}}
function tname(o){try{return cstr(u32(u32(o+4)+0xc));}catch(e){return '?';}}
function isstr(o){var t=tname(o);return t==='str'||t==='string';}
function pyb(p){try{var n=u32(p+8);if(n<0||n>100000)return null;var u=new Uint8Array(ptr(p+0x14).readByteArray(n));var s='';for(var i=0;i<u.length;i++){var c=u[i];s+=(c>=32&&c<127)?String.fromCharCode(c):'.';}return s;}catch(e){return null;}}
function longInfo(p){try{var sz=i32(p+8);var neg=sz<0;var n=Math.abs(sz);
  if(n<=4){var val=0;for(var i=n-1;i>=0;i--){val=val*32768+(u32(p+0xc+2*i)&0x7fff);}return (neg?'-':'')+val+' (small,'+n+'dig)';}
  var hi=[];for(var i=Math.min(n-1,n-1);i>=Math.max(0,n-4);i--)hi.push((u32(p+0xc+2*i)&0x7fff).toString(16));
  return 'BIG bits~'+(n*15)+' topdigs='+hi.join(',');
}catch(e){return '<e>';}}
function constsTuple(co){for(var off=8;off<0x4c;off+=4){var v;try{v=u32(co+off);}catch(e){continue;}
  if(v&&tname(v)==='tuple'){return v;}}return 0;}
function dumpCode(co){var R=[];for(var off=8;off<0x4c;off+=4){var v;try{v=u32(co+off);}catch(e){continue;}if(!v)continue;
  if(tname(v)==='tuple'){var sz=u32(v+8);if(sz<0||sz>2000)continue;var it=[];
    for(var i=0;i<sz;i++){var x=u32(v+0xc+4*i);if(!x){it.push('None');continue;}var tn=tname(x);
      if(tn==='str'||tn==='string')it.push("'"+pyb(x)+"'");else if(tn==='int')it.push(''+i32(x+8));
      else if(tn==='long')it.push('LONG['+longInfo(x)+']');else it.push('<'+tn+'>');}
    R.push('   +0x'+off.toString(16)+' tuple: ['+it.join(', ').slice(0,1100)+']');}}
  return R.join('\n');}
function findInDict(d,name){var mask=u32(d+0x10),tbl=u32(d+0x14);
  for(var i=0;i<=mask&&i<40000;i++){var e=tbl+i*12,k,v;try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}
    if(k&&v&&isstr(k)&&pyb(k)===name)return v;}return 0;}
function install(){if(installed)return;try{var b=new Uint8Array(HOOK.readByteArray(6));for(var i=0;i<6;i++)if(b[i]!==EXPECT[i])return;}catch(e){return;}
  installed=true;AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
  Interceptor.attach(HOOK,{onEnter:function(args){if(done)return;var nm='';try{nm=args[0].readUtf8String();}catch(e){}
    if(nm&&nm.indexOf('urllib2')>=0){done=true;var L=[];
      var mod=AddMod(Memory.allocUtf8String('patch.Headcode'));var m=mod.toInt32()>>>0;var d=u32(m+8);
      // getMd5 longs
      var g=findInDict(d,'getMd5');L.push('== getMd5 (RSA key in consts) ==');
      if(g){var co=u32(g+8);L.push(dumpCode(co));}else L.push(' getMd5 not found');
      // HeadCode class methods
      var hc=findInDict(d,'HeadCode');L.push('\n== HeadCode class ('+tname(hc)+') ==');
      if(hc){var cld=u32(hc+0xc); L.push(' cl_dict type='+tname(cld));
        if(tname(cld)==='dict'){
          ['verifyHotfixCode','hotfix','do_first_patch','fetch','init'].forEach(function(fn){
            var f=findInDict(cld,fn); if(f){ var fco=(tname(f)==='function'||tname(f)==='instancemethod')?u32((tname(f)==='instancemethod'?u32(f+8):f)+8):0;
              L.push('\n  --- '+fn+' ('+tname(f)+') ---'); if(fco&&tname(fco)==='code')L.push(dumpCode(fco)); else L.push('   (no code)'); }
            else L.push('\n  '+fn+': not in class'); });
          // list all method names in class
          var mask=u32(cld+0x10),tbl=u32(cld+0x14),names=[];
          for(var i=0;i<=mask&&i<40000;i++){var e=tbl+i*12,k,v;try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}
            if(k&&v&&isstr(k))names.push(pyb(k));}
          L.push('\n  ALL class members: '+names.join(', '));
        }}
      send({dump:L.join('\n')});
    }}});send('HOOK INSTALLED');}
setInterval(install,6);send('polling...');
'''
def on_msg(m,d):
    p=m.get('payload',m)
    if isinstance(p,dict) and 'dump' in p: open(r'D:\Game\RosOfflineReborn\ros-revival\INJECT_RSA2.txt','w',encoding='latin1').write(p['dump']);print('[+] INJECT_RSA2.txt')
    else: print('[f]',p)
print('spawning ...');pid=frida.spawn([EXE],cwd=CWD);session=frida.attach(pid)
s=session.create_script(JS);s.on('message',on_msg);s.load();frida.resume(pid);time.sleep(26);print('done.')
