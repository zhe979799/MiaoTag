<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; object-src 'none'; base-uri 'none'">
<meta name="referrer" content="no-referrer">
<title>喵迹 · A6 主板离线烧录包</title>
<style>
{{BASECSS}}
header,main,footer{max-width:1000px}
header{height:86px}main{display:grid;grid-template-columns:1.25fr 1fr;gap:20px;align-items:start}main>*{min-width:0}
h1,h2,p{margin:0}h1{font-size:25px;letter-spacing:-.7px}h2{font-size:19px;letter-spacing:-.3px}
h3{font-size:14px;margin:0 0 9px}p,small,li{font-size:13px;color:var(--muted)}section,aside{background:#fff;border:1px solid var(--line);border-radius:24px;overflow:hidden}
section,.body{padding:25px}fieldset{border:0;margin:0;padding:0;min-width:0}
.actions{gap:8px;flex-wrap:wrap;margin-top:10px}.actions>*{flex:1 auto;min-width:0}
.sub{margin:6px 0 0}button{min-height:41px;font-size:14px}
.part{margin:22px 0 0;padding-top:21px;border-top:1px solid var(--line)}
.mode{display:flex;gap:4px;padding:4px;background:var(--soft);border-radius:15px}
.mode label{display:flex;align-items:center;justify-content:center;min-width:0;position:relative;flex:1;font-weight:600}
.mode input{position:absolute;opacity:0;cursor:pointer;width:100%;height:100%;margin:0}
.mode span{display:block;padding:9px 0;border-radius:11px;font-size:14px;text-align:center;width:100%;color:var(--muted)}
.mode input:focus-visible+span{outline:3px solid var(--hot)}.mode input:checked+span{background:#fff;color:var(--ink);box-shadow:0 2px 6px #173e3814}
label>strong{display:block;font-size:14px;margin:14px 0 7px}
input:not([type=radio],[type=checkbox]){border:1px solid var(--line);padding:11px 10px;border-radius:12px;background:#f9fbf8;display:block;width:100%;font:14px/1.5 var(--mono);min-width:0}
input[type=file]::file-selector-button{border:0;padding:5px 9px;background:var(--soft);color:var(--teal);border-radius:6px;margin-right:10px}
input[type=checkbox]{width:18px;height:18px;flex:none;accent-color:var(--teal);margin:0}
details{margin-top:15px;font-size:14px}summary{cursor:pointer;color:var(--teal);font-size:13px}
.check{display:flex;gap:9px;align-items:center;margin-top:12px;font-size:13px}
.board{display:flex;align-items:center;justify-content:space-between;background:#e2efe6;padding:21px 26px;gap:14px}
.board img{width:35%;height:auto;box-shadow:2px 5px 10px #123b3026;border-radius:7%;transform:rotate(-8deg)}
.version{font:12px var(--mono);color:var(--teal)}
dl{margin:15px 0}dl div{display:flex;justify-content:space-between;gap:9px;border-top:1px solid var(--line);padding:9px 0;font-size:14px}dt{color:var(--muted)}dd{margin:0;font-weight:600}
ol{padding-left:20px;margin-bottom:0}li{padding-left:3px;margin-top:7px}li b{color:var(--ink)}
#status{margin:12px 0 0;min-height:1.5em;font-size:14px;color:var(--teal)}#status.err{color:#a13c16}
#save{width:100%;padding:13px 12px;font-size:16px}#access{width:100%;margin-top:9px}
footer{display:flex;justify-content:space-between;gap:20px;margin:18px auto 28px;font-size:13px;color:var(--muted)}
@media(max-width:780px){header,main,footer{padding:0 16px}header{height:72px}main{display:block;max-width:530px}aside{margin-top:14px}section,.body,.board{padding:19px}.brand{font-size:21px}.brand svg{width:34px}footer{max-width:530px;flex-wrap:wrap;gap:8px}.mode span{font-size:13px}.actions{gap:6px}.actions button{padding:8px 10px}#key{font-size:12px;letter-spacing:-.45px}.part{margin-top:17px;padding-top:16px}}
</style>
</head>
<body>
<header>{{LOGO}}<button id="forget" class="ghost">清除本页</button></header>
<main>
<section>
<h1>制作烧录包</h1>
<p class="sub">每台设备单独配置。文件在本机生成，不会连接服务器。</p>
<fieldset id="form">
<div class="part">
<h3>运行模式</h3>
<div class="mode" role="radiogroup" aria-label="运行模式">
<label><input type="radio" name="mode" value="ble" checked><span>仅附近</span></label>
<label><input type="radio" name="mode" value="signal"><span>SIM 测试</span></label>
<label><input type="radio" name="mode" value="remote"><span>4G 远程</span></label>
</div>
<p id="hint" class="sub"></p>
<div id="cloud" hidden>
<label><strong>HTTPS 上报与查询地址</strong><input type="url" spellcheck="false" id="endpoint" placeholder="https://你的域名/v1/latest" autocomplete="off"></label>
<label><strong>签发服务器证书的公开 CA</strong><input type="file" id="ca" accept=".pem,.crt,.cer"></label>
<p class="sub">仅选 PEM 格式的 CA 证书或证书链，不可放私钥。域名与证书链需另行核对。</p>
</div>
</div>
<div class="part">
<h3><label for="key">设备密钥</label></h3>
<input id="key" type="password" placeholder="生成新密钥或粘贴已有的 32 位十六进制值" autocomplete="off" autocapitalize="off" spellcheck="false">
<div class="actions"><button id="newKey" class="light">生成密钥</button><button id="reveal" class="ghost">显示</button></div>
<p class="sub">请安全备份。手机连接时需填同一密钥，重刷原设备请沿用该设备的密钥。</p>
<details><summary>从手机控制页导出的配置恢复</summary>
<label><strong>已有的 device.lua</strong><input id="import" type="file" accept=".lua"></label>
<p class="sub">只读取本版标准配置中的字段，不执行文件内容。远程版还需另选 CA。</p>
</details>
</div>
<div class="part">
<label class="check"><input type="checkbox" id="sht">已在工作台接好 SHT40 扩展探头</label>
</div>
</fieldset>
</section>
<aside>
<div class="board"><div><div class="version">A6  /  MOON A5 · REV 5</div><h2>Air8000A</h2><p>应用版本 {{VERSION}}</p></div><img alt="A5 主板顶面铜皮及焊盘示意" src="data:image/png;base64,{{BOARD}}"></div>
<div class="body">
<h2>Luatools 脚本</h2>
<dl>
<div><dt>设备目录</dt><dd id="count"></dd></div>
<div><dt>蜂窝通信</dt><dd id="network"></dd></div>
<div><dt>运动传感器</dt><dd id="sensor"></dd></div>
<div><dt>蜂鸣器</dt><dd>默认静音</dd></div>
</dl>
<button id="save" class="primary">下载烧录包 ZIP</button>
<button id="access" class="light" hidden>单独下载接收端配置</button>
<p id="status" role="status" aria-live="polite"></p>
<div class="part">
<h3>烧录前</h3>
<ol>
<li>解压到私有目录。ZIP 内有设备密钥，不要上传、公开或发给工厂。</li>
<li>在 Luatools 中选择与实物匹配的原厂 <b>.soc</b>，将 <b>LuaTools</b> 目录内全部文件加入脚本区根目录。</li>
<li>按夹具接线下载。除非已完成电气与佩戴验收，只在离体台架试验。</li>
</ol>
</div>
</div>
</aside>
</main>
<footer><span>仅在本机使用，内含未配置的应用源码。</span><a href="../index.html" rel="noopener">打开手机控制页 ↗</a></footer>
<script>
'use strict';
const $=id=>document.getElementById(id);
{{SHARED}}
const nativeFiles={{SOURCES}};
const schema=new RegExp({{SCHEMA}});

// 固定清单的压缩数据由 Python 从当前版无密钥应用源码生成。
// 两个本地文件只在内存中写入 ZIP。目录中没有文件路径输入。
function crc32(bytes){
 let x=0xffffffff;
 for(let b of bytes){
  x^=b;
  for(let i=0;i<8;i++)x=x&1?(0xedb88320^(x>>>1)):x>>>1;
 }
 return (x^0xffffffff)>>>0
}
function zip(device,ca){
 const from64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 const inputs=nativeFiles.map(([name,n,crc,raw])=>[name,n,crc,from64(raw),8]);
 function local(name,text){
  const body=utf.encode(text);
  inputs.push([name,body.length,crc32(body),body,0])
 }
 local('device.lua',device);
 if(ca)local('server_ca.crt',ca);
 const front=[],back=[];
 let offset=0,size=0;
 for(const [name,n,crc,body,method] of inputs){
  const filename=utf.encode('LuaTools/'+name);
  function buf(directory){
   const ar=new Uint8Array(directory?46:30),v=new DataView(ar.buffer);
   let pos=0;
   const u16=i=>{v.setUint16(pos,i,true);pos+=2};
   const u32=i=>{v.setUint32(pos,i,true);pos+=4};
   u32(directory?0x02014b50:0x04034b50);
   if(directory)u16(20);
   u16(20);u16(0x0800);u16(method);u16(0);u16(0x21);
   u32(crc);u32(body.length);u32(n);u16(filename.length);u16(0);
   if(directory){u16(0);u16(0);u16(0);u32(0);u32(offset)}
   return ar
  }
  front.push(buf(false),filename,body);back.push(buf(true),filename);
  offset+=30+filename.length+body.length;
  size+=46+filename.length
 }
 const end=new Uint8Array(22),v=new DataView(end.buffer);
 v.setUint32(0,0x06054b50,true);v.setUint16(8,inputs.length,true);v.setUint16(10,inputs.length,true);
 v.setUint32(12,size,true);v.setUint32(16,offset,true);
 return new Blob([...front,...back,end],{type:'application/zip'})
}
const mode=()=>document.querySelector('input[name="mode"]:checked').value;
let revision=0;
function info(message='',error=false){
 $('status').textContent=message;
 $('status').className=error?'err':''
}
function refresh(){
 revision++;
 const kind=mode(),remote=kind==='remote';
 $('cloud').hidden=!remote;
 $('access').hidden=!remote;
 $('hint').textContent=({
  ble:'关闭蜂窝，正常使用蓝牙、运动检测、卫星定位和本地围栏。',
  signal:'启用 SIM 卡注册与信号检测，不向服务器发送位置。',
  remote:'连接自备的 HTTPS 接收端，离开附近后按策略间歇上报。'
 })[kind];
 $('network').textContent=({ble:'关闭',signal:'只测信号',remote:'HTTPS 上报'})[kind];
 $('count').textContent='LuaTools · '+(nativeFiles.length+(remote?2:1))+' 个文件';
 $('sensor').textContent=$('sht').checked?'DA221 + SHT40':'DA221';
 info()
}
function mask(){$('key').type='password';$('reveal').textContent='显示'}
function protect(fn){
 return async()=>{try{await fn()}catch(e){info(e?.message||'未能生成文件，请检查输入。',true)}}
}
function parseEndpoint(str){
 const prev=$('endpoint').value;
 try{$('endpoint').value=str;return endpoint()}finally{$('endpoint').value=prev}
}
function replaceAllowed(){return !$('key').value||confirm('替换当前设备密钥？请先安全备份旧密钥。')}
$('form').oninput=refresh;
$('reveal').onclick=()=>{
 if($('key').type==='password'){$('key').type='text';$('reveal').textContent='隐藏'}
 else mask()
};
$('newKey').onclick=protect(()=>{
 checkCrypto();
 if(!replaceAllowed())return;
 mask();$('key').value=hex(newIV());refresh();info('请备份这把密钥，手机控制页需使用同一密钥。')
});
$('forget').onclick=()=>{
 for(let id of ['key','endpoint','ca','import'])$(id).value='';
 $('sht').checked=false;document.querySelector('input[value="ble"]').checked=true;
 mask();refresh();info('已清除本页输入，下载过的文件需单独保管。')
};
$('import').onchange=protect(async()=>{
 const file=$('import').files[0],rev=revision;
 if(!file)return;
 $('import').value='';
 if(file.size>2048)throw Error('配置过大，请选择 device.lua。');
 const match=schema.exec(await file.text());
 if(rev!==revision)return;
 if(!match)throw Error('请使用随包手机页导出的 device.lua。');
 const [,k,url,usb,beep,sht,radio]=match;
 if(usb!=='true'||beep!=='false'||(url&&radio==='true'))throw Error('台架或非标准配置请用 stage.py 单独核对。');
 const verified=url?parseEndpoint(url):'';
 if($('key').value!==k&&!replaceAllowed())return;
 const kind=verified?'remote':radio==='true'?'ble':'signal';
 document.querySelector('input[value="'+kind+'"]').checked=true;
 $('key').value=k;$('endpoint').value=verified;$('ca').value='';$('sht').checked=sht==='true';
 mask();refresh();info(verified?'已读取设备配置，请另选服务器 CA 证书。':'已读取设备配置。')
});
async function signingCA(){
 const f=$('ca').files[0];
 if(!f)throw Error('远程版需选择服务器 CA 证书。');
 if(f.size>65536)throw Error('证书应不超过 64 KiB。');
 const raw=await f.text();
 if(/[^\x09\x0a\x0d\x20-\x7e]/.test(raw)||raw.includes('PRIVATE KEY'))throw Error('只能选择公开 CA 的 PEM 证书，不可包含私钥。');
 const pem=raw.replace(/\r\n?/g,'\n').trim();
 const chunks=pem.split('-----END CERTIFICATE-----');
 const bad=()=>Error('需要完整的 PEM 证书或证书链。请用 stage.py 进行详细校验。');
 if(chunks.length<2||chunks.pop()!=='')throw bad();
 for(let chunk of chunks){
  const m=/^-----BEGIN CERTIFICATE-----\s+([a-zA-Z0-9+/=\s]+)$/.exec(chunk.trim());
  if(!m)throw bad();
  let bin;
  try{bin=atob(m[1])}catch{throw bad()}
  if(bin.length<128||bin.charCodeAt(0)!==48)throw bad()
 }
 return pem+'\n'
}
$('save').onclick=protect(async()=>{
 info();
 const rev=revision,k=keyText(),kind=mode(),uri=kind==='remote'?endpoint():'';
 const cfg=deviceConfig(k,uri,kind==='signal',$('sht').checked);
 const ca=uri?await signingCA():null;
 if(rev!==revision)return;
 download('Moon-A5-'+kind+'-PRIVATE.zip',zip(cfg,ca));
 info(uri?'脚本包已生成。接收端另存 access.json，证书这里只检查了封装格式。':'已生成设备脚本包。请确认已备份密钥。')
});
$('access').onclick=protect(async()=>{
 const rev=revision,k=keyText();
 if(mode()!=='remote')return;
 endpoint();
 const {upload,read}=await derive(k);
 if(rev!==revision)return;
 download('access.json',JSON.stringify({upload,read},null,2)+'\n');
 info('请把 access.json 保存在接收端的私有目录，不要加入 Luatools。')
});
refresh()
</script>
</body></html>
