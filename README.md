# 喵迹 A6 · 双板 USB-C 猫用定位器

## [三维展厅](https://zhe979799.github.io/MiaoTag/)与物料清单

| 版本及交互模型 | 每台板级 BOM | 电池、天线、结构件与服务 |
| --- | --- | --- |
| [A5](https://zhe979799.github.io/MiaoTag/a5/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/Accessories.csv) |
| [A6](https://zhe979799.github.io/MiaoTag/a6/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Main/BOM.csv) · [USB 板 6 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/USB/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Accessories.csv) |
| [A7](https://zhe979799.github.io/MiaoTag/a7/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Accessories.csv) |

板级件数按 Quantity 合计。A6 整机附件中的 USB 小板预算与小板单独报价不能重复计入。附件目标价与样机参数待实物确认。

**先试 Moon C 弧形。** 如果项圈上可用的连续长度不足 48 mm，Mini 小方形可缩短约 13 mm，代价是向外多突出约 5.8 mm。两款都使用 Air8000A、同一块 215 mAh 电池和普通 5 V USB-C 充电线，取消专用充电座。工程已完成模型及设计文件检查，尚未制作和验证实物。

[打开 3D 对比](Start.html) · [交互剖面](Start.html#section-view) · [外形对照](design/Compare.pdf) · [纸样](design/Scale.pdf) · [桌面试形](case/Trial.md) · [整机原理图与接线](hardware/System.pdf) · [手机蓝牙页](index.html) · [整机预算](design/Budget.xlsx)

![左为 Moon C，右为 Mini，同尺度 CAD 渲染](visuals/Mini-Pair.png)

## 两种布局怎么选

| 项目 | Moon C 弧形 | Mini 小方形 |
| --- | --- | --- |
| 取舍 | 贴合参考弧面，卫星天线面朝外 | 沿项圈少占 13.17 mm，卫星天线侧放 |
| 结构 | 主板与电池沿弧面分布，小板叠在模组旁的上方空间 | 主板在上，电池与小板并排置于下方 |
| 外包尺寸（沿项圈 × 跨织带 × 厚） | 47.73 × 33.61 × 16.54 mm | 34.56 × 35.87 × 22.04 mm |
| 参考内周 240 mm，离颈最大突出 | 14.48 mm | 20.26 mm |
| 估重，含 10 mm 软托和电池，不含项圈 | 19.61 g | 19.63 g |
| 对应装配 | [STEP](case/MoonC-assembly.step) · [分解](visuals/Exploded.png) | [STEP](case/Mini-assembly.step) · [分解](visuals/Mini-Exploded.png) |

Mini 的长宽包围矩形缩小约 23%，按试形实心件计算的外形体积反而增加约 14%。所以选型时先看侧面。原 A5 主板和电池尺寸都没有变，Moon C 加入 USB-C 后厚度与 A5 一致，口沿使跨织带方向多出 0.07 mm。两个版本都没有靠削减电池来减重。小板、插座、软线和绝缘件合计暂按 0.82 g，最终需要称重。

[沿充电口看厚度](visuals/Mini-Profile.png) · [成猫比例示意](visuals/Mini-Wear.png) · [侧面佩戴示意](visuals/Mini-OnCat.png) · [普通线插入示意](visuals/Wired.png)

![正对充电口的同尺度轮廓](visuals/Mini-Profile.png)

![穿过两款 USB-C 口的实际剖面](visuals/Section.png)

两块 PCB 与每块 PCB 内的铜层是两个概念。主板已经双面贴装，保留四层铜可继续使用现有布线和射频参考地。改成两层铜需要重新布线，并不会自动缩小器件占地。本版把充电插座、CC 下拉和静电保护放在独立双层铜小板上。两块板用两根绝缘软线连接，省去板间插座高度。

正圆扁饼受主板对角线约束。按主板居中平放，R1.75 圆角、0.42 mm 单边安装余量和 0.85 mm 硬壳计算，外径下限约 41.57 mm。此数尚未计入天线、固定件与 USB-C 周边空间。早期方形 [Pebble](case/Pebble-assembly.step) 为对照样，未完成全部线束和支撑。它的厚度为 25.26 mm，Mini 将卫星天线移至侧面后减薄了 3.22 mm。

## 工程入口

完整解压，保留目录层级。离线查看先打开 Start.html。浏览器有 WebGL 和 gzip 解压接口时可旋转，切换双板、拆盖、爆炸和插线。向下滚至“剖开看双板”，拖动滑杆可分别沿项圈或跨织带剖切两款机身。文件链接使用相对路径。

| 需要核对 | 文件 |
| --- | --- |
| 嘉立创 EDA 专业版 | [A5 Rev 5 主板](EDA/MiaoTag-A5/MiaoTag-A5.eprj3) · [A6 供电板](EDA/MiaoTag-A6-USB/MiaoTag-A6-USB.eprj3) |
| 原理图、焊盘、BOM、坐标、CAM | [硬件入口](hardware/README.md) · [主板图](hardware/Main/Schematic.pdf) · [小板图](hardware/USB/Schematic.pdf) · [小板网络查看](hardware/USB/Board.html) |
| 结构、打印与装配 | [装配图及步骤](case/README.md) · [电池图](case/Pack.pdf) · [板外物料](hardware/Accessories.csv) · [可编辑 CAD](design/CAD/README.md) |
| 程序与联调 | [Air8000A 固件](firmware/README.md) · [离线配置](firmware/Prepare.html) · [主板烧录工装](fixture/README.md) · [可选接收端](receiver/README.md) |
| 验证 | [验证记录和缺口](validation/README.md) · [首件供电与续航测量](validation/Bench.md) · [文件完整性](SHA256SUMS) |

主板工程、板上标记、蓝牙设备名 MiaoTag-A5 和程序版本 005.000.004 沿用同一硬件基线。两款无需两份不同的固件。手机控制页可先试演示。实物连接需要支持 Web Bluetooth 的浏览器和安全上下文。无设备时，模拟行为不能证明手机或底层固件兼容。没有在本包中预置私人密钥、SIM 账号、云服务器或上传地址。

定位采用北斗与 GPS 接收，远程回传用中国大陆适用的 LTE 数据 SIM。Wi-Fi 扫描用于识别熟悉的热点，BLE 用于近距离查看与配置。卫星部分没有卫星短报文发射能力。手机页面使用离线坐标示意，设置围栏时先核对坐标系。三轴器件为 DA221 加速度计，用于活动识别，不能直接提供三轴绝对速度。蜂鸣器默认静音。

## 充电和续航

用常规 5 V 供电，J201 仅作充电口。两条 CC 线各有独立下拉，不含 USB 数据或 PD 快充。取下定位器并保持干燥再插线。设计上外部电源接入时主机关机，定位和蓝牙暂停，拔线后重启。LED 在壳内。外壳没有防水等级。需完成正反插、A 转 C 和 C 转 C、温度保护、压降与充满验证。暂不承诺与所有电源和线材兼容。

215 mAh 按可用 80% 计为 172 mAh。以下均为功耗模型。主板供电不变，两款采用同一组基线。实际天线方向和网络状况可能造成明显差别。

| 使用条件 | 预计时长 |
| --- | --- |
| 每日静止 22 h、活动 2 h，熟悉热点可命中，正常蜂窝信号 | 39.74 h |
| 同条件，省电模式 | 51.93 h |
| 省电模式，无熟悉热点且弱网 | 22.82 h |
| 持续远离，标准快速寻找 | 3.92 h |

[日常模型](design/Day.csv)中 A5_h 指所用主板的计算值。[持续寻找](design/Search.csv)和[每分钟数据](design/Search-minute.csv)可核对上报频率影响。省电模式会增加围栏判断与手机发现延迟。

## 成本与打样

沿用主板公开料价快照和工艺假设，含 215 mAh 保护电池、三路天线、SIM、外壳、软托、两块板及装配。取消原每台 8 元充电座，小板总成暂按每台 4 元，额外批费暂按 300 元，变动费用留 5% 备损。主板按 6 拼、最低 12 块贴片和 30 块裸板试算。小板的额外拼板余料、工装和开机费计入新增批费。实际 MOQ、天线定制、外壳样件和返工费用待询。

| 成品数 | 条件预算 / 台 |
| ---: | ---: |
| 12 | ¥244.54 |
| 30 | ¥177.69 |
| 60 | ¥156.65 |
| 100 | ¥149.50 |
| 120 | ¥146.14 |

120 台时，若小板批费分别为 300、600、1,200 元，要严格低于 150 元，小板总成单价按分取整最多分别为 7.67、5.29、0.53 元。批费达到 1,200 元且单价为 4 元时，整机约 153.64 元。小批和单件需单独询价，不应按 120 台推算。尚未取得嘉立创的订单回单。预算未计流量、服务器、通用电源与线材、开模、认证、整机调谐、试错及税差。

[可编辑预算](design/Budget.xlsx)的“单台”B18 和“批费”B12 可换成实际报价。“质量”和“续航”页可换成实测数据。[预算 PDF](design/Budget.pdf)是相同数值的静态快照。[主板元件依据](design/parts.csv)与[板外采购条件](hardware/Accessories.csv)分列。

## 首件边界

实物尚未打样。先用无电试形件、三档检具和电池替身。板厂须复核叠层、钢网、插座槽宽和拼板，电池厂须核定脉冲输出、寿命末期尺寸和温度保护。必须完成插拔与导线拉力、外壳固定、异常充电、射频、皮毛接触和安全脱扣等验证再考虑实戴。不要在宠物身上试验、充电或使用未验证的打印样。
