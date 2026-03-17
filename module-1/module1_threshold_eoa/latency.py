import numpy as np

class LatencySampler:
    def __init__(self, dist_type: str, seed: int = 42, **kwargs):
        self.rng = np.random.default_rng(seed)
        self.dist_type = dist_type.lower()
        self.kwargs = kwargs

    def sample(self) -> float:
        """
        Sample a latency value in seconds.
        """
        if self.dist_type == 'uniform':
            low = self.kwargs.get('low', 0.01)
            high = self.kwargs.get('high', 1.0)
            return self.rng.uniform(low, high)
            
        elif self.dist_type == 'normal':
            loc = self.kwargs.get('loc', 0.5)
            scale = self.kwargs.get('scale', 0.2)
            val = self.rng.normal(loc, scale)
            return max(0.0, val) # Clip at 0
            
        elif self.dist_type == 'lognormal':
            # Default parameters: mode at exp(mean - sigma^2)
            # Using mean=-1.0, sigma=0.5 -> center around ~0.36s
            mean = self.kwargs.get('mean', -1.0)
            sigma = self.kwargs.get('sigma', 0.5)
            return self.rng.lognormal(mean, sigma)
            
        else:
            # Fallback fixed latency
            return 0.1
