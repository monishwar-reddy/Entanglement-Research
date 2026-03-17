import numpy as np

def get_signer_delay(dist_type: str, seed: int = None) -> float:
    """
    Returns a random delay in seconds based on the distribution type.
    """
    if seed is not None:
        np.random.seed(seed)
        
    if dist_type == "lognormal":
        # log-normal distribution: mu=0, sigma=1 (example parameters, can be tuned)
        # Often used to model latency. 
        # Mean = exp(mu + sigma^2/2) ~ exp(0.5) ~ 1.6s
        # Scale to match roughly 1-5s typical latency
        return np.random.lognormal(mean=0.5, sigma=0.8)
        
    elif dist_type == "uniform":
        # uniform distribution between 0.1 and 5.0 seconds
        return np.random.uniform(0.1, 5.0)
        
    elif dist_type == "exponential":
        # exponential with lambda=1/2 (mean 2s)
        return np.random.exponential(scale=2.0)
        
    else:
        # constant default
        return 1.0

def is_offline(probability: float, seed: int = None) -> bool:
    if seed is not None:
        np.random.seed(seed)
    return np.random.random() < probability
