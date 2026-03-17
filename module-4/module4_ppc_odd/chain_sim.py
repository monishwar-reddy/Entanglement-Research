import numpy as np

class ChainSimulator:
    def __init__(self, block_time: float, 
                 p_builder_censor: float, 
                 inclusion_timeout_blocks: int,
                 p_nonce_jam: float,
                 nonce_jam_delay_blocks: int):
        self.block_time = block_time
        self.p_builder_censor = p_builder_censor
        self.inclusion_timeout_blocks = inclusion_timeout_blocks
        self.p_nonce_jam = p_nonce_jam
        self.nonce_jam_delay_blocks = nonce_jam_delay_blocks

    def try_include_bundle(self, 
                           submission_time: float, 
                           current_block_height: int) -> tuple[bool, int, str, bool]: 
                           # success, inclusion_block/fail_block, reason, nonce_race_occured
        
        # Determine current block at submission_time
        # (Assuming simulation starts at t=0, block 0 at t=0)
        # Block N starts at N*block_time
        # Earliest inclusion block is ceil(submission_time / block_time)
        first_possible_block = int(np.ceil(submission_time / self.block_time))

        nonce_race_occurred = False
        
        # Check for nonce race at the start (simplification: jam happens around submission)
        # With probability p_nonce_jam, another attempt locks/consumes nonce
        # If jam occurs, we can fail instantly OR delay. 
        # Prompt says: "either delay inclusion by extra blocks (serialization) OR fail with failure_reason=nonce_race"
        # We will choose: Delay logic (serialization) primarily, but could also make it a hard failure.
        # "If nonce contention occurs: either delay inclusion... OR fail..."
        # Let's model it as a delay to inclusion start time, but mark the event.
        
        start_block_offset = 0
        if np.random.random() < self.p_nonce_jam:
            nonce_race_occurred = True
            # For this sim, let's treat it as a delay. The concurrent tx takes precedence.
            # We wait `nonce_jam_delay_blocks` before our nonce is valid/we retry.
            start_block_offset = self.nonce_jam_delay_blocks
            
        current_check_block = first_possible_block + start_block_offset

        # Attempt inclusion for up to timeout blocks
        # timeout is relative to submission or "readiness". 
        # Typically timeout is from submission. 
        end_block = first_possible_block + self.inclusion_timeout_blocks

        while current_check_block <= end_block:
            # Check builder censorship
            # "with probability p_builder_censor_pair, the builder refuses the pair for that block"
            is_censored = np.random.random() < self.p_builder_censor
            
            if not is_censored:
                # Included!
                return True, current_check_block, "success", nonce_race_occurred
            
            # If censored, try next block
            current_check_block += 1
            
        # If loop finishes without inclusion
        return False, end_block, "builder_censorship", nonce_race_occurred
