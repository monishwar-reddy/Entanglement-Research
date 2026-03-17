from dataclasses import dataclass, field
import random

@dataclass
class BundlerConfig:
    p_nonce_race: float
    p_bundler_reject: float
    p_censor: float
    inclusion_timeout_blocks: int
    wait_dist: str
    wait_mean: float

def simulate_bundler_wait_and_inclusion(config: BundlerConfig, time_to_ready: float, block_time: float) -> tuple:
    """
    Returns (success, failure_reason, wait_seconds, inclusion_delay_blocks)
    """
    # 1. Nonce Race
    if random.random() < config.p_nonce_race:
        # Failure occurs "after submission" or parallel to it
        # Model: another op lands first
        return False, "nonce_race", 0.0, 0
    
    # 2. Bundler Rejection (static checks failed or reputation)
    if random.random() < config.p_bundler_reject:
        return False, "bundler_rejection", 0.0, 0
    
    # 3. Wait in mempool
    # Using latency helper but need to import it or recreate
    # Recreate simply here to avoid circular dep if any
    wait_sec = 0.0
    if config.wait_dist == 'exponential':
        wait_sec = random.expovariate(1.0/config.wait_mean) if config.wait_mean > 0 else 0
    elif config.wait_dist == 'uniform':
        wait_sec = random.uniform(0, config.wait_mean * 2)
    else:
        wait_sec = config.wait_mean

    # 4. Inclusion Delay (blocks)
    # Simple model: geometric distribution or just random blocks
    # Prompt says: "wait seconds sampled... then inclusion delay blocks sampled"
    # Let's say getting into a block takes 1 block minimum if not censored
    # We can model inclusion delay as geometric or just uniform 1-3 blocks typical
    inclusion_blocks = 1 + int(random.expovariate(0.5)) # mean 2 blocks delay
    
    # 5. Censorship / Timeout
    # If builder censors, it might never get included or take too long
    if random.random() < config.p_censor:
        # Fails due to timeout
        return False, "builder_censorship", wait_sec, config.inclusion_timeout_blocks
        
    if inclusion_blocks > config.inclusion_timeout_blocks:
        return False, "builder_censorship", wait_sec, config.inclusion_timeout_blocks

    return True, "success", wait_sec, inclusion_blocks
