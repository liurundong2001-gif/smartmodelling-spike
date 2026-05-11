"""Geometry metrics: Hausdorff distance, surface comparison.

Placeholder for V0.5 alpha - full implementation will include:
- Hausdorff distance (bidirectional nearest-neighbor)
- Mean surface distance
- Mesh-to-mesh comparison
- Error distribution statistics

Currently, these functions are implemented inline in
backend/scripts/run_exp_b.py for the Spike experiment.
"""


def hausdorff_distance(pts_a, pts_b):
    """Bidirectional Hausdorff distance between two point clouds."""
    from scipy.spatial import cKDTree
    tree_a = cKDTree(pts_a)
    tree_b = cKDTree(pts_b)
    dist_a_to_b, _ = tree_b.query(pts_a)
    dist_b_to_a, _ = tree_a.query(pts_b)
    return max(dist_a_to_b.max(), dist_b_to_a.max())


def mean_surface_distance(pts_a, pts_b):
    """Mean distance between two point clouds (chamfer-like)."""
    from scipy.spatial import cKDTree
    tree_a = cKDTree(pts_a)
    tree_b = cKDTree(pts_b)
    d_ab, _ = tree_b.query(pts_a)
    d_ba, _ = tree_a.query(pts_b)
    return (d_ab.mean() + d_ba.mean()) / 2.0
