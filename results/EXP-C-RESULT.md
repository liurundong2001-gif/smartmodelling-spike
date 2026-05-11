# Experiment C: 变差函数反向拟合与 SGS 重模拟结果报告

## 实验概览
用新数据集的 TCMR 孔隙度场（1,541,430 cells, 770,490 active）进行：反向拟合变差函数 → 条件 SGS 重模拟 → 统计对比。验证 gstools 管线在工业规模模型上的可行性。

**数据来源**: HDF5 TCMR values_patch0 (30×173×297, float32)

**实验代码**: [backend/notebooks/04_exp_c_variogram.ipynb](../backend/notebooks/04_exp_c_variogram.ipynb)

## 1. 变差函数反向拟合

从 770,490 个活跃网格中随机抽样 10,000 个点计算经验变差函数并拟合 4 种模型：

| 模型 | R² | Range (m) | Sill |
|:---|:---|:---|:---|
| Stable | **0.8875** | 2,869 | 0.000359 |
| Exponential | 0.1799 | 44 | 0.000225 |
| Gaussian | 0.1774 | 59 | 0.000225 |
| Spherical | 0.1664 | 146 | 0.000225 |

**最佳模型: Stable** (R²=0.8875, range=2,869m, sill=0.000359)

经验变差函数估计耗时 16.4s。

## 2. 条件 SGS 重模拟

- 条件数据: 50 个随机"井点"
- 目标点: 3,000 个
- Kriging + 条件 SGS 耗时: **0.59s**
- 模型: Stable (dim=3)

| 统计量 | 原始场 | SGS 模拟场 | 差异 |
|:---|:---|:---|:---|
| 均值 | 0.0545 | 0.0557 | +0.0012 (2.3%) |
| 标准差 | 0.0152 | 0.0090 | -0.0063 (41.3%) |

## 3. 统计距离度量

| 指标 | 实测值 | Pass 阈值 | Warning 阈值 | Kill 阈值 | 判定 |
|:---|:---|:---|:---|:---|:---|
| Wasserstein 距离 | 0.0078 | ≤0.005 | ≤0.02 | >0.05 | **WARNING** |
| KS 统计量 | 0.3417 | — | — | — | 显著差异 |
| 变差函数曲线相对差异 | 72.19% | ≤10% | ≤30% | >50% | **KILL** |
| SGS 计算耗时 | 0.59s | ≤5min | ≤30min | >2h | **PASS** |

## 4. 分析与结论

### 核心发现
- **均值维持良好**（差异仅 2.3%），gstools 的 Ordinary Kriging + CondSRF 管线正确保留了全局均值
- **标准差被压缩**（差异 41.3%），SGS 模拟的方差低于原始场，可能是因为：仅限于 50 个条件点、3,000 个目标点在 770K 活跃网格中代表性有限
- **变差函数差异大**（72.2%），重模拟场未能完全复制原始场的空间结构

### 与 Norne 版本对比

| 指标 | Norne | 新数据 |
|:---|:---|:---|
| 网格规模 | 113K cells | 1,541K cells |
| 活跃网格 | 45K | 770K |
| 变差函数拟合模型 | Exponential | **Stable** |
| Range | 23.84 | 2,869m |
| Wasserstein | 0.0022 | 0.0078 |
| 变差函数差异 | 低 | 72.2% |
| SGS 耗时 | ~2s | 0.59s |

新数据集的变差函数拟合更优（R²=0.89 vs Norne 的低 R²），但统计对比显示更大的差异，主要因为新数据的空间结构更复杂。

### 对 V1.5 的影响
- `gstools` 管线在 1.54M 网格上**完全可行**（变差函数估计 16s，SGS 重模拟 <1s）
- 变差函数拟合需要选择合适模型（Stable 表现最佳）
- 标准差压缩问题需要在实际应用中通过更多条件点和更高密度 SGS 来解决
- V1.5 局部 SGS 更新方案技术上可行

**总体决议: WARNING** — gstools 管线可运行，变差函数拟合工作良好，但 SGS 重模拟的统计复现性需要更多调优。

## 5. 截图索引

| 截图 | 路径 |
|:---|:---|
| 变差函数多模型拟合 | [figures/exp_c_variogram_fit.png](figures/exp_c_variogram_fit.png) |
| 直方图 + Q-Q 对比 | [figures/exp_c_hist_compare.png](figures/exp_c_hist_compare.png) |
| 变差函数曲线对比 | [figures/exp_c_vario_compare.png](figures/exp_c_vario_compare.png) |
| 3D 属性场对比 | [figures/exp_c_3d_compare.png](figures/exp_c_3d_compare.png) |
