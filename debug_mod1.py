
import sys
import os
sys.path.append(os.getcwd())
# Adapter path setup is in runner/adapter
# Let's try importing Module 1 adapter manually
import importlib.util

path = "d:/entanglement-2/module-1/adapter.py"
spec = importlib.util.spec_from_file_location("mod1_adapter", path)
mod1 = importlib.util.module_from_spec(spec)
sys.modules["mod1_adapter"] = mod1
spec.loader.exec_module(mod1)

from benchmark.config import BenchmarkConfig
conf = BenchmarkConfig(runs=2)
recs = mod1.run_module(conf)
print(f"Records: {len(recs)}")
print(recs[0])
