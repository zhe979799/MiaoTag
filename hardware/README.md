# 喵迹 A8 · 复用 A7 双板 · 电路、生产文件与首件验收

[整机与双板原理图](System.pdf)　[跨板接线表](Interconnect.csv)　[钢网与工艺说明](Process.pdf)　[非贴片物料](Accessories.csv)　[电池与线束装配顺序](../case/README.md)

两块独立刚性板，设计可供制样评审。须保留每个 .eprj3 同级的 pcb 与 sch 文件夹，在嘉立创 EDA 专业版中分别打开。单板都有完整原理图、PCB 和独立生产文件。两板有意共用 VBAT 与 GND，网络通过两根实心镀锡铜线跨接。打样前按本页检查器件、叠层、极性、天线与电池限界。

| 文件或工艺 | Core · 核心板 | Power · 电源板 |
|---|---|---|
| 专业版工程 | [MiaoTag-A7-Core.eprj3](../EDA/MiaoTag-A7-Core/MiaoTag-A7-Core.eprj3) | [MiaoTag-A7-Power.eprj3](../EDA/MiaoTag-A7-Power/MiaoTag-A7-Power.eprj3) |
| 原理图与板面 | [原理图](Core/Schematic.pdf) · [顶](Core/PCB-top.png) · [底](Core/PCB-bottom.png) | [原理图](Power/Schematic.pdf) · [顶](Power/PCB-top.png) · [底](Power/PCB-bottom.png) |
| 裸板 | [CAM 压缩包](Core/Gerber-A7-Core-CAM.zip) · [板框](Core/Outline.dxf) · [电测](Core/IPC-D-356A.dat) | [CAM 压缩包](Power/Gerber-A7-Power-CAM.zip) · [板框](Power/Outline.dxf) · [电测](Power/IPC-D-356A.dat) |
| 贴片 | [BOM](Core/BOM.csv) · [CPL](Core/CPL.csv) · [不贴](Core/Do-not-place.csv) | [BOM](Power/BOM.csv) · [CPL](Power/CPL.csv) · [不贴](Power/Do-not-place.csv) |
| 检查表 | [焊盘](Core/Pads.csv) · [钢网](Core/Stencil.csv) | [焊盘](Power/Pads.csv) · [钢网](Power/Stencil.csv) |
| 尺寸 mm | 31 × 26，R1.75，4 层，厚 0.80 | 31 × 12.6，R1.05，2 层，厚 0.80 |
| 贴片量 | 正 17、反 15，共 32 件 | 正 7、反 14，共 21 件 |
| 锡膏开口 | 正 136、反 36，共 172 | 正 18、反 37，共 55 |
| 孔槽 | 78 过孔、2 个 Ø0.70 镀通孔，卡座 Ø0.8 与 Ø1 非镀孔各一 | 31 过孔、2 个 Ø0.70 镀通孔、4 个 0.50 × 1.20 镀通槽 |

## 坐标、电源与信号

单板坐标 u、v 按各自顶面朝上、板框左下为原点，单位 mm。将 Core 绕 X 翻转装配，装配坐标 X = u、Y = 26 − v。Power 保持 X = u、Y = v。板间只需两根导体。以下给出标称位置，实际 EDA 输出有 0.1 mil 量化，见接线表。

| 针号 | Core 的 u、v | Power 的 u、v | 用途 |
|---|---|---|---|
| J7.1 ↔ J8.1 | 2.58，15.00 | 2.58，11.00 | 经 Q1、Q2 切换的 VBAT 正 |
| J7.2 ↔ J8.2 | 2.58，16.60 | 2.58，9.40 | 共地 |

