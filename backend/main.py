"""
FastAPI backend for SmartModelling Spike.
Serves new dataset grid (HDF5 corner-point geometry + TCMR porosity) to Vue + VTK.js frontend.
"""
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import pyvista as pv
import numpy as np
import os
import tempfile
import asyncio
import h5py

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
)

# --- Load grid once at startup ---
NEW_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../new data"))
h5_files = [os.path.join(NEW_DATA_DIR, f) for f in os.listdir(NEW_DATA_DIR) if f.endswith('.h5')]
H5_PATH = h5_files[0] if h5_files else None

_grid_cache = None


def build_grid():
    """Build PyVista UnstructuredGrid from HDF5 corner-point geometry."""
    global _grid_cache
    if _grid_cache is not None:
        return _grid_cache

    NI, NJ, NK = 297, 173, 30
    NJP1, NIP1 = NJ + 1, NI + 1
    TOTAL = NI * NJ * NK

    with h5py.File(H5_PATH, 'r') as f:
        pts_full = f['RESQML/0a4267f9-0c84-4cc8-b2ef-f3bc7eb5739d/Points'][:]
        geom_def = f['RESQML/0a4267f9-0c84-4cc8-b2ef-f3bc7eb5739d/CellGeometryIsDefined'][:]
        poro_full = f['RESQML/871263aa-62e5-48bb-adb5-da70170fae34/values_patch0'][:]

    pts_flat = pts_full.reshape(-1, 3)

    def cidx(k, j, i):
        return k * NJP1 * NIP1 + j * NIP1 + i

    i_arr, j_arr, k_arr = np.meshgrid(np.arange(NI), np.arange(NJ), np.arange(NK), indexing='ij')
    i_arr, j_arr, k_arr = i_arr.flatten(), j_arr.flatten(), k_arr.flatten()

    c0 = cidx(k_arr, j_arr, i_arr)
    c1 = cidx(k_arr, j_arr, i_arr + 1)
    c2 = cidx(k_arr, j_arr + 1, i_arr + 1)
    c3 = cidx(k_arr, j_arr + 1, i_arr)
    c4 = cidx(k_arr + 1, j_arr, i_arr)
    c5 = cidx(k_arr + 1, j_arr, i_arr + 1)
    c6 = cidx(k_arr + 1, j_arr + 1, i_arr + 1)
    c7 = cidx(k_arr + 1, j_arr + 1, i_arr)

    corners = np.column_stack([c0, c1, c2, c3, c4, c5, c6, c7])
    conn = np.hstack([np.full((TOTAL, 1), 8), corners]).flatten().astype(np.int64)
    cell_types = np.full(TOTAL, pv.CellType.HEXAHEDRON, dtype=np.uint8)

    ugrid = pv.UnstructuredGrid(conn.tolist(), cell_types.tolist(), pts_flat.tolist())
    ugrid.cell_data['PORO'] = poro_full.flatten(order='F')
    ugrid.cell_data['ACTNUM'] = geom_def.flatten(order='F').astype(float)

    active = ugrid.threshold([0.5, 1.5], scalars='ACTNUM')
    active.points[:, 2] = -active.points[:, 2]

    _grid_cache = active
    return _grid_cache


@app.get("/")
def read_root():
    return {"project": "SmartModelling Spike", "dataset": "Petrel Export (297x173x30)"}


@app.get("/health")
def health_check():
    return {"status": "ok", "grid_loaded": _grid_cache is not None}


@app.get("/api/grid/sample")
def get_sample_grid():
    """Return active grid surface as VTP binary for VTK.js with PORO color data."""
    active_grid = build_grid()

    # Convert cell data to point data so extract_surface preserves colors
    active_grid = active_grid.cell_data_to_point_data()

    # Extract surface as Polydata
    surface = active_grid.extract_surface()

    # Ensure PORO is the active scalar for VTK.js coloring
    surface.set_active_scalars('PORO')

    with tempfile.NamedTemporaryFile(suffix=".vtp", delete=False) as tmp:
        tmp_path = tmp.name
    surface.save(tmp_path, binary=True)
    with open(tmp_path, "rb") as f:
        data = f.read()
    os.remove(tmp_path)

    return Response(content=data, media_type="application/octet-stream")


@app.get("/api/grid/info")
def get_grid_info():
    """Return grid metadata."""
    active_grid = build_grid()
    return {
        "total_cells": 297 * 173 * 30,
        "active_cells": active_grid.n_cells,
        "ni": 297, "nj": 173, "nk": 30,
        "poro_mean": float(active_grid.cell_data['PORO'].mean()),
        "poro_range": [float(active_grid.cell_data['PORO'].min()),
                       float(active_grid.cell_data['PORO'].max())],
    }


@app.websocket("/ws/progress")
async def websocket_progress(websocket: WebSocket):
    await websocket.accept()
    for i in range(101):
        await websocket.send_json({"progress": i, "stage": "loading"})
        await asyncio.sleep(0.03)  # faster for demo (3s total vs 5s)
