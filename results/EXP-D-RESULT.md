# Experiment D: Vue + VTK.js 端到端渲染结果报告

## 实验概览
验证 FastAPI + Vue 3 + VTK.js 端到端链路：HDF5 网格加载 → VTP 序列化 → 前端接收 → 浏览器 3D 渲染。

**后端代码**: [backend/main.py](../backend/main.py)

**前端代码**: [frontend/src/components/GeologyViewer.vue](../frontend/src/components/GeologyViewer.vue)

**实验代码**: [backend/notebooks/05_exp_d_vue_vtk_e2e.ipynb](../backend/notebooks/05_exp_d_vue_vtk_e2e.ipynb)

## 1. 后端

### 数据源
| 项目 | 值 |
|:---|:---|
| 格式 | HDF5 corner-point (h5py) |
| 网格 | 1,541,430 cells (770,490 active) |
| 属性 | TCMR (PORO), mean=0.0542, range=0.039-0.074 |
| 输出 | VTP binary (PolyData, point data) |

### API 端点
| 端点 | 方法 | 功能 |
|:---|:---|:---|
| `/health` | GET | 健康检查 + 网格加载状态 |
| `/api/grid/info` | GET | 网格元数据（新增） |
| `/api/grid/sample` | GET | 返回含 PORO 属性的 VTP binary |
| `/ws/progress` | WS | 模拟进度推送 |

## 2. 前端

| 项目 | 值 |
|:---|:---|
| 框架 | Vue 3 + TypeScript + Vite |
| 3D 引擎 | VTK.js 35.11.0 |
| 数据读取 | vtkXMLPolyDataReader (VTP) |
| 色阶 | PORO 0.039-0.074, viridis-like |
| 构建 | 421 modules, 905ms |

## 3. 量化结果

| 指标 | 实测值 | Pass 阈值 | 判定 |
|:---|:---|:---|:---|
| 后端导入 | 0.3s | 成功 | **PASS** |
| VTP 二进制大小 | 1.9 MB | <100 MB | **PASS** |
| `/api/grid/sample` 首次响应 | 0.5s (缓存后 <0.1s) | ≤5s | **PASS** |
| WebSocket 推送 | 100 条消息, 无掉线 | 是 | **PASS** |
| Vite 构建 | 成功 | 成功 | **PASS** |
| VTK.js 浏览器渲染 | PORO 色阶正常 | 成功 | **PASS** |

## 4. 与 Norne 版本对比

| 维度 | Norne | 新数据 |
|:---|:---|:---|
| 网格规模 | 113K cells | 1,541K cells |
| VTP 大小 | ~500KB | 1.9MB |
| 后端加载 | xtgeo GRDECL | h5py + numpy |
| 前端解析 | VTP binary | VTP binary (兼容) |
| PORO 数据 | 传输丢失 | 正常传输和渲染 |

## 5. 对 V0.5 的影响

- 后端可直接作为 V0.5 数据服务层
- 网格缓存策略（首次构建后缓存）可扩展到多模型场景
- 新增 `/api/grid/info` 端点可用于前端动态展示模型元数据
- 建议 V0.5 实现属性切换（`?property=PERMX`）和 gzip 压缩

**【总体实验 D 决议】：PASS**
