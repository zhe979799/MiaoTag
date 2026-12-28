<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f8f8f3">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file: data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<title>喵迹 A5 · Moon 整机设计</title>
<style>
:root{--main:#173e38;--on:#176856;--mute:#536d65;--paper:#f8f8f3;--light:#e3eee6;--rule:#d5e1d9;--warn:#ab472a;--num:ui-rounded,"Avenir Next","PingFang SC","Microsoft Yahei",system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0 auto;padding:0 42px;color:var(--main);background:var(--paper);font:15px/1.6 "PingFang SC","Microsoft YaHei",system-ui,sans-serif;max-width:1352px;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
h1,h2,h3,p,figure,ul,ol,dl,dd{margin:0}button,input,select,a{font:inherit;color:inherit;touch-action:manipulation}button,select{cursor:pointer}a{text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}button{border:0;background:transparent;padding:6px;border-radius:7px}button:hover,button:focus-visible{background:#dde9df}
:focus-visible{outline:3px solid #bf623c;outline-offset:3px}
header,nav,.line,.tabs,.actions,.split,.pick,.options{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header,.line,.split{justify-content:space-between}header{padding:22px 0 20px;border-bottom:1px solid var(--rule)}.logo{display:flex;align-items:center;gap:9px;letter-spacing:1px;font-weight:680;font-size:20px}.logo svg{width:38px;height:32px}.logo span{font-size:14px;font-family:var(--num);letter-spacing:.3px}nav{gap:24px;font-size:14px;font-weight:560}.cta{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:var(--main);color:white;padding:12px 20px;border-radius:13px;font-weight:620}.cta:hover{background:#23584e;text-decoration:none}.secondary{background:var(--light);color:var(--on)}.secondary:hover{color:white}
main>section{padding:46px 0;border-bottom:1px solid var(--rule);scroll-margin-top:0}.hero{display:grid;grid-template-columns:minmax(0,1.26fr) minmax(365px,1fr);gap:clamp(24px,4vw,72px);align-items:center;padding-top:34px;padding-bottom:32px}
#big{display:block;background:#e6e7df;border-radius:22px;overflow:hidden;aspect-ratio:1.53}#pic{width:100%;height:100%;object-fit:contain;display:block}.tabs{margin-top:12px;gap:4px}.tabs button,.pick button{font-size:14px;padding:7px 13px;font-weight:570}.tabs button[aria-pressed="true"],.pick button[aria-pressed="true"]{background:var(--main);color:white}.caption,small{font-size:13px;display:block;color:var(--mute)}.caption{margin-top:8px;min-height:42px}
.kicker{font:650 13px/1.6 var(--num);letter-spacing:2px;color:var(--on);text-transform:uppercase}h1{font:620 clamp(44px,5.2vw,76px)/1.13 var(--num);letter-spacing:-.05em;margin:12px 0 6px}h1 i{font-size:.45em;font-weight:510;letter-spacing:0;margin-left:.4em;font-style:normal;color:var(--on)}h2{font-weight:660;font-size:clamp(25px,2.4vw,35px);line-height:1.36;letter-spacing:-.02em}.hero h2{font-size:clamp(20px,2.1vw,27px)}.lead{color:var(--mute);font-size:15px;margin:13px 0 19px;max-width:37em}dl{display:flex;gap:18px;justify-content:space-between;padding:16px 0 18px;border-block:1px solid var(--rule)}dt{font-size:13px;color:var(--mute)}dd{font:620 clamp(23px,2.2vw,32px)/1.6 var(--num);letter-spacing:-.02em}dd span{font-size:13px;letter-spacing:0;margin-left:2px}.actions{margin-top:22px}.actions+small{margin-top:14px}
.num{font:600 .54em var(--num);color:var(--on);margin-right:14px;vertical-align:.18em}.line>a,.more{color:var(--on);font-weight:570}a.out:after{content:" ↗";font-weight:400}
.part{display:grid;grid-template-columns:1fr 1fr;gap:clamp(22px,4.5vw,72px);margin-top:23px;align-items:start}.part>*,.book>div,.hero>*{min-width:0}label{display:block}.row{display:flex;gap:11px;align-items:center;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--rule)}.row:first-child{padding-top:0}.row label{color:var(--mute)}.row input[type=number],.row select{padding:8px 11px;background:white;border:1px solid #bfd2c6;border-radius:9px;color:var(--main);min-height:43px;max-width:65%;min-width:0;text-align:right}.row input[type=number]{width:126px;font:580 17px var(--num)}input:invalid{border-color:var(--warn)!important}.pick{padding:11px 0 13px;gap:6px} .pick button{background:var(--light);min-width:46px}.options{font-size:14px;margin:15px 0 9px;gap:16px}.options label{display:flex;align-items:center;gap:7px}input[type=checkbox]{width:18px;height:18px;accent-color:var(--on);margin:0}.slip{background:white;padding:26px clamp(17px,2.7vw,44px);border:1px solid var(--rule);border-radius:21px}.slip strong#price{font:640 clamp(35px,4.2vw,62px)/1.3 var(--num);color:var(--on);letter-spacing:-.047em}.slip strong#price.high,.high{color:var(--warn)}.slip .line{gap:8px;align-items:baseline;margin-bottom:12px}.slip b{font-weight:580}.slip .split{padding:10px 0;border-top:1px solid var(--rule);color:var(--mute);font-size:14px}.slip .split strong{color:var(--main);font-weight:610}#suggest{border-radius:11px;padding:13px 15px;margin-top:16px;color:var(--main);background:#ebf3e9;font-size:14px}#suggest.high{background:#fff1e7;color:#953c20}#extra{margin-top:8px}.notes{font-size:13px;margin-top:18px;color:var(--mute)}#reset{font-weight:570;color:var(--on);margin-left:auto}
.scenes{display:grid;gap:4px}.bar{margin:15px 0 20px}.bar .split{font-size:14px;gap:6px}.bar b{font-weight:600}.track{height:9px;background:#e0e9e1;margin-top:7px;border-radius:7px}.track>div{height:100%;border-radius:7px;background:#398975}.bar:nth-of-type(2) .track>div{background:var(--on)}.bar:last-child .track>div{background:#b16b47}h3{font-size:17px;font-weight:630;margin-bottom:8px}.life .line+.part{align-items:stretch}.life .row{padding:12px 0 15px}.life .row select{font-size:14px}
.book{display:grid;grid-template-columns:1fr 1fr 1fr;gap:32px;margin-top:30px}.book h3{padding-bottom:12px;border-bottom:2px solid var(--main);margin-bottom:0}.book a{border-bottom:1px solid var(--rule);display:flex;justify-content:space-between;align-items:center;min-height:46px;line-height:1.35;gap:10px;font-size:14px}.book a:after{content:attr(data-fmt) "  ↗";font:540 12px var(--num);color:var(--mute);white-space:nowrap}footer{font-size:13px;color:var(--mute);padding:25px 0 42px}
@media(max-width:1040px){body{padding:0 24px}.hero{gap:26px;grid-template-columns:minmax(0,1.08fr) minmax(335px,1fr)}.hero .actions{gap:9px}.hero .cta{padding:11px 15px}.tabs button{font-size:13px;padding:7px 10px}.book{gap:20px}nav{gap:18px}}
@media(max-width:800px){body{max-width:700px;padding:0 19px}.hero,.part,.book{grid-template-columns:1fr}.hero{gap:12px}.hero article{display:contents}.hero .title{grid-row:1}.lead{font-size:14px;margin:8px 0 4px}.title h1,.title h2{display:inline-block;vertical-align:baseline;line-height:1.13}.title h1{font-size:40px;margin:4px 13px 3px 0}.title h2{font-size:20px}.caption{min-height:auto;font-size:12.5px}.hero .actions{margin-top:4px}.actions+small{margin-top:0}.part{gap:22px}.options{gap:14px}.book{gap:26px}main>section{padding:31px 0}header{padding:15px 0 13px}.kicker{font-size:11px}.hero{padding:25px 0 27px}.logo span{display:none}.logo{font-size:17px;gap:5px}nav{font-size:13px;gap:16px}.slip{padding:21px}.book a{min-height:48px}.tabs{justify-content:space-between}.tabs button,.pick button{min-height:40px}dd{font-size:27px}.row{font-size:14px}}
@media(max-width:485px){body{padding:0 15px}.logo svg{width:31px}.tabs button{font-size:12.5px;padding:6px}.tabs{gap:1px}.hero .title h1{font-size:36px}.title h2{font-size:17px}.line>a{font-size:13px}dl{gap:7px}dd{font-size:23px}dd span,dt{font-size:12px}nav{gap:12px}.cta{font-size:14px;flex:1}.row select{font-size:13px}.slip .split{font-size:13px}.pick{gap:5px}.pick button{min-width:40px;padding:6px}.actions .cta{padding:10px 7px}.book a{font-size:14px}}
@media(max-width:370px){.logo svg{display:none}nav{gap:10px}.tabs button{font-size:12px;padding:6px 4px}.title h2{font-size:16px}.hero .title h1{font-size:29px}dd{font-size:21px}.slip{padding:14px}.pick{gap:4px}.pick button{min-width:36px}.life .row select{font-size:12px}.options{gap:12px}#reset{margin-left:0}}
.panels{margin-top:21px;background:var(--light);border-radius:14px;padding:18px 22px;display:flex;align-items:center;gap:15px;justify-content:space-between}.panels[hidden]{display:none}.panels h3{font-size:16px;margin-bottom:3px}.panels button{display:flex;flex:1;min-width:0;justify-content:space-between;gap:8px;align-items:center;text-align:left;padding:13px 16px;border-radius:10px;font-size:14px}.panels .ways{display:flex;gap:2px;flex:1;min-width:0}.ways b{font:620 17px var(--num);letter-spacing:-.3px;overflow-wrap:anywhere}.panels button[aria-pressed=true]{background:white;color:var(--on);box-shadow:0 1px 3px #0f3a3020}.panels>div:first-child{width:27%}
@media(max-width:1080px){.panels button{flex-direction:column;align-items:start}.ways b{font-size:16px}}
@media(max-width:800px){.panels{display:block;padding:14px}.panels>div:first-child{width:auto}.panels button{padding:10px 7px;font-size:13px;gap:2px}.ways{margin-top:12px}}
@media(max-width:450px){.panels .ways{display:grid;grid-template-columns:1fr}.ways button{flex-direction:row;align-items:center;justify-content:space-between;min-height:44px;padding:9px 12px}}
</style>
<header id="top"><a class="logo" href="#top"><svg viewBox="0 0 44 36" aria-hidden="true"><path d="M2 7Q2 2 5 4L12 8Q18 7 23 8L30 3Q33 2 33 7L33 18Q33 25 25 27Q9 33 3 22Q1 19 2 7M28 27Q40 25 36 14Q34 10 38 10Q44 10 43 20Q42 34 23 34H14Q11 34 12 31Q13 29 21 29Z" fill="#176856"/><path d="M7 15q3 4 6 0m7 0q3 4 6 0m-11 5h2" fill="none" stroke="#f8f8f3" stroke-width="2.5" stroke-linecap="round"/></svg>喵迹<span>MiaoTag</span></a><nav aria-label="整机导航"><a href="#pricing">成本</a><a href="#power">续航</a><a href="#files">图纸</a><a class="out" href="index.html">手机控制</a></nav></header>
<main>
<section class="hero">
<figure><a id="big" href="visuals/Studio.png" aria-label="单独查看大图"><img id="pic" src="visuals/Studio.png" alt="薄荷绿全弧机身和 10 毫米织带"></a>
<div class="tabs" aria-label="切换模型图片"><button aria-pressed="true" data-view="Studio">外观</button><button aria-pressed="false" data-view="Compare">佩戴</button><button aria-pressed="false" data-view="Profile">侧视</button><button aria-pressed="false" data-view="Inside">内部</button><button aria-pressed="false" data-view="Back">背部</button><button aria-pressed="false" data-view="Stand">试装</button></div>
<figcaption class="caption" id="caption" aria-live="polite">机身含软托 47.73 × 33.54 × 16.54 mm。以项圈内周 240 mm 为参考，渲染仅示意佩戴比例。</figcaption>
</figure>
<article><div class="title"><div class="kicker">Air8000A　 /　中国大陆</div>
<h1>Moon<i>A5</i></h1><h2>全弧形猫用定位器</h2>
<p class="lead">弧面包住两块平面，主板和电池各放一侧。三副天线藏在上盖内，保留北斗、GPS、4G、蓝牙和 Wi-Fi 扫描。</p></div>
<dl><div><dt>最大径向突出</dt><dd>14.48<span> mm</span></dd></div><div><dt>估算佩戴重量</dt><dd>@mass@<span> g</span></dd></div><div><dt>标称电量</dt><dd>215<span> mAh</span></dd></div></dl>
<div class="actions"><a class="cta out" href="case/Preview.html">旋转与拆解</a><a class="cta secondary out" href="design/Guide.pdf">九页设计图解</a></div>
<small>Rev 5 工程样机。重量含卡与 10 mm 软托，不含项圈。尚未制板、实测或试戴，先做无电试装。</small></article>
</section>
<section id="pricing">
<div class="line"><h2><span class="num">01</span>每台能否低于 150 元</h2><a class="out" href="design/Budget.xlsx">完整预算表</a></div>
<div class="part">
<div>
<div class="row"><label for="qty">准备做几台</label><input id="qty" type="number" min="1" step="1" max="10000" inputmode="numeric" value="120" required></div>
<div class="pick" id="presets"><button>1</button><button>12</button><button>60</button><button>96</button><button>100</button><button>120</button><button>300</button></div>
<div class="row"><label for="batch">拼板方案</label><select id="batch"><option value="2">六拼　74 × 92 mm</option><option value="1">四拼　74 × 74 mm</option><option value="0">单板加边 · 需确认</option></select></div>
<div class="row"><label for="module">Air8000A 单价 / 元</label><input id="module" type="number" min="0" max="9999" step=".01" inputmode="decimal" value="@module@" required></div>
<div class="row"><label for="battery">电池及三副天线 / 元</label><input id="battery" type="number" min="0" max="9999" step=".01" inputmode="decimal" value="@battery@" required></div>
<div class="row"><label for="fees">批次固定费 / 元</label><input id="fees" type="number" min="0" max="999999" step=".01" inputmode="decimal" value="@fees@" required></div>
<div class="options"><label><input type="checkbox" id="own">已有 SIM</label><label><input type="checkbox" id="xray">追加一面 X 光</label><button id="reset">恢复预算</button></div>
</div>
<div class="slip" aria-live="polite">
<div class="line"><strong id="price"></strong><b id="gap"></b></div>
<div class="split"><span>整批预算</span><strong id="grand"></strong></div>
<div class="split"><span>实贴板数 / 多出裸板</span><strong id="units"></strong></div>
<div class="split"><span>电池和天线合计上限</span><strong id="room"></strong></div>
<p id="suggest"></p><small id="extra"></small>
</div>
</div>
<div class="panels" id="compare">
<div><h3>相同台数换个拼法</h3><small id="cheapest" aria-live="polite"></small></div>
<div class="ways" aria-label="按每台成本比较并选择拼板">
<button data-plan="2"><span>六拼</span><b></b></button>
<button data-plan="1"><span>四拼</span><b></b></button>
<button data-plan="0"><span>单板加边 · 待核</span><b></b></button>
</div></div>
<p class="notes">按 2 拼起贴、5 拼起购，板费按面积折算。批次费已预留顶面阶梯钢网 200 元、底面钢网 50 元。计入主板、贴片、X 光预留、电池、三副天线、壳、软托、充电托、总装、SIM 和 5% 变动备损。不含项圈、流量、服务端、开模、射频调试和认证。价格输入只在本页计算，未提交订单。实际拼板、料价和费用以工厂回单为准。</p>
</section>
<section class="life" id="power">
<div class="line"><h2><span class="num">02</span>不同情形能用多久</h2><a class="out" href="design/Budget.pdf">计算明细</a></div>
<div class="part">
<div>
<h3>日常佩戴</h3>
<div class="row"><label for="health">可用电量</label><select id="health"><option value="3">80% · 172 mAh</option><option value="2">75% · 161.25 mAh</option><option value="1">70% · 150.5 mAh</option><option value="0">65% · 139.75 mAh</option></select></div>
<div class="row"><label for="home">在家暂关 4G</label><select id="home"><option value="0">8 秒回网</option><option value="1">20 秒回网</option><option value="2">28 秒回网</option><option value="3">46 秒超时退避</option><option value="4">飞行底流偏高</option></select></div>
<div id="daily" aria-live="polite"></div>
<small>典型一天假设静止 22 小时，活动 2 小时。暂关 4G 默认关闭，需满足围栏、静止、热点与网络条件。再次入网慢，节电收益会消失。断网期间无法实时上报。</small>
</div>
<div>
<h3>外出寻找</h3>
<div class="row"><label for="net">4G 信号</label><select id="net"><option value="0">常规</option><option value="5">弱网</option></select></div>
<div class="row"><label for="reply">位置提交</label><select id="reply"><option value="1">持续成功</option><option value="0">全部失败</option></select></div>
<div id="hunt" aria-live="polite"></div>
<small id="search_note"></small>
</div>
</div>
<p class="notes">两组分别从满电起算，不能相加。可用率两组共用，其余参数只影响所在列。结果来自程序调度与假设电流，电池内阻、气温、搜星遮挡和网络重试都会影响实机表现。</p>
</section>
<section id="files">
<div class="line"><h2><span class="num">03</span>从试装到首板</h2><a class="out" href="README.md">工程说明</a></div>
<div class="book">
<div><h3>试装与机身</h3>
<a href="case/Scale-100.pdf" data-fmt="PDF">1∶1 外形纸样</a>
<a href="case/Trial.stl" data-fmt="STL">无电试装块</a>
<a href="case/Fit-card.pdf" data-fmt="PDF">220 / 240 / 260 mm 弧面检具</a>
<a href="case/Grip.stl" data-fmt="STL">10 mm 织带软托</a>
<a href="case/Grip12.stl" data-fmt="STL">12 mm 织带软托</a>
<a href="case/Moon-fit.step" data-fmt="STEP">整机装配</a>
<a href="case/Dock-fit.step" data-fmt="STEP">离体充电座</a>
<a href="case/Patterns.pdf" data-fmt="PDF">切片与定位</a>
<a href="case/Ends.pdf" data-fmt="PDF">电池与天线焊点</a>
<a href="case/Pack.pdf" data-fmt="PDF">电池包询价图</a>
<a href="case/README.md" data-fmt="MD">外壳分件与装配</a></div>
<div><h3>电路与制板</h3>
<a href="hardware/Schematic.pdf" data-fmt="PDF">整机原理图</a>
<a href="EDA/MiaoTag-A5/MiaoTag-A5.eprj3" data-fmt="EDA">嘉立创工程 · 保留同目录</a>
<a href="hardware/Assembly.html" data-fmt="HTML">双面交互装配图</a>
<a href="hardware/Assembly.pdf" data-fmt="PDF">贴片方向检查</a>
<a href="hardware/Fab.pdf" data-fmt="PDF">制板核对单</a>
<a href="hardware/RF.pdf" data-fmt="PDF">三路天线与回流</a>
<a href="hardware/BOM.csv" data-fmt="CSV">板上器件清单</a>
<a href="hardware/Accessories.csv" data-fmt="CSV">板外采购清单</a>
<a href="hardware/Stencil.pdf" data-fmt="PDF">双面钢网与开口评审</a>
<a href="hardware/CPL.csv" data-fmt="CSV">贴片坐标</a>
<a href="hardware/README.md" data-fmt="MD">生产资料与风险</a></div>
<div><h3>刷写与验证</h3>
<a href="fixture/Setup.pdf" data-fmt="PDF">探针治具与连接</a>
<a href="fixture/Wired-fit.step" data-fmt="STEP">带线夹具</a>
<a href="fixture/README.md" data-fmt="MD">首板自检说明</a>
<a href="fixture/Check/main.lua" data-fmt="LUA">独立自检程序</a>
<a href="firmware/Prepare.html" data-fmt="HTML">生成私有脚本包</a>
<a href="firmware/README.md" data-fmt="MD">底包选择与刷写步骤</a>
<a href="index.html" data-fmt="HTML">手机控制与演示</a>
<a href="receiver/README.md" data-fmt="MD">可选的远程接收端</a>
<a href="validation/Bench.md" data-fmt="MD">样机实测方法</a>
<a href="validation/README.md" data-fmt="MD">复核与测试范围</a>
<a href="validation/Checks.txt" data-fmt="TXT">离线检查记录</a></div>
</div>
</section>
</main>
<footer class="split"><span>MiaoTag A5　/　Air8000A　·　设计与模拟资料　·　完整解压后离线使用</span><a href="#top">回到顶部 ↑</a></footer>
<script>
'use strict';
const data=/*@embed*/null;
const el=id=>document.getElementById(id),setText=(id,t)=>el(id).textContent=t;
const captions={
 Studio:el('caption').textContent,
 Compare:'左为上一版 Air，右为 A5。两只参考猫、项圈宽度和相机比例相同。此图按模型渲染，不能代替实物试戴。',
 Profile:'以项圈内周 240 mm 为参考。左侧最大径向突出 20.38 mm，右侧 14.48 mm，约减少 29%。',
 Inside:'主板与电芯分别放在左右斜面上，两者都保持平直。点「旋转与拆解」可以在模型里单独看三条天线引线。',
 Back:'软托配合四个固定柱，兼容 10 mm 或 12 mm 织带。摘下充电，不要影响原有安全脱扣。',
 Stand:'三种项圈内周的无电试装检具。用试装块和软托检查间隙、滑移与干涉，实际佩戴需另行评估。'
};
document.querySelectorAll('[data-view]').forEach(button=>button.addEventListener('click',()=>{
 const k=button.dataset.view,path='visuals/'+k+'.png';
 for(const item of document.querySelectorAll('[data-view]'))item.setAttribute('aria-pressed',item===button);
 el('pic').src=path;el('pic').alt=button.textContent+'示意图';el('big').href=path;
 setText('caption',captions[k]);
}));
const yuan=x=>'¥'+x.toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2});
const fields=['qty','batch','module','battery','fees','own','xray'],starter=data.price;
function reprice(){
 const invalid=fields.find(key=>!el(key).validity.valid);
 el('compare').hidden=!!invalid;
 for(const b of document.querySelectorAll('#presets button'))b.setAttribute('aria-pressed',+b.textContent===el('qty').valueAsNumber);
 if(invalid){
  for(const id of ['price','gap','grand','units','room','extra'])setText(id,'—');
  setText('suggest',invalid==='qty'?'请输入 1 到 10000 的整台数量。':'请输入非负金额，保留至多两位小数。');
  el('suggest').classList.add('high');return;
 }
 const n=+el('qty').value, pack=+el('battery').value,fees=+el('fees').value;
 const selected=+el('batch').value,p=starter;
 const [label,,,k]=data.panels[selected];
 const accessories=p.access-(p.pack+p.cellular+p.ble+p.sat)+pack-(el('own').checked?p.sim:0);
 function total(count,plan=selected){
  const [,w,h,k]=data.panels[plan];
  const bare=p.bare*6*w*h/(74*92*k);
  const board=p.pcba-p.bare+bare+(el('xray').checked?p.xray:0)+(+el('module').value-p.chip);
  const fitted=Math.max(2,Math.ceil(count/k))*k,left=Math.max(0,5*k-fitted);
  const sum=(fitted*board+count*accessories)*(1+p.margin)+left*bare+fees;
  return {plan,sum,fitted,left,price:sum/count,board,bare};
 }
 const options=data.panels.map((_,i)=>total(n,i));
 const {sum,fitted,left,price,board,bare}=options[selected];
 const best=options.reduce((x,y)=>x.sum<y.sum?x:y);
 for(const b of document.querySelectorAll('[data-plan]')){
  b.setAttribute('aria-pressed',selected===+b.dataset.plan);
  b.querySelector('b').textContent=yuan(options[+b.dataset.plan].price);
 }
 const method=['单板加边需确认，','四拼','六拼'][best.plan];
 setText('cheapest',method+(sum-best.sum>=.005?'整批可再省 '+yuan(sum-best.sum)+'。':'在三种方案中预算最低。'));
 const diff=p.goal-price,cap=pack+diff/(1+p.margin);
 const fits=diff>0;
 setText('price',yuan(price));setText('gap',fits?'每台余 '+yuan(diff):'每台超 '+yuan(-diff));
 setText('grand',yuan(sum));setText('units',fitted+' 块 / '+left+' 块');
 setText('room',cap>0?yuan((Math.ceil(cap*100-1e-9)-1)/100):'其他成本已超标');
 el('price').classList.toggle('high',!fits);el('suggest').classList.toggle('high',!fits);
 let first=k;
 while(first<=10000&&total(first).price>=p.goal)first+=k;
 let note=first<=10000?label+'，按整拼交付时首次低于目标为 '+first+' 台。':'一万台内，按这组报价仍无法低于目标。';
 if(first<=10000&&k>1)note+='不足整拼也要补齐板数，增加一台可能反而更贵。';
 if(k===1)note+='需工厂确认单板加宽工艺边可做。';
 setText('suggest',note);
 setText('extra','实贴每块按 '+yuan(board)+'，板外每套按 '+yuan(accessories)+'。未贴裸板另计 '+yuan(left*bare)+'。');
}
for(const b of document.querySelectorAll('[data-plan]'))b.onclick=()=>{el('batch').value=b.dataset.plan;reprice()};
for(const key of fields)el(key).addEventListener('input',reprice);
for(const b of document.querySelectorAll('#presets button'))b.onclick=()=>{el('qty').value=b.textContent;reprice()};
el('reset').onclick=()=>{
 for(const id of fields){const i=el(id);if(i.type==='checkbox')i.checked=i.defaultChecked;else i.value=id==='batch'?'2':i.defaultValue}
 reprice();
};
function renderBars(dst,rows,max){
 const parent=el(dst);
 parent.replaceChildren();
 for(const [label,h] of rows){
  const block=document.createElement('div');block.className='bar';
  block.innerHTML='<div class="split"><span></span><b></b></div><div class="track" aria-hidden="true"><div></div></div>';
  block.querySelector('span').textContent=label;
  block.querySelector('b').textContent=(Math.round(h*100+1e-9)/100).toFixed(2)+' 小时';
  block.querySelector('.track div').style.width=Math.min(h*100/max,100)+'%';
  parent.append(block);
 }
}
function replan(){
 const v=+el('health').value,w=+el('net').value,s=el('reply').value==='1';
 const capacity=data.mah*(65+5*v)/100;
 const daily=i=>capacity*24/data.life[i];
 const trail=i=>data.trail[i+w][v];
 renderBars('daily',[
  ['标准日常',daily(4)],
  ['省电日常',daily(9)],
  ['省电并在家暂关 4G',capacity*24/data.nap[+el('home').value]],
  ['省电 · 无家庭热点',daily(15)],
  ['省电 · 弱网',daily(16)],
  ['省电 · 弱网且无热点',daily(17)]
 ],65);
 const lanes=[['标准快速',trail(0)],['省电快速',trail(1)]];
 if(s)lanes.push(['标准长时',trail(2)],['省电长时',trail(3)]);
 else lanes.push(['省电长时 · 未达降频条件',trail(4)]);
 renderBars('hunt',lanes,16);
 setText('search_note',s?'按持续离围栏圆心约 600 m 估计。长时模式需单独开启，连续成功上报且同区停留足够久才会逐步降频。':'全部提交失败时，长时模式也不会降频。估算仅表示设备可运行多久，远端不会收到新位置。');
}
for(const id of ['health','net','home','reply'])el(id).addEventListener('change',replan);
reprice();replan();
</script>
</html>
