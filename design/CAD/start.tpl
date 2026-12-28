<!doctype html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>喵迹 A6 · 双板猫用定位器</title>
<style>
:root{--ink:#163832;--green:#106851;--dim:#546a64;--hair:#dbe3dd;--card:#fff;--mint:#e3f0e9;--fog:#f5f7f3;--terra:#a9512a}*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--fog);font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft Yahei",sans-serif;font-variant-numeric:tabular-nums}
a{color:var(--green);text-decoration:underline;text-decoration-color:#99b4aa;text-underline-offset:4px}
button,input,select{font:inherit;color:inherit}
button,select{background:#fff;border:1px solid var(--hair);border-radius:8px;padding:6px 12px;cursor:pointer;font-size:14px;white-space:nowrap}
input[type=range]{accent-color:var(--green);display:block;width:min(106px,19vw)}
button[aria-pressed=true],button[aria-selected=true]{background:var(--ink);color:white;border-color:var(--ink)}
button:hover,a:hover{filter:brightness(.89)}
:focus-visible{outline:3px solid #7bad79;outline-offset:2px}
header{border-bottom:1px solid var(--hair);background:#fff}
nav,main{width:min(calc(100% - 52px),1160px);margin:auto}nav,.row,.tabs,.flex,.split,.actions,.ctrl{display:flex;align-items:center;gap:12px}nav,.split{justify-content:space-between}
nav{height:62px}nav a{text-decoration:none;font-size:14px;font-weight:500}nav .row{gap:24px}
.brand{display:flex;align-items:center;gap:11px;font-size:18px;letter-spacing:.3px;font-weight:650}.brand svg{width:38px;height:28px}
main{padding-bottom:42px}.hero{margin:29px 0 20px}.hero h1,h2,h3,p{margin:0}h1{font-size:clamp(25px,3.2vw,34px);line-height:1.35;letter-spacing:-1px}
h2{font-size:21px;font-weight:630;letter-spacing:-.45px}h3{font-size:17px;font-weight:620}p,.small,small{color:var(--dim)}small,.small{font-size:13px}strong{font-weight:650}
.hero p{margin-top:7px}.hero .small{text-align:right}.print{border:1px solid var(--hair);background:#fff;padding:7px 14px;border-radius:8px;text-decoration:none}
section{margin-top:27px}section>h2{margin-bottom:10px}article,.sheet,.card{background:var(--card);border:1px solid var(--hair);border-radius:16px;overflow:hidden}
.bar{padding:12px 16px}.tabs,.actions{gap:5px;flex-wrap:wrap}.tabs button{border-color:transparent}.tabs button[aria-pressed=true]{background:#e2f0e7;color:#145742}
#stage{position:relative;height:clamp(345px,36vw,447px);background:#edf1eb;border-block:1px solid var(--hair);overflow:hidden}
canvas{position:absolute;width:100%;height:100%;inset:0;cursor:grab;touch-action:none}canvas:active{cursor:grabbing}
.caption{position:absolute;top:16px;left:3%;right:3%;display:flex;justify-content:space-between;pointer-events:none;text-align:center;font-size:13px;line-height:1.4;color:var(--dim)}
.caption div{flex:1}.caption b{color:var(--ink);font-weight:675;margin-right:9px}.caption .clay{color:var(--terra)}.caption div:last-child:empty{display:none}
#tip{position:absolute;bottom:6px;left:0;right:0;text-align:center;pointer-events:none;font-size:12.5px;color:#536761}
#msg{position:absolute;inset:36% 10% auto;text-align:center;padding:16px;background:#fff;border-radius:12px}
#static{width:100%;height:100%;object-fit:contain;background:#efefeb}
.ctrl{flex-wrap:wrap;gap:7px}.ctrl button{font-size:13px;padding:5px 11px}.ctrl .row{gap:7px}.ctrl .end{margin-left:auto}
.info{border-top:1px solid var(--hair);display:grid;grid-template-columns:1fr 1fr}
.info>div{padding:17px 23px}.info>div+div{border-left:1px solid var(--hair)}
.info h3{display:flex;align-items:baseline;justify-content:space-between;gap:6px;flex-wrap:wrap}.info h3 b{font-variant-numeric:tabular-nums;font-size:19px}.info p{margin:5px 0}
.info small{display:block;margin:6px 0}.info .row{margin-top:11px;font-size:13px;gap:17px;flex-wrap:wrap}
.clay{color:var(--terra)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:15px}.card img,.photo img{width:100%;display:block}.card figcaption,figcaption,.pad{padding:17px 20px}.card h3{margin-bottom:5px}.micro{font-size:14px}
figure{margin:0}.tspace{margin-top:13px}
.gallery img{width:100%;display:block}.gallery .split{padding:11px 18px;gap:5px}.gallery figcaption{border-top:1px solid var(--hair)}
.card ul{padding-left:18px;margin:8px 0}.card li{margin-bottom:4px}button[data-picture]{padding:5px 9px}
dl{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:13px 0 0}dl>div{background:#f1f5ef;border-radius:9px;padding:11px 13px}dt{font-size:12px;color:var(--dim)}dd{font-size:22px;margin:3px 0 0;font-weight:600;line-height:1.15}
label.num{display:flex;align-items:center;justify-content:space-between;color:var(--dim);gap:10px;margin-top:10px}input[type=number]{border:1px solid #b6c9c2;padding:6px 10px;border-radius:7px;max-width:112px;background:#fff;font-variant-numeric:tabular-nums;color:var(--ink)}
.value{background:var(--mint);border-radius:10px;padding:11px 14px;margin-top:14px}.value.bad{background:#f9e9db;color:#88411d}.value b{font-size:24px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.grid a{display:block;margin:8px 0;font-size:14px}
.details{background:#fff;border-radius:12px;border:1px solid var(--hair);padding:13px 20px;margin-top:15px}
summary{cursor:pointer;font-weight:600}.details p{margin-top:10px}.foot{padding-top:24px;font-size:13px;color:var(--dim)}
[hidden]{display:none!important}
@media (max-width:825px){nav,main{width:calc(100% - 28px)}nav .row{gap:13px}.hero{margin:22px 0 14px}.hero>.small{display:none}.split.bar,.gallery .split{flex-wrap:wrap}.actions{gap:4px}.actions button{padding:5px 9px}.info>div{padding:16px}
.grid{grid-template-columns:1fr 1fr}.grid .card:last-child{grid-column:1/-1}.grid .pad{padding:15px}
}
@media(max-width:618px){body{font-size:14px}nav{height:52px}.brand{font-size:16px;gap:6px}.brand svg{width:31px}.hide-sm{display:none}nav .row{gap:14px}nav a{font-size:13px}
.hero h1{font-size:24px;letter-spacing:-.6px}h2{font-size:19px}.bar{padding:9px 10px}.tabs,.actions{gap:4px}.tabs button,.actions button,.ctrl button{font-size:13px;padding:5px 8px}.split.bar{gap:6px}.actions button{flex:1 0 auto}.actions{width:100%}
#stage{height:327px}#stage.dual{height:460px}.caption{top:10px;font-size:12px}#stage.dual .caption{bottom:6px;flex-direction:column}
.caption div{flex:1}.info,.cols,.grid{grid-template-columns:1fr}.info>div+div{border-left:0;border-top:1px solid var(--hair)}.ctrl{gap:5px}.ctrl .end{margin-left:0;flex-basis:100%;justify-content:space-between}input[type=range]{width:43vw}.card figcaption,figcaption,.pad{padding:14px 16px}
.grid .card:last-child{grid-column:auto}.gallery .split{padding:10px}.info h3{font-size:16px}.info h3 b{font-size:17px}.info .row{gap:13px}.brand .small{display:none}
}
.cross-heading{margin-bottom:10px}
.slice-control{flex-wrap:wrap;gap:5px}
.slice-control .row{gap:5px}
.sections{display:grid;grid-template-columns:1fr 1fr;border-block:1px solid var(--hair)}
.sections figure{min-width:0;padding:12px 18px 16px}.sections figure+figure{border-left:1px solid var(--hair)}
.sections label{display:flex;align-items:center;gap:16px}
.sections output{color:var(--dim);font-size:13px}
.sections input[type=range]{flex:1;min-width:80px;height:23px;margin:0}
.sections canvas{position:static;display:block;width:100%;height:auto;aspect-ratio:54/29;margin:8px 0;cursor:default;touch-action:auto}
.legends{display:flex;flex-wrap:wrap;gap:9px 20px;padding:15px 18px 9px}.legends span{display:inline-flex;align-items:center;gap:6px}.legends span:before{content:'';background:var(--swatch);width:14px;height:11px;border-radius:3px}
#sectionHint{padding:0 18px 15px}
@media(max-width:680px){.sections{grid-template-columns:1fr}.sections figure+figure{border:0;border-top:1px solid var(--hair)}.slice-control button{font-size:13px;padding:5px 8px}.slice-control .tabs,.slice-control .row{flex:1}.slice-control button{flex:auto}.sections figure{padding:12px 14px}.legends{gap:7px 13px}}
</style></head><body>
<header><nav><div class="brand"><svg viewBox="0 0 53 34" aria-hidden="true"><path fill="#176651" d="M2 6Q1 1 5 3L14 8Q19 7 24 8L31 3Q35 1 35 6V18Q35 30 18 30T2 18Z"/><path d="M9 16q3 4 6 0m7 0q3 4 6 0" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/><path fill="#176651" d="M40 9Q37 3 44 3C59 7 52 33 27 32Q47 23 40 9"/></svg>喵迹 A6 <span class="small"> / Air8000A</span></div><div class="row"><a href="#section-view" hidden id="cutLink">剖面</a><a href="#try">佩戴</a><a class="hide-sm" href="#power">电量与成本</a><a href="#files">工程文件</a></div></nav></header>
<main>
<div class="split hero"><div><h1>猫用定位器的两种双板布局</h1><p>都用 215 mAh 电池和侧边 USB-C。弧形更贴颈，方形沿项圈少占 13.17 mm。</p></div><div class="small"><a class="print" href="design/Scale.pdf">下载 1∶1 尺寸纸样</a></div></div>
<article id="viewer">
<div class="split bar"><div class="tabs" id="switch"><button data-device="pair" aria-pressed="true">同尺度对比</button><button data-device="MoonC">弧形</button><button data-device="Mini">小方形</button></div><div class="actions" id="modes"><button data-mode="skin">整机</button><button data-mode="open">拆盖</button><button data-mode="boards">双板</button><button data-mode="split">爆炸</button><button data-mode="cable">插线</button></div></div>
<div id="stage" class="dual"><canvas id="scene" tabindex="0" aria-label="同尺度三维模型，拖动或方向键旋转。加减键缩放，按 0 复位。"></canvas><img id="static" src="visuals/Mini-Pair.png" alt="弧形与小方形外观" hidden>
<div class="caption" id="labels"><div id="l1"></div><div id="l2"></div></div>
<div id="tip">拖动旋转 · 双指缩放</div><div id="msg" role="status">正在加载三维模型…</div></div>
<div class="bar ctrl"><button data-view="default">斜视</button><button data-view="side">看厚度</button><button data-view="top">俯视</button><button data-view="bottom">底面</button><button id="plug" hidden>拔出线头</button>
<div class="row end"><label for="zoom" class="small">缩放</label><input type="range" min="60" max="218" id="zoom" value="100" step="1"><output id="zoomOut" class="small" for="zoom">100%</output><button id="reset">复位</button></div></div>
<div class="info"><div><h3>Moon C · 弧形 <b>突出 14.48 mm</b></h3><p>47.73 × 33.61 × 16.54 mm</p><div class="micro">小板叠在模组上方，电池沿弧面错开。优先试这款，保留天线朝外的布局。</div><div class="row"><a href="case/MoonC-assembly.step">装配 STEP</a><a href="case/MoonC-Trial.stl">实心试形 STL</a><a href="visuals/Internal.png">看内部</a></div></div>
<div><h3 class="clay">Mini · 小方形 <b>突出 20.26 mm</b></h3><p>34.56 × 35.87 × 22.04 mm</p><div class="micro">电池和主板上下布置，卫星天线立在侧边。正面包围面积小约 23%，接收方向需实测。</div><div class="row"><a href="case/Mini-assembly.step">装配 STEP</a><a href="case/Mini-Trial.stl">实心试形 STL</a><a href="visuals/Mini-Internal.png">看内部</a></div></div></div>
</article>
<div class="small tspace" id="modeNote" aria-live="polite"></div>
<section id="section-view" hidden>
<div class="split cross-heading"><h2>剖开看双板</h2><span class="small">同尺度 · 每格 5 mm</span></div>
<article>
<div class="split bar slice-control"><div class="tabs" id="planes"><button data-plane="0" aria-pressed="true">沿项圈</button><button data-plane="1" aria-pressed="false">跨织带</button></div>
<div class="row"><button id="toUSB">切到充电口</button><button id="toMid">切到中心</button></div>
</div>
<div class="sections">
<figure><div class="split"><strong>Moon C</strong><output for="cutMoonC" id="atMoonC"></output></div><canvas id="cutViewMoonC" role="img" aria-label="弧形机身的装配剖面"></canvas><label><span class="small" id="axisMoonC">移动切面</span><input id="cutMoonC" type="range" min="-15" max="15" step=".1" value="10.6"></label></figure>
<figure><div class="split"><strong class="clay">Mini</strong><output for="cutMini" id="atMini"></output></div><canvas id="cutViewMini" role="img" aria-label="小方形机身的装配剖面"></canvas><label><span class="small" id="axisMini">移动切面</span><input id="cutMini" type="range" min="-15" max="15" step=".1" value="10.6"></label></figure>
</div>
<div class="legends small">
<span style="--swatch:#12745e">四层主板</span><span style="--swatch:#c2502b">双层小板</span><span style="--swatch:#8c4238">USB-C 座</span><span style="--swatch:#386991">Air8000A</span><span style="--swatch:#e3af4c">电池包</span><span style="--swatch:#8062a2">天线</span><span style="--swatch:#a8c6c1">上下壳</span>
</div>
<p id="sectionHint" class="micro"></p></article></section>
<section id="try"><h2>戴在猫颈上</h2>
<article class="gallery"><div class="split"><div class="tabs" id="pictures"><button data-picture="Wear" aria-pressed="true">佩戴</button><button data-picture="OnCat">侧面</button><button data-picture="Profile">轮廓</button><button data-picture="Pair">外观</button><button data-picture="Wired">充电</button></div><a class="small" id="full" href="visuals/Mini-Wear.png">打开大图 ↗</a></div>
<figure><img loading="lazy" id="wear" src="visuals/Mini-Wear.png" alt="成猫比例模型，两种定位器同尺度对照"><figcaption class="micro" id="wearInfo">左侧为弧形，右侧为小方形。成猫比例模型以 240 mm 项圈内周、10 mm 织带为基准，实际松紧、毛量和佩戴姿态会影响外观。</figcaption></figure></article></section>
<section><h2>空间用在了哪里</h2>
<div class="cols"><figure class="card"><a href="visuals/Exploded.png"><img loading="lazy" src="visuals/Exploded.png" alt="弧形版爆炸图"></a><figcaption><h3>弧形 · 把 USB-C 放到主板上方</h3><p>主板继续用四层铜、双面贴装。13 × 9.5 mm 双层铜小板利用卫星天线旁的高度，用两根线把 5 V 和地接到 J2，不再需要专用底座。</p></figcaption></figure>
<figure class="card"><a href="visuals/Mini-Exploded.png"><img loading="lazy" src="visuals/Mini-Exploded.png" alt="小方形版爆炸图"></a><figcaption><h3>小方形 · 把电池放到主板下面</h3><p>电池与 USB-C 板并排，整块主板在其上方。把卫星天线移出叠层，省下 3.22 mm 高度。换来的代价是天线朝向和馈线都要重新验证。</p></figcaption></figure></div>
<details class="details"><summary>为什么不选最小的 34 mm 方块或圆饼？</summary>
<p>最初的 <a href="visuals/Pair.png">Pebble 方案</a> 把电池、主板和卫星天线都叠在一起。外形约 34 × 34.07 × 25.26 mm，沿项圈内周向外突出 23.48 mm。<a href="case/Pebble-Trial.stl">实心样件</a>用来比形，未配完整线束和支撑。</p>
<p>保留 31 × 26 mm 的 R1.75 主板，若主板平放在同心圆饼内，每侧加 0.42 mm 间隙和 0.85 mm 壁厚，直径至少约 41.6 mm。电池叠在下面依然占厚度。<a href="design/Scale.pdf">打印纸样</a>可直接比较。</p></details></section>
<section id="power"><h2>充电、续航与成本</h2>
<div class="cols"><article class="card pad"><h3>摘下定位器，用普通 USB-C 线充电</h3><p>接口仅供电，未做快充协商或数据下载。沿用 TP4056 和电池包 NTC。插线时切断主机负载，定位暂停，拔线后设计为自动重启。开口没有防水等级。</p>
<dl><div><dt>日常上报 · 估计</dt><dd>39.7 h</dd></div><div><dt>省电模式 · 估计</dt><dd>51.9 h</dd></div></dl>
<p class="small tspace">两款含软托均估算约 19.6 g，未经称重。使用 80% 可用容量，22 小时静止、2 小时活动，热点可命中且蜂窝信号正常。持续远离、快速寻找时约 3.9 小时。天线换位和遮挡可能明显改变耗电。<a href="design/Day.csv">查看情景</a></p></article>
<article class="card pad"><h3>120 台试算</h3><p class="small">沿用 A5 的主板、附件和备损假设，扣掉每台 8 元充电托。下方两项可以代入工厂回单。</p>
<label class="num">USB-C 板总成（元 / 台）<input id="variable" type="number" min="0" max="1000" value="4" step="0.1" inputmode="decimal"></label>
<label class="num">新增批费（元 / 120 台）<input id="fixed" type="number" min="0" max="999999" value="300" step="1" inputmode="decimal"></label>
<div class="value" id="budget" aria-live="polite"><div class="split"><b id="price"></b><span id="balance"></span></div><div class="small" id="max"></div></div><p class="small tspace">含电池、SIM 与三路天线，未含套餐、认证和通用线材。仅做预算，12 台按相同条件约 245 元 / 台。<a href="design/Budget.xlsx">下载试算表</a></p>
</article></div></section>
<section id="files"><h2>设计文件</h2><div class="grid">
<article class="card pad"><h3>电路</h3><a href="hardware/System.pdf">整机原理图及两板接线</a><a href="hardware/Join.pdf">接线位置与焊接说明</a><a href="hardware/Main/Schematic.pdf">主板原理图</a><a href="hardware/USB/Schematic.pdf">USB-C 小板原理图</a><a href="hardware/USB/Board.html">小板正反面与网络</a><a href="EDA/MiaoTag-A5/MiaoTag-A5.eprj3">主板 EDA 工程</a><a href="EDA/MiaoTag-A6-USB/MiaoTag-A6-USB.eprj3">小板 EDA 工程</a><a href="hardware/README.md">制板与首件注意事项</a></article>
<article class="card pad"><h3>外壳</h3><a href="design/Scale.pdf">1∶1 对比纸样</a><a href="case/Pack.pdf">电池包尺寸与出线</a><a href="case/Trial.md">量规与试形步骤</a><a href="case/Grip-10.stl">10 mm 软托</a><a href="case/Grip-12.stl">12 mm 软托</a><a href="case/README.md">装配顺序与公差</a><a href="validation/README.md">检查范围与遗留风险</a></article>
<article class="card pad"><h3>应用</h3><a href="index.html">手机蓝牙页面</a><a href="firmware/Prepare.html">离线配置工具</a><a href="firmware/README.md">Air8000A 程序说明</a><a href="receiver/README.md">上报接收端</a><a href="design/Compare.pdf">两款外观对比图</a><a href="design/CAD/README.md">参数化设计源码</a><a href="README.md">版本与目录</a></article>
</div></section><p class="foot">喵迹 A6 · 工程样机设计。三维模型、估重、续航和预算均用于比较，尚未完成实物打样、射频、充电及佩戴安全验证。先用无电件在量规上试装。</p></main>
<script>
'use strict'
const $=id=>document.getElementById(id)
const canvas=$('scene'),stage=$('stage'),zoom=$('zoom'),rad=Math.PI
let device='pair',mode='skin',view='default',yaw=rad+.345,tilt=.89,connected=true,ready=false,program
function mark(parent,key,value){for(const b of $(parent).querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset[key]===value)}
function update(){
 let pair=device==='pair';stage.classList.toggle('dual',pair)
 mark('switch','device',device);mark('modes','mode',mode)
 const badge=k=>k==='MoonC'?'<b>Moon C</b>突出 14.48 mm':'<b class="clay">Mini</b>突出 20.26 mm'
 $('l1').innerHTML=badge(pair?'MoonC':device);$('l2').innerHTML=pair?badge('Mini'):''
 $('plug').hidden=mode!=='cable';$('plug').textContent=connected?'拔出线头':'插上线头'
 for(let b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===view)
 $('modeNote').textContent=({skin:'外包尺寸含 10 mm 软托和插座，未计项圈与充电线。突出量从内周 240 mm 的参考圆柱表面沿半径量至最外侧。',open:'隐藏上盖和软托，以原位置显示三组天线与八根线束。铜色为 LTE，蓝色为 Wi-Fi 与蓝牙，浅色陶瓷为卫星天线。',boards:'仅保留主板、供电小板及两根连接线。红线接 J2.1，黑线接 J2.2。弧形版叠在主板上方，方形版在主板下方。',split:'为了看清装配层次，零件沿高度方向移开，省略跨层软线。此视图不能用于量取实际间隙。',cable:'已摘下软托。线头外包按 13.6 × 7.6 mm 模拟，实物还需核对不同线缆的包胶。使用前取下定位器并确保接口干燥。'})[mode]
 draw()
}
function setView(v){
 view=v;yaw=rad+(v==='default'?(mode==='cable'?.48:.34):0)
 tilt=({top:0,bottom:rad,side:rad/2,default:mode==='split'?1.125:mode==='open'?.57:.89})[v]
 zoom.value=100;update()
}
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>setView(b.dataset.view)
for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{mode=b.dataset.mode;connected=true;setView('default')}
for(const b of document.querySelectorAll('[data-device]'))b.onclick=()=>{device=b.dataset.device;zoom.value=100;update()}
$('plug').onclick=()=>{connected=!connected;update()}
$('reset').onclick=()=>{connected=true;setView('default')};zoom.oninput=()=>draw()
const pointers=new Map()
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY])}
canvas.onpointermove=e=>{
 const p=pointers.get(e.pointerId);if(!p)return
 let x=e.clientX,y=e.clientY
 if(pointers.size===2){
  const q=[...pointers.values()].find(t=>t!==p)
  zoom.value=+zoom.value*Math.hypot(x-q[0],y-q[1])/Math.max(1,Math.hypot(p[0]-q[0],p[1]-q[1]))
 }else{
  yaw+=(x-p[0])*.012;tilt+=(y-p[1])*.012;view=''
  for(let b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed','false')
 }
 pointers.set(e.pointerId,[x,y]);draw()
}
canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>pointers.delete(e.pointerId)
canvas.onkeydown=e=>{
 if(!['0','ArrowUp','ArrowDown','ArrowRight','ArrowLeft','+','-','='].includes(e.key))return
 e.preventDefault()
 if(e.key==='0'){setView('default');return}
 if(e.key.startsWith('Arrow'))view=''
 if(e.key==='ArrowUp')tilt-=.12;if(e.key==='ArrowDown')tilt+=.12
 if(e.key==='ArrowRight')yaw+=.12;if(e.key==='ArrowLeft')yaw-=.12
 if(e.key==='+'||e.key==='=')zoom.value=+zoom.value+8;if(e.key==='-')zoom.value=+zoom.value-8
 update()
}
canvas.onwheel=e=>{if(!e.ctrlKey&&document.activeElement!==canvas)return;e.preventDefault();zoom.value=+zoom.value-e.deltaY*.12;draw()}
const modes={Wear:'左侧为弧形，右侧为小方形。成猫比例模型以 240 mm 项圈内周、10 mm 织带为基准，实际松紧、毛量和姿态会影响外观。',OnCat:'两种机身装在同一位置。小方形沿项圈少占 13.17 mm，从颈部往外多出 5.78 mm。',Profile:'相机比例相同。左侧弧形的插口随主板倾斜 12.56°，右侧小方形的插口位于两板之间。',Pair:'两种尺寸使用相同的 215 mAh 电池、主板与 USB-C 小板。浅绿为弧形，暖白为小方形。',Wired:'弧形版充电示意。软托已取下，使用 5 V 电源。图中线头只用于检查空间。'}
for(const btn of document.querySelectorAll('[data-picture]'))btn.onclick=()=>{
 const k=btn.dataset.picture;mark('pictures','picture',k);$('wear').src=$('full').href='visuals/'+(k==='Wired'?'':'Mini-')+k+'.png'
 $('wearInfo').textContent=$('wear').alt=modes[k]
}
function calculate(){
 let c=$('variable').valueAsNumber,f=$('fixed').valueAsNumber
 if(!Number.isFinite(c+f)||c<0||c>1000||f<0||f>999999){$('price').textContent='请检查金额';$('balance').textContent=$('max').textContent='';return}
 const base=17740.3742/120-8*1.05,p=base+c*1.05+f/120,d=150-p,cap=(150-base-f/120)/1.05
 $('budget').classList.toggle('bad',d<=0);$('price').textContent='¥'+p.toFixed(2)+' / 台'
 $('balance').textContent=(d>0?'余量 ':'达线或超出 ')+'¥'+Math.abs(d).toFixed(2)
 $('max').textContent=cap>0?'若要低于 150 元，总成需控制在 '+(Math.ceil(cap*100-1)*.01).toFixed(2)+' 元 / 台以内。':'仅本批新增费用就已没有小板预算。'
}
$('variable').oninput=$('fixed').oninput=calculate;calculate()
// 在导出的装配三角网上逐边求交。每段到共同基线构成四边形，按奇偶规则填充，保留插座内孔和壳内空隙。
function sections(mesh){
 const tags=['MoonC','Mini']
 let across=true
 const color=k=>k==='PCB'?'#12745e':k==='U1'?'#386991':k==='Pack'?'#e3af4c':k==='USB-PCB'?'#c2502b':k==='USB-C'?'#8c4238':
     ['GNSS','Radio24','LTE'].includes(k)?'#8062a2':['Shell','Cap'].includes(k)?'#a8c6c1':k==='Belt'?'#cedcd6':k==='Grip'?'#76988f':
     /^(RF|In|Lead)/.test(k)?'#816044':/^(PSA|Bond|Foam|Spacer)/.test(k)?'#c6c2b9':'#708088'
 const label={PCB:'主板','USB-PCB':'充电板',U1:'Air8000A',Pack:'电池包','USB-C':'插座',GNSS:'卫星天线',LTE:'蜂窝天线',Radio24:'蓝牙与 Wi-Fi 天线'}
 function render(tag){
   const el=$('cutView'+tag),ctrl=$('cut'+tag)
   const ix=+across,axis=1-ix,at=Number(ctrl.value),pos=480*at+.31
   $('at'+tag).textContent=(across?'X':'Y')+' = '+at.toFixed(1)+' mm'
   const ctx=el.getContext('2d'),u=24
   el.width=54*u;el.height=29*u
   ctx.setTransform(u,0,0,-u,27*u,62*u)
   ctx.fillStyle='#fafbf9';ctx.fillRect(-27,33,54,29)
   ctx.beginPath()
   for(let i=-25;i<=25;i+=5){ctx.moveTo(i,33);ctx.lineTo(i,62)}
   for(let y=35;y<=60;y+=5){ctx.moveTo(-27,y);ctx.lineTo(27,y)}
   ctx.lineWidth=.067;ctx.strokeStyle='#e2e9e3';ctx.stroke()
   const seen=[]
   for(const [k,key] of Object.entries(data.models[tag])){
     if(cable(k))continue
     const [,off,len]=data.index[key],end=(off+len)/2
     const fill=new Path2D(),line=new Path2D()
     let n=0,x0=0,z0=0
     for(let i=off/2;i<end;i+=18){
       const d0=mesh[i+axis]>pos,d1=mesh[i+6+axis]>pos
       if(d0===d1&&d0===(mesh[i+12+axis]>pos))continue
       let first=true
       for(let j=i;j<i+18;j+=6){
         const l=j===i+12?i:j+6,a=mesh[j+axis],b=mesh[l+axis]
         if((a>pos)===(b>pos))continue
         const t=(pos-a)/(b-a)
         const x=(mesh[j+ix]+t*(mesh[l+ix]-mesh[j+ix]))/480
         const z=(mesh[j+2]+t*(mesh[l+2]-mesh[j+2]))/480+45
         if(first){x0=x;z0=z;first=false;continue}
         fill.moveTo(x0,z0);fill.lineTo(x,z);fill.lineTo(x,31);fill.lineTo(x0,31);fill.closePath()
         line.moveTo(x0,z0);line.lineTo(x,z);n++
       }
     }
     if(!n)continue
     if(label[k])seen.push(label[k])
     ctx.fillStyle=color(k);ctx.fill(fill,'evenodd')
     ctx.lineWidth=.063;ctx.strokeStyle='#33463f';ctx.stroke(line)
   }
   el.setAttribute('aria-label',(tag==='MoonC'?'弧形':'小方形')+'剖面，'+$('at'+tag).textContent+'，切到'+(seen.join('、')||'壳体边缘'))
 }
 function preset(mid){
   for(const tag of tags){
     const ctrl=$('cut'+tag),lim=across?(tag==='MoonC'?23:17):tag==='MoonC'?16.5:17.5
     ctrl.min=-lim;ctrl.max=lim;ctrl.value=mid?0:across?(tag==='MoonC'?-12.5:0):12.2
     $('axis'+tag).textContent=across?'沿项圈移动':'跨织带移动'
     render(tag)
   }
   $('sectionHint').textContent=across?'切至充电口时，接口朝右。弧形把充电板放在模组上方，与卫星天线错开。小方形把充电板放在电池旁边，主板位于两者上方。':'拖动两条滑杆可分别查看机身各处。切至中心时，弧形的电池和模组沿颈围错开，小方形的电池位于主板下方。'
   $('sectionHint').textContent+=' 灰色为其他器件和辅料。剖面由 STEP 三角网格计算，器件显示的是外形包络。'
 }
 for(const tag of tags)$('cut'+tag).oninput=()=>render(tag)
 for(const b of document.querySelectorAll('[data-plane]'))b.onclick=()=>{across=b.dataset.plane==='1';mark('planes','plane',b.dataset.plane);preset(false)}
 $('toUSB').onclick=()=>preset(false);$('toMid').onclick=()=>preset(true)
 mark('planes','plane','1');preset(false);$('section-view').hidden=false;$('cutLink').hidden=false; if(location.hash==='#section-view')requestAnimationFrame(()=>$('section-view').scrollIntoView())
}
const data=MESH_DATA
const gl=canvas.getContext('webgl',{antialias:true,preserveDrawingBuffer:true})
const un={}
async function start(){
 if(!gl||!window.DecompressionStream)throw Error('unsupported')
 program=gl.createProgram()
 for(const [typ,str] of [[gl.VERTEX_SHADER,`attribute vec3 pos,n;uniform vec2 dims,angles,offset;uniform vec3 move;varying vec3 N,P;varying float logo;
 vec3 rot(vec3 p){vec2 a=cos(angles),b=sin(angles);float y=p.x*b.x+p.y*a.x;return vec3(p.x*a.x-p.y*b.x,y*a.y+p.z*b.y,p.z*a.y-y*b.y);}
 void main(){P=pos/480.;logo=step(19000.,length(n));N=rot(n/16000.);vec3 p=rot(P+move);gl_Position=vec4((p.xy+offset)*dims,-p.z*.008,1.);}`],
 [gl.FRAGMENT_SHADER,`precision highp float;uniform vec3 color;uniform float mark;varying vec3 N,P;varying float logo;
 void main(){vec3 n=normalize(N);float l=.67+.25*max(0.,dot(n,normalize(vec3(-.45,.60,.70))))+.14*n.z;
 vec3 c=color;if(mark<0. && P.y<(-mark-.055))c*=.24; if(mark>0. && logo>.5)c=mark>55.?vec3(.64,.285,.12):vec3(.08,.39,.34);
 float edge=.023*pow(max(1.-abs(n.z),0.),2.);gl_FragColor=vec4(c*l+edge+.034*pow(max(0.,dot(n,normalize(vec3(-.28,.5,.80)))),20.),1.);}`]]){
  const s=gl.createShader(typ);gl.shaderSource(s,str);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s)
 }
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
 gl.useProgram(program)
 for(const name of ['offset','move','dims','angles','color','mark'])un[name]=gl.getUniformLocation(program,name)
 const raw=atob(data.bin),ar=new Uint8Array(raw.length)
 for(let i=0;i<raw.length;i++)ar[i]=raw.charCodeAt(i)
 const stream=new Blob([ar]).stream().pipeThrough(new DecompressionStream('gzip'))
 const bytes=await new Response(stream).arrayBuffer()
 const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW)
 for(let [i,k] of ['pos','n'].entries()){
  const slot=gl.getAttribLocation(program,k);gl.enableVertexAttribArray(slot);gl.vertexAttribPointer(slot,3,gl.SHORT,false,12,6*i)
 }
 gl.enable(gl.DEPTH_TEST);gl.clearColor(237/255,241/255,235/255,1)
 $('msg').hidden=true;ready=true;update();try{sections(new Int16Array(bytes))}catch(e){console.warn(e)}
}
const cable=k=>/^(Cable|USB-Lead|PlugMetal)/.test(k)
const card=k=>/^(USB-PCB|USB-C|ShellLeg|Pin|Solder|Tongue|Rd|ESD|Link|BondUSB|Spacer)/.test(k)
function draw(){
 $('zoomOut').textContent=zoom.value+'%'
 if(!ready)return
 const d=Math.min(devicePixelRatio,1.75),w=Math.round(canvas.clientWidth*d),h=Math.round(canvas.clientHeight*d)
 if(!w||!h)return
 if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
 gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
 const pair=device==='pair',stack=pair&&matchMedia('(max-width:618px)').matches
 const dx=w/(pair&&!stack?2:1),dy=h/(stack?2:1),sx=mode==='cable'?88:68,sy=mode==='split'?85:mode==='cable'?74:57
 const p=Math.min(dx/sx,(dy-38*d)/sy)*zoom.value/100
 gl.uniform2f(un.dims,2*p/w,2*p/h);gl.uniform2f(un.angles,yaw,tilt)
 for(const [i,tag] of (pair?['MoonC','Mini']:[device]).entries()){
  const moon=tag==='MoonC'
  gl.uniform2f(un.offset,pair&&!stack?(i-.5)*dx/p:0,stack?(.5-i)*dy/p-5*d/p:-3*d/p)
  for(const [k,key] of Object.entries(data.models[tag])){
   if(k==='Belt'||(mode!=='cable'&&cable(k)))continue
   if(mode!=='skin'&&k==='Grip')continue
   if(['skin','cable'].includes(mode)&&!['Cap','Shell','USB-C','Tongue','USB-PCB','Grip'].includes(k)&&!cable(k))continue
   if(mode==='open'&&k==='Cap')continue
   if(mode==='boards'&&/^(Cap|Shell$|Pack|Foam|PSA|GNSS|Lead|RF|LTE|Radio|Spacer|BondUSB)/.test(k))continue
   if(mode==='split'&&/^(Lead|RF|In)/.test(k))continue
   let z=-2.,y=0
   if(mode==='split'){
    z-=moon?3.6:1.25
    z+=k==='Cap'?23:k==='Shell'?-15:card(k)?(moon?13:-7):/^(LTE|Radio)/.test(k)?7:/^GNSS/.test(k)?(moon?4:3):/^(Pack|Foam)/.test(k)?(moon?0:-7):moon?0:3
   }
   if(mode==='cable')y=-10+(cable(k)&&!connected?10:0)
   if(mode==='boards')z=moon?.3:-4.
   const [c,off,len]=data.index[key]
   let tint=k==='Cap'?(moon?[.69,.84,.74]:[.98,.89,.74]):k==='Shell'?(moon?[.12,.37,.32]:[.12,.27,.28]):k==='Radio24'?[.16,.46,.67]:k==='USB-C'?[.77,.82,.83]:k==='Tongue'?[.12,.16,.17]:c
   gl.uniform3f(un.move,0,y,z);gl.uniform3fv(un.color,tint);gl.uniform1f(un.mark,k==='Cap'?(moon?52.562:58.342):k==='USB-C'?(moon?-16.84:-17.97):0)
   gl.drawArrays(gl.TRIANGLES,off/12,len/12)
  }
 }
}
new ResizeObserver(()=>draw()).observe(stage)
setView('default')
start().catch(e=>{console.warn(e);$('static').hidden=false;canvas.hidden=true;$('tip').hidden=true;$('labels').hidden=true;$('msg').hidden=true;$('modeNote').textContent='此浏览器无法显示本地 3D，已改用同尺度模型渲染图。可在下方切换其他视图。';document.querySelectorAll('#viewer .bar').forEach(n=>n.hidden=true);stage.classList.remove('dual')})
</script></body></html>
