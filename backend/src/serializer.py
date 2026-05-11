"""PyVista to VTK.js binary serializer.

Placeholder for V0.5 alpha - full implementation will include:
- PyVista mesh -> VTP/VTU binary serialization
- Apache Arrow IPC format support
- Gzip compression for large meshes
- Server-side subregion extraction

Currently, the serialization logic is inline in backend/main.py.
"""

import io
import os
import tempfile


def mesh_to_vtp_binary(mesh):
    """Serialize a PyVista mesh to VTP binary format for VTK.js."""
    with tempfile.NamedTemporaryFile(suffix=".vtp", delete=False) as tmp:
        tmp_path = tmp.name
    mesh.save(tmp_path, binary=True)
    with open(tmp_path, "rb") as f:
        data = f.read()
    os.remove(tmp_path)
    return data
