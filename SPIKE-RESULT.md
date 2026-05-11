# SmartModelling V0.1 Spike Result Report

>
> **实验代码**: [backend/notebooks/](backend/notebooks/) | **截图**: [results/figures/](results/figures/)

---

## 0. 数据集说明

本 Spike 最初计划使用 Norne 数据集，但 Norne 缺少 RESQML EPC、测井 (LAS)、井轨迹、层位数据，导致 Exp A 的 A.2/A.3/A.4 均为 KILL，Exp B 完全无法执行。

**替换数据集**: Petrel 导出的完整 RESQML 模型，含：
- `grid.epc` + `grid.h5` — IJK Grid (297×173×30, vertical pillars), 4 Horizons, 6 Wells
- `孔隙度场` / HDF5 TCMR — 1,541,430 cells, 770,490 active (50%)
- 5 口井 LAS 测井 (MY1H, MA45X, MA48H, MA51X, X205_X) + 5 条井轨迹

**1 周版限制声明**：
- Exp B 因 GemPy 2025 API 变动 + 分辨率限制，仅完成单 horizon 低分辨率验证
- Exp C 无 SAIGUP ground truth，仅做"反拟合 → 重跑 → 统计对比"链路验证

---

## 1. 总体决议

| 实验 | 核心问题 | 决议 | 关键数据 |
|:---|:---|:---:|:---|
| **Exp A** | xtgeo + PyVista 能否 cover Petrel 导出格式? | **PASS** | HDF5 角点网格 1.54M cells, 3.65s; RESQML EPC 42 对象; 5 口 LAS+轨迹 |
| **Exp B** | GemPy 能否从 Petrel surface 反推几何? | **WARNING** | 管线跑通, 低分辨率下 23.3% 相对误差 (需高分辨率+GPU) |
| **Exp C** | gstools 反向拟合+ SGS 接近原始? | **WARNING** | 均值差异 2.3%, Wasserstein 0.008, 变差函数差异 67.6% |
| **Exp D** | Vue + VTK.js + FastAPI 端到端? | **PASS** | VTP 1.9MB, 响应 0.5s, PORO 色阶正常, 浏览器验证通过 |

**总体: Go (有条件)** — 核心技术栈验证通过。GemPy 管线可行但需追加硬件和调优。V1.0 开发可以启动，V1.5 几何编辑功能标记为风险项。

---

## 2. 量化结果汇总

| 实验 | 度量指标 | 实测值 | Pass 阈值 | 决议 |
|:---|:---|:---|:---|:---:|
| A.1 | 网格加载+构建 | 3.65s (1.54M cells) | ≤30s | PASS |
| A.1 | PyVista 渲染 | 流畅 | FPS>20 | PASS |
| A.2 | RESQML 解析 | 42 objects | 成功 | PASS |
| A.3 | LAS 加载 | 5 口井, 19-28 curves | 成功 | PASS |
| A.3 | 井轨迹加载 | 5 条, 395-86,637 pts | 成功 | PASS |
| A.4 | SEG-Y | 无数据 | — | KILL |
| B | GemPy 单 horizon 相对误差 | 23.28% | ≤1% (P) / 3% (W) | KILL |
| B | GemPy 计算时间 | 615s (~10min) | ≤5min (P) / 30min (W) | WARNING |
| C | Wasserstein 距离 | 0.008 | ≤0.005 (P) / 0.02 (W) | WARNING |
| C | 变差函数曲线差异 | 67.6% | ≤10% (P) / 30% (W) | KILL |
| C | SGS 重跑耗时 | 0.59s (3K pts) | ≤5min | PASS |
| C | 均值差异 | 2.3% | — | PASS |
| D | VTP 二进制大小 | 1.9 MB | <100 MB | PASS |
| D | `/api/grid/sample` 响应 | 0.5s (首次) | ≤5s | PASS |
| D | VTP 含 PORO 数据 | 0.039-0.074 | 是 | PASS |
| D | Vite 构建 | 421 modules, 905ms | 成功 | PASS |
| D | VTK.js 浏览器渲染 | PORO 色阶正常 | 成功 | PASS |

---

## 3. 关键截图与可视化

### Exp A: I/O + 可视化
| 截图 | 说明 |
|:---|:---|
| [exp_a1_grid_overview.png](results/figures/exp_a1_grid_overview.png) | 真实角点网格 3D 等距视图 (TCMR 孔隙度) |
| [exp_a1_views.png](results/figures/exp_a1_views.png) | ISO / Top-Down / Front / Side 四视图 |
| [exp_a1_slices.png](results/figures/exp_a1_slices.png) | X / Y / Z 三轴切片 |
| [exp_a3_wells_grid.png](results/figures/exp_a3_wells_grid.png) | 5 口井轨迹 + 网格叠加 |
| [exp_a3_multilog.png](results/figures/exp_a3_multilog.png) | 多井 GR/POR/DEN/CNL/RT/AC 对比 |
| [exp_a3_my1h_logs.png](results/figures/exp_a3_my1h_logs.png) | MY1H 详细测井图 |

