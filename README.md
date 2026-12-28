# 喵迹 A7 · Air8000A 双平板猫用定位器

## [三维展厅](https://zhe979799.github.io/MiaoTag/)与物料清单

| 版本及交互模型 | 每台板级 BOM | 电池、天线、结构件与服务 |
| --- | --- | --- |
| [A5](https://zhe979799.github.io/MiaoTag/a5/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/Accessories.csv) |
| [A6](https://zhe979799.github.io/MiaoTag/a6/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Main/BOM.csv) · [USB 板 6 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/USB/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Accessories.csv) |
| [A7](https://zhe979799.github.io/MiaoTag/a7/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Accessories.csv) |

板级件数按 Quantity 合计。A6 整机附件中的 USB 小板预算与小板单独报价不能重复计入。附件目标价与样机参数待实物确认。

**A7 把两块功能板真正叠起来了。** 31 × 26 mm 的核心板放在靠颈侧，31 × 12.6 mm 电源板覆盖前半部。电池紧挨电源板，不再单独垫高一层。机身前缘用普通 USB-C 线充电，不需要专用充电座。当前是做过数字校核的工程设计，未打样、烧录实机或给动物试戴。

[打开离线 3D 和剖面](Start.html) · [一页总览](design/A7.pdf) · [纸样与装配图](design/Scale.pdf) · [手机控制页](index.html) · [电路总图](hardware/System.pdf) · [可编辑预算](design/Budget.xlsx)

![双板、电池、外壳、USB-C 与穿带桥](visuals/A7.png)

## 佩戴尺寸

壳体为 **35.47 × 34.26 × 16.42 mm**，顺序是沿织带、跨织带、机身厚度。含穿带桥总厚 19.03 mm，金属座口比壳边多 0.06 mm。预计重约 19.6 g，含电池、卡和壳，不含项圈。两块板厚均为 0.8 mm，背面净空 4.12 mm，电源板和核心板共用约 391 mm² 的平面空间。合并后的 PCB 投影与核心板相同。

A7 比上一版 Mini 含安装件薄 3.01 mm，包围盒体积约少 15%。宽度沿项圈增加 0.91 mm，跨带减少 1.61 mm。按 240 mm 内周、1 mm 织带模拟，离颈最远约 19.68 mm，比 Mini 少 0.58 mm。平板两端更容易突出，若优先贴合颈部，原 Moon C 的参考突出约 14.48 mm。三者重量估算接近。

[成猫比例示意](visuals/Wear.png) · [侧面](visuals/Profile.png) · [穿带](visuals/Belt.png) · [充电插线](visuals/Charging.png) · [双板](visuals/Boards.png) · [机内](visuals/Inside.png) · [分解](visuals/Exploded.png)

推荐先打印 [1∶1 纸样](design/Scale.pdf)第一页，检查 50 mm 校准线。再用两件外壳、一个双板量块及两种厚度的电池量块在模拟颈圈试装。参考 10 或 12 mm 宽、约 1.0 mm 厚的可穿入织带，不能遮挡安全脱扣。1.2 mm 织带在参考圆周上会干涉。当前未做跌落、勾挂、夹毛、防水、宠物安全或认证验证。

## 文件与工作顺序

将工程完整解压，保留子目录。在本机打开 Start.html 查看六种视图，拖动旋转、拉开两板，或选 USB-C、卫星天线、连接铜柱、模组与电池观察剖面。

| 任务 | 入口 |
|---|---|
| 试外形和双板间距 | [无电试装说明](case/trial/README.md) · [两件壳和两支撑](case/print/) · [试装量块](case/trial/) |
| 改装配 | [整机 STEP](case/A7-assembly.step) · [叠板 STEP](case/A7-pcb-stack.step) · [结构与装配](case/README.md) · [参数源码](design/CAD/README.md) |
| 修改电路 | [核心板工程](EDA/MiaoTag-A7-Core/MiaoTag-A7-Core.eprj3) · [电源板工程](EDA/MiaoTag-A7-Power/MiaoTag-A7-Power.eprj3) · [跨板接线](hardware/Interconnect.csv) |
| 询价与制样 | [硬件说明及两板文件](hardware/README.md) · [钢网工艺](hardware/Process.pdf) · [非贴片物料](hardware/Accessories.csv) · [线束](case/Harness.csv) |
| 烧录和首件 | [夹具 PDF](fixture/Setup.pdf) · [针床与首检程序](fixture/README.md) · [固件整理页](firmware/Prepare.html) · [程序说明](firmware/README.md) |
| 控制与远传 | [手机端与演示](index.html) · [可选接收端](receiver/README.md) |
| 验证 | [结果和复查脚本](validation/README.md) · [首件波形与续航测量](validation/Bench.md) · [文件校验](SHA256SUMS) |

Core 和 Power 各自的 .eprj3 都要连同同级 sch 和 pcb 保留。核心板用四层铜，电源板用两层铜。两板背面相对，以两根铜线连接 VBAT 和地，绝缘支架承受插拔力。两块板的 J7.1 和 J8.1 对应电源正，J7.2 和 J8.2 对应地。必须先各自检查，再叠放。**J201 仅供 5 V 充电，插线后定位负载切断，拔线重启。** 烧录用核心板测试点，先于叠板完成。

## 使用和续航

- 控制程序为 LuatOS 007.000.000，广播名 MiaoTag-A7。Air8000A 负责蜂窝、蓝牙、Wi-Fi、GNSS 与三轴加速度采集。北斗等卫星用于定位，远传由 SIM 蜂窝数据承担。Wi-Fi 扫描用于识别已登记的家中热点。离家、运动、失去可信热点或定位不可靠时，程序按策略恢复搜星。三轴加速度用于判断活动，地面速度由卫星定位提供。
- 可直接在控制页选演示，查看围栏、运动、位置和电池。连接实物建议 Android Chrome 加受信任 HTTPS，浏览器需支持 Web Bluetooth。通过 Prepare.html 在私有环境为每台生成独立配置，再用匹配的合宙底层和 Luatools 烧录。没有附带真实密钥、厂商底层、SIM、已部署服务或定位数据。低功率蜂鸣功能默认关闭，只允许台架测声。
- 以 215 mAh、80% 可用容量、每天静止 22 小时和活动 2 小时、信号正常且家庭热点有效估算，常规约 40 小时，续航模式约 52 小时。省电模式在无热点且弱信号时约 23 小时。持续快速寻找约 4 小时，弱信号约 2.5 小时。[日常假设](design/Day.csv) · [持续寻找](design/Search.csv) · [不同可用容量](design/Usable-search.csv)。这些值来自模型，需用机内总电流和真实网络修正。

## 人民币成本

[表格](design/Budget.xlsx)按两块裸板、四个贴装面、53 个实贴件、电池、三副天线、壳、装配、SIM 和 5% 备损估算。参数参考[合宙选型](https://docs.openluat.com/SelectionGuide/SelectionGuide/)和[嘉立创标准型价格示例](https://www.jlc.com/portal/server_guide_4018.html)，未正式询价或下单。可查[静态预算](design/Budget.pdf)及[贴片料明细](design/parts.csv)。

| 成品数 | 估计每台 | 影响项 |
|---:|---:|---|
| 5 | 542.65 元 | 假定核心板起贴 12 块、电源板 20 块，整拼余量分摊。若按件贴，约 450.88 元 |
| 60 | 157.97 元 | 每批固定费用暂估 1,478 元 |
| 90 | 149.75 元 | 在本组假设下几乎没有涨价空间 |
| 100 | 149.33 元 | 核心板按 102 块计 |
| 120 | 145.65 元 | 每台约余 4.35 元，电池与三副天线按合计 43 元 |
| 150 | 143.19 元 | 两块板均可按整拼分摊 |

120 台时若电池和天线合计贵 10 元，每台约 156.15 元。若单独增加整批专项费 1,200 元，每台约 155.65 元。未计开模、射频开发、认证、税费差额、流量套餐或服务器。小批首件优先验证空间和电源，当前不能承诺 150 元以内。

## 制作前的关键条件

1. 215 mAh 采用高倍率裸电芯规格作尺寸参考，带 PCM 和 10 kΩ B3950 NTC 的三线成品包尚待签样。限界 29.14 × 17.80 × 7.72 mm，最大预留到 8.22 mm。组装前确认包输出可安全隔离和唤醒。禁止带电焊接或用挤压软包换取空间。
2. 核对首板极性、供电压降、保护温度、NTC 断短路停充、漏电、上电和拔线重启。2 A 仅为脉冲验收设计点，需电池厂家指定脉宽和条件。充电从动物身上取下，保持干燥。
3. 天线均在壳内，LTE 绕后壁，蓝牙与 Wi-Fi 在右壁，有源北斗/GPS 朝上盖。三路实装匹配、佩戴环境衰减、卫星解算与 LTE 发射须实测。接电池前先检查装配公差、焊点、胶、绝缘和织带。所有渲染、功耗及费用均为工程参考。
