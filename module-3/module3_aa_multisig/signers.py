from dataclasses import dataclass, field
from typing import List, Tuple
import random
from latency import get_signer_latency

@dataclass
class Signer:
    id: int
    dist: str
    offline_prob: float
    current_latency: float = 0.0

    def generate_latency(self) -> float:
        self.current_latency = get_signer_latency(self.dist, self.offline_prob)
        return self.current_latency

def collect_signatures(signers: List[Signer], m: int, timeout: float) -> Tuple[bool, float, List[int], str]:
    """
    Returns (success, time_to_ready, approved_signer_ids, reason)
    success: True if M signatures gathered within timeout
    time_to_ready: max latency of the Mth signer
    """
    latencies = [] # (latency, signer_id)
    for s in signers:
        lat = s.generate_latency()
        latencies.append((lat, s.id))
    
    # Sort by latency
    latencies.sort(key=lambda x: x[0])
    
    # Check if we have M valid signers
    # Filter out offline/inf
    valid = [x for x in latencies if x[0] != float('inf')]
    
    if len(valid) < m:
        return False, 0.0, [], "signer_dropout_insufficient_quorum"
    
    # Check if Mth signer is within timeout
    mth_latency = valid[m-1][0]
    if mth_latency > timeout:
        return False, mth_latency, [], "signer_delay_timeout"
        
    approvers = [x[1] for x in valid[:m]]
    return True, mth_latency, approvers, "success"