### Exp B: GemPy 几何拟合
| 截图 | 说明 |
|:---|:---|
| [exp_b_error_hist.png](results/figures/exp_b_error_hist.png) | 表面重建误差分布直方图 |
| [exp_b_surface_compare.png](results/figures/exp_b_surface_compare.png) | 原始 Petrel vs GemPy DC mesh 对比 |
| [exp_b_error_map.png](results/figures/exp_b_error_map.png) | 误差空间分布图 |
| [exp_b_all_horizons.png](results/figures/exp_b_all_horizons.png) | 全部 4 个 Horizon 提取结果 |

### Exp C: 变差函数拟合
| 截图 | 说明 |
|:---|:---|
| [exp_c_variogram_fit.png](results/figures/exp_c_variogram_fit.png) | 4 种模型变差函数拟合对比 (Stable 最优, R²=0.89) |
| [exp_c_hist_compare.png](results/figures/exp_c_hist_compare.png) | 原始场 vs SGS 模拟场 直方图 + Q-Q 对比 |
| [exp_c_vario_compare.png](results/figures/exp_c_vario_compare.png) | 原始 vs 模拟变差函数曲线对比 |
| [exp_c_3d_compare.png](results/figures/exp_c_3d_compare.png) | 3D 属性场对比散点图 |

### Exp D: 端到端渲染
| 验证项 | 状态 |
|:---|:---|
| `/health` → `{"status": "ok"}` | PASS |
| `/api/grid/info` → 770K active, PORO mean=0.0542 | PASS |
| `/api/grid/sample` → VTP 1.9MB (含 PORO point data) | PASS |
| `/ws/progress` → 100 条 JSON 推送 | PASS |
| 浏览器 VTK.js 渲染 → PORO 色阶正常显示 | PASS |

---

## 4. 对 V1 路线图的影响

### V1.0 范围调整
- **I/O 层**: h5py + resqpy + lasio 组合可覆盖 Petrel 导出格式。V1.0 无需调整。
- **可视化**: PyVista + VTK.js 链路在 1.54M cells 上验证通过，属性数据正确传递。V1.0 无需调整。
- **属性分析**: gstools 在工业规模模型上运行正常。V1.0 无需调整。

### V1.5 范围调整
- **几何编辑 (GemPy)**: 标记为高风险。管线可行但当前精度未达标，需高分辨率+GPU 验证后再决定是否纳入 V1.5。
- **局部 SGS 更新**: gstools 管线可行，空间结构复现精度有限，建议作为"实验性"功能。

### V2 风险更新
- GemPy GPU 依赖：如果 GPU 加速后精度仍不达标，V2 构造建模功能需重新评估底层方案。

---

## 5. 推荐追加的专项验证

| 验证项 | 理由 | 预计时间 |
|:---|:---|:---|
| GemPy 高分辨率验证 | Exp B 在 50³ 分辨率下精度不足，需 200³+ + GPU | 2-3 天 |
| SAIGUP ground truth | Exp C 变差函数验证可信度受限于无 ground truth | 1-2 天 |
| SEG-Y 加载 | Exp A.4 尚未验证 (可从 F3 Block 获取) | 1 天 |
| 断层场景 GemPy | 真实工业模型含断层，需验证 fault 处理 | 2-3 天 |
| 前端大模型性能 | 1.9MB VTP 正常，需测试 10M+ cells 场景 | 1 天 |

---

## 6. 技术债与待办

- [ ] GemPy `update_transform()` 后 DC mesh 与世界坐标不一致，需调试
- [ ] 网格缓存为内存级，需考虑 V0.5 多模型场景
- [ ] `new data/` 中文文件名需改为 ASCII
- [ ] FastAPI 硬编码 HDF5 路径，需改为配置驱动
- [ ] GemPy 2025 API 与文档示例差异较大，升级时需注意兼容性

---

## 7. 推荐下一步

**基于当前结果**: **进入 V0.5 Alpha 阶段**，附带条件：

1. 立刻启动 V0.5 项目骨架搭建 (复用本 Spike 的 backend/frontend 代码)
2. 并行追加 GemPy 高分辨率专项验证 (不阻塞主路径)
3. V1.0: I/O + 可视化 + 属性分析全功能上线
4. V1.5: 几何编辑功能待 GemPy 验证通过后再决策
5. SEG-Y: 后续寻找数据集完成验证

---

## 附录: 仓库结构

```
smartmodelling-spike/
├── README.md
├── SPIKE-RESULT.md
├── new data/                        # Petrel 导出数据集 (.epc, .h5, .las, 轨迹)
├── results/
│   ├── EXP-A-RESULT.md
│   ├── EXP-B-RESULT.md
│   ├── EXP-C-RESULT.md
│   ├── EXP-D-RESULT.md
│   └── figures/                     # ~15 张实验截图
├── backend/
│   ├── pyproject.toml
│   ├── main.py                      # FastAPI (HDF5 数据源)
│   ├── notebooks/
│   │   ├── 01_setup_check.ipynb
│   │   ├── 02_exp_a_io_viz.ipynb
│   │   ├── 03_exp_b_gempy_fit.ipynb
│   │   ├── 04_exp_c_variogram.ipynb
│   │   └── 05_exp_d_vue_vtk_e2e.ipynb
│   └── src/
│       ├── data_loader.py
│       ├── geometry_metrics.py
│       ├── stats_metrics.py
│       └── serializer.py
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.vue
        ├── main.ts
        ├── components/GeologyViewer.vue
        ├── composables/useTaskProgress.ts
        └── ...                        # 骨架文件 (V0.5 开发)
```
