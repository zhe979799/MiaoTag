<!doctype html><html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>喵迹 A7 · 叠板结构与装配</title>
<style>
:root{--ink:#153e37;--dim:#516a64;--teal:#126b5c;--sand:#f3f4ee;--rule:#d5ded7;--paper:#fff;--clay:#a85330;--green:#e3f1e9}
*{box-sizing:border-box}body{margin:0;font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft Yahei",sans-serif;background:#f6f7f3;color:var(--ink);font-variant-numeric:tabular-nums}
h1,h2,h3,p,figure,dl,dd{margin:0}a{color:var(--teal);text-decoration:underline;text-decoration-color:#96b4a8;text-underline-offset:4px}
button,a,input{font:inherit;color:inherit}button,a{touch-action:manipulation}a:hover{color:#008262}
button{border:1px solid var(--rule);border-radius:9px;cursor:pointer;line-height:1.35;padding:8px 14px;font-size:14px;background:var(--paper);white-space:nowrap}
button:hover{background:var(--green)}button[aria-pressed=true],a.main{background:var(--ink);color:white;border-color:var(--ink)}
:focus-visible{outline:3px solid #c37a4f;outline-offset:3px}
header{background:white;border-bottom:1px solid var(--rule)}nav,main{width:min(1220px,calc(100% - 72px));margin:auto}
nav,.flex,.brand,.links,.tabbar,.toolbar,.settings,.preset,.section,.leg,.fact,.asidehead{display:flex;align-items:center}
nav,.flex,.toolbar,.section,.asidehead{justify-content:space-between}nav{height:64px}
.brand{font-size:19px;font-weight:650;gap:12px}.brand svg{width:40px}.brand span{color:#67807a;font-weight:450;font-size:15px;border-left:1px solid var(--rule);padding-left:14px}
.links{gap:25px;font-size:14px}.links a{text-decoration:none}.links .main{padding:7px 14px;border-radius:9px}
.intro{margin:30px 0 22px;gap:18px;align-items:end}h1{font-size:clamp(27px,2.4vw,36px);letter-spacing:-1px;line-height:1.28;margin-bottom:7px}p{color:var(--dim)}
.tag{display:inline-block;padding:4px 10px;border-radius:8px;color:#8d4c2b;background:#f6e9db;white-space:nowrap;font-size:13px}
.deck{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,29%);border:1px solid var(--rule);border-radius:19px;background:white;overflow:hidden}
.viewer{min-width:0;background:radial-gradient(ellipse at 51% 34%,#fbfcf9,#e6ece6);position:relative;display:flex;flex-direction:column}
.tabbar{padding:14px 17px 0;gap:5px;max-width:100%;flex-wrap:wrap}
.tabbar button{padding:7px 13px;border:1px solid transparent;background:transparent}
.tabbar button[aria-pressed=true]{color:var(--ink);background:white;border-color:#d2ddd4;box-shadow:0 1px 3px #1d3e3510;font-weight:600}
.tabbar button:hover{background:#fff9}
#stage{position:relative;height:clamp(400px,53vh,610px);min-height:0;flex:1 1 auto}
canvas{display:block;width:100%;touch-action:none}#scene{height:100%;position:absolute;inset:0;cursor:grab}#scene:active{cursor:grabbing}
#shadow{position:absolute;bottom:5%;left:50%;transform:translateX(-50%);width:44%;height:9%;background:radial-gradient(ellipse at center,#203e372f,transparent 70%);filter:blur(6px)}
#still{position:absolute;width:100%;height:100%;inset:0;object-fit:contain}
#help{font-size:12px;position:absolute;left:21px;bottom:14px;color:#556d67;pointer-events:none}
.viewtools{position:absolute;display:flex;flex-direction:column;right:18px;top:16px;gap:5px}.viewtools button{background:#fffffff0;min-width:36px;height:36px;padding:0 7px;font-size:20px}
.viewtools button:last-child{font-size:18px}
.toolbar{background:#fff;border-top:1px solid var(--rule);padding:13px 19px;min-height:68px;gap:16px;flex-wrap:wrap}.toolbar output{min-width:42px}
input[type=range]{min-width:68px;max-width:280px;accent-color:var(--teal);flex:1;cursor:pointer}
.settings{gap:12px;flex:1;font-size:14px;white-space:nowrap}.preset{gap:6px;flex-wrap:wrap}.preset button{padding:6px 11px;font-size:13px}
aside{border-left:1px solid var(--rule);padding:25px 26px 22px;display:flex;flex-direction:column}
.asidehead{gap:8px;margin-bottom:10px}h2{font-size:22px;line-height:1.37}h3{font-size:17px;line-height:1.45}
#desc{min-height:4.8em;font-size:14px}
#legend{margin:14px 0 18px;flex:1}
.fact{border-top:1px solid #e3e9e4;gap:13px;padding:13px 0 12px;align-items:baseline;justify-content:space-between;font-size:14px}
.fact dt{display:flex;align-items:center;gap:8px;white-space:nowrap}i{display:inline-block;width:10px;height:10px;border-radius:3px;background:var(--chip);flex-shrink:0}
.fact dd{font-weight:550;text-align:right}
.note{background:#f4f6f2;border-radius:12px;padding:14px 15px;font-size:13px;line-height:1.7;color:#4b655e}.note b{display:block;color:var(--ink);margin-bottom:4px;font-size:14px}
.section{margin:42px 0 15px;gap:18px}.section p,.small,figcaption{font-size:14px;color:var(--dim)}.section p{text-align:right}
.card,.metrics{background:white;border:1px solid var(--rule);border-radius:16px;overflow:hidden}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);margin-top:15px}.metrics>div{padding:18px 23px}.metrics>div+div{border-left:1px solid var(--rule)}
.metrics b{display:block;font-size:24px;line-height:1.62;font-weight:630;letter-spacing:-.4px}.metrics span,.metrics p{font-size:13px}.metrics span{color:var(--dim)}
.cut{padding:20px 24px 18px}.cut .settings{max-width:480px}.cut .settings input{max-width:none}.cut .flex{gap:16px}.cut output{min-width:69px;text-align:right}
#slice{height:280px;margin:8px 0 2px;cursor:ew-resize}.leg{gap:15px;flex-wrap:wrap;font-size:13px;color:var(--dim)}.leg span{display:flex;align-items:center;gap:6px}
.gallery{display:grid;grid-template-columns:1fr 1fr;gap:16px}.gallery img{width:100%;height:auto;display:block;aspect-ratio:1.55;object-fit:cover}
figcaption{background:white;padding:16px 21px 20px}figcaption strong{color:var(--ink);display:block;font-size:17px;margin-bottom:5px;font-weight:600}
.wear img{aspect-ratio:1.21;object-fit:contain;background:#ddd8ce}.entries{display:grid;grid-template-columns:1fr 1fr 1fr;gap:15px}.entries .card{padding:22px}.entries a{display:block;padding:8px 0;font-size:14px;color:var(--teal)}
.entries h3{margin-bottom:11px}.end{border-top:1px solid var(--rule);margin:35px 0 45px;padding:21px 0;max-width:95ch}
[hidden]{display:none!important}
@media(max-width:1010px){nav,main{width:calc(100% - 40px)}.tabbar button{padding:6px 9px}.tabbar{gap:4px}aside{padding:20px}.metrics>div{padding:16px}.metrics b{font-size:21px}.cut .flex{flex-wrap:wrap}.cut .settings{min-width:260px}.toolbar{padding:12px 14px;gap:9px}#help{font-size:11px}}
@media(max-width:800px){.deck{grid-template-columns:1fr}aside{border-left:none;border-top:1px solid var(--rule)}#desc{min-height:0}.fact{padding:9px 0}#legend{display:grid;grid-template-columns:1fr 1fr;column-gap:22px;margin-bottom:8px}.brand span,.links .extra{display:none}.metrics{grid-template-columns:1fr 1fr}.metrics>div:nth-child(3){border-left:none}.metrics>div:nth-child(n+3){border-top:1px solid var(--rule)}.entries{grid-template-columns:1fr 1fr}.entries .card:last-child{grid-column:1/-1}.intro .tag{display:none}.section{margin-top:32px}.links{gap:16px}.cut{padding:17px}.cut .settings{flex:1 1 100%;max-width:none}.card img{aspect-ratio:1.4}}
@media(max-width:570px){nav,main{width:calc(100% - 26px)}nav{height:56px}.brand{font-size:17px;gap:7px}.brand svg{width:32px}.links{font-size:13px;gap:13px}.links .main{padding:6px 10px}.intro{margin:22px 1px 16px}.intro p{font-size:14px}.deck{border-radius:14px}.tabbar{display:grid;grid-template-columns:repeat(3,1fr);gap:3px;padding:10px 10px 0}.tabbar button{font-size:13px}.viewtools{top:16px;right:10px}.viewtools button{min-width:32px;height:32px}.toolbar .settings{flex:1 1 100%}.toolbar .preset{width:100%}.toolbar button{flex:1}.settings input{max-width:none}#stage{height:clamp(345px,45svh,455px)}#help{left:13px;bottom:7px}.metrics>div{padding:13px 12px}.metrics p{font-size:12px}.metrics b{font-size:20px}.section{display:block;margin-top:28px}h2{font-size:20px}.section p{text-align:left;margin-top:5px}.entries,.gallery,#legend{grid-template-columns:1fr}#legend{margin-top:13px}.fact{padding:8px 0}aside{padding:18px}.gallery{gap:12px}.gallery img{aspect-ratio:auto}.cut{padding:14px}.cut label,.cut output{font-size:13px}.cut .preset{display:grid;grid-template-columns:1fr 1fr;width:100%}.leg{gap:8px 13px}.leg span{font-size:12px}#slice{height:300px}.entries .card{padding:18px}.end{font-size:13px}}
</style></head>
<body><header><nav><div class="brand"><svg viewBox="0 0 53 34" aria-hidden="true"><path fill="#176651" d="M2 6Q1 1 5 3L14 8Q19 7 24 8L31 3Q35 1 35 6V18Q35 30 18 30T2 18Z"/><path d="M9 16q3 4 6 0m7 0q3 4 6 0" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/><path fill="#176651" d="M40 9Q37 3 44 3C59 7 52 33 27 32Q47 23 40 9"/></svg>喵迹 A7 <span>结构预览</span></div><div class="links"><a class="extra" href="#cross">剖面</a><a href="#files">工程文件</a><a class="main" href="index.html">手机控制页 ↗</a></div></nav></header>
<main>
<div class="flex intro"><div><h1>两块平板叠放的猫用定位器</h1><p>Air8000A 在底层，充电板和电池并排在上层。用普通 USB-C 线充电。</p></div><span class="tag">工程样机 · 待实测</span></div>
<div class="deck">
<div class="viewer">
<div class="tabbar" id="modes" role="group" aria-label="结构视图">
<button data-mode="explode" aria-pressed="true">拆解</button><button data-mode="pcb">双板</button><button data-mode="wire">内部走线</button><button data-mode="case">整机</button><button data-mode="strap">穿带</button><button data-mode="usb">充电</button></div>
<div id="stage"><div id="shadow"></div><canvas id="scene" tabindex="0" aria-label="可旋转的叠板结构，拖动旋转或用方向键调整，按加减键缩放"></canvas><img id="still" src="visuals/Exploded.png" alt="叠板拆解图"><div id="viewtools" class="viewtools"><button id="plus" aria-label="放大">+</button><button id="minus" aria-label="缩小">−</button><button id="home" aria-label="复位视角">↺</button></div><div id="help" role="status">正在打开本地 STEP 网格…</div></div>
<div class="toolbar" id="tools"><div class="settings"><label for="split">分解距离</label><input id="split" type="range" min="0" max="100" value="92"><output for="split" id="splitVal">92%</output></div>
<div class="preset" id="angles"><button data-view="a">斜视</button><button data-view="f">正面</button><button data-view="s">侧面</button><button data-view="t">俯视</button><button data-view="b">底面</button></div></div>
</div>
<aside><div class="asidehead"><h2 id="topic">双层叠放</h2><span class="small" id="seq">01 / 06</span></div><p id="desc"></p><dl id="legend"></dl><div class="note"><b id="nTitle"></b><div id="note"></div></div></aside>
</div>
<div class="metrics">
<div><span>沿带 × 跨带 · mm</span><b>35.47 × 34.26</b><p>两块板在平面上重叠</p></div>
<div><span>机身厚度</span><b>16.42 mm</b><p>含两道穿带桥 19.03 mm</p></div>
<div><span>估计佩戴重量</span><b>约 19.6 g</b><p>计入电池和 SIM，不含项圈</p></div>
<div><span>215 mAh · 估计续航</span><b>约 40–52 h</b><p>持续快速寻找约 4 小时</p></div>
</div>
<div class="section" id="cross"><h2>沿机身切开看</h2><p>下方贴颈，上方朝外。剖面来自同一套装配模型。</p></div>
<div class="card cut">
<div class="flex"><div class="settings"><label for="station" id="axisLabel">剖切位置 X</label><input type="range" id="station" min="-1.95" max="33.45" value="22.95" step=".05"><output id="read" for="station">22.95 mm</output></div><div id="stations" class="preset">
<button data-x="22.95">USB-C</button><button data-x="8.25">卫星天线</button><button data-y="9.4">连接铜柱</button><button data-y="19.5">模组与电池</button></div></div>
<canvas id="slice" aria-label="CAD 实体纵剖与横剖"></canvas>
<div class="leg"><span><i style="--chip:#176459"></i>核心板</span><span><i style="--chip:#378fc5"></i>电源板</span><span><i style="--chip:#d59034"></i>电池包</span><span><i style="--chip:#53978c"></i>天线</span><span><i style="--chip:#7d846f"></i>支架</span><span><i style="--chip:#b54d2f"></i>板间铜线</span><span><i style="--chip:#657779"></i>器件</span></div></div>
<div class="section"><h2>佩戴与充电</h2><p>模型渲染 · 10 mm 参考织带，未标注防水等级</p></div>
<div class="gallery">
<figure class="card wear"><a href="visuals/Wear.png"><img loading="lazy" src="visuals/Wear.png" alt="参考成猫正面佩戴比例模型"></a><figcaption><strong>成猫比例示意</strong>模型使用 240 mm 内周参考项圈。猫身与整机按相同毫米坐标渲染，未按个体颈围或毛量修正。</figcaption></figure>
<figure class="card wear"><a href="visuals/Profile.png"><img loading="lazy" src="visuals/Profile.png" alt="侧面机身突出高度"></a><figcaption><strong>侧面突出程度</strong>与 A6 Mini 相比，机身总厚度减少 3.01 mm，同一参考颈围的最远突出减少约 0.58 mm。</figcaption></figure>
<figure class="card"><a href="visuals/Belt.png"><img loading="lazy" src="visuals/Belt.png" alt="织带穿过机身背后的两个桥"></a><figcaption><strong>把织带穿过两道圆角桥</strong>按 240 mm 内周、1 mm 厚织带，离颈最远处估算 19.68 mm。选带安全脱扣的项圈，先做无源台架试装。</figcaption></figure>
<figure class="card"><a href="visuals/Charging.png"><img loading="lazy" src="visuals/Charging.png" alt="普通 USB-C 插头与靠近机身边缘的充电口"></a><figcaption><strong>从前缘插入 USB-C</strong>摘下、干燥后再充。只接 5 V 供电，充电期间定位负载停机。核心板烧录仍使用测试触点。</figcaption></figure>
</div>
<div class="section" id="files"><h2>工程文件</h2><p>将整包解压后打开此页，保留子目录。</p></div>
<div class="entries">
<div class="card"><h3>电路与贴片</h3><a href="hardware/System.pdf">整机接线和两板原理图 ↗</a><a href="EDA/MiaoTag-A7-Core/MiaoTag-A7-Core.eprj3">嘉立创 EDA · 核心板</a><a href="EDA/MiaoTag-A7-Power/MiaoTag-A7-Power.eprj3">嘉立创 EDA · 电源板</a><a href="hardware/README.md">BOM、板厂与装配要求</a></div>
<div class="card"><h3>结构与试装</h3><a href="case/A7-assembly.step">完整装配 STEP</a><a href="case/A7-pcb-stack.step">双板 STEP</a><a href="design/Scale.pdf">1∶1 纸样与装配图 ↗</a><a href="case/README.md">外壳与无源量块</a></div>
<div class="card"><h3>程序与核算</h3><a href="firmware/Prepare.html">固件打包工具 ↗</a><a href="fixture/Setup.pdf">下载探针接线 ↗</a><a href="design/Budget.xlsx">成本、压降与续航表</a><a href="design/Budget.pdf">查看预算 PDF ↗</a></div></div>
<p class="end small">A7 为待打样的工程设计。几何检查按标称尺寸及电池厚度上限进行。电池放电能力、充电温升、天线、密封和脱扣安全仍需实物验证。页面可以离线运行，不会连接定位器或上传位置。</p>
</main>
<script id="parts" type="application/json">@MESH@</script>
<script>
'use strict';
const $=id=>document.getElementById(id);
const model=JSON.parse($('parts').textContent), entities=Object.entries(model.parts), boardMap=@ASSIGN@, images=@TEXTURES@;
const views={
explode:['双层叠放','电源板占核心板投影的约 48%。其余位置留给电池，避免多叠一整层。','装入顺序','先装两板和线束，插座朝前入壳，最后下压上盖。分解图将零件拉开，并隐藏柔性线束。','Exploded', [['上盖','0.86 mm 壁厚','#dacaa2'],['电池包','215 mAh 目标','#d59034'],['电源板','31 × 12.6 mm','#378fc5'],['两件支架','净距 4.12 mm','#889380'],['核心板','31 × 26 mm','#176459']]],
pcb:['两块双面贴片板','核心板的模组朝颈，电源板的充电口朝外。两板用两根铜线直焊，支架承担插拔载荷。','跨板只走供电','J7 接 J8，同号脚相接。1 脚接 VBAT，2 脚接 GND。先验证板间极性，再连接带保护的电池包。','Boards',[['核心板','4 层铜 · 0.8 mm','#176459'],['电源板','2 层铜 · 0.8 mm','#378fc5'],['贴片件','32 + 21 件','#687676'],['铜线中心距','1.60 mm','#b54d2f'],['铜线直径','0.40 mm','#b54d2f']]],
wire:['天线和电池走线','隐藏上盖与外壳，显示三根微同轴和电池包三线。天线位置为安装空间，具体型号及匹配仍待调试。','天线都在壳内','无需为天线开孔。北斗与 GPS 用有源天线。2.4 GHz 由蓝牙与 Wi-Fi 共用，LTE 沿后壁转弯。','Inside',[['J3 · LTE','后侧 36.8 mm','#c96f34'],['J4 · 2.4 GHz','侧壁 16.2 mm','#42a591'],['J5 · 北斗','10 × 10 mm','#d7b677'],['J1 · 电池','正 / 负 / NTC','#aa5738']]],
case:['圆角方形外壳','两块 PCB 都是普通平板，弧度留在外壳圆角和穿带桥。上盖与底壳对位后粘接。','相比 A6 Mini','含穿带结构总厚减少 3.01 mm，沿带增长 0.91 mm，跨带缩小 1.61 mm。外接长方体体积减少约 15%。','Hero',[['沿项圈方向','35.47 mm','#126b5c'],['跨项圈方向','34.26 mm','#126b5c'],['主体厚','16.42 mm','#d59034'],['含穿带桥','19.03 mm','#176459']]],
strap:['从背面穿带','两道桥直接做在底壳上，戴上时顺着项圈方向穿带。背部没有独立充电座或外露金属触点。','实际贴颈差别','240 mm 内周的模型中，离颈最远处较 A6 Mini 约少 0.58 mm。织带厚度、毛量与松紧都会改变实物效果。','Belt',[['建议先试','10 或 12 mm 织带','#b0754e'],['织带厚度','1.0 mm 参考','#b0754e'],['穿带口','13.2 × 1.68 mm','#176459'],['两桥中心距','8.0 mm','#176459']]],
usb:['直接插线充电','电源板上的六脚 USB-C 插座穿过前壳。两面都可插入，只用 5 V，不协商高压快充。','样机操作','取下后在干燥环境充电。没有防水等级。图中插头只用于尺寸核对，插座位置公差仍需样件实测。','Charging',[['插座','J201 · 6P','#657779'],['开口','9.52 × 3.76 mm','#176459'],['插头模拟外形','13.6 × 7.6 mm','#b1bdae'],['充电电流','约 120–130 mA','#d59034']]]};
const group=n=>/^(Plug|Strain|Cable)/.test(n)?'usb':n==='Lid'?'lid':n==='Base'?'base':n==='Belt'?'belt':/^(Frame|Block|Post|Film)/.test(n)?'support':/^(Pack|Guard)/.test(n)?'pack':/^(GNSS|Backing)/.test(n)?'sat':/^(LTE|Radio24|Lte)/.test(n)?'aerial':/^(Lead|RF|Rail)/.test(n)?'wire':(boardMap[n]==='Power'||/^(Power|Tongue|Tab|Pin|Joint|BatteryTin)/.test(n))?'power':'core';
let mode='explode',az=.50,el=.36,zoom=1,explode=.92,gl,data,program,drawPending=false,live=false,axis=0,cutValue=22.95;
const poses={explode:[.53,.34,.92],case:[.66,.62,0],pcb:[.47,.47,.60],strap:[.70,-.72,0],wire:[.86,.91,0],usb:[.54,.51,0]};
const special={Pack:[.88,.57,.20],Power:[.11,.43,.63],Core:[.05,.38,.34],LTE:[.82,.42,.16],GNSS:[.92,.79,.57],Post1:[.85,.38,.21],Post2:[.65,.68,.68],Frame:[.66,.74,.61]};
const rows=entities.map(([name,[rgb,off,bytes]])=>({name,g:group(name),rgb:special[name]||rgb,first:off/12,count:bytes/12}));
const vert=`#version 300 es
layout(location=0) in vec3 v;
layout(location=1) in vec3 n;
uniform vec3 X,Y,Z,C;
uniform vec2 scale;
uniform float dz;
out vec3 normal,at;
void main(){
 at=v/480.;
 vec3 q=at+vec3(0.,0.,dz)-C;
 gl_Position=vec4(dot(q,X)*scale.x,dot(q,Y)*scale.y,-dot(q,Z)/126.,1.);
 normal=normalize(n);
}`;
const frag=`#version 300 es
precision highp float;
uniform vec3 color,X,Y,Z;
uniform int obj;
uniform sampler2D T0,T1,T2,T3;
in vec3 normal,at;
out vec4 rgba;
void main(){
 vec3 c=color;vec3 a=normalize(normal);
 if(obj==1&&abs(at.x-15.745)<8.&&abs(at.y-16.01)<4.5&&abs(at.z-12.58)<.003&&a.z>.95)c=vec3(.095,.41,.36);
 if((obj==2||obj==3)&&abs(a.z)>.94){
   bool core=obj==2;bool bottom=core?(a.z>0.):(a.z<0.);
   vec2 uv=vec2(at.x/31.,core?(at.y/26.):(1.-at.y/12.6));
   if(bottom)uv.x=1.-uv.x;
   vec3 tx=core?(bottom?texture(T1,uv).rgb:texture(T0,uv).rgb):(bottom?texture(T3,uv).rgb:texture(T2,uv).rgb);
   c=tx;
   if(!core&&tx.r<.2)c=mix(tx,vec3(.10,.40,.56),.52);
 }
 vec3 light=normalize(-.46*X+.83*Y+.52*Z);
 float s=.63+.32*max(dot(a,light),0.)+.11*max(dot(a,Z),0.)+.12*max(a.z,0.);
 float gloss=pow(max(dot(a,normalize(light+Z)),0.),27.);
 float rim=pow(max(1.-abs(dot(a,Z)),.0),3.);
 vec3 lit=c*s+vec3(.096*gloss+.041*rim);
 rgba=vec4(lit,1.);
}`;
const U={};
function shader(type,code){
 const sh=gl.createShader(type);gl.shaderSource(sh,code);gl.compileShader(sh);
 if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(sh));
 gl.attachShader(program,sh);
}
async function startGL(){
 gl=$('scene').getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true});
 if(!gl)throw new Error('WebGL2');
 program=gl.createProgram();shader(gl.VERTEX_SHADER,vert);shader(gl.FRAGMENT_SHADER,frag);gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));gl.useProgram(program);
 for(const name of 'X Y Z C scale dz color obj T0 T1 T2 T3'.split(' '))U[name]=gl.getUniformLocation(program,name);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
 for(let i=0;i<2;i++){gl.vertexAttribPointer(i,3,gl.SHORT,false,12,i*6);gl.enableVertexAttribArray(i);}
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(0,0,0,0);
 await Promise.all(images.map(async(src,k)=>{
  const im=new Image();im.src=src;await im.decode();
  gl.activeTexture(gl.TEXTURE0+k);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.generateMipmap(gl.TEXTURE_2D);gl.uniform1i(U['T'+k],k);
 }));
 live=true;$('still').hidden=true;$('help').textContent='拖动旋转 · 双指或滚轮缩放';
}
function displacement(r){
 const n=r.name,g=r.g;
 if(mode==='usb')return g==='belt'?null:0;
 if(mode==='strap')return g==='usb'?null:0;
 if(g==='belt'||g==='usb')return null;
 if(mode==='wire')return ['base','lid'].includes(g)?null:0;
 if(mode==='pcb'&&!['power','core','support'].includes(g))return null;
 if(explode>.01&&(/^(Film|PackBond|RailBond|Guard|LteBond|BatteryTin|CoreTin|ReturnTin)/.test(n)||g==='wire'))return null;
 return explode*({base:-12,lid:30,pack:14,sat:13,power:13,core:0,aerial:1,support:6.5}[g]||0);
}
function resize(canvas){
 const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(2,window.devicePixelRatio||1);
 if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)}
 return [w,h,d];
}
function render(){
 drawPending=false;if(!live)return;
 const canvas=$('scene');const [w,h]=resize(canvas);if(!w||!h)return;
 gl.viewport(0,0,canvas.width,canvas.height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el),X=[ca,sa,0],Y=[-se*sa,se*ca,ce],Z=[sa*ce,-ca*ce,se];
 gl.uniform3fv(U.X,X);gl.uniform3fv(U.Y,Y);gl.uniform3fv(U.Z,Z);
 const thick=mode==='pcb'?12.4+13*explode:19.03+42*explode;
 const spanX=mode==='strap'?50:36,spanY=mode==='usb'?77:35;
 const dims=[spanX,spanY,thick];
 const width=dims.reduce((v,z,i)=>v+z*Math.abs(X[i]),0),height=dims.reduce((v,z,i)=>v+z*Math.abs(Y[i]),0);
 const scale=Math.min((w-30)/width,(h-42)/height)*zoom;
 gl.uniform3f(U.C,15.745,mode==='usb'?-3.9:16,mode==='pcb'?3.4+6.5*explode:3.2+9*explode);
 gl.uniform2f(U.scale,scale*2/w,scale*2/h);
 $('shadow').hidden=el<.06||mode==='pcb'||mode==='wire'||zoom>1.1;
 for(const r of rows){
  let dz=displacement(r);if(dz===null)continue;
  gl.uniform1f(U.dz,dz);gl.uniform3fv(U.color,r.rgb);
  gl.uniform1i(U.obj,r.name==='Lid'?1:r.name==='Core'?2:r.name==='Power'?3:0);
  gl.drawArrays(gl.TRIANGLES,r.first,r.count);
 }
}
function schedule(){if(live&&!drawPending){drawPending=true;requestAnimationFrame(render)}}
function selected(id,key,v){$(id).querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[key]===v)))}
function caption(){
 const [title,desc,sub,note,img,lines]=views[mode];$('topic').textContent=title;$('desc').textContent=desc;$('nTitle').textContent=sub;$('note').textContent=note;
 $('seq').textContent='0'+(Object.keys(views).indexOf(mode)+1)+' / 06';
 $('legend').innerHTML=lines.map(([a,b,col])=>'<div class="fact"><dt><i style="--chip:'+col+'"></i>'+a+'</dt><dd>'+b+'</dd></div>').join('');
 selected('modes','mode',mode);$('split').disabled=!['explode','pcb','case'].includes(mode);
 $('split').parentNode.hidden=$('split').disabled;
 if(!live){$('still').src='visuals/'+img+'.png';$('still').alt=title}
}
function zoomTo(v){zoom=Math.min(3.7,Math.max(.48,v));schedule()}
function change(m){
 mode=m;[az,el,explode]=poses[m];zoom=1;
 $('split').value=Math.round(explode*100);$('splitVal').textContent=$('split').value+'%';
 selected('angles','view','a');caption();schedule();
}
$('modes').onclick=e=>{if(e.target.dataset.mode)change(e.target.dataset.mode)};
$('split').oninput=e=>{
 explode=Number(e.target.value)/100;$('splitVal').textContent=e.target.value+'%';
 if(mode!=='pcb'){mode=explode>.01?'explode':'case';caption()}
 schedule();
};
function pose(v){
 [az,el]=({a:poses[mode],f:[0,0],s:[Math.PI/2,0],t:[0,Math.PI/2],b:[0,-Math.PI/2]})[v];
 zoom=1;selected('angles','view',v);schedule();
}
$('angles').onclick=e=>{if(e.target.dataset.view)pose(e.target.dataset.view)};
$('plus').onclick=()=>zoomTo(zoom*1.16);$('minus').onclick=()=>zoomTo(zoom/1.16);$('home').onclick=()=>change(mode);
const scene=$('scene'),pts=new Map();
function orbit(x,y){az+=x;el=Math.max(-Math.PI/2,Math.min(Math.PI/2,el+y));selected('angles','view','');schedule()}
const distance=()=>{const [a,b]=pts.values();return Math.hypot(b[0]-a[0],b[1]-a[1])};
scene.onpointerdown=e=>{scene.setPointerCapture(e.pointerId);pts.set(e.pointerId,[e.clientX,e.clientY])};
scene.onpointermove=e=>{
 if(!pts.has(e.pointerId))return;
 const [x,y]=pts.get(e.pointerId),d=pts.size===2?distance():0;
 pts.set(e.pointerId,[e.clientX,e.clientY]);
 if(d)zoomTo(zoom*distance()/d);else if(pts.size===1)orbit((x-e.clientX)*.009,(e.clientY-y)*.009);
};
scene.onpointerup=scene.onpointercancel=scene.onlostpointercapture=e=>pts.delete(e.pointerId);
scene.addEventListener('wheel',e=>{e.preventDefault();zoomTo(zoom*Math.exp(-e.deltaY*.0014))},{passive:false});
scene.onkeydown=e=>{
 const delta={ArrowUp:[0,.12],ArrowDown:[0,-.12],ArrowLeft:[-.12,0],ArrowRight:[.12,0]}[e.key];
 if(delta){e.preventDefault();orbit(...delta)}
 if(e.key==='+'||e.key==='=')zoomTo(zoom*1.12);
 if(e.key==='-')zoomTo(zoom/1.12);
 if(e.key==='Home'){e.preventDefault();change(mode)}
};
const slice=$('slice'),station=$('station');
const paint={base:'#89b7ac',lid:'#e7ddbd',pack:'#d59034',core:'#176459',power:'#378fc5',support:'#7d846f',aerial:'#53978c',sat:'#53978c',wire:'#c36445'};
function sliceColor(r){
 const n=r.name;
 if(n.startsWith('Post'))return '#b54d2f';
 if(n==='U1')return '#809596';
 if(['core','power'].includes(r.g)&&n!=='Core'&&n!=='Power')return '#657779';
 if(n==='Guard'||n.startsWith('PackBond'))return '#b5b093';
 return paint[r.g]||'#899b91';
}
let sliceReq=false;
function drawCut(){
 sliceReq=false;if(!data)return;
 const [w,h,d]=resize(slice),ctx=slice.getContext('2d'),W=axis?35.47:34.26,L=axis?-1.99:-1.12;
 ctx.setTransform(d,0,0,d,0,0);ctx.clearRect(0,0,w,h);
 const s=Math.min((w-42)/W,(h-64)/19.03),left=(w-W*s)/2,top=(h-19.03*s)/2,base=top+12.70*s;
 const x=u=>left+(u-L)*s,y=z=>base-z*s;
 const plane=cutValue*480+.019;
 ctx.lineJoin='round';
 for(const r of rows){
  if(['usb','belt'].includes(r.g))continue;
  // 所有截线均来自 STEP 回读的定向三角网格。略偏离量化平面，避开共面三角形。
  const seg=[],lookup=new Map();
  const key=p=>Math.round(p[0]*1e5)+','+Math.round(p[1]*1e5);
  for(let j=r.first*6;j<(r.first+r.count)*6;j+=18){
   const m0=data[j+axis]-plane,m1=data[j+6+axis]-plane,m2=data[j+12+axis]-plane;
   if((m0>0)===(m1>0)&&(m0>0)===(m2>0))continue;
   const pts=[];
   for(let a=0;a<3;a++){
    const i=j+a*6,k=j+(a+1)%3*6,m=data[i+axis]-plane,p=data[k+axis]-plane;
    if((m>0)===(p>0))continue;
    const f=m/(m-p);
    const at=n=>(data[i+n]+(data[k+n]-data[i+n])*f)/480;
    pts.push([at(1-axis),at(2)]);
   }
   if(pts.length!==2)continue;
   for(const pt of pts){
    const name=key(pt);
    if(!lookup.has(name))lookup.set(name,[]);
    lookup.get(name).push(seg.length);
   }
   seg.push(pts);
  }
  if(!seg.length)continue;
  ctx.beginPath();
  for(let a=0;a<seg.length;a++){
   if(!seg[a])continue;
   const start=seg[a][0];ctx.moveTo(x(start[0]),y(start[1]));
   let p=seg[a][1];seg[a]=null;
   for(let i=0;i<=seg.length;i++){
    ctx.lineTo(x(p[0]),y(p[1]));
    const k=key(p);if(k===key(start))break;
    const b=lookup.get(k).find(q=>seg[q]);if(b===undefined)break;
    p=seg[b][key(seg[b][0])===k?1:0];seg[b]=null;
   }
   ctx.closePath();
  }
  ctx.fillStyle=sliceColor(r);ctx.fill('evenodd');
  ctx.strokeStyle='rgba(34,65,61,.65)';ctx.lineWidth=.58;ctx.stroke();
 }
 ctx.fillStyle='#516a64';ctx.font='12px -apple-system,BlinkMacSystemFont,sans-serif';
 ctx.textAlign='center';ctx.fillText('朝外',w/2,top-12);
 ctx.fillText('贴颈',w/2,top+19.03*s+21);
 ctx.textAlign='left';ctx.fillText(axis?'左端':'充电口侧',left,top+19.03*s+21);
 ctx.textAlign='right';ctx.fillText(axis?'右端':'后壁',w-left,top+19.03*s+21);
 if(w>610){
  const tx=left-23;ctx.strokeStyle='#849e91';ctx.lineWidth=1;ctx.beginPath();
  ctx.moveTo(tx,top);ctx.lineTo(tx,y(-6.33));
  for(let z of [top,y(-6.33)]){ctx.moveTo(tx-4,z);ctx.lineTo(tx+4,z)}
  ctx.stroke();ctx.textAlign='right';ctx.fillText('19.03 mm',tx-10,(top+y(-6.33))/2+4);
  ctx.fillText('含穿带桥',tx-10,(top+y(-6.33))/2+23);
  ctx.textAlign='left';const x0=w-left+34;ctx.fillText('5 mm',x0,y(0)+19);ctx.beginPath();ctx.moveTo(x0,y(0));ctx.lineTo(x0+s*5,y(0));ctx.lineWidth=2.4;ctx.stroke();
 }
 slice.dataset.position=(axis?'Y':'X')+cutValue.toFixed(2);
}
function cutSchedule(){if(!sliceReq){sliceReq=true;requestAnimationFrame(drawCut)}}
function setCut(a,u){
 axis=a;station.min=axis?-1.1:-1.95;station.max=axis?33.1:33.45;
 station.value=u;cutValue=Number(station.value);
 $('read').textContent=cutValue.toFixed(2)+' mm';$('axisLabel').textContent='剖切位置 '+(axis?'Y':'X');
 for(const b of $('stations').querySelectorAll('button'))b.setAttribute('aria-pressed',String(Number(b.dataset[axis?'y':'x'])===cutValue));
 cutSchedule();
}
$('stations').onclick=e=>{const q=e.target.dataset;if(q.x||q.y)setCut(q.y?1:0,Number(q.y||q.x))};
station.oninput=()=>setCut(axis,station.value);
let prev;
slice.onpointerdown=e=>{slice.setPointerCapture(e.pointerId);prev=[e.clientX,cutValue]};
slice.onpointermove=e=>{if(prev)setCut(axis,prev[1]+35*(e.clientX-prev[0])/slice.clientWidth)};
slice.onlostpointercapture=slice.onpointerup=slice.onpointercancel=()=>{prev=null};
const observer=new ResizeObserver(()=>{schedule();cutSchedule()});observer.observe($('stage'));observer.observe(slice);
function fallback(){live=false;$('still').hidden=false;$('viewtools').hidden=true;$('shadow').hidden=true;$('tools').hidden=true;$('help').textContent='静态视图 · 可切换图片';caption()}
scene.addEventListener('webglcontextlost',fallback);
async function init(){
 change(mode);
 try{
  const compressed=Uint8Array.from(atob(model.bin),c=>c.charCodeAt(0));
  const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
  data=new Int16Array(await new Response(stream).arrayBuffer());
  if(data.byteLength!==rows.reduce((n,r)=>n+r.count*12,0))throw Error('网格不完整');
  setCut(0,22.95);
  await startGL();schedule();document.body.dataset.ready='3d';
 }catch(error){
  document.body.dataset.ready='static';fallback();
  if(!data){$('cross').nextElementSibling.hidden=true;$('cross').querySelector('p').innerHTML='<a href="design/Scale.pdf">改看装配图与纸样</a>'}
 }
}
init();
</script></body></html>
