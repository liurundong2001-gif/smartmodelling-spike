# SmartModelling V0.1 Spike

> 1 周技术风险验证项目

## 项目简介
SmartModelling 是一个面向油气地质工程的开源软件平台。本仓库是 V0.1 Spike 阶段的技术风险验证产出，用最小代价验证 4 个关键技术假设。

4 个待验证核心问题：
1. xtgeo + PyVista 能否完整 cover Petrel 导出格式? (Exp A)
2. GemPy 能否从 Petrel surface 精确反推几何（误差 ≤1%）? (Exp B)
3. gstools 反向拟合变差函数 + 重跑 SGS 是否接近原始? (Exp C)
4. Vue 3 + TS + VTK.js + FastAPI 端到端通信是否顺畅? (Exp D)

## Quick Start

### 环境要求
- Python 3.11+, Node.js 18+, uv

### 后端启动
```bash
cd backend && uv sync
uvicorn main:app --reload
```

### 前端启动
```bash
cd frontend && npm install && npm run dev
```

### 数据准备
将 Petrel 导出的 RESQML 数据集 (.epc + .h5 + LAS + 井轨迹) 放置于 `new data/` 目录。

## 目录结构
```
smartmodelling-spike/
├── README.md
├── SPIKE-RESULT.md                  # 最终报告 (强制)
├── new data/                        # Petrel 导出数据集
├── results/
│   ├── EXP-A-RESULT.md
│   ├── EXP-B-RESULT.md
│   ├── EXP-C-RESULT.md
│   ├── EXP-D-RESULT.md
│   └── figures/
├── backend/
│   ├── pyproject.toml
│   ├── main.py                      # FastAPI app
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
        ├── main.ts
        ├── App.vue
        ├── components/
        │   ├── GeologyViewer.vue
        │   ├── PropertyPanel.vue
        │   └── ProgressBar.vue
        ├── composables/
        │   ├── useVTKRenderer.ts
        │   └── useTaskProgress.ts
        ├── stores/
        │   └── projectStore.ts
        ├── api/
        │   └── client.ts
        └── views/
            └── HomeView.vue
```

## 实验进度表

| 实验 | 核心问题 | 决议 |
|:---|:---|:---:|
| Exp A | I/O + 可视化 | PASS |
| Exp B | GemPy 几何拟合 | WARNING |
| Exp C | 变差函数反向拟合 | WARNING |
| Exp D | Vue + VTK.js E2E | PASS |

## 提交规范
- Commit message 用英文，遵循 Conventional Commits
- 大数据文件 (>100MB) 用 .gitignore 排除
- 截图存 results/figures/ 目录
- Python: black 格式化, TypeScript: prettier 格式化
