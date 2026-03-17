
from dataclasses import dataclass

@dataclass
class GasConfig:
    approval_gas: int
    execute_gas: int
    # overheads or signatures check could be folded into execute_gas if needed
    
def calculate_gas_costs(
    approvals_mined: int,
    execute_mined: bool,
    gas_config: GasConfig,
    effective_gas_price_wei: int
) -> int:
    """
    Calculates total gas paid in Wei.
    total = (approvals_mined * approval_gas + (1 if execute_mined else 0) * execute_gas) * gas_price
    """
    total_gas_units = (approvals_mined * gas_config.approval_gas)
    if execute_mined:
        total_gas_units += gas_config.execute_gas
        
    return total_gas_units * effective_gas_price_wei
