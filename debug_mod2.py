
import sys
import os
import importlib.util

sys.path.append(os.getcwd())

path = "d:/entanglement-2/module-2/adapter.py"
spec = importlib.util.spec_from_file_location("mod2_adapter", path)
mod2 = importlib.util.module_from_spec(spec)
sys.modules["mod2_adapter"] = mod2
spec.loader.exec_module(mod2)

from benchmark.config import BenchmarkConfig
conf = BenchmarkConfig(runs=2)
recs = mod2.run_module(conf)
print(f"Records: {len(recs)}")
print(recs[0])
