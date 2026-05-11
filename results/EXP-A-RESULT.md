# Experiment A: I/O 与可视化验证结果报告

## 实验概览
验证系统读取新 Petrel 导出数据集（RESQML EPC + HDF5 几何 + LAS 测井 + 井轨迹）并通过 PyVista 进行 3D 可视化的能力。

**数据来源**: new data/（Petrel 导出，fesapi 0.16.0.0，2026-05-10）

**实验代码**: [backend/notebooks/02_exp_a_io_viz.ipynb](../backend/notebooks/02_exp_a_io_viz.ipynb)

## 1. 量化指标与结论

| 测试小项 | 验证内容 | 结果判定 | 关键量化数据 |
| :--- | :--- | :--- | :--- |
| **A.1 HDF5** | 从 HDF5 加载真实角点网格几何 | **PASS** | Points: (31,174,298,3) float64，CellGeometryIsDefined: (30,173,297) uint8 |
| **A.1 网格构建** | 角点坐标→PyVista UnstructuredGrid | **PASS** | **1,541,430 cells** → 770,490 active (50.0%)，构建耗时 **3.65s**（远低于 30s 阈值） |
| **A.1 PyVista 渲染** | 3D 视图 + 多角度 + 切片 | **PASS** | ISO/XY/XZ/YZ 四视图 + X/Y/Z 三轴切片，渲染流畅 |
| **A.2** | 加载 RESQML 综合模型 (.epc) | **PASS** | 成功解析 **42 个对象**：1 个 IJK Grid (297×173×30)、4 个 Horizon (P1f1/P1f2/P1f3/P2x)、6 口井、1 个 TCMR 属性 |
| **A.3 LAS** | 加载 LAS 测井文件 | **PASS** | **5 口井**（MY1H, MA45X, MA48H, MA51X, X205_X），每口井含 **19-28 条**曲线 |
| **A.3 井轨迹** | 加载 Petrel 井轨迹 | **PASS** | 5 口井轨迹全部加载（395-86,637 点/井），含 MD/X/Y/Z/TVD/INCL/AZIM |
| **A.3 叠加显示** | 井 + 网格 PyVista 叠加 | **PASS** | 5 口井正确叠加在真实角点网格上，空间关系匹配 |
| **A.4** | 加载 SEG-Y 地震体 | **KILL** | 无 SEG-Y 数据，Projects/SEGY/ 为空 |

**【总体实验 A 决议】：PASS（3/4 子项通过，1 项因数据缺失不予执行）**

### 与 Norne 版本对比

| 子项 | Norne | 新数据 |
|:---|:---|:---|
| A.1 网格加载 | PASS (GRDECL, 113K cells) | **PASS** (HDF5 corner-point, 1.54M cells) |
| A.2 RESQML | KILL (Norne 无 .epc) | **PASS** (42 objects, HDF5 linked) |
| A.3 LAS + 轨迹 | KILL (Norne 无 LAS) | **PASS** (5 wells, 19-28 curves each) |
| A.4 SEG-Y | KILL | KILL |
| 网格规模 | 113,344 (Norne) | 1,541,430 (13.6x larger) |

## 2. 真实角点网格几何

HDF5 文件加载成功后，网格使用真实的 IJK 角点坐标构建：

| 属性 | 值 |
|:---|:---|
| X 范围 | 15,411,550 - 15,435,310 m |
| Y 范围 | 5,101,250 - 5,115,090 m |
| Z 范围 | -5,260 - -3,649 m |
| Pillar 形状 | vertical (51,852 pillars) |
| K 方向 | up |
| Z 递增方向 | downward = false |
| 活跃网格占比 | 50.0% |
| TCMR 孔隙度范围 | 0.0393 - 0.0742 |
| TCMR 孔隙度均值 | 0.0542 |

## 3. 关键发现

### 3.1 网格规模远大于 Norne
新数据集有 154 万网格单元（vs Norne 的 11 万），是更接近真实工业规模的模型。PyVista 在 3.65s 内完成 154 万单元的 UnstructuredGrid 构建和属性赋值，性能完全满足 Spike 指标要求。

### 3.2 井位与网格空间关系
5 口井轨迹成功叠加到网格上，空间位置合理。各井的 LAS 曲线（GR/POR/DEN/RT/AC 等）可用于后续 V0.5 的过井剖面分析。

### 3.3 HDF5 数据完整性
HDF5 包含完整的 RESQML 数据层级：Grid Points → CellGeometryIsDefined → Property (TCMR) → Horizon SubRepresentation → Well Trajectory ControlPoints。这为 Exp B（GemPy 拟合）提供了完整的数据基础。

## 4. 对下一阶段（V0.5）的影响
- I/O 链路已全面验证，可进入 V0.5 开发
- 真实角点网格几何使 Exp B（GemPy 拟合）成为可能
- SEG-Y 需后续寻找替代数据（如 F3 Block）
- 建议 V0.5 中优化 154 万单元网格的前端传输性能

## 5. 截图索引

| 截图 | 路径 |
| :--- | :--- |
| 网格等距视图 | [figures/exp_a1_grid_overview.png](figures/exp_a1_grid_overview.png) |
| 四角度视图 (ISO/Top/Front/Side) | [figures/exp_a1_views.png](figures/exp_a1_views.png) |
| X/Y/Z 切片视图 | [figures/exp_a1_slices.png](figures/exp_a1_slices.png) |
| 井 + 网格叠加 | [figures/exp_a3_wells_grid.png](figures/exp_a3_wells_grid.png) |
| 多井测井曲线对比 | [figures/exp_a3_multilog.png](figures/exp_a3_multilog.png) |
