# A5 Rev 5 验证说明

[检查记录](Checks.txt)来自本地软件，未连接实体定位器。**本目录的通过记录不代表工厂接受、真实续航、充电安全、动物舒适性或认证。** 实测请用[样机采集说明](Bench.md)和[手册末页](../design/Guide.pdf)。

## 可复现范围

以完整工程根目录为当前目录，保持文件的大小写。使用独立的 Python 3.13 环境，依赖版本见 [requirements.txt](requirements.txt)。程序行为在 Lupa 中执行本项目 Lua 源码，手机与预览测试采用 Playwright 和电脑已安装的 Google Chrome。Gerber 位图依赖 CairoSVG 与本机 Cairo 动态库。请在已具备这些依赖的机器上运行，勿用禁用断言的 Python 优化模式。以下命令只读工程内相应文件与临时目录，不提交生产订单、不连接固件下载器，也不需要服务器或真实密钥。

```sh
python3 -B validation/run.py pcb
python3 -B validation/run.py case
python3 -B validation/run.py device
python3 -B validation/run.py cost
python3 -B validation/run.py release
```

可单选，例如 `python3 -B validation/run.py bluetooth energy objects`。无参数会按上表顺序串行复核本包。默认不改报告。只有显式追加 `--record` 且所有分组通过时才替换 Checks.txt。请保留一份原始交付包。使用个人密钥、访问令牌或自定义程序时另建私有目录。

| 组别 | 检查的证据 | 边界 |
|---|---|---|
| pcb | 对比两套 CAM、外形与钻孔，Gerber 到焊盘与 IPC、阻焊和焊膏、SIM 禁区、双面印膏与台阶、NTC 网络、双管压降、参考地和测量工具 | 20 µm 栅格有分辨率限制。实际焊接、厂方 DFM、外形偏差和板厂叠层仍需复核 |
| case | [落壳路径](insert.json)、[板厚极限](stack.json)、[卡槽](sim.json)、[夹具](jig.json)、[端接](joints.json)、[试装](arc.json)、[STEP 回读](step.json)与离线 WebGL | 采用理想实体及偏保守器件包络。插入检查是离散位置，不包含外力、毛发、变形和全部公差叠加 |
| device | 正式主循环和自检入口，假时钟、传感器、GNSS、Wi-Fi、BLE 断连与重连、低压、热点丢失、回网失败、围栏、上传与网页收发、私有配置生成、协议互通 | 在进程内用 Mock 模拟 LuatOS 外设、蓝牙和蜂窝，接收端调用 WSGI 接口。没有测试真实底层、网络、手机系统或无线兼容性 |
| cost | BOM 数量与价格、预算公式及缓存、拼板数量和备损、网页换算、不同可用电量和搜索情形 | 工程费、阶梯钢网、运费、外购件、定制与总装按假设计。取得报价后自行代入 |
| release | 重新比较每件 STL 与 STEP、成品电池检具、六线几何、不同间隙、交付文件、链接、PDF 页与私有配置隔离 | 能识别版本错配与文件遗漏。外部参考网页未做永久性保证 |

## EDA 检查分两步

1. 本机嘉立创 EDA 专业版重开工程、读取网络与板图，再导出制造数据。将铜层、阻焊、焊膏、钻带、位号与 IPC 同初次导出核对，忽略导出时间等头信息。见 [EDA 摘要](eda-a5.json)、[原理图检查](erc.json)、[板图检查](drc.json)和[飞线](rat.json)。格式报告中原理图和 PCB 各留 1 条 REF_UNVERIFIABLE 信息，不能据此确认远端器件库引用。请保留整个项目树，开料前在工厂使用的客户端版本重新检查型号、封装、引脚和设计规则。
2. 独立读取已导出的数据，按层复核 72 个位号、252 个焊盘和 38 个有名网络，67 个无连接端分别处理。20 µm 栅格采样得到 105 个独立组。母板按标准双面贴装，17 件在顶面、31 件在底面。检查 [81 个镀通孔与两孔](../hardware/Fab.pdf)、[213 个印膏开口](../hardware/Stencil.pdf)、[RF 路径](../hardware/RF.md)和[压降输入](../design/Voltage.json)。命令中的 pcb 组执行这一步，第一步依赖 EDA 客户端，不由本脚本自动控制。

## 读懂几项容易混淆的记录

- test_joints 中的 Full-pad 记录是反例。把整个 J1 焊盘都当成 1 mm 高的锡块，会占用相邻电池线空间。判定依据是[局部焊锡包络与出线](../case/Ends.pdf)，装配后需要测实际高度。卡槽也保留了从相反方向插卡会碰到 R13 的反例。
- [最厚电池检具](../case/gauge.json)检查 0.80 mm 板厚，另用 [stack.json](stack.json) 复核 0.70 和 0.90 mm 两端。放大轮廓、极限电池和随板移动的器件及同轴均进入检查。保留 0.50 mm 是待电池厂确认的尺寸假设。
- [Day.csv](../design/Day.csv)统计 19 种日程的代码调度时长。[Home.csv](../design/Home.csv)单列重入网与断网功耗假设。[Search.csv](../design/Search.csv)、[逐分钟积分](../design/Search-minute.csv)和[容量敏感性](../design/Usable-search.csv)记录持续追踪。程序真实执行，耗电电流、定位与上报结果使用假设。请用测量结果替换假设后再决定是否投产。
- 运行对象检查时按单个封闭实体、网格方向、体积和包围盒核对 9 对 STL / STEP。安装坐标以 STEP 为准，STL 为打印方向。夹具用 Jig-fit 或带线版 Wired-fit 检视，整机用 Moon-fit，端接限制另叠加 Joints-fit。

## 设计文件更新顺序

修改电路请先在项目副本中保存 EDA 并重新导出，按[生产说明](../hardware/README.md)复核 CAM、BOM、CPL 和坐标，勿将旧报告沿用到新版本。结构模型由 case/model.py、gauge.py、patterns.py、dock.py、trial.py、arcstand.py 和 fixture/jig.py 等生成。图纸采用 ReportLab 和中文字体，按需设 MIAO_FONT_B、MIAO_FONT_R 指向本机有权使用的 ttf 字体。内部图和夹具图使用 Blender 4.5。重新生成预算需可用的 LibreOffice 做公式重算。日常打开 HTML、PDF、STL、STEP 或已有预算表均不需要重建工具。

完整压缩包附 `SHA256SUMS`。在解压后的工程根目录可用 `shasum -a 256 -c SHA256SUMS` 验证交付内容。打开可编辑工程或改价后，已修改文件的校验值会随之变化。

