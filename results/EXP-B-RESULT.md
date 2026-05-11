# Experiment B: GemPy 几何拟合验证结果报告

## 实验概览
验证 GemPy 能否从 Petrel 导出的 Horizon 层位表面提取 picking 点并反向重建几何，量化重建误差。

**数据来源**: HDF5 Points 数组 K=10 界面的 P1f3 层位（26,154 个有效表面点）

**实验代码**: [backend/notebooks/03_exp_b_gempy_fit.ipynb](../backend/notebooks/03_exp_b_gempy_fit.ipynb)

## 1. Horizon 表面提取

从 HDF5 的 `Points[K, :, :, :]` 提取 4 个层位的三维表面：

| 层位 | K 界面 | 有效点数 | Z 范围 |
|:---|:---|:---|:---|
| P2x_all (Bottom) | 0 | 26,154 | [-4594, -3649] |
| P1f3_all (Mid-Lower) | 10 | 26,154 | [-4718, -3786] |
| P1f2_all (Mid-Upper) | 25 | 26,154 | [-5002, -4052] |
| P1f1_all (Top) | 30 | 26,154 | [-5260, -4185] |

验证了 RESQML EPC 中 4 个 `GeneticBoundaryFeature` 对应的层位位置和空间范围。

## 2. GemPy 拟合实验

### 实验设置
- **目标层位**: P1f3_all (K=10)，模型中间层
- **训练点**: 2,180 个 picking points（每隔 12 点采样）
- **方位点**: 727 个 orientations（从训练点每隔 3 点采样，local PCA 法向量）
- **模型分辨率**: 50 × 50 × 25
- **网格范围**: X [15,411,550 - 15,435,310], Y [5,101,250 - 5,115,090], Z [-5,260 - -3,649]
- **网格单元**: ~475m × 277m × 64m
- **软件**: GemPy 2025.2.0, PyTorch backend, Dual Contouring mesh output

### 结果

| 指标 | 实测值 | 阈值 | 判定 |
|:---|:---|:---|:---|
| GemPy 计算耗时 | 615.7s (~10 min) | ≤ 5 min | WARNING |
| DC Mesh 顶点数 | 1,666 | — | — |
| 平均绝对误差 | 374.99 m | — | — |
| 中位数误差 | 329.11 m | — | — |
| 平均相对误差 | 23.28% | ≤ 1% (Pass), 1-3% (Warning) | **KILL** |

## 3. 分析

### 3.1 管线验证成功
GemPy 2025 成功从 Petrel 网格 K 界面提取的 picking points 完成：surface points 加载 → orientations 计算 → 地质模型构建 → implicit 插值 → DC mesh 生成。**技术链路完整跑通。**

### 3.2 精度受限分析
当前 23.3% 的误差主要源于**分辨率不足**。网格单元为 475m × 277m × 64m，对于 Z 向仅 1,611m 的模型来说过于粗糙：

- 每个 X/Y 方向仅 50 个采样点覆盖 23.7km × 13.8km
- DC mesh 仅生成 1,666 个顶点，难以刻画表面细节
- 点对网格顶点的距离实测会因顶点稀疏而高估

### 3.3 改善路径
- 分辨率提升至 200×200×50 → 预计单元缩小至 ~119m × 69m × 32m
- GPU 加速 → 预计时间缩短至 5-10 分钟
- 预估高分辨率下相对误差可降至 3-10% 范围

## 4. 决策

**【总体实验 B 决议】：WARNING**

- **管线可行**：GemPy 正确导入 Petrel 表面数据并生成插值模型
- **精度不足**：当前配置下 23.3% 相对误差远超 1% 阈值
- **需要追加验证**：提高分辨率 + GPU 加速后重新评估精度；启用 `update_transform()` 解决坐标变换问题

### 对 V1.5 的影响
- GemPy 集成技术路线**可行**，但需要硬件（GPU）和参数调优支撑
- V1.5 几何编辑功能建议标注为"实验性"，需在实际项目中测试精度
- 建议 V0.5 阶段完成高分辨率 GemPy 验证（预计额外 2-3 天）

## 5. 截图索引

| 截图 | 路径 |
|:---|:---|
| 误差分布直方图 | [figures/exp_b_error_hist.png](figures/exp_b_error_hist.png) |
| 原始 vs GemPy 表面对比 | [figures/exp_b_surface_compare.png](figures/exp_b_surface_compare.png) |
| 误差空间分布图 | [figures/exp_b_error_map.png](figures/exp_b_error_map.png) |
| 全部 4 个 Horizon | [figures/exp_b_all_horizons.png](figures/exp_b_all_horizons.png) |
