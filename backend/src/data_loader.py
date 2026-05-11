"""Data loading utilities for the new Petrel-exported dataset."""

import os
import zipfile
import numpy as np
import pandas as pd
import lasio
import pyvista as pv

NEW_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../new data"))
EPC_PATH = os.path.join(NEW_DATA_DIR, "grid.epc")
PORO_PATH = os.path.join(NEW_DATA_DIR, "孔隙度场")

# Grid dimensions from EPC: Ni=297, Nj=173, Nk=30
NI, NJ, NK = 297, 173, 30
TOTAL_CELLS = NI * NJ * NK  # 1,541,430

# Well files mapping
WELL_FILES = {
    "MY1H": {
        "las": os.path.join(NEW_DATA_DIR, "MY1Hlogs"),
        "traj": os.path.join(NEW_DATA_DIR, "MY1H轨迹"),
    },
    "MA45X": {
        "las": os.path.join(NEW_DATA_DIR, "MA45Xlogs"),
        "traj": os.path.join(NEW_DATA_DIR, "MA45X轨迹"),
    },
    "MA48H": {
        "las": os.path.join(NEW_DATA_DIR, "MA48Hlogs"),
        "traj": os.path.join(NEW_DATA_DIR, "Ma48H轨迹"),
    },
    "MA51X": {
        "las": os.path.join(NEW_DATA_DIR, "MA51X"),
        "traj": os.path.join(NEW_DATA_DIR, "MA51X轨迹"),
    },
    "X205_X": {
        "las": os.path.join(NEW_DATA_DIR, "X205_Xlogs"),
        "traj": os.path.join(NEW_DATA_DIR, "X205_X轨迹"),
    },
}


def parse_epc_objects(epc_path=None):
    """Parse the RESQML EPC file (ZIP) and list all contained objects."""
    if epc_path is None:
        epc_path = EPC_PATH
    objects = []
    with zipfile.ZipFile(epc_path, "r") as z:
        for name in z.namelist():
            if name.startswith("obj_") and name.endswith(".xml") and "rels" not in name:
                obj_type = name.split("_", 1)[1].rsplit("_", 1)[0]
                uuid = name.rsplit("_", 1)[-1].replace(".xml", "")
                xml_content = z.read(name).decode("utf-8")
                # Extract title
                title_start = xml_content.find("<eml20:Title")
                if title_start > 0:
                    title_tag_end = xml_content.find(">", title_start)
                    title_end = xml_content.find("</eml20:Title>", title_tag_end)
                    title = xml_content[title_tag_end + 1 : title_end]
                else:
                    title = "N/A"
                objects.append({"type": obj_type, "uuid": uuid, "title": title, "file": name})
    return objects


def load_porosity(poro_path=None):
    """Load the Petrel-exported porosity property file.

    Format: PETREL: Properties header (3 lines), then whitespace-separated float values.
    Null value is -99.00.
    Returns: 3D numpy array with shape (NK, NJ, NI) matching xtgeo ordering.
    """
    if poro_path is None:
        poro_path = PORO_PATH
    with open(poro_path, "r") as f:
        lines = f.readlines()
    data_lines = lines[3:]  # Skip "PETREL: Properties", "1", "TCMR unit1 scale1"
    values = np.array([float(line.strip()) for line in data_lines if line.strip()], dtype=np.float64)

    if values.size != TOTAL_CELLS:
        print(f"Warning: expected {TOTAL_CELLS} values, got {values.size}")

    # Reshape: Petrel exports in Fortran order (K fastest, then J, then I)
    # xtgeo convention: (nk, nj, ni) with Fortran ordering
    poro_3d = values.reshape((NK, NJ, NI), order="F")
    return poro_3d, values


