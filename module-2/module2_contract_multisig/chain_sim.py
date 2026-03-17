
import numpy as np
from dataclasses import dataclass

@dataclass
class ChainParams:
    block_time_seconds: float
    base_fee_gwei: float
    max_fee_gwei: float
    max_priority_fee_gwei: float
    p_censor: float # Probability per block that a valid tx is NOT included (censorship/congestion)
    inclusion_timeout_blocks: int

class BlockSimulator:
    def __init__(self, params: ChainParams, rng: np.random.Generator):
        self.params = params
        self.rng = rng

    def get_inclusion_delay(self) -> int:
        """
        Samples the number of blocks effectively waited for inclusion.
        Uses a geometric distribution based on (1 - p_censor).
        Returns delay in blocks (0 means included in the next immediate block after broadcast).
        Wait, usually 0 is impossible if broadcast happen within a block interval?
        Actually, let's assume if broadcast at t, it can be included at earliest in block ceil(t/block_time).
        However, here we are modeling *extra* delay due to censorship.
        Let's interpret:
          delay = 0 means included in the very first eligible block.
          delay = k means included in the (k+1)-th eligible block.
        
        Geometric(p) supports count of failures before first success. P(X=k) = (1-p)^k * p.
        Here success prob p = 1 - p_censor.
        """
        if self.params.p_censor >= 1.0:
            return 999999 # Infinite delay
        
        # numpy geometric gives number of TRIALS to get first success (1-based).
        # We want failures (0-based delay).
        # p = probability of inclusion per block
        p_include = 1.0 - self.params.p_censor
        trials = self.rng.geometric(p_include)
        return trials - 1

    def is_included(self, delay_blocks: int) -> bool:
        return delay_blocks <= self.params.inclusion_timeout_blocks

    def get_effective_gas_price_wei(self) -> int:
        base_fee = int(self.params.base_fee_gwei * 1e9)
        max_fee = int(self.params.max_fee_gwei * 1e9)
        max_priority = int(self.params.max_priority_fee_gwei * 1e9)
        
        # effective_gas_price = min(maxFeePerGas, baseFeePerGas + maxPriorityFeePerGas)
        # Using EIP-1559 logic.
        # We assume base_fee is constant for this simple sim, or we could vary it.
        # The prompt implies base_fee is a config input, likely static for a run.
        return min(max_fee, base_fee + max_priority)

    def seconds_to_blocks(self, seconds: float) -> int:
        # blocks = ceil(seconds / block_time_seconds)
        if seconds <= 0: return 0
        return int(np.ceil(seconds / self.params.block_time_seconds))
