# Hunt the RSA key + verification recipe in patch.Headcode, live.
#  - reconstruct every PyLong in the module/class (RSA modulus n + exponent e candidates)
#  - dump verifyHotfixCode / RSA_decrypt / getMd5 co_names (calls) + co_consts (literals)
# If e is a small readable constant we can patch it to 1 and forge signatures.
import sys, time, frida
EXE = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app\ros.exe'
CWD = r'D:\Game\RosOfflineReborn\ros-revival\client_full\app'

JS = r'''
var HOOK=ptr('0x1560f10'), EXPECT=[0x55,0x8b,0xec,0x53,0x56,0x57];
var AddMod=null, installed=false, done=false;
function u32(p){ return ptr(p).readU32(); }
function i32(p){ return ptr(p).readS32(); }
function cstr(p){ try{return ptr(p).readUtf8String();}catch(e){return '?';} }
function tname(o){ try{return cstr(u32(u32(o+4)+0xc));}catch(e){return '?';} }
function isstr(o){ var t=tname(o); return t==='str'||t==='string'; }
function pyb(p){ try{var n=u32(p+8); if(n<0||n>100000)return null; var u=new Uint8Array(ptr(p+0x14).readByteArray(n)); var s=''; for(var i=0;i<u.length;i++){var c=u[i];s+=(c>=32&&c<127)?String.fromCharCode(c):'.';} return s;}catch(e){return null;} }
// PyLong (2.7, 15-bit digits, 2 bytes each): ob_size@+8 (signed digit count), digits@+0xc
function pylong(p){
  try{ var sz=i32(p+8); var neg=sz<0; var n=Math.abs(sz); if(n>2000) return '<huge>';
    // reconstruct as decimal string via big-int accumulation in base 2^15
    var digs=[]; for(var i=0;i<n;i++){ digs.push(u32(p+0xc+2*i)&0x7fff); }
    // value = sum digs[i] * 2^(15i); produce decimal via repeated add
    var dec=[0];
    function mulAdd(arr, mul, add){ var carry=add; for(var k=0;k<arr.length;k++){ var v=arr[k]*mul+carry; arr[k]=v%10; carry=Math.floor(v/10);} while(carry){arr.push(carry%10);carry=Math.floor(carry/10);} }
    for(var i=n-1;i>=0;i--){ // dec = dec*2^15 + digs[i]
      for(var s=0;s<15;s++) mulAdd(dec,2,0);
      mulAdd(dec,1,digs[i]);
    }
    var str=dec.slice().reverse().join(''); if(neg)str='-'+str;
    return {dec:str, bits:n*15};
  }catch(e){ return '<err '+e+'>'; }
}
function codeOf(fn){ try{ var co=u32(fn+8); return tname(co)==='code'?co:0; }catch(e){return 0;} }
function tuples(co){ // return {consts:[...], names:[...]} by scanning tuple fields
  var res=[];
  for(var off=8; off<0x4c; off+=4){ var v; try{v=u32(co+off);}catch(e){continue;} if(!v)continue;
    if(tname(v)==='tuple'){ var sz=u32(v+8); if(sz<0||sz>2000)continue; var items=[];
      for(var i=0;i<sz;i++){ var it=u32(v+0xc+4*i); if(!it){items.push('None');continue;} var tn=tname(it);
        if(tn==='str'||tn==='string')items.push("'"+pyb(it)+"'"); else if(tn==='int')items.push(''+i32(it+8)); else items.push('<'+tn+'>'); }
      res.push('+0x'+off.toString(16)+': ['+items.join(', ').slice(0,900)+']'); } }
  return res.join('\n      ');
}
function install(){
  if(installed)return;
  try{var b=new Uint8Array(HOOK.readByteArray(6)); for(var i=0;i<6;i++)if(b[i]!==EXPECT[i])return;}catch(e){return;}
  installed=true; AddMod=new NativeFunction(HOOK,'pointer',['pointer'],'mscdecl');
  Interceptor.attach(HOOK,{onEnter:function(args){
    if(done)return; var nm=''; try{nm=args[0].readUtf8String();}catch(e){}
    if(nm && nm.indexOf('urllib2')>=0){ done=true;
      var L=[]; var mod=AddMod(Memory.allocUtf8String('patch.Headcode'));
      var m=mod.toInt32()>>>0; var d=u32(m+8);
      var mask=u32(d+0x10), tbl=u32(d+0x14);
      L.push('== patch.Headcode LONGS (RSA key candidates) ==');
      for(var i=0;i<=mask&&i<40000;i++){ var e=tbl+i*12,k,v; try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}
        if(!k||!v||!isstr(k))continue; var kn=pyb(k); var vt=tname(v);
        if(vt==='long'){ var r=pylong(v); L.push('  '+kn+' = long bits~'+(r.bits||'?')+' : '+(r.dec||r)); }
        if(vt==='int'){ var iv=i32(v+8); if(Math.abs(iv)>2 && Math.abs(iv)<100000000) L.push('  '+kn+' = int '+iv); }
      }
      L.push('\n== key functions (co_consts / co_names) ==');
      ['verifyHotfixCode','RSA_decrypt','getMd5','hotfix','_fetch_http_data_antihijack'].forEach(function(fnm){
        // find the function object in the dict
        for(var i=0;i<=mask&&i<40000;i++){ var e=tbl+i*12,k,v; try{k=u32(e+4);v=u32(e+8);}catch(x){continue;}
          if(!k||!v||!isstr(k))continue; if(pyb(k)!==fnm)continue; if(tname(v)!=='function')continue;
          var co=codeOf(v); if(!co)continue; L.push('  --- '+fnm+' ---\n      '+tuples(co)); break; }
      });
      // also dig the HeadCode class dict for longs/methods
      send({dump:L.join('\n')});
    }
  }});
  send('HOOK INSTALLED');
}
setInterval(install,6); send('polling...');
'''
def on_msg(m,d):
    p=m.get('payload',m)
    if isinstance(p,dict) and 'dump' in p:
        open(r'D:\Game\RosOfflineReborn\ros-revival\INJECT_RSA.txt','w',encoding='latin1').write(p['dump']); print('[+] INJECT_RSA.txt written')
    else: print('[f]',p)
print('spawning ...')
pid=frida.spawn([EXE],cwd=CWD); session=frida.attach(pid)
s=session.create_script(JS); s.on('message',on_msg); s.load(); frida.resume(pid)
time.sleep(26); print('done.')
