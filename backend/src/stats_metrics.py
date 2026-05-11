"""Statistical metrics: KL divergence, Wasserstein distance, KS test.

Placeholder for V0.5 alpha - full implementation will include:
- Kullback-Leibler divergence
- Wasserstein (Earth Mover's) distance
- Kolmogorov-Smirnov two-sample test
- Variogram curve comparison
- Histogram overlap metrics

Currently, these functions are implemented inline in
backend/scripts/run_exp_c.py for the Spike experiment.
"""

import numpy as np
from scipy.stats import wasserstein_distance, ks_2samp


def kl_divergence(hist_p, hist_q, eps=1e-10):
    """KL divergence between two histograms."""
    p = hist_p + eps
    q = hist_q + eps
    return np.sum(p * np.log(p / q))


def variogram_relative_diff(gamma_a, gamma_b):
    """Relative L2 difference between two variogram curves."""
    return np.linalg.norm(gamma_a - gamma_b) / (np.linalg.norm(gamma_a) + 1e-10)
