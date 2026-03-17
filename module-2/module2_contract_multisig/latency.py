
import numpy as np

def sample_latency(n: int, dist: str, rng: np.random.Generator, 
                  uniform_low: float = 0.5, uniform_high: float = 5.0,
                  normal_loc: float = 2.0, normal_scale: float = 1.0,
                  lognormal_mean: float = 0.0, lognormal_sigma: float = 1.0) -> np.ndarray:
    """
    Samples latencies for N participants based on the specified distribution.
    """
    if dist == 'uniform':
        return rng.uniform(uniform_low, uniform_high, size=n)
    elif dist == 'normal':
        latencies = rng.normal(normal_loc, normal_scale, size=n)
        return np.maximum(0.1, latencies) # Ensure positive latency
    elif dist == 'lognormal':
        # lognormal parameters (mu, sigma) of the underlying normal distribution
        # If mean/sigma are for the lognormal distribution itself, we need to convert.
        # But typically here, we just use the params directly for ease unless specified otherwise.
        # Assuming lognormal_mean corresponds to mu and sigma to sigma of the underlying normal.
        return rng.lognormal(lognormal_mean, lognormal_sigma, size=n)
    else:
        raise ValueError(f"Unknown distribution: {dist}")

def check_offline(n: int, offline_prob: float, rng: np.random.Generator) -> np.ndarray:
    """Returns boolean array of length n, True if online, False if offline."""
    return rng.random(n) > offline_prob
