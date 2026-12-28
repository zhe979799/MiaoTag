# 喵迹 A8 · 验证记录和待测边界

下表只列工程文件与软件检查。实物、电芯、射频和佩戴均未验证。

| 检查 | 结果与边界 |
|---|---|
| 嘉立创 EDA 专业版 4.1.140 | 沿用相同 A7 双板的原始记录，A8 另行回读 CAM，[Core ERC](Core/erc.json)、[Core DRC](Core/drc.json)、[Power ERC](Power/erc.json)、[Power DRC](Power/drc.json) 均为空。两份飞线表 [Core](Core/rat.json) 和 [Power](Power/rat.json) 均为零 |
| 文件格式 | [Core](Core/format.json) 与 [Power](Power/format.json) 的原理图和 PCB 均为 0 错误、0 警告。每个文件有一条 REF_UNVERIFIABLE 信息，外部库引用仍需在目标客户端核对。自绘库还需与实物逐项比对 |
| 铜面和孔 | [独立 CAM 回读](Copper.log)核对 272 个 IPC 焊盘，227 个锡膏开口。Core 96 个、Power 13 个带焊盘的连通分组，包含独立悬空脚。底面 IPC 层编号分别为 04 和 02。两份钻孔均去重，槽保留 G85 |
| 工装 | [记录](Jig.json)覆盖三种板厚与两种引线工况。[铜面回读](Copper.log)按直径 0.38 针头居中时，针沿至可接触焊盘边缘最小剩余约 0.21 mm。定位、阻焊偏差和针尖偏心另计 |
| CAD | [STEP](Step.json)回读整机 110 个命名实体及叠板 89 个，53 个贴片件按两份 CPL 校核。[正式打印件](Print.json)和[无电试装件](Trial.json)均为闭合网格。含模拟插头、织带和限高包的 116 个实体在[名义位置](Envelope.json)未检出体积重叠 |
| 安装过程 | [离散采样](Motion.json) 27 + 17 + 12 个位置无干涉。[双桥候选](Loops.json) 6 组，整机采用 6.4 mm 中心距、1.56 mm 孔高。未计打印公差、引线焊锡高度分布、软包膨胀压力或插拔载荷 |
| 板重与射频 | [铜面和介质估重](Bare-boards.json)与[地平面投影](RF.json)使用 CAM 栅格。用于识别地参考中断风险，不能确认整机天线性能、回流路径连续阻抗或传输线实际阻抗 |
| 供电 | [计算日志](Power-path.log)和[等效电阻](../design/Voltage.json)按三组网格、两路取电检查直流压降。含两颗 MOSFET 和跨板铜线，未计实际焊点、温升与脉冲。充电分压见[阻值角点](../design/Power.json) |
| 固件、网页和接收端 | [主机模拟](Programs.log)覆盖前后端帧往返、围栏、传感器、定位、低电量、断网与回退、广播窗口、离线准备与自检。没有真机蓝牙操作、联网部署、开卡或实测功耗 |
| 结构页 | [浏览器检查](Viewer.log)在 1390 和 390 宽度验证 3D、旋转、分解、剖切，在 375 宽度模拟静态后备，检查本地图片和外部请求。使用桌面 Chrome 模拟视口 |
| 首件 | 先读[硬件检验](../hardware/README.md)、[夹具接线](../fixture/README.md)、[示波器波形测量](Bench.md)及[试装](../case/trial/README.md)。当前没有真实波形或安全认证 |

## 离线复查

从项目根目录运行。仅校验交付文件完整性时可执行 `shasum -a 256 -c SHA256SUMS`，无须安装 Python。Python 复查建议用 3.13 的隔离环境，依赖见 [requirements.txt](requirements.txt)。CAM 栅格渲染需要 Cairo，浏览器用本机 Chrome。不要加 `-O` 关闭断言。

```sh
python validation/test_release.py
python validation/test_cam.py
python validation/test_drop.py
python validation/test_power.py
python validation/test_bench.py
python firmware/builder.py --check
python validation/test_checkout.py
python validation/test_eco.py
python validation/test_bluetooth.py
python validation/test_system.py
python validation/test_activity.py
python validation/test_wifi.py
python validation/test_energy.py
python validation/test_home.py
python validation/test_trail.py
python validation/test_stage.py
python validation/test_viewer.py
```

[test_release.py](test_release.py) 对照已导出的 EDA 网络、点位、工装、贴片和模型，并回读工作簿、链接和散列。重新修改原理图或 PCB 后应在专业版重新同步、铺铜、跑 ERC、DRC、飞线检查并重新导出，静态日志不会自动刷新。

[test_cam.py](test_cam.py) 读取交付的两个 ZIP，按 65 像素/mm 栅格独立提取铜连通关系，与原先 60 像素/mm 的 [Core](Core/CAM.json) 和 [Power](Power/CAM.json) 记录比对。按孔中心连接有铜的层，不能识别所有小于栅格的毛刺或实际孔铜缺陷。PCB 仍需由板厂做 DFM 和电测。重新生成结构文件见[CAD 说明](../design/CAD/README.md)。[measure.py](measure.py) 和 [jig.py](../fixture/jig.py) 会覆盖对应的派生文件，应在工作副本运行。
