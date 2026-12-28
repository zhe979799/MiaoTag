# 喵迹 A8 · 猫用定位器

[在线 3D](https://zhe979799.github.io/MiaoTag/a8/) · [离线预览](Start.html) · [整机图册](design/A8.pdf) · [1∶1 纸样](design/Scale.pdf) · [手机页](index.html)

![A8 结构与外观](visuals/Pair.png)

面向中国大陆的工程样机设计。A8 复用 A7 的两块刚性 PCB 和板号，更新外壳、电池空间、活动记录、联网调度、手机页及接收端。尚未打样、实测续航或验证动物佩戴。不要直接批量下单。

| 项目 | A7 | A8 |
|---|---:|---:|
| 长 × 宽 × 厚 mm | 35.47 × 34.26 × 16.42 | 35.47 × 32.56 × 15.99 |
| 含穿带桥厚度 mm | 19.03 | 18.48 |
| 估重 g，不含项圈 | 19.56 | 19.07 |
| 电池目标 mAh | 215 | 210 |

两版都按电池 5.4 g 计。最大未决项为定制三线包，含 PCM 和 NTC 须放进 28.90 × 16.10 × 7.40 mm，并验证 2 A 脉冲和 150 mA 充电。采购未确认。实装前还需测射频、压降、温升、插拔、防水和安全脱扣。

## 工程与成本

- [整机原理图](hardware/System.pdf) · [嘉立创 EDA 工程](EDA/) · [双板生产资料、Gerber 与贴片表](hardware/README.md) · [整机装配与打印](case/README.md)
- [核心板 BOM](hardware/Core/BOM.csv) · [电源板 BOM](hardware/Power/BOM.csv) · [整机附件](hardware/Accessories.csv) · [价格明细](design/parts.csv) · [预算工作簿](design/Budget.xlsx)
- [程序与烧录](firmware/README.md) · [本地打包](firmware/Prepare.html) · [可选接收端](receiver/README.md) · [验证记录](validation/README.md)

板上元件约 62.18 元，附件等预算 64.80 元，批费假设 1478 元。按表中拼板和备损模型，120 台约 145.65 元/台，5 台约 450.88 至 542.65 元/台。小批未达到 150 元目标。价格是测算，未取得定制包及贴片实时报价，不含持续流量和服务器支出。

## 主控取舍

依据[合宙选型表](https://docs.openluat.com/SelectionGuide/SelectionGuide/)和[模组说明](https://docs.openluat.com/air8000/product/)，价格仅用于同口径比较。

| 方案 | 取舍 |
|---|---|
| Air8000A，参考 46 元 | 复用 A7 叠板，保留 Cat.1、GNSS 北斗、BLE、Wi-Fi 和[内置 DA221](https://docs.openluat.com/air8000/luatos/hardware/gsensor/)，无需另购加速度计。保留 I²C 测试点供扩展。 |
| Air8000AB，参考 57 元 | 北斗单系统需求才优先考虑，增加约 11 元。 |
| Air780EGP，参考 29.8 元 | 若要保留 BLE 和 Wi-Fi，额外无线 MCU、电源、接口及装配合计需低于 16.2 元才有料价优势。 |
| [Air780EGH](https://docs.openluat.com/air780egh/product/) + [ESP32-C3-MINI-1U](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_cn.pdf) | 17.7 × 15.8 加 13.2 × 12.5，名义面积约 445 mm²，相比 22 × 22 仅少约 8%，未计外围和天线净空。需重画板并验证双芯待机。 |

## 续航和寻找

手机近场优先 BLE。家中有可靠位置、距围栏边缘至少 75 m、强热点且三轴正常时，约一小时上报并取一次指令。附近可通过蓝牙直接请求定位。远程寻找需等下次成功上报，网络中断时可能超时。越界由设备本地判定，正常电压默认在定位后等 45 秒，远离等 20 秒。低压和失锁按保护策略运行。USB-C 插线会切断定位负载。蜂鸣器默认静音。

以下按 210 mAh 可用 80%、22 小时静止和 2 小时围栏内活动估算。无长期联网成本实测。见[任务表](design/Day.csv)、[蜂窝暂关](design/Home.csv)、[Wi-Fi 模拟](validation/test_wifi.py)和[持续寻找](design/Search.csv)。

| 条件 | 预计小时 |
|---|---:|
| 标准，仅识别热点，蜂窝上报 | 46.95 |
| 省电，仅识别热点，蜂窝上报 | 56.20 |
| 省电，扫描热点并暂关蜂窝，回网 8 / 20 秒 | 61.47 / 52.23 |
| 省电，真正连接 Wi-Fi，关联与 HTTPS 共 3 / 12 秒 | 83.65 / 73.96 |
| 省电，无家庭热点且弱蜂窝 | 30.85 |
| 持续远离，标准快速，常规 / 弱网 | 3.90 / 2.43 |

Wi-Fi 模拟按 90 次扫描、24 次成功上报、22 小时关闭蜂窝、3 次重入网。飞行底流假设 0.55 mA，普通底流 1.7 mA，扫描增量 90 mA，联网增量 100 mA。完全室内无卫星解时不会伪造家庭位置。活动页可导出三轴 CSV，尚无动作分类模型。仓库不含真实凭据，Pages 只发布展示文件。

## [三维展厅](https://zhe979799.github.io/MiaoTag/)与物料清单

| 版本及交互模型 | 每台板级 BOM | 电池、天线、结构件与服务 |
| --- | --- | --- |
| [A5](https://zhe979799.github.io/MiaoTag/a5/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/main/hardware/Accessories.csv) |
| [A6](https://zhe979799.github.io/MiaoTag/a6/) | [主板 48 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Main/BOM.csv) · [USB 板 6 件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/USB/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a6/hardware/Accessories.csv) |
| [A7](https://zhe979799.github.io/MiaoTag/a7/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a7/hardware/Accessories.csv) |
| [A8](https://zhe979799.github.io/MiaoTag/a8/) | [核心板 32 件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Core/BOM.csv) · [电源板 21 件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Power/BOM.csv) | [整机附件](https://github.com/zhe979799/MiaoTag/blob/feat/a8/hardware/Accessories.csv) |
