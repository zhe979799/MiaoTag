# 参数化外壳模型与复算

本目录包含生成装配 STEP、打印 STL、间隙报告和离线预览网格的 CadQuery 源文件。毫米制，含 A5 Rev 5 板端基线。直接读取工程内的主板与小板坐标表，无需在旁边另放 A5 仓库。仅需看模型时打开[原版预览](../../Start.html)。

## 修改入口

| 文件 | 内容 |
| --- | --- |
| [model.py](model.py)、[base.py](base.py) | 颈围圆、贴装包络、壳体弧线、软托、支柱与图案 |
| [dims.py](dims.py)、[moon.py](moon.py) | USB-C 组件、开口、弧形版胶位、间隔件及装配 |
| [mini.py](mini.py)、[pebble.py](pebble.py) | 两种小方形布局。后者仅作对照 |
| [ports.json](ports.json)、[r7.json](r7.json)、[mini.json](mini.json) | 卷绕天线和引线的三维贝塞尔控制点。r7 为弧形版主板局部坐标，其余为各自装配坐标 |
| [generate.py](generate.py)、[arcstand.py](arcstand.py) | 单件、组合、插头检具、实心试形块、三档弧度量规、极限电池检具 |
| [mesh.py](mesh.py)、[align.py](align.py) | 重新读取 STEP，核对两块板在 CAD 中的元件、焊盘和导线落点 |
| [stack.py](stack.py)、[checkmini.py](checkmini.py) | 尺寸极限组合，分别对应弧形、小方形 |
| [slide.py](slide.py)、[stand.py](stand.py) | 合盖与插线 16 个行程位置，三档弧度与两种软托 |
| [verifygap.py](verifygap.py)、[bound.py](bound.py) | STL 点到面距离、Mini 馈线对上盖的保守间隙复核 |
| [footprint.py](footprint.py)、[page.py](page.py)、[start.tpl](start.tpl) | 两向 CAD 外轮廓、网格着色和离线 WebGL 查看器及可拖动剖面 |

## 独立重建

在工程根目录执行以下命令。校验环境使用 Python 3.13 与 [requirements.txt](../../validation/requirements.txt) 中的版本。CAD 步骤主要使用 CadQuery、NumPy、Pillow、trimesh、SciPy 与 Shapely。请在隔离的 Python 环境中安装相应依赖。无需加载嘉立创客户端，不发起网络请求。不要加 -O，复核依赖断言。

```sh
python3 design/CAD/rebuild.py ./A6-rebuild
```

目标文件夹须为新目录，脚本拒绝覆盖已有结果。默认目录是 design/CAD/build。运行会创建目标目录下的 case、validation、design、Start.html 和中间网格 model.json，复制静态示意图。电子资料的相对链接回到原工程。交付物中已有成品 CAD，不必先运行重建。

复算针对当前几何。若改变型号、出线、天线、曲率或外形，需同步更新极限验证、线束表、对应的纸样与装配说明。重建不会重新布 PCB，也不会重新渲染静态产品图或自动替换表格和 HTML 中的说明数值。三维块体用作器件包络，与厂家详细 STEP 有差异。
