# A8 参数化模型

本目录的 CAD 采用毫米。发布的 [装配 STEP](../../case/A8-assembly.step)、[试装件](../../case/trial/README.md) 和 [交互预览](../../Start.html) 可直接查看，无须运行代码。重新生成会覆盖同名派生文件，请在工作副本内操作，尺寸修改后需重做板框、线束、工艺和装配检查。

| 文件 | 负责内容 |
|---|---|
| [spec.py](spec.py)、[base.py](base.py) | 读取两份 CPL 和 Pads，核对跨板坐标、统一单位和零件包络。外壳前缘为 −Y，朝外为 +Z |
| [housing.py](housing.py) | 两件壳、充电口开孔、止口、双桥、支架和参考织带 |
| [electronics.py](electronics.py) | PCB、金属槽、模组、插头规、保护包及三副天线的限界 |
| [leads.py](leads.py)、[assembly.py](assembly.py) | 线束中心线、圆弧与切向、接地焊点、装配命名及干涉 |
| [make.py](make.py)、[check.py](check.py) | 实体导出与回读、单件 STL、装配坐标、间隙、轨迹和织带圆弧 |
| [dummy.py](dummy.py)、[loops.py](loops.py) | 无电试装件及穿带桥参数扫描 |
| [start.py](start.py)、[start.tpl](start.tpl) | 把网格、Gerber 贴图和位号打包到离线页面，页面在浏览器端沿 X / Y 求截线 |
| [render.py](render.py)、[studio.py](studio.py)、[wear.py](wear.py) | 外观、装配和佩戴示意，摄像机和场景使用同一毫米单位 |

使用 CPython 3.13 与 [依赖版本](../../validation/requirements.txt)。在此目录按下面顺序运行。Blender 是独立软件，图像使用 4.5 版 Cycles 生成。以下示例仅重新输出一张图。

```sh
python make.py
python check.py
python dummy.py
python loops.py
python start.py
blender -b -t 2 --python-exit-code 1 -P render.py -- Exploded
```

可把最后一个参数改成 Hero、Pair、Boards、Inside、Belt、Charging、Wear、Profile。佩戴渲染按 240 mm 参考内周和 10 mm 织带建立模型，猫头与毛发仅为比例示意。试算导出与页面不会更新纸样、工艺图和预算静态快照。更改 CPL、板厚、板框、贴膜或贴装面后，不应继续引用旧 PDF、尺寸或散列值。
