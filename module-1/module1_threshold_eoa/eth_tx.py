from eth_account import Account
from eth_utils import to_bytes, keccak

def create_and_sign_tx(private_key_hex: str, nonce: int = 0, chain_id: int = 1) -> tuple:
    """
    Creates a type-2 EIP-1559 transaction and signs it with the provided private key.
    Returns (signed_tx_hex, tx_hash_hex)
    """
    # Dummy EOA address for demonstration
    dummy_to = "0xc0ffee254729296a45a3885639AC7E10F9d54979"
    
    tx = {
        'nonce': nonce,
        'to': dummy_to,
        'value': 1000000000000000, # 0.001 ETH
        'gas': 21000,
        'maxFeePerGas': 2000000000, # 2 gwei
        'maxPriorityFeePerGas': 1000000000, # 1 gwei
        'chainId': chain_id,
        'data': b'',
        'type': 2
    }
    
    # Sign with the key (simulating the final aggregation step signing with group key)
    account = Account.from_key(private_key_hex)
    signed_tx = account.sign_transaction(tx)
    
    return signed_tx.raw_transaction.hex(), signed_tx.hash.hex()
