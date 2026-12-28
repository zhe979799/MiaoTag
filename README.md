# 喵迹 Moon A5 · Air8000A

## [三维展厅](https://zhe979799.github.io/MiaoTag/)与物料清单

| 版本及交互模型 | 每台板级 BOM | 电池、天线、结构件与服务 |
| --- | --- | --- |
| [A5](https://zhe979799.github.io/MiaoTag/a5/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/Accessories.csv) |
| [A6](https://zhe979799.github.io/MiaoTag/a6/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Main/BOM.csv) · [USB 板 6 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/USB/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Accessories.csv) |
| [A7](https://zhe979799.github.io/MiaoTag/a7/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Accessories.csv) |
| [A8](https://zhe979799.github.io/MiaoTag/a8/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Accessories.csv) |

板级件数按 Quantity 合计。A6 整机附件中的 USB 小板预算与小板单独报价不能重复计入。附件目标价与样机参数待实物确认。

**中国大陆全弧形工程样机，主板 Rev 5，应用 005.000.004。** 两片连续弧面壳把平直主板与平直软包电池分放在颈部圆弧的两侧。两片柔性天线贴上盖内壁，北斗 / GPS 有源天线朝外。电池和主板都保持平直。没有外伸天线。可拆软托适配已有的 10 或 12 mm 织带。

请完整解压后打开 [Start.html](Start.html)。可切换佩戴、侧面与内部视图，按批量和报价重算预算，按网络和定位策略比较续航。离线浏览无需注册。另有 [九页图解](design/Guide.pdf)、[可旋转装配](case/Preview.html)和[手机控制页](index.html)。

![整机与织带](visuals/Studio.png)

## 这版的取舍

| 项目 | A5 Moon | 条件 |
|---|---|---|
| 外包 | 47.73 × 33.54 × 16.54 mm | 含 10 mm 软托，沿主轴包围盒 |
| 径向最大突出 | 14.48 mm | 240 mm 内周圆形基准，织带也计入径向距离 |
| 佩戴质量 | 约 18.77 g | PA12 壳、TPU 托、215 mAh 包及 SIM。未计项圈。采用较密的树脂时约 19.33 g |
| 主板 | 31 × 26 × 0.80 mm | 4 层、48 贴装件、双面组装。模组为合宙 Air8000A |
| 常规日用 / 省电 | 约 39.74 / 51.93 h | 172 mAh 可用，22 h 静止、2 h 活动，常规网络，家中热点命中 |
| 持续找回 | 约 3.92 至 4.04 h 快速，13.16 至 15.11 h 长时 | 从满电开始，持续距围栏圆心约 600 m，常规网且位置持续送达 |
| 整机成本 | 120 台估算 147.84 元/台 | 估算余量 2.16 元/台。样机显著更贵，暂未获得工厂报价 |

实际佩戴、称重、充放电和射频结果均待首件测试。按同一圆柱比较 A4 Air，峰值从 20.38 降至 14.48 mm，估重减少 1.76 g。长、宽分别增加 1.03 和 3.40 mm。[与 A4 Moon 的尺寸、克重和容量记录](design/size.json)也保留在包内。A4 Moon 原来更薄约 0.06 mm 的径向突出，A5 把外包长度缩短约 2.27 mm，容量从 200 增至 215 mAh，估重减少约 0.59 g。老版本续航估计的负载假设不尽相同。

![同尺度侧视，左 A4 Air，右 A5 Moon](visuals/Compare.png)

上图按相同内周和相机比例绘制。猫是比例模型，毛发压缩、体型、项圈松量与活动姿态会改变接触。建议先在检具和柔性假颈上测试。实心无电试装块加 10 mm 托按 PA12 估算 20.56 g，略重于装有电路的机身。

## 直接找文件

| 用途 | 入口 |
|---|---|
| 先试大小 | [100% 打印纸样](case/Scale-100.pdf) · [试装块](case/Trial.stl) · [三档弧度检具](case/Arc-stand.stl) · [试装卡](case/Fit-card.pdf) |
| 电路 | [原理图 PDF](hardware/Schematic.pdf) · [可编辑工程](EDA/MiaoTag-A5/MiaoTag-A5.eprj3) · [原理图文件](EDA/MiaoTag-A5/sch/Tracker/MiaoTag.esch2) · [PCB 文件](EDA/MiaoTag-A5/pcb/MiaoTag_A5.epcb2) |
| 板厂评审 | [工艺与风险](hardware/README.md) · [装配查位号](hardware/Assembly.html) · [制板](hardware/Fab.pdf) · [钢网](hardware/Stencil.pdf) · [射频](hardware/RF.pdf) |
| 贴装 | [单套钻带 CAM](hardware/Gerber-A5-CAM.zip) · [BOM](hardware/BOM.csv) · [贴片坐标](hardware/CPL.csv) · [不贴位](hardware/Do-not-place.csv) |
| 外壳和配件 | [装配说明](case/README.md) · [整机 STEP](case/Moon-fit.step) · [上盖](case/Cap.step) · [底壳](case/Shell.step) · [10 mm 托](case/Grip.step) · [12 mm 托](case/Grip12.step) · [充电托](case/Dock-fit.step) |
| 线束与采购 | [板外件](hardware/Accessories.csv) · [电池包询价](case/Pack.pdf) · [电池检具](case/Pack-gauge.step) · [材料与定位](case/Patterns.pdf) · [接头限高](case/Ends.pdf) · [线束表](case/Harness.csv) |
| 烧录与自检 | [针床接线](fixture/Setup.pdf) · [有线夹具](fixture/Wired-fit.step) · [首板步骤](fixture/README.md) · [首板程序](fixture/Check/main.lua) |
| 日常程序 | [准备私人脚本](firmware/Prepare.html) · [LuatOS 应用](firmware/main.lua) · [底层与烧录顺序](firmware/README.md) · [可选接收端](receiver/README.md) |
| 预算与实测 | [可改的 11 页预算表](design/Budget.xlsx) · [PDF 快照](design/Budget.pdf) · [实测数据处理](validation/Bench.md) · [验证方法](validation/README.md) · [本次记录](validation/Checks.txt) |

用嘉立创 EDA 专业版打开工程时请保留整个 `EDA/MiaoTag-A5`，包括 sch、pcb 和 ecfg。原始 Gerber 含重复的过孔钻带，归档备查。工艺评审使用 Gerber-A5-CAM.zip 一份即可。工厂须先核对导出层、钻孔、极性、坐标、引脚方向和阶梯钢网。

## 配好定位器

1. **网页演示**　直接打开 [index.html](index.html)，选演示即可尝试圆形围栏、远离距离、状态和轨迹。北斗和 GPS 提供定位。BLE 用于附近读写，Wi-Fi 扫描已登记的家庭热点，离开后由蜂窝上传。没有卫星上行功能。页面采用本地坐标图，使用 WGS-84，避免直接混填国内地图的 GCJ-02 或 BD-09 坐标。
2. **首板**　先按[硬件检查](hardware/README.md)在台架验证供电，接妥天线。使用 [Check](fixture/README.md) 下的独立应用，不装 SIM 就能做初步自检。再断电装卡、测试注册和 LTE，装壳前再次断电。手焊同轴、装卡和充电接触不要互相遮挡。
3. **正式应用**　先阅读[合宙固件列表](https://docs.openluat.com/air8000/luatos/firmware/)和[程序说明](firmware/README.md)。可选仅本地、蜂窝联调或远程三种配置。通过 [Prepare.html](firmware/Prepare.html) 或 [stage.py](firmware/stage.py) 为单台生成私有文件。下载到设备的是板端脚本和匹配的原厂底层。包内无 .soc、真实密钥、SIM 和服务器证书。不要混用首板程序，也不要把私钥、access.json 和整个工程目录发布到网络。
4. **手机**　安卓 Chrome 通过受信任的 HTTPS 页面由用户点选蓝牙设备。Web Bluetooth 存在浏览器兼容限制，iPhone 的 Safari 通常无法直连。要远程查看，另需能上网的 SIM、用户自己的 HTTPS 接收端和证书。这里只交付代码，未部署服务、开端口或开通套餐。
5. **功耗**　先按标准模式测一整天，再打开省电。可选在家暂关 4G，仅在围栏、静止、热点和网络条件满足时生效。模拟假设 8 秒重入网时日用约 60.79 h，20 秒时约 54.61 h，弱网且无热点的普通省电约 22.82 h。断网期间无法实时上传。长时追踪单独开启，成功上报一段时间后降低刷新频率。各项续航从满电独立估算，不相加。

[DA221](https://docs.openluat.com/air8000/luatos/hardware/gsensor/)测三轴加速度，运动唤醒用于调度。三维速度由卫星地速、航向和高度差推算，垂直方向噪声更大。预留 TP11–TP13 以及可选温湿度驱动，外设另接兼容电源。蜂鸣器默认静音，台架测试短响以评估可闻性、声压和功耗。

## 做多少才接近 150 元

按[合宙公开选型](https://docs.openluat.com/SelectionGuide/SelectionGuide/)的模组参考价 46 元、[嘉立创计价示例](https://www.jlc.com/portal/server_guide_4018.html)及本设计的工艺预留计算。主板含料和加工约 60.16 元，板外件及总装 73 元，变动部分另加 5% 备损。整批固定 962 元含双面钢网预留 250 元。样品报价容易受客供模组、最少拼数、运费和电池定制影响。请在 [Start.html](Start.html) 或 [Budget.xlsx](design/Budget.xlsx) 填入厂商确认值。网页仅在本地试算，不会改写表格。

| 目标成品 | 拼法与实际贴板 | 单台估算 |
|---|---|---|
| 1 台 | 单板加宽工艺边，至少贴 2 块，另有 3 块裸板，需工厂同意 | 1,221.27 元 |
| 1 台 | 四拼，贴 8 块，余板与材料未摊给后续产品 | 1,584.54 元 |
| 12 台 | 六拼，贴 12 块 | 223.74 元 |
| 60 台 | 六拼，贴 60 块 | 155.85 元 |
| 96 台 | 六拼，贴 96 块 | 149.84 元 |
| 100 台 | 四拼，贴 100 块 / 六拼，贴 102 块 | 149.98 / 150.70 元 |
| 120 台 | 六拼，贴 120 块 | 147.84 元 |

120 台约 17,740.37 元。电池和三副天线合计预算 43 元，其他价格不变时上限约 45.06 元。每批另收 1,200 元定制费就会升到约 157.84 元/台。已计板、电池包、三副天线、SIM 卡、壳托、接触充电托和装配。未计项圈、外部 5 V 电源、流量、服务器、开模、试错、射频调谐、认证和新增税费。以上为条件预算，非采购报价。

## 首件放行前

- **电池先签样。** [721726](https://www.batterea.com/li-polymer-battery-pack/) 是裸电芯尺寸参考。保护板、三根线、NTC、绝缘与根部全部装好后，必须核对 17.80 × 29.14 × 7.72 mm 交付外形、全寿命高 8.22 mm 上限、压降和温升。厂商未确认前不要批量购料或靠压紧电池合盖。电池和天线任一超界都应先调整结构。
- **先断电干装。** 验证镂空、线束弯曲、装卡、胶层、机械固定、充电托对中和脱扣。下托须配已有的安全脱扣项圈，不能妨碍原有脱开功能。未通过接触、温升、密封和脱扣测试前不要给动物通电试戴，不戴着充电。
- **再做电气与整机测试。** 供电与充电、两档瞬态压降、定位首次锁定与重捕获、整机射频、在网功耗和湿毛环境都须实测。未给出防水等级。小型天线的效率、蜂鸣器效果和真实续航无法仅由 CAD、程序模拟或裸板走线确认。

