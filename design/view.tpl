<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>喵迹 · A5 Moon 全弧机身</title>
<style>
*{box-sizing:border-box}body{background:#f9f9f6;color:#1b3533;font:15px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;margin:auto;max-width:1332px;padding:22px 4vw 36px}header,.line,.toolbar,nav,.slider,.actions,.metric{display:flex;align-items:center;gap:10px}header,.line,.metric{justify-content:space-between}
header{padding:4px 0 16px;border-bottom:1px solid #e0e5df}header b{font-size:21px;letter-spacing:1px}small,.quiet,dt{font-size:13px;color:#59716b}button,select,a{font:inherit;color:inherit;cursor:pointer}a{color:#106960;text-underline-offset:4px;font-size:14px}button,select{border:1px solid #cddad1;background:#fff;border-radius:10px;padding:7px 14px;white-space:nowrap}button[aria-pressed=true]{background:#124d46;color:white;border-color:#124d46}h1{font-size:32px;letter-spacing:-.7px;line-height:1.26;margin:0}h2{font-size:23px;margin:0 0 10px}p{margin:6px 0 16px}.line{margin:24px 0 17px}.line nav button{min-width:93px}.main{display:grid;grid-template-columns:minmax(0,1fr) 304px;gap:24px}.sheet{background:#eef1eb;border-radius:20px;overflow:hidden;position:relative}.toolbar{flex-wrap:wrap;position:relative;padding:13px 16px;gap:6px}.toolbar button{padding:5px 10px;font-size:14px;background:transparent;border-color:transparent}.toolbar button[aria-pressed=true]{background:#fff;color:#153f38;border-color:#dbe2da;box-shadow:0 1px 3px #2c4f3812}button:disabled,select:disabled{opacity:.45;cursor:default}canvas{display:block;width:100%;height:clamp(320px,45vh,630px);touch-action:none;cursor:grab}canvas:active{cursor:grabbing}.slider{padding:10px 18px 16px;justify-content:space-between}.slider input{flex:1;max-width:206px;min-width:60px;accent-color:#20594c}.toolbar button:focus-visible,*:focus-visible{outline:3px solid #e7a565;outline-offset:1px}aside{padding:15px 0 0}aside h2{font-size:22px}#measure{font-size:29px;font-weight:600;line-height:1.18}dl{margin:17px 0}.metric{border-top:1px solid #dfe5dd;padding:10px 0}dd{margin:0;font-variant-numeric:tabular-nums;font-weight:570}.actions{justify-content:space-between;margin:14px 0}#msg{position:absolute;left:0;right:0;top:40%;text-align:center;font-size:14px}.error{outline:1px solid #dbb7a2;background:#f8ebde;padding:14px;margin:14px auto}.compare{margin-top:32px;border-top:1px solid #dae2db;padding-top:26px}.comparison{display:grid;grid-template-columns:1.2fr 1fr 1fr;border-radius:14px;overflow:hidden;background:#eff2ed}.plate{padding:17px 16px 6px;font-variant-numeric:tabular-nums}.plate.selected{background:#dfeae2}.plate b{display:block;color:#12564d;font-size:17px}.plate svg{width:100%;display:block;margin-top:5px}.note{font-size:14px;color:#48655d;margin:12px 0}#spec{color:#12574d;font-weight:600}aside p{font-size:14px}#help{min-height:25px;margin:12px 0}.disclose{font-size:13px;color:#5a706a;max-width:800px}
@media(max-width:874px){body{padding:16px}.line{align-items:flex-start;flex-direction:column;margin:17px 0 13px}.line nav{width:100%}.line nav button{flex:1;min-width:0}.main{display:block}.comparison{grid-template-columns:1fr 1fr}h1{font-size:27px}aside{padding-top:12px}canvas{height:clamp(266px,41vh,455px)}.plate{padding:12px 9px 3px;font-size:13px}.toolbar{padding:9px;gap:4px;display:grid;grid-template-columns:repeat(4,1fr)}.toolbar button{padding:6px 1px}.toolbar:has(button:disabled){grid-template-columns:repeat(3,1fr)}.toolbar button:disabled{display:none}.slider{font-size:12px;gap:6px;padding:6px 12px 14px}.slider select{padding:6px}header small{display:none}}
.plate img{width:100%;aspect-ratio:1.53;object-fit:cover;border-radius:10px;margin-bottom:9px}.plate{display:block;padding:16px;text-decoration:none}.actions{flex-wrap:wrap;gap:12px}.slider{gap:7px}.plate:hover{background:#e3ece6}.toolbar{justify-content:flex-start}.plate svg{margin:0}.toolgroup{display:flex;gap:6px;flex-wrap:wrap}.note{max-width:950px}#help{padding-left:2px}a:hover{color:#082c29}
@media(max-width:690px){.comparison{grid-template-columns:1fr}.slider{padding:8px}.toolbar{padding:8px;gap:2px}.toolbar button{padding:5px 7px}h1{font-size:26px}.line .quiet{margin-top:6px}.slider select,.slider button{font-size:14px;padding:6px 9px}canvas{height:330px}}
</style>
<header><b>喵迹 <small>　MiaoTag A5</small></b><a href="Scale-100.pdf">打印 1∶1 纸样 ↗</a></header>
<div class="line"><h1>Moon 全弧机身</h1><div class="quiet">拖动旋转 · 滚轮缩放 · Home 复位</div></div>
<div class="main"><div><div class="sheet">
<nav class="toolbar" aria-label="装配视角" id="tools"><button>外观</button><button>侧面</button><button>打开上盖</button><button>分解</button><button>天线</button><button>背面</button><button>充电托</button><button>主板</button></nav>
<canvas aria-label="机身三维视图，可拖动或使用方向键旋转，Home 复位" tabindex="0"></canvas><div id="msg" role="status">正在装入本地模型…</div>
<div class="slider"><select id="band" aria-label="织带宽度"><option value="10">10 mm 织带</option><option value="12">12 mm 织带</option></select><label for="zoom">缩放</label><input id="zoom" type="range" value="100" min="62" max="230"><button id="reset">复位</button></div></div>
<p id="help" class="quiet" aria-live="polite"></p></div>
<aside><div id="spec"></div><h2 id="name"></h2><div id="measure"></div><small>最大径向凸出 · 按内周长 240 mm</small><dl id="metrics"></dl><p id="desc"></p><div class="actions"><a id="cad">装配 STEP ↗</a><a id="cat">佩戴效果 ↗</a></div></aside></div>
<section class="compare"><h2>从截面到佩戴</h2>
<div class="comparison">
<div class="plate selected"><b>长边投影 · 同一毫米标尺</b><svg id="profile" viewBox="-32 -58 64 32" aria-label="上盖、底壳、软托与颈部参考圆"></svg><span>内周 240 mm · 浅灰为颈部参考圆</span></div>
<a class="plate" href="../visuals/Compare.png"><img src="../visuals/Compare.png" alt="A4 Air 与 Moon 佩戴对比"><b>同角度佩戴 ↗</b>左边为 A4 Air，右边为 A5 Moon</a>
<a class="plate" href="../visuals/Inside.png"><img src="../visuals/Inside.png" alt="主板与电池错位排布"><b>装配细节 ↗</b>打开盖子看电池与三路天线</a></div>
<p class="note">从软托内面到最高点的径向距离比 A4 Air 少 5.90 mm。外包高度还包含内弧两端的落差。模型按公称尺寸生成，佩戴效果为比例示意，未经过活体试戴。</p>
<p class="disclose">估重含 10 mm 软托、SIM 和天线，不含项圈及充电托。续航假设每天静止 22 小时、活动 2 小时，使用已设置的家庭热点，可用电量按 80% 计算。省电模式在家中深处放宽检查间隔，远离时约 4.4 小时，均待样机测量。</p>
<div class="actions"><a href="Dock-fit.step">充电托 STEP ↗</a><a href="../hardware/Assembly.html">焊盘与装配 ↗</a><a href="../design/Budget.xlsx">成本和电量估算 ↗</a><a href="../index.html">手机控制页 ↗</a></div></section>
<script>
const el=id=>document.getElementById(id),canvas=document.querySelector('canvas'),sizes=SIZE_DATA,profiles=CURVE_DATA;
const tools=[...el('tools').children],band=el('band'),zoom=el('zoom');
let mode=0,yaw=-.31,tilt=.76,ready=false,last=null;
const angles=[[-.34,.78,34],[0,Math.PI/2,34],[-.16,.36,31],[.26,1.16,55],[-.08,.37,31],[Math.PI,Math.PI,31],[-.35,1.9,35],[-.04,Math.PI-.24,24]];
const views=[
 '全弧形上盖与底壳。猫纹浅凹 0.118 mm，颜色为示意。',
 '沿项圈的方向看，软托承托一段 1.2 mm 厚的参考织带。',
 '左侧主板倾斜 −12.56°，右侧电池倾斜 16.72°。两者都保持平直。',
 '分解仅展示结构，省略连接线。组装与开盖前要保护极短的同轴线。',
 '橙色为 4G，蓝色为蓝牙和 Wi-Fi，黄色为卫星天线。天线均内藏，未作整机天线测试。',
 '拆去软托后能看到两孔充电口和四个非对称扣柱。请取下设备后再充电。',
 '台架式充电托的分离位置。先拆下织带和软托。点下方按钮可查看压合姿态。',
 '31 × 26 mm 四层板。默认看背面，旋转可查看 Air8000A。器件按 48 个实装位号的空间包络显示。'];
const sizes5=sizes.Moon;
el('spec').textContent='A5  /  全弧版';
el('name').textContent='Air8000A';
el('measure').textContent=sizes5.max.toFixed(2)+' mm';
el('metrics').innerHTML=[['外包尺寸',sizes5.size.join(' × ')+' mm'],['估重 · 10 mm 软托',sizes5.g.toFixed(1)+' g'],['电池目标',sizes5.mAh+' mAh'],['日常估算',sizes5.hours+' h'],['省电估算',sizes5.eco+' h']].map(([k,v])=>'<div class="metric"><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
el('desc').textContent='将主板缩短 12 mm，电池转到侧面。上盖与底面沿颈部弯曲，三根天线不外露。';
el('cad').href='Moon-fit.step';el('cat').href='../visuals/Wear.png';
el('profile').innerHTML='<circle cx="0" cy="0" r="38.197" fill="#c3cfc6"/>'+Object.keys(profiles).map(k=>profiles[k].map(q=>'<path fill="'+({Shell:'#15574f',Cap:'#82b7a9',Grip:'#619b8b'})[k]+'" stroke="#345d51" stroke-width=".095" d="M'+q.map(p=>p[0]+','+(-p[1])).join('L')+'Z"/>').join('')).join('');
const seat=document.createElement('button');seat.textContent='压合';seat.hidden=true;seat.style.marginBottom='9px';
el('help').after(seat);let engaged=false;
seat.onclick=()=>{engaged=!engaged;seat.textContent=engaged?'分离':'压合';el('help').textContent=engaged?'压合姿态。弹针由 5.3 mm 压至 4.7 mm。台架需用非导电压带固定。':views[6];draw()};
function press(list,index){list.forEach((k,i)=>k.setAttribute('aria-pressed',i===index))}
function reset(i){
 mode=i;[yaw,tilt]=angles[i];zoom.value=100;press(tools,i);
 seat.hidden=i!==6;engaged=false;seat.textContent='压合';
 el('help').textContent=views[i];band.disabled=![0,1,3].includes(i);draw()
}
tools.forEach((b,i)=>b.onclick=()=>reset(i));
el('reset').onclick=()=>reset(mode);zoom.oninput=draw;band.onchange=draw;window.onresize=draw;
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);last=[e.clientX,e.clientY]};
canvas.onpointermove=e=>{if(canvas.hasPointerCapture(e.pointerId)&&last){yaw+=(e.clientX-last[0])*.012;tilt-=(e.clientY-last[1])*.012;last=[e.clientX,e.clientY];draw()}};
canvas.onkeydown=e=>{
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(e.key))return;
 e.preventDefault();if(e.key==='Home'){reset(mode);return}
 if(e.key==='ArrowLeft')yaw-=.12;if(e.key==='ArrowRight')yaw+=.12;if(e.key==='ArrowUp')tilt+=.12;if(e.key==='ArrowDown')tilt-=.12;draw()
};
canvas.onwheel=e=>{zoom.value=+zoom.value-e.deltaY*.12;draw();e.preventDefault()};
const pack=MESH_DATA;
const gl=canvas.getContext('webgl',{antialias:true,preserveDrawingBuffer:true});
let program;
function uniforms(k){return gl.getUniformLocation(program,k)}
async function init(){
 if(!gl||!window.DecompressionStream)throw Error('WebGL or GZIP unsupported')
 program=gl.createProgram();
 function shader(kind,src){
  let k=gl.createShader(kind);gl.shaderSource(k,src);gl.compileShader(k);
  if(!gl.getShaderParameter(k,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(k));
  gl.attachShader(program,k);
 }
 shader(gl.VERTEX_SHADER,'attribute vec3 pos,n; uniform vec2 size,angles; uniform float lift; varying vec3 N,P;vec3 rot(vec3 p){vec2 a=cos(angles),b=sin(angles);float y=p.x*b.x+p.y*a.x;return vec3(p.x*a.x-p.y*b.x,y*a.y+p.z*b.y,p.z*a.y-y*b.y);} void main(){P=pos/500.;N=rot(n/16000.);vec3 p=rot(P+vec3(0.,0.,lift));gl_Position=vec4(p.xy*size,-p.z*.013,1.);}');
 shader(gl.FRAGMENT_SHADER,'precision highp float;uniform vec3 color;uniform float mark; varying vec3 N,P;void main(){vec3 n=normalize(N);float a=dot(n,normalize(vec3(-.5,.7,.85)));float h=max(dot(n,normalize(vec3(-.3,.48,1.))),0.);vec3 mat=color;if(mark>0.&&abs(P.x)<7.7&&abs(P.y)<4.5){float r=mark>40.?length(vec2(P.x,P.z+45.)):P.z;if(abs(r-mark)<.05)mat=vec3(.12,.39,.32);} gl_FragColor=vec4(mat*(.69+.35*a)+vec3(.078*pow(h,26.)),1.);}');
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);gl.enable(gl.DEPTH_TEST);gl.clearColor(238/255,241/255,235/255,1);
 const bytes=atob(pack.bin),data=new Uint8Array(bytes.length);
 for(let i=0;i<data.length;i++)data[i]=bytes.charCodeAt(i)
 const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
 const buf=await new Response(stream).arrayBuffer();
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,buf,gl.STATIC_DRAW);
 ['pos','n'].forEach((k,j)=>{let i=gl.getAttribLocation(program,k);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.SHORT,false,12,6*j)});
 ready=true;el('msg').hidden=true;draw()
}
function draw(){
 if(!ready)return;
 const d=Math.min(devicePixelRatio,2),w=canvas.width=Math.round(canvas.clientWidth*d),h=canvas.height=Math.round(canvas.clientHeight*d);
 if(!w||!h)return
 gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const units=Math.min(w,h)*zoom.value/100/angles[mode][2];
 gl.uniform2f(uniforms('size'),units/w,units/h);gl.uniform2f(uniforms('angles'),yaw,tilt);

 const shown={...pack.models.Moon};
 if(band.value==='12')Object.assign(shown,pack.models.Belt12);
 if(mode===6)Object.assign(shown,pack.models.Dock);
 for(let [name,key] of Object.entries(shown)){
  if(mode>=2&&mode!==3&&['Belt','Grip'].includes(name))continue;
  if(mode===4&&['Pack','Cap','Lead1','Lead2','Lead3','Foam1','Foam2'].includes(name))continue;
  if(mode===2&&name==='Cap')continue;
  if(mode===3&&/^(RF|Lead)/.test(name))continue;
  if(mode===7&&/^(RF|Lead|Pack|Cap|Shell|Foam|PSA|GNSS|LTE|Radio24)/.test(name))continue;
  let [c,off,len]=pack.index[key];
  if(mode===4)c={LTE:[.95,.52,.16],Radio24:[.19,.48,.89],GNSS:[.91,.76,.26],RF3:[.95,.52,.16],RF4:[.19,.48,.89],RF5:[.91,.76,.26]}[name]||c;
  if(name==='Cap')c=[.62,.82,.72];
  gl.uniform1f(uniforms('mark'),name==='Cap'?52.562:0);
  let z=0;
  if(mode===3)z=name==='Grip'?-27:name==='Belt'?-22:name==='Shell'?-14:name==='Cap'?32:/^(LTE|Radio24)/.test(name)?16:/^GNSS/.test(name)?8:/^(Pack|Foam)/.test(name)?1.8:0;
  if(mode===6)z=engaged?4:/^(Tray|Sleeve|Spring|Pad)/.test(name)?-9:9;
  gl.uniform1f(uniforms('lift'),z);gl.uniform3fv(uniforms('color'),c);gl.drawArrays(gl.TRIANGLES,off/12,len/12)
 }
}
reset(0);
init().catch(e=>{el('msg').className='error';el('msg').textContent='此浏览器无法显示 3D。可查看下方轮廓或打开 STEP 文件。';console.error(e)})
</script></html>
