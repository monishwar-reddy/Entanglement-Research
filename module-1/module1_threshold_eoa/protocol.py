import hmac
import hashlib
from typing import List, Tuple, Optional
from module1_threshold_eoa.latency import LatencySampler

class Signer:
    def __init__(self, signer_id: int, offline_prob: float, delay_sampler: LatencySampler, secret: bytes):
        self.signer_id = signer_id
        self.offline_prob = offline_prob
        self.delay_sampler = delay_sampler
        self.secret = secret

    def get_approval(self, tx_digest: bytes) -> Tuple[Optional[bytes], float]:
        """
        Simulate signer checking and approving a request.
        Returns (approval_hmac, delay_seconds).
        Returns (None, 0.0) if the signer is offline.
        """
        # Determine if offline
        if self.delay_sampler.rng.random() < self.offline_prob:
            return None, 0.0
            
        # Determine response time
        delay = self.delay_sampler.sample()
        
        # Create "approval" (HMAC of digest)
        approval = hmac.new(self.secret, tx_digest, hashlib.sha256).digest()
        
        return approval, delay

class Coordinator:
    def __init__(self, t: int, timeout: float):
        self.t = t
        self.timeout = timeout

    def run_round(self, signers: List[Signer], tx_digest: bytes) -> Tuple[List[int], Optional[float], bool]:
        """
        Simulate a signing round.
        Returns:
            - List of participant IDs who contributed to the quorum
            - ready_time (float): The time when the t-th approval was received
            - success (bool): True if t approvals were received within timeout
        """
        approvals = []
        
        # Collect responses from all signers
        for signer in signers:
            sig, delay = signer.get_approval(tx_digest)
            if sig is not None:
                approvals.append((signer.signer_id, delay))
                
        # Sort approvals by arrival time
        approvals.sort(key=lambda x: x[1])
        
        # Check sufficient approvals
        if len(approvals) < self.t:
            return [], None, False
            
        # Check timing constraints
        # The quorum is complete when the t-th signer arrives
        participant_approvals = approvals[:self.t]
        ready_time = participant_approvals[-1][1]
        
        if ready_time > self.timeout:
            # Failed due to timeout
            return [], None, False
            
        participants = [p[0] for p in participant_approvals]
        return participants, ready_time, True
