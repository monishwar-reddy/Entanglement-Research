
import random
import numpy as np

def init_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
