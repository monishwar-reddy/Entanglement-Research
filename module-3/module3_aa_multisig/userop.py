from dataclasses import dataclass, field
from typing import List

@dataclass
class UserOperation:
    sender: str
    nonce: int
    call_data: str   # Mock data
    signatures: List[int] # List of signer IDs
    
    # Gas limits
    call_gas_limit: int = 100000
    verification_gas_limit: int = 100000
    pre_verification_gas: int = 21000
    max_fee_per_gas: int = 0
    max_priority_fee_per_gas: int = 0

    def get_signature_bytes(self) -> int:
        """
        Estimate signature size: 
        Typically 65 bytes per signature + some overhead.
        """
        return len(self.signatures) * 65

    def get_packed_user_op(self) -> str:
        """
        Mock packing for artifacts counting.
        """
        return f"UserOp(sender={self.sender}, sig_count={len(self.signatures)})"