def build_regular_grid(poro_values_flat=None, di=50.0, dj=50.0, dk=5.0):
    """Build a regular IJK grid based on known dimensions.

    Since the HDF5 geometry file is unavailable, we construct a regular Cartesian grid
    using well head coordinates to estimate the origin.

    Returns: pyvista.UnstructuredGrid with cell_data["PORO"] and cell_data["ACTNUM"].
    """
    # Estimate origin from well head coordinates (use minimums with some margin)
    x_origin = 15414000.0
    y_origin = 5102000.0
    z_top = 300.0  # approximate top of model (Z increases downward is false)

    # Build corner point coordinates for a regular grid
    # Each grid cell has 8 corners
    x = np.linspace(x_origin, x_origin + NI * di, NI + 1)
    y = np.linspace(y_origin, y_origin + NJ * dj, NJ + 1)
    # Z increases upward (ZIncreasingDownward=false), so top-down
    z = np.linspace(z_top, z_top - NK * dk, NK + 1)

    # Build unstructured grid using pyvista's structured grid approach
    grid_pv = pv.StructuredGrid(
        x.reshape(-1, 1, 1) + np.zeros((NI + 1, NJ + 1, NK + 1)),
        y.reshape(1, -1, 1) + np.zeros((NI + 1, NJ + 1, NK + 1)),
        z.reshape(1, 1, -1) + np.zeros((NI + 1, NJ + 1, NK + 1)),
    )

    # Convert to unstructured grid for cell data assignment
    ugrid = grid_pv.cast_to_unstructured_grid()

    # Assign porosity and ACTNUM
    if poro_values_flat is not None:
        ugrid.cell_data["PORO"] = poro_values_flat
        # ACTNUM: active if PORO > -90 (null value is -99)
        actnum = (poro_values_flat > -90).astype(np.float64)
        ugrid.cell_data["ACTNUM"] = actnum

    return ugrid


def load_well_trajectory(traj_path):
    """Load a Petrel well trace file.

    Format: TAB-separated with header lines starting with #.
    Columns: MD, X, Y, Z, TVD, DX, DY, AZIM, INCL, DLS
    Returns: pandas DataFrame with parsed trajectory data.
    """
    # Find the header line that starts the data
    with open(traj_path, "r") as f:
        lines = f.readlines()

    data_start = None
    col_names = None
    for i, line in enumerate(lines):
        if line.strip().startswith("#") or line.strip() == "":
            continue
        # Check if this looks like a column header
        parts = line.strip().split()
        if len(parts) >= 6:
            # Check if these are column names or data
            try:
                float(parts[0])
                # This is data, the header is the previous non-comment line
                data_start = i
                break
            except ValueError:
                col_names = parts
                data_start = i + 1
                break

    if data_start is None:
        raise ValueError(f"Could not find data start in {traj_path}")

    # Parse data lines
    data = []
    for line in lines[data_start:]:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and not stripped.startswith("==="):
            parts = stripped.split()
            try:
                data.append([float(p) for p in parts])
            except ValueError:
                continue

    if col_names is None:
        col_names = ["MD", "X", "Y", "Z", "TVD", "DX", "DY", "AZIM", "INCL", "DLS"]

    # Truncate columns if data has fewer columns than names
    n_cols = min(len(col_names), len(data[0]) if data else 0)
    df = pd.DataFrame(data, columns=col_names[:n_cols])
    return df


def load_well_las(las_path):
    """Load a LAS format well log file.

    Returns: lasio.LASFile object.
    """
    return lasio.read(las_path)


def load_all_wells():
    """Load all well trajectories and LAS files.

    Returns: dict mapping well name to {"trajectory": DataFrame, "las": LASFile}.
    """
    wells = {}
    for name, paths in WELL_FILES.items():
        well_data = {}
        if os.path.exists(paths["traj"]):
            well_data["trajectory"] = load_well_trajectory(paths["traj"])
            print(f"  {name}: trajectory ({len(well_data['trajectory'])} points)")
        if os.path.exists(paths["las"]):
            try:
                well_data["las"] = load_well_las(paths["las"])
                curves = [c.mnemonic for c in well_data["las"].curves]
                print(f"  {name}: LAS ({len(curves)} curves: {', '.join(curves[:8])}...)")
            except Exception as e:
                print(f"  {name}: LAS load error - {e}")
        wells[name] = well_data
    return wells


def get_grid_extent_from_wells(wells):
    """Estimate grid bounding box from well trajectories."""
    all_x, all_y, all_z = [], [], []
    for name, data in wells.items():
        if "trajectory" in data:
            df = data["trajectory"]
            all_x.extend(df["X"].values)
            all_y.extend(df["Y"].values)
            all_z.extend(df["Z"].values)
    if all_x:
        return {
            "xmin": min(all_x), "xmax": max(all_x),
            "ymin": min(all_y), "ymax": max(all_y),
            "zmin": min(all_z), "zmax": max(all_z),
        }
    return None
