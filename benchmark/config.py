
from dataclasses import dataclass
from typing import Literal

@dataclass
class BenchmarkConfig:
    n: int = 5
    m: int = 3
    runs: int = 100
    seed: int = 42
    dist: Literal["uniform", "normal", "lognormal"] = "uniform"
    offline_prob: float = 0.05
    timeout_seconds: float = 60.0
    block_time_seconds: float = 12.0
    
    # Gas config
    base_fee_gwei: float = 10.0
    max_fee_gwei: float = 20.0
    max_priority_gwei: float = 2.0
    
    # Failure rates
    p_nonce_race: float = 0.01
    p_censor: float = 0.01
    p_bundler_reject: float = 0.01
    inclusion_timeout_blocks: int = 50
    
    # PPC specific
    ppc_pair_censor_prob: float = 0.05
    ppc_nonce_jam_prob: float = 0.01
    ppc_nonce_jam_delay_blocks: int = 5
