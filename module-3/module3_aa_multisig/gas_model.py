from dataclasses import dataclass

@dataclass
class GasConfig:
    # Defaults from prompt
    account_validation_base_gas: int = 25000
    sigcheck_gas_per_signature: int = 5000
    base_userop_overhead_gas: int = 35000    # EntryPoint accounting + calldata
    handleops_tx_overhead_gas: int = 45000   # Main TX cost
    execution_gas: int = 21000               # Simple transfer

def calculate_gas_needed(config: GasConfig, m: int) -> int:
    """
    Returns total gas units consumed:
    UserOp validation + Execution + HandleOps overhead
    """
    validation_gas = config.account_validation_base_gas + (m * config.sigcheck_gas_per_signature)
    total_gas = (
        config.base_userop_overhead_gas +
        validation_gas +
        config.execution_gas +
        config.handleops_tx_overhead_gas
    )
    return total_gas

def calculate_gas_cost_wei(gas_units: int, base_fee: int, max_fee: int, max_priority_fee: int) -> int:
    """
    Calculates cost using EIP-1559 logic.
    effective_gas_price = min(max_fee, base_fee + max_priority_fee)
    """
    effective_gas_price = min(max_fee, base_fee + max_priority_fee)
    return gas_units * effective_gas_price
