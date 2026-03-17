import random
import numpy as np

def get_signer_latency(dist: str, offline_prob: float) -> float:
    """
    Returns a latency value in seconds based on distribution.
    If signer is offline (based on offline_prob), returns float('inf').
    """
    if random.random() < offline_prob:
        return float('inf')

    if dist == 'uniform':
        # Uniform [0.5, 3.0] based on typical interaction times
        return random.uniform(0.5, 3.0)
    elif dist == 'normal':
        # Normal (mean=1.5, std=0.5), clipped at 0.1
        val = random.gauss(1.5, 0.5)
        return max(0.1, val)
    elif dist == 'lognormal':
        # Lognormal (mu=0, sigma=0.5), typical for user response times
        val = random.lognormvariate(0, 0.5)
        return max(0.1, val)
    elif dist == 'exponential':
         # Exponential (mean=2.0)
        return random.expovariate(1.0/2.0)
    else:
        # Default fallback
        return 1.0

def get_bundler_wait_latency(dist: str, mean: float) -> float:
    """
    Simulates time in seconds the UserOp sits in mempool before picked by a bundler.
    """
    if dist == 'exponential':
        return random.expovariate(1.0/mean)
    elif dist == 'uniform':
        # Uniform [0, 2*mean]
        return random.uniform(0, mean * 2)
    else:
        return mean
