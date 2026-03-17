class GasModel:
    def __init__(self, effect_gas: int, effective_gas_price: int):
        self.effect_gas = effect_gas
        self.effective_gas_price = effective_gas_price

    def calculate_gas_cost(self, success: bool) -> int:
        if success:
            # Charge gas ONCE per successful pair
            # effect_tx_gas * effective_gas_price
            # witness receipt gasUsed = 0 => add 0
            return self.effect_gas * self.effective_gas_price
        else:
            return 0
