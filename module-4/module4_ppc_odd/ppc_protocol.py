from dataclasses import dataclass
import numpy as np
from latency import get_signer_delay, is_offline

# Shared nonce state for the simulation run (reused across attempts if we ran sequential attempts)
# The prompt implies a single spend attempt per 'run' in the main loop, OR multiple concurrent.
# But "Model shared nonce as a single integer shared across attempts" and "simulate concurrency via...".
# The simplest interpretation for the requested metrics is one spend attempt per "run",
# but heavily influenced by external factors (nonce jamming).

class SharedNonceState:
    def __init__(self, check_jam_prob: float):
        self.value = 0
        self.check_jam_prob = check_jam_prob
        self.jammed = False

    def check_contention(self) -> bool:
        """Returns True if nonce is jammed by a competitor this block/attempt."""
        return np.random.random() < self.check_jam_prob

    def increment(self):
        self.value += 1

@dataclass
class PPCBundle:
    run_id: int
    signerA_ready_time: float
    signerB_ready_time: float
    submitted_time: float

class PPCOddSigner:
    def __init__(self, name: str, offline_prob: float, dist: str):
        self.name = name
        self.offline_prob = offline_prob
        self.dist = dist
        self.is_offline = False
        self.ready_time = 0.0

    def prepare(self, current_time: float):
        self.is_offline = is_offline(self.offline_prob)
        if not self.is_offline:
            delay = get_signer_delay(self.dist)
            self.ready_time = current_time + delay
        else:
            self.ready_time = float('inf')

class SpendAttempt:
    def __init__(self, run_id: int, signer_a: PPCOddSigner, signer_b: PPCOddSigner,  current_time: float):
        self.run_id = run_id
        self.signer_a = signer_a
        self.signer_b = signer_b
        self.star_time = current_time
        
        # Determine offline status and ready times
        self.signer_a.prepare(current_time)
        self.signer_b.prepare(current_time)
        
    def get_ready_time(self) -> float:
        if self.signer_a.is_offline or self.signer_b.is_offline:
            return float('inf')
        return max(self.signer_a.ready_time, self.signer_b.ready_time)

    def is_failure_offline(self) -> bool:
        return self.signer_a.is_offline or self.signer_b.is_offline