- 两根 Ø0.40、长约 6.40、中心距 1.60 的镀锡铜线穿过两板。板间净空 4.12，支架限位后两外侧各露约 0.34。用定位工装防止 180° 误装，先验极性再通电。电源板 J1 朝内，1 脚接保护包正 BAT，2 脚包负，3 脚包内 NTC。不能直接把 BAT 跨到 VBAT。先确认能在包输出隔离状态下装配。
- J201 是 [C52750851](https://item.szlcsc.com/55649267.html)，按[插座图纸](https://atta.szlcsc.com/upload/public/pdf/source/20261201/12D986511A902CF8A6F461176CD5C1FF.pdf)核对板边、脚距和固定脚。B4、B9 接 VBUS，A1、A12 与外壳接地。A5、B5 通过 R201、R202 各自用 5.1 kΩ 1% 下拉，D201、D202 负责 CC 的 ESD，D2 保护 VBUS。参照 [TI 的 USB-C 受电端说明](https://www.ti.com/lit/an/sdaa284/sdaa284.pdf)。普通 5 V 充电，未设计 PD 协商和数据通路。核验两个方向的 A 转 C、C 转 C、压降、ESD 和插拔寿命。
- 正常插线时 VBUS 经过 D1 到 VCHG，U2 给 BAT 充电，同时抬高 Q1、Q2 栅极使定位负载断开。拔线后 R5 放电，负载恢复。R7 把开机脚拉低，主机应重启。验证 5 V 低端、肖特基压降、线损、满电、低温、插拔抖动和掉电状态。LED1 在壳内，只能作开壳观察。充电须摘下、干燥并在有人照看时进行。
- 核心板 [TP1 至 TP10](../fixture/README.md) 用于下载和调试。TP2 仅检测电脑 USB 5 V，和 J201 完全分开。背面 TP11、TP12、TP13 分别为 I²C1 SCL、SDA、GND，对应 U1.66、U1.67 和地。可在叠板前试接 SHT40，需自备匹配的电源与上拉，无独立电源针。加器件后要重做干涉、供电和固件检查。
- 选用 [Air8000A](https://docs.openluat.com/air8000/product/shouce/) 全功能版本，控制、蜂窝、卫星定位、蓝牙、Wi-Fi 和运动检测使用模块内资源。DA221 提供三轴加速度，地速来自卫星定位，未集成能直接输出空间三轴速度的传感器。近距网页靠 BLE，蜂窝远传需要可用的实体卡和接收端。
- J6 按 [NANOSIM-6P-H135](https://atta.szlcsc.com/upload/public/pdf/source/20251209/43B03665A4E7D830AF1AF34E1C8C4508.pdf) 设计。从 Core 的 u = 0 边向 +u 送入 4FF SIM，中心 v = 6.47。C1、C2、C3、C5、C7 为供电、复位、时钟、地、数据，C6 空置。断电时核对缺角并在装壳前插卡。BZ1 是 [4 kHz 压电蜂鸣器](https://atta.szlcsc.com/upload/public/pdf/source/20250627/44ABA89DAB100D71336E19E8B6902325.pdf)，经 U1.30、R14、C21 驱动，R15 泄放。默认静音，无对颈出声孔。

## 天线布置

三路天线全在非金属壳内，无外露天线孔。只有 USB-C 从前缘开口。每路 50 Ω 微同轴按 Ø0.81 预留，焊盘 2 接芯线，1 和 3 接屏蔽。按 [天线采购限界](Accessories.csv) 和 [线束中心线](../case/Harness.csv) 签样，缩短剥线处未屏蔽段。印制天线实物形状及射频性能须供应商按成品复核。

| 焊点 | 模组引脚与板上网络 | 位置 |
|---|---|---|
| J3 | U1.33 → R8 初装 0 Ω，C9、C10 空置 | 后壁 LTE 柔性天线，绕两角，中心 R2.70 |
| J4 | U1.51 → R9 初装 0 Ω，C11、C12 空置 | 右壁 2.4 GHz 柔性天线，蓝牙与 Wi-Fi 共用 |
| J5 | U1.62 → C8 33 pF 隔直，U1.64 经 L1 47 nH 送偏置，C13、C14 空置 | 电源板上方的有源北斗/GPS，陶瓷面朝外 |

J5 带直流。按实际天线核对偏置电压、电流和天线地，保护仪器输入。无源天线不可直接套用本版。核心板表层约 0.035 mm 铜，至第一内层地介质约 0.0994 mm，射频线宽目标 0.155 mm。厂商须按量产叠层、阻焊和侧铜重新算 50 Ω 并出阻抗条。地投影检查见 [RF.json](../validation/RF.json)，不能替代阻抗或天线效率测量。整机装卡、电池和织带后，在空旷及仿颈条件下复核三路匹配、灵敏度、共存、北斗实际参与解算、不同运营商入网及弱信号重连。避免大块金属饰盖与含导电填料的壳体。

## 生产评审

1. 两份独立 CAM 均为单板坐标。分别给板厂，Core 四层 0.8、Power 两层 0.8，不混拼。每包只有一份完整镀通钻孔数据，已去除重复的仅过孔文件。Core 另有 NPTH。Power 的 G85 四槽必须镀铜，不能当圆孔。板厚应按成品确认。预算试算按 2 × 3 和 2 × 5 加工艺边，最终拼板、定位标记、连接筋、路由避让和掰板方向由工厂确认。
2. 对应 BOM.csv 与 CPL.csv 按单板导入。PickPlace-raw.tsv 只作追溯，CPL.csv 去掉手工和空置件，并按 J201 壳体中心而非焊盘重心校正。首件核对 J201 中心 (22.95, 2.07)、朝向、吸嘴、四固定脚及流焊工艺。核对 U1 的 104 焊盘、脚 1 标志和 U2.9 地。Q1 和 Q2 的 1、2、3 依次为 G、S、D，D1 和 LED1 的 1 脚为阴极。不得用不匹配的库封装自动替换。
3. 按[合宙硬件手册](https://docs.openluat.com/air8000/product/file/Air8000%E7%A1%AC%E4%BB%B6%E6%89%8B%E5%86%8CV1.8.pdf)和[钢网沟通图](Process.pdf)评估顶面模组区域 0.20 mm 加厚，其他区域及其余三面暂按 0.10 mm。先做 Core 背面，模组最后回流。核验卡座及蜂鸣器二次耐温。Power 的 GBP 当前是 U2.9 全窗，建议与厂家评估四窗、SPI 和 X 光空洞率。工艺图的分窗提议没有替换原始 Gerber。
4. 贴片后分板电测，再上电。验证烧录触点、板间孔、充电座绝缘和应力，特别注意壳脚补焊不要碰到 Frame。走线、天线、SIM、绝缘及电池焊接顺序见[结构说明](../case/README.md)。完成开壳全功能验证后再粘接。

## 供电和热保护

- 按[合宙供电资料](https://docs.openluat.com/air8000/luatos/hardware/vbat/)使用单节 4.2 V 充电体系，禁止向 VBAT 接 USB 5 V。模块电压范围 3.3–4.35 V，供电能力要大于 1 A。测试中 3.3–4.30 V 为项目板端检查窗。U1.7、U1.8 均需实测。C3、C7 为两颗标称 100 µF 的 [1206 MLCC](https://product.samsungsem.com/mlcc/CL31A107MQHNNN.do)，须检查直流偏压、电压纹波和实际有效容量。
- 按[两板直流估算](../design/Voltage.json)，20 ℃ 下两板、MOSFET 和铜线合计约 37.67 mΩ。以 3.65 V 起点、2 A 瞬态、带引线和保护板的电池阶跃等效 100 mΩ 举例，模组端约 3.375 V。扣除最低电压和 50 mV 预留后，额外阻抗余量只有约 12.33 mΩ。此例未验证焊接、温漂、瞬态电感、保护板动作、老化或电池允许脉宽。量测见 [Bench.md](../validation/Bench.md)，不能为通过测试短接保护。
- 采购目标 210 mAh，含保护板及 10 kΩ B3950 NTC 的三线整包不超过 28.90 × 16.10 × 7.40 mm，限高 7.90 mm。尚未定品。需支持 150 mA 充电，2 A 相当于约 9.52 C，要求供应商明确该脉冲的时长、间隔、温度、电量、保护板阈值与寿命后能力。例如 [PD651723](https://www.pdbattery.com/tiny-size-lipo-battery-200mah-pd651723.html) 带保护板规格虽小，200 mAh、2 C 峰值仅 0.4 A，不可替用。签样前验证包含 PCM、NTC、绝缘与出线后的长宽高，并有安全的断电装配方案。
- 按 [TP4056-42-ESOP8 数据表](https://pdf.voron.ua/files/pdf/micoshema/1809261820_TOPPOWER-Nanjing-Extension-Microelectronics-TP4056-42-ESOP8_C16581.pdf)，R1 = 10 kΩ 估计约 120–130 mA。按成品包允许充电电流、恒压容差、终止电流和温区验证，检查欠压、插拔、温升、再充及漏电。若不允许此充电倍率需改 R1 和相关检查。
- NTC 与包负相连，10 kΩ B3950。R2 上拉 6.8 kΩ，R3 下拉 1 MΩ，R4 串联 470 Ω。按 TEMP 80% 和 45% 的标称条件，冷、热截止点约 3.86 / 40.84 ℃。[128 组假设](../design/Power.json)给出 0.62–4.45 ℃ 和 40.14–43.85 ℃，须以器件规格、实测偏差及包温滞后校核。J1.3 开路时分压约 99.3%，短到包负时约 6.46%。由合格人员使用电池模拟器和热敏模拟负载验证两者都停充。任何一种故障未能停充都应先修改电路。禁止直接把 TEMP 接地或旁路电池保护。
- 先台架验证过流、保护关断、4G 突发、低电量、充电、壳内温升与信号。当前未验证实物安全、防水等级、射频暴露、认证或动物适佩性，不直接封装给宠物佩戴。
